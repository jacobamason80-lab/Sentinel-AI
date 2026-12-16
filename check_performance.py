"""Measure a warmed, isolated Sentinel demo. Only aggregate measurements leave memory."""
from datetime import datetime, timezone
from io import BytesIO
import json
import os
import math
from pathlib import Path
import sys
import time

import httpx
import psutil


def cpu_seconds(process):
    times = process.cpu_times()
    return times.user + times.system


def complete(response, mime):
    return (response.status_code == 200 and "content-range" not in response.headers
            and response.headers.get("content-type", "").split(";")[0].strip().lower() == mime)


def verify_reports(reports, end):
    from pypdf import PdfReader
    def utc(stamp):
        return datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m-%d %H:%M")
    expected = ["SENTINEL AI", "SYNTHETIC DEMO", "Security overview",
                f"15 minutes {utc(end-900)} to {utc(end)} UTC (end excluded)",
                "Failed sign-ins", "11", "Account lockouts", "1", "Security log coverage OK"]
    for body in reports:
        pages = PdfReader(BytesIO(body), strict=True).pages
        if len(pages) != 1:
            raise ValueError("Invalid report length")
        lines = [" ".join(line.split()) for line in pages[0].extract_text().splitlines()]
        if lines[:len(expected)] != expected:
            raise ValueError("Invalid report sample")


def demo_read(client):
    response = client.get("/snapshot")
    if not complete(response, "application/json"):
        raise ValueError("Expected a complete synthetic response")
    sample = response.json()
    if (not isinstance(sample, dict) or type(sample.get("end")) is not int
            or sample["end"] % 60 or sample.get("state") != "OK"
            or sample.get("partial") is not False or not isinstance(sample.get("revision"), str)
            or not sample["revision"].strip() or sample.get("demo") is not True or sample.get("failed") != 11
            or sample.get("locked") != 1 or len(sample.get("minutes", [])) != 15):
        raise ValueError("Expected an isolated synthetic demo")
    return sample["revision"], sample["end"]


def measure(client, process):
    demo_read(client)
    rss = [process.memory_info().rss]
    start_cpu = cpu_seconds(process)
    start = time.perf_counter()
    result = {}
    reports = []
    for route, count in (("snapshot", 100), ("report", 5)):
        durations = []
        for _ in range(count):
            tick = time.perf_counter()
            if route == "snapshot":
                revision, end = demo_read(client)
            else:
                response = client.get("/report.pdf", params={"revision": revision})
                body = response.content
                if (not complete(response, "application/pdf") or len(body) > 1048576
                        or not body.startswith(b"%PDF-") or not body.rstrip().endswith(b"%%EOF")):
                    raise ValueError("Invalid report")
                reports.append(body)
            durations.append(1000 * (time.perf_counter() - tick))
            rss.append(process.memory_info().rss)
        durations.sort()
        result[route] = dict(requests=count, p95_ms=round(durations[math.ceil(.95*count)-1], 3),
                             max_ms=round(durations[-1], 3))
    result.update(elapsed_seconds=round(time.perf_counter()-start, 3),
                  server_cpu_seconds=round(cpu_seconds(process)-start_cpu, 3),
                  initial_rss_bytes=rss[0], sampled_max_rss_bytes=max(rss), final_rss_bytes=rss[-1])
    verify_reports(reports, end)
    return result


if __name__ == "__main__":
    server = psutil.Process(int(sys.argv[1]))
    with httpx.Client(base_url="http://127.0.0.1:8765", trust_env=False, timeout=5) as client:
        result = measure(client, server)
    if len(sys.argv) == 5:
        result.update(phase=sys.argv[3], source=os.environ["GITHUB_SHA"],
                      run_id=os.environ["GITHUB_RUN_ID"], sha256=sys.argv[4].lower())
    with Path(sys.argv[2]).open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
