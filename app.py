import json
import os
import sqlite3
from uuid import uuid4
import time
from contextlib import closing
from datetime import datetime, timezone
from io import BytesIO
from pathlib import Path
from threading import Lock

import httpx
import uvicorn
from fastapi import FastAPI, Request, Response, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from reportlab.pdfgen.canvas import Canvas

from monitor import sample

UI = Path(__file__).parent / "ui"
HOME = Path(os.getenv("LOCALAPPDATA", str(Path.home()))) / "SentinelAI"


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


def history(path, data, *, include_hours=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path, timeout=2)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS totals (minute INTEGER PRIMARY KEY, failed INTEGER, locked INTEGER)")
        if data["state"] == "OK" and not data["demo"]:
            db.executemany("INSERT OR REPLACE INTO totals VALUES(?,?,?)", data["minutes"])
        db.execute("DELETE FROM totals WHERE minute < ?", (data["end"] - 604800,))
        days = db.execute("""SELECT minute/86400*86400, SUM(failed), SUM(locked), COUNT(*)
            FROM totals WHERE minute < ? GROUP BY 1 ORDER BY 1 DESC""", (data["end"],)).fetchall()
        if not include_hours:
            return days
        rows = db.execute("SELECT minute, failed, locked FROM totals WHERE minute >= ? AND minute < ?",
                          (data["end"] - 86400, data["end"]))
        return days, hourly(rows, data["end"])


OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MAX_REPLY = 65536


def explain(data):
    prompt = (f"Explain these 15-minute totals in plain English. Failed logins {data['failed']}, "
              f"lockouts {data['locked']}. Give one safe verification step, no commands. "
              "Do not infer compromise. Under 70 words.")
    try:
        deadline = time.monotonic() + 20
        with httpx.Client(trust_env=False, timeout=20, follow_redirects=False) as client:
            with client.stream("POST", OLLAMA_URL, headers={"Accept-Encoding": "identity"},
                               json={"model": "llama3.2:3b", "prompt": prompt, "stream": False,
                                     "options": {"num_predict": 140}}) as response:
                response.raise_for_status()
                if response.headers.get("content-encoding", "identity").lower() != "identity":
                    raise ValueError("Unsupported encoding")
                body = bytearray()
                for chunk in response.iter_raw():
                    if len(body) + len(chunk) > MAX_REPLY or time.monotonic() > deadline:
                        raise ValueError("Reply limit exceeded")
                    body.extend(chunk)
            payload = json.loads(body.decode("utf-8"))
            if isinstance(payload, dict) and "error" not in payload and payload.get("done", True) is True:
                result = payload.get("response")
                if isinstance(result, str) and result.strip():
                    result.encode("utf-8")  # Reject unmatched surrogate escapes before JSON output.
                    return result.strip()[:900]
    except (httpx.HTTPError, ValueError, RecursionError):
        pass
    return "Local Ollama unavailable. Check the service and installed model."


def report(data):
    output = BytesIO()
    pdf = Canvas(output, pagesize=(612, 792))
    pdf.setTitle("Sentinel AI - Authentication summary")
    pdf.setFont("Helvetica-Bold", 19)
    pdf.drawString(45, 738, "Sentinel AI   /   Authentication summary")
    pdf.setFont("Helvetica", 11)
    prefix = "at least " if data["partial"] else ""
    lines = ["SYNTHETIC DEMO" if data["demo"] else "Local Windows sample",
             "15 completed minutes ending " + datetime.fromtimestamp(data["end"], timezone.utc).isoformat(),
             data["state"], f"Failed sign-ins   {prefix}{data['failed']}      Lockouts   {prefix}{data['locked']}",
             *data["alerts"], "", data["storage"], "UTC day         Failed       Locked       Minutes observed"]
    for day, failed, locked, count in data["days"]:
        lines.append(f"{datetime.fromtimestamp(day, timezone.utc).date()}         {failed}             {locked}             {count}")
    lines.append("Missing minutes are unknown. Counts alone do not establish compromise.")
    for index, line in enumerate(lines):
        pdf.drawString(45, 700 - index * 23, line)
    pdf.save()
    return output.getvalue()


def create_app(demo=True, ai=False, path=HOME / "history.sqlite"):
    app = FastAPI(openapi_url=None)
    lock = Lock()
    model_lock = Lock()
    cached = {}
    previous = {}

    @app.middleware("http")
    async def local(request: Request, call_next):
        if (request.headers.get("host") != "127.0.0.1:8765" or
                request.headers.get("sec-fetch-site") not in (None, "same-origin", "none") or
                request.headers.get("origin") not in (None, "http://127.0.0.1:8765")):
            return Response(status_code=403)
        response = await call_next(request)
        response.headers["Content-Security-Policy"] = "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'"
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    @app.get("/")
    def home():
        return FileResponse(UI / "index.html")

    @app.get("/snapshot")
    def snapshot():
        with lock:
            if cached.get("end") != int(time.time()) // 60 * 60:
                data = sample(demo)
                data.update(ai=ai, days=[], hours=[], storage="Demo - current sample only" if demo else "Rolling 7 days")
                if demo:
                    data["hours"] = hourly(data["minutes"], data["end"])
                else:
                    try:
                        data["days"], data["hours"] = history(path, data, include_hours=True)
                    except (sqlite3.Error, OSError):
                        data["storage"] = "History unavailable. Check local storage."
                previous.clear()
                previous.update(cached)
                data["revision"] = uuid4().hex
                cached.update(data)
            return cached.copy()

    def displayed(revision):
        # A second tab can refresh while the user is reading a sample.
        if revision is None:
            return snapshot()
        with lock:
            for entry in (cached, previous):
                age = time.time() - entry.get("end", 0)
                if entry.get("revision") == revision and 0 <= age < 120:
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
            return {"text": explain(data)}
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


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--live", action="store_true")
    parser.add_argument("--ollama", action="store_true")
    args = parser.parse_args()
    uvicorn.run(create_app(not args.live, args.ollama), host="127.0.0.1", port=8765,
                access_log=False, proxy_headers=False)
