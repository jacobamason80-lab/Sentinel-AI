import asyncio
import json
import os
import sqlite3
import unicodedata
from uuid import uuid4
import time
from contextlib import closing
from datetime import datetime, timezone, timedelta
from io import BytesIO
from pathlib import Path
from threading import Lock, Thread

import httpx
import uvicorn
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from reportlab.pdfgen.canvas import Canvas

from monitor import Traffic, sample

UI = Path(__file__).parent / "ui"
HOME = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "SentinelAI"


def utc_datetime(seconds):
    """Windows CRT rejects negative timestamps in synthetic UTC windows."""
    return datetime(1970, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=seconds)


def hourly(rows, end):
    start = end - 86400
    buckets = [[start + i * 3600, None, None, 0] for i in range(24)]
    for minute, failed, locked in rows:
        if start <= minute < end:
            bucket = buckets[(minute - start) // 3600]
            bucket[1] = (bucket[1] or 0) + failed
            bucket[2] = (bucket[2] or 0) + locked
            bucket[3] += 1
    return buckets


def coverage_summary(data, rows):
    """Summarize observed minutes without inferring activity during gaps."""
    end = data["end"]
    start = end - 86400
    rows = [row for row in rows if start <= row[0] < end]
    cursor = start
    longest = 0
    # Include both edges. For equal gaps prefer the most recent interval.
    for minute in sorted(row[0] for row in rows) + [end]:
        if minute - cursor >= longest:
            longest = minute - cursor
            left, right = cursor, minute
        cursor = minute + 60
    if not rows:
        data["gap"] = "No minutes observed in the last 24 hours."
    elif not longest:
        data["gap"] = "No missing minutes in the last 24 hours."
    else:
        def utc(stamp):
            return utc_datetime(stamp).strftime("%Y-%m-%d %H:%M")
        data["gap"] = (f"Longest gap: {longest // 60:,} min "
                       f"({utc(left)} to {utc(right)} UTC)")
    return hourly(rows, end)


# SQLite stores both the original IF NOT EXISTS statement and the current
# statement in this form. Do not rewrite unfamiliar databases during upgrades.
HISTORY_SQL = "CREATE TABLE totals (minute INTEGER PRIMARY KEY, failed INTEGER, locked INTEGER)"


def prepare_history(db):
    # Validate under the same write lock as retention and overlapping updates.
    db.execute("BEGIN IMMEDIATE")
    objects = db.execute("SELECT type, name, sql FROM sqlite_schema LIMIT 2").fetchall()
    if db.execute("PRAGMA user_version").fetchone()[0] != 0:
        raise sqlite3.DatabaseError("Unrecognized history version")
    if db.execute("PRAGMA application_id").fetchone()[0] != 0:
        raise sqlite3.DatabaseError("History belongs to another application")
    if not objects:
        db.execute(HISTORY_SQL)
        return
    if objects != [("table", "totals", HISTORY_SQL)]:
        raise sqlite3.DatabaseError("Unrecognized database")
    # Neither preview creates indexes. Implicit UNIQUE indexes can silently
    # replace unrelated minutes even when the column definitions match.
    if db.execute("PRAGMA index_list(totals)").fetchone():
        raise sqlite3.DatabaseError("Unexpected history index")
    columns = db.execute("PRAGMA table_xinfo(totals)").fetchall()
    if columns != [(0, "minute", "INTEGER", 0, None, 1, 0),
                   (1, "failed", "INTEGER", 0, None, 0, 0),
                   (2, "locked", "INTEGER", 0, None, 0, 0)]:
        raise sqlite3.DatabaseError("Unexpected history schema")
    if db.execute("""SELECT 1 FROM totals WHERE
            minute % 60 != 0 OR typeof(failed) != 'integer' OR typeof(locked) != 'integer'
            OR failed < 0 OR locked < 0 OR failed + locked > 2000 LIMIT 1""").fetchone():
        raise sqlite3.DatabaseError("Invalid history counts")


RETAINED = "Rolling 7 days - earlier readings retained where counts fell."


class FutureHistoryError(sqlite3.DatabaseError):
    """An existing completed minute is still in progress or in the future."""


def history(path, data, *, include_hours=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=2)) as db, db:
        prepare_history(db)
        # Compare inside the write transaction before overlap updates or pruning.
        if db.execute("SELECT 1 FROM totals WHERE minute >= ? LIMIT 1",
                      (data["end"],)).fetchone():
            raise FutureHistoryError("Saved readings ahead of clock")
        if data["state"] == "OK" and not data["demo"]:
            # A later read can lose events after log rotation or clearing.
            # Preserve the whole prior pair if either count falls. Combining
            # maxima could invent a pair never observed in one sample.
            completed = [row for row in data["minutes"] if row[0] < data["end"]]
            written = db.executemany("""
                INSERT INTO totals VALUES(?,?,?)
                ON CONFLICT(minute) DO UPDATE SET
                    failed=excluded.failed, locked=excluded.locked
                WHERE excluded.failed >= totals.failed AND excluded.locked >= totals.locked
            """, completed)
            if written.rowcount < len(completed):
                data["storage"] = RETAINED
        db.execute("DELETE FROM totals WHERE minute < ?", (data["end"] - 604800,))
        days = db.execute("""SELECT minute/86400*86400, SUM(failed), SUM(locked), COUNT(*)
            FROM totals WHERE minute < ? GROUP BY 1 ORDER BY 1 DESC""", (data["end"],)).fetchall()
        if not include_hours:
            return days
        rows = db.execute("SELECT minute, failed, locked FROM totals WHERE minute >= ? AND minute < ?",
                          (data["end"] - 86400, data["end"]))
        return days, coverage_summary(data, rows)


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MAX_REPLY = 65536
MODEL_TIMEOUT = 20


