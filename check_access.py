"""Hosted Windows acceptance check. No event generation or current-time query."""
import os

import monitor


def main():
    required = {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted",
                "GITHUB_REPOSITORY": "jacobamason80-lab/Sentinel-AI",
                "GITHUB_REF": "refs/heads/main"}
    if os.name != "nt" or any(os.getenv(k) != v for k, v in required.items()):
        raise SystemExit("Requires an isolated hosted Windows main build")
    # Same fixed interval as the denied account, before this runner existed.
    end = 946685700
    state, rows = monitor.windows_events(end)
    if state != "OK" or rows:
        raise SystemExit("Expected an authorized, confirmed empty window")
    sample = monitor.analyze(rows, end)
    if sample["minutes"] != [[t, 0, 0] for t in range(end - 900, end, 60)] or sample["alerts"]:
        raise SystemExit("Empty window summary mismatch")
    print("Authorized historical empty window passed")


if __name__ == "__main__":
    main()