MODEL_ERROR = "Local Ollama unavailable. Check the service and installed model."


def explain(data):
    # Called from the synchronous FastAPI worker. Cancel stalled headers and
    # slow body transfers even if individual socket reads still make progress.
    try:
        return asyncio.run(read_explanation(data))
    except (httpx.HTTPError, TimeoutError, ValueError, RecursionError):
        return MODEL_ERROR


def model_object(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate model field")
    return fields


def invalid_constant(_):
    raise ValueError("Invalid JSON number")


async def read_explanation(data):
    prompt = (f"Explain these 15-minute totals in plain English. Failed logins {data['failed']}, "
              f"lockouts {data['locked']}. Give one safe verification step, no commands. "
              "Do not infer compromise. Under 70 words.")
    async with asyncio.timeout(MODEL_TIMEOUT):
        async with httpx.AsyncClient(trust_env=False, timeout=MODEL_TIMEOUT, follow_redirects=False) as client:
            async with client.stream("POST", OLLAMA_URL, headers={"Accept-Encoding": "identity"},
                               json={"model": "llama3.2:3b", "prompt": prompt, "stream": False,
                                     "options": {"num_predict": 140}}) as response:
                response.raise_for_status()
                media = response.headers.get("content-type", "").split(";", 1)[0].strip().lower()
                if (response.status_code != 200 or "content-range" in response.headers
                        or media != "application/json"):
                    raise ValueError("Expected a complete JSON reply")
                if response.headers.get("content-encoding", "identity").lower() != "identity":
                    raise ValueError("Unsupported encoding")
                body = bytearray()
                async for chunk in response.aiter_raw():
                    if len(body) + len(chunk) > MAX_REPLY:
                        raise ValueError("Reply limit exceeded")
                    body.extend(chunk)
            payload = json.loads(body.decode("utf-8"), object_pairs_hook=model_object,
                                 parse_constant=invalid_constant)
            if (isinstance(payload, dict) and "error" not in payload
                    and payload.get("done") is True and payload.get("done_reason", "stop") == "stop"):
                result = payload.get("response")
                if isinstance(result, str) and 0 < len(result.strip()) <= 900:
                    if any((unicodedata.category(c) == "Cc" and c not in "\r\n\t")
                           or unicodedata.bidirectional(c) in {
                               "LRE", "RLE", "LRO", "RLO", "PDF", "LRI", "RLI", "FSI", "PDI"
                           } for c in result):
                        raise ValueError("Unexpected display control")
                    result.encode("utf-8")
                    return result.strip()
            raise ValueError("Incomplete or invalid explanation")


def report(data):
    """One page of aggregate readings from exactly the selected revision."""
    output = BytesIO()
    pdf = Canvas(output, pagesize=(612, 792))
    pdf.setTitle("Sentinel AI - Security overview")
    ink, teal, gray = "#142B40", "#08665F", "#465D70"

    def label(x, y, value, size=11, color=ink, bold=False, right=False):
        pdf.setFillColor(color)
        pdf.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        (pdf.drawRightString if right else pdf.drawString)(x, y, str(value))

    def section(y, name):
        label(40, y, name, 13, teal, True)
        pdf.setStrokeColor("#B6CDCF")
        pdf.line(40, y-7, 572, y-7)

    label(40, 750, "SENTINEL AI", 12, teal, True)
    label(572, 750, "SYNTHETIC DEMO" if data["demo"] else "LOCAL WINDOWS SAMPLE",
          10, teal, True, True)
    label(40, 714, "Security overview", 24, ink, True)
    end = utc_datetime(data["end"])
    start = utc_datetime(data["end"] - 900)
    label(40, 691, f"15 minutes    {start:%Y-%m-%d %H:%M} to {end:%Y-%m-%d %H:%M} UTC (end excluded)", 11, gray)
    prefix = "at least " if data["partial"] else ""
    for x, title, key in [(40, "Failed sign-ins", "failed"), (315, "Account lockouts", "locked")]:
        label(x, 657, title, 11, gray)
        value = "Unknown" if data["partial"] and data[key] == 0 else prefix + str(data[key])
        label(x, 630, value, 20, ink, True)
    label(40, 607, "Security log coverage    " + data["state"], 10, teal, True)
    if data["partial"]:
        label(40, 592, "Missing event types have unknown totals. This sample is excluded from saved history.", 10, gray)
    section(574, "Local alerts")
    fallback = "Coverage incomplete." if data["partial"] else "No thresholds reached."
    for i, alert in enumerate(data["alerts"] or [fallback]):
        label(40, 548-i*17, alert)
    section(475, "Network health")
    links = data["links"]
    label(40, 449, "Interfaces up    " + (f"{links[0]} of {links[1]}" if links else "Unknown"), 11)
    net = data["traffic"]
    if "reason" in net:
        label(40, 429, net["reason"])
    else:
        label(40, 429, f"Received {net['receive']} KiB/s     Sent {net['send']} KiB/s")
        label(40, 412, f"Packet errors {net['errors']}     Sample duration {net['seconds']} s")
    label(40, 393, "Reported counters only. Virtual links may double-count traffic.", 10, gray)
    section(359, "Authentication history")
    label(40, 333, data["storage"])
    if data["hours"]:
        observed = sum(row[3] for row in data["hours"])
        label(40, 300, data.get("gap", ""), 10, gray)
        label(40, 315, f"Last 24 hours    {observed:,} of 1,440 minutes observed", 10, gray)

    def row(y, values, heading=False):
        for x, value in zip((40, 265, 395, 572), values):
            label(x, y, value, 11, teal if heading else ink, heading, x != 40)

    row(283, ("UTC day", "Failed sign-ins", "Lockouts", "Minutes observed"), True)
    for i, (day, failed, locked, count) in enumerate(data["days"]):
        row(261-i*21, (utc_datetime(day).date(),
                       f"{failed:,}", f"{locked:,}", f"{count:,}"))
    if not data["days"]:
        label(40, 261, "No saved daily readings shown.", 10, gray)
    label(40, 78, "Missing minutes are unknown. Counts alone do not establish compromise.", 10, gray)
    label(40, 45, "PRIVATE   /   Aggregate data only", 10, teal, True)
    label(572, 45, "1 / 1", 10, gray, right=True)
    pdf.save()
    return output.getvalue()


def create_app(demo=True, ai=False, path=HOME / "history.sqlite"):
    app = FastAPI(openapi_url=None)
    app.state.awaiting_dashboard = False
    lock = Lock()
    model_lock = Lock()
    traffic = Traffic()
    cached = {}
    previous = {}
    deadlines = {}
    clock_offset = None

    @app.middleware("http")
    async def local(request: Request, call_next):
        if (request.headers.get("host") != "127.0.0.1:8765" or
                request.headers.get("sec-fetch-site") not in (None, "same-origin", "none") or
                request.headers.get("origin") not in (None, "http://127.0.0.1:8765")):
            response = Response(status_code=403)
        else:
            response = await call_next(request)
            # One local diagnostic only. Fetch metadata is a hint, never authentication.
            if (app.state.awaiting_dashboard and request.method == "GET"
                    and request.url.path == "/snapshot" and response.status_code == 200
                    and request.headers.get("sec-fetch-site") == "same-origin"
                    and request.headers.get("sec-fetch-dest") == "empty"):
                app.state.awaiting_dashboard = False
                try:
                    print("Dashboard requested readings. Keep this console open.", flush=True)
                except OSError:
                    pass
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/")
    def home():
        return FileResponse(UI / "index.html")

    def expire_samples(now, tick):
        # Under lock, retire both slots permanently once expiry is observed.
        # A later clock correction must never revive a rejected revision.
        for entry in (cached, previous):
            if entry and (not 0 <= now - entry["end"] < 120 or
                          tick >= deadlines[entry["revision"]]):
                deadlines.pop(entry["revision"])
                entry.clear()

    @app.get("/snapshot")
    def snapshot():
        nonlocal clock_offset
        with lock:
            now = time.time()
            tick = time.monotonic()
            expire_samples(now, tick)
            offset = now - tick
            if clock_offset is None:
                clock_offset = offset
            shifted = not demo and abs(offset - clock_offset) >= 180
            if (cached.get("end") != int(now) // 60 * 60 or
                    cached.get("clock_shift", False) != shifted):
                data = sample(demo)
                data["traffic"] = traffic.read(demo, data["links"])
                data.update(ai=ai, days=[], hours=[], storage="Demo - current sample only" if demo else "Rolling 7 days")
                if demo:
                    data["hours"] = coverage_summary(data, data["minutes"])
                elif (shifted or abs(data["end"] - now) >= 180 or
                      abs(time.time() - time.monotonic() - clock_offset) >= 180):
                    # A forward jump could age out the entire database in one request.
                    data["clock_shift"] = True
                    data["storage"] = "History paused. Verify the system clock before restarting Sentinel."
                    data["state"] = "Clock changed" if data["state"] == "OK" else data["state"] + " (clock changed)"
                    data["alerts"].append("System time changed. Treat timestamps as uncertain.")
                else:
                    try:
                        data["days"], data["hours"] = history(path, data, include_hours=True)
                    except FutureHistoryError:
                        data["storage"] = "History paused. Saved minutes are ahead of the clock."
                        if data["state"] == "OK":
                            data["state"] = "History ahead of clock"
                        else:
                            data["state"] += " (history ahead of clock)"
                        data["alerts"].append("Verify system time. History resumes after the last saved minute.")
                    except (sqlite3.Error, OSError) as exc:
                        # Extended SQLite error codes retain the primary code in the low byte.
                        code = (getattr(exc, "sqlite_errorcode", 0) or 0) & 0xff
                        if code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
                            data["storage"] = "History unavailable (busy). Unsaved. Retry next minute."
                        else:
                            data["storage"] = "History unavailable. Check local storage."
                if data["storage"] == RETAINED:
                    data["state"] = "Counts fell on reread"
                    data["alerts"].append("Check Security log coverage. Saved counts may exceed current readings.")
                # Keep elapsed deadlines private and bounded to the two sample slots.
                deadlines.pop(previous.get("revision"), None)
                previous.clear()
                previous.update(cached)
                data["revision"] = uuid4().hex
                deadlines[data["revision"]] = tick + min(120, data["end"] + 120 - now)
                cached.clear()
                cached.update(data)
            return cached.copy()

    def displayed(revision):
        # A second tab can refresh while the user is reading a sample.
        if revision is None:
            return snapshot()
        with lock:
            expire_samples(time.time(), time.monotonic())
            for entry in (cached, previous):
                if entry.get("revision") == revision:
                    return entry.copy()
        raise HTTPException(409, "Sample expired. Refresh the dashboard.")

    @app.post("/explain")
    def explanation(request: Request, revision: str | None = None):
        if not ai or request.headers.get("x-sentinel") != "local":
            return Response(status_code=403)
        data = displayed(revision)
        if data["state"] != "OK":
            return Response(status_code=409)
        if not model_lock.acquire(blocking=False):
            return Response(status_code=429)
        try:
            text = explain(data)
            if text == MODEL_ERROR:
                return JSONResponse({"text": MODEL_ERROR}, status_code=503)
            return {"text": text}
        finally:
            model_lock.release()

    @app.get("/report.pdf")
    def download(revision: str | None = None):
        data = displayed(revision)
        if data["failed"] is None:
            return Response(status_code=409)
        return Response(report(data), media_type="application/pdf",
                        headers={"Content-Disposition": "attachment; filename=sentinel.pdf"})

    app.mount("/ui", StaticFiles(directory=UI))
    return app


class DashboardServer(uvicorn.Server):
    """Open a local dashboard only after this process has bound its listener."""

    def __init__(self, config, opener=None):
        super().__init__(config)
        self.opener = opener
        self.browser_thread = None

    async def startup(self, sockets=None):
        await super().startup(sockets=sockets)
        if not self.started or self.should_exit or self.opener is None:
            return
        host, port = self.servers[0].sockets[0].getsockname()[:2]
        if host != "127.0.0.1" or port != 8765:
            return
        url = "http://127.0.0.1:8765/"
        self.config.app.state.awaiting_dashboard = True
        print(f"Dashboard: {url}  |  Stop Sentinel with Ctrl+C.", flush=True)
        print("If the dashboard is hidden, check the Sentinel AI tab or paste the address above into your browser.", flush=True)
        # A shell prompt or stalled association must not hold startup or exit.
        self.browser_thread = Thread(target=self.open_dashboard, args=(url,), daemon=True)
        try:
            self.browser_thread.start()
        except RuntimeError:
            print("Browser launch unavailable. Open the address above manually.", flush=True)

    def open_dashboard(self, url):
        try:
            self.opener(url)
            print("Browser request sent to Windows.", flush=True)
        except OSError:
            print("Could not launch the default browser. Open the address above manually.", flush=True)


def main(argv=None):
    import argparse
    import sys

    class LaunchParser(argparse.ArgumentParser):
        def error(self, message):
            # Never echo arbitrary arguments to the local console.
            self.print_usage(sys.stderr)
            self.exit(2, "Invalid launch options for this system. Use --help for supported flags.\n")

    parser = LaunchParser(prog="SentinelAI", allow_abbrev=False,
                          description="Local security dashboard. Starts in synthetic demo mode.")
    parser.add_argument("--live", action="store_true", help="Read local Windows events and network counters")
    parser.add_argument("--ollama", action="store_true", help="Enable optional local explanations")
    parser.add_argument("--open-browser", action="store_true",
                        help="Open the dashboard in the default Windows browser")
    args = parser.parse_args(argv)
    if args.open_browser and os.name != "nt":
        parser.error("--open-browser requires Windows")
    config = uvicorn.Config(create_app(not args.live, args.ollama), host="127.0.0.1", port=8765,
                access_log=False, proxy_headers=False)
    run_dashboard(DashboardServer(config, os.startfile if args.open_browser else None),
                  args.open_browser, sys.stdin)


def run_dashboard(server, shortcut, stream):
    """Keep shortcut startup errors readable without blocking redirected launches."""
    try:
        server.run()
    except SystemExit as error:
        if error.code == 3 and not server.started:
            print("Sentinel could not start. Check whether port 8765 is already in use. "
                  "If another Sentinel console is running, stop it with Ctrl+C before "
                  "switching modes. Do not open an unknown listener.", flush=True)
            try:
                if shortcut and stream is not None and stream.isatty():
                    print("Press Enter to close.", flush=True)
                    stream.readline()
            except (EOFError, OSError, ValueError, KeyboardInterrupt):
                pass
        raise


if __name__ == "__main__":
    main()
