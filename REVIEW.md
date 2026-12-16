# Sentinel AI release checklist · 2026-12-13 UTC

**OPEN · no release or final sign-off.** SOL prerequisite verified from private [final report](https://github.com/jacobamason80-lab/SOL-AI-Assistant/blob/cf252d1a9d787c549427f8d07cab142bda80f156/REVIEW.md) and matching [Windows run](https://github.com/jacobamason80-lab/SOL-AI-Assistant/actions/runs/49066291874).

Initial Linux development evidence through local commit 4a789e8. Tests use synthetic fixtures. No real Security channel, attacks, network probing or user databases involved.

| Requirement | Evidence and remaining checks |
| --- | --- |
| Dashboard, charts, accessibility | HTML ID contract and JS syntax passed. Chromium executable missing. Run check_ui.py, then manual keyboard, zoom, screen reader and contrast checks. |
| Windows Security events | Simulated PowerShell success, cap, permission, timeout and malformed result passed. Validate genuine limited-permission behavior in isolated Windows. |
| Failure and lockout analysis, alerts | Boundary, threshold and offline adapter cases passed. Review false positives with more fixtures. |
| Local interface health | Synthetic counts, no-interface-up and permission cases. Verify Windows adapter behavior. |
| Optional Ollama | Mock success, refusal and disabled path passed. Real offline local model pending. |
| SQLite history | Duplicate windows, UTC rollover, pruning, demo separation and storage error passed. Check restart and locked database recovery on Windows. |
| PDF | Loopback download parsed with pypdf, synthetic label and count verified. Visual print review pending. |
| Optional SOL | Manual ticket text implemented. Verify copy into disposable SOL instance. |
| Privacy, invalid input, recovery | Foreign origin, host and missing header rejected. Review installed networking and outage recovery. |
| Performance | 100 cached synthetic loopback reads in about 0.10 s on Linux. Windows CPU and memory measurements pending. |
| Setup, docs, packaging | Windows workflow parsed only. No verified remote commit, installer, hash, clean install, launch without Python, upgrade or uninstall evidence. |
| Full QA | 11 unittest cases passed locally. FastAPI TestClient warned about httpx deprecation. Repeat all checks against the final packaged revision and record UTC time and evidence here. |

Next run should restore the included Git bundle if needed, check remote access and existing work, verify private ownership, integrate safely and verify the resulting commit. Run the Windows workflow, triage failures, then test the exact artifact in a disposable VM. Record artifact URL, hash, commit and final UTC review time before sign-off. No completion email sent.

## 2026-12-13 UTC · development retest

**Open.** Local revisions 8ba7ad7 and f2f4d81. Reproduced a report request ignoring a prior minute and returning the current window. The dashboard now identifies its sample for PDF and Ollama requests. Stale and cross-session requests fail safely.

* 16 Linux unittest cases passed, including minute rollover, expiration, cross-session rejection, a gap across reopened database connections, an exclusive SQLite lock with recovery and an unreadable fixture left unchanged.
* Parsed the PDF with pypdf after a simulated clock rollover and verified the original timestamp, synthetic label and history status. Node syntax check passed. Ollama responses remain mocked.
* The Chromium executable is absent. The added browser failure scenario, Windows installer lifecycle, live Windows adapter checks and final review remain pending. No remote commit or installer is verified. Next verify private GitHub access and run the packaged checks.

## 2026-12-13 08:44 UTC · partial readings · OPEN

At a619c36, the synthetic 2,000-event cutoff now suppresses the timeline that previously showed 14 apparently quiet minutes. Reports and ticket text show lower bounds. Missing adapter readings are explicitly unknown. The PowerShell query uses UTC boundaries and the adapter rejects out-of-window timestamps. The Windows path remains unverified.

19 Python tests passed on Linux. Node simulated DOM checks passed for partial, denied and recovered samples. Parsed the capped PDF with pypdf and confirmed minimum counts and missing-adapter warning. GitHub access remains unavailable. Next run should verify private repository access, sync the checkpoint and exercise the packaged app on Windows including a daylight-saving time boundary. No installer or final approval yet.

## 2026-12-13 09:44 UTC · Windows test preparation · OPEN

Local implementation 699e30a. Replaced placeholder data with synthetic minute totals using the application writer. Added file checks, listening process verification, post-reinstall relaunch and SHA-256 evidence tied to the workflow revision. Linux tests cover synthetic file mismatch, tampering, missing assets, existing database protection and SQLite integrity. All 22 Python cases and simulated DOM checks passed. Workflow YAML parsed. No actual EXE, live Windows run, PowerShell execution or browser pass was available.

Next verify private GitHub access, preserve any remote work, run the workflow and inspect checks.json against the artifact. Reinstall remains distinct from cross-version upgrade. Final review and notification remain open.

## 2026-12-13 10:44 UTC · optional model reliability · OPEN

Local change 0b85375. Reproduced UnicodeEncodeError on malformed model output. Added bounded response handling and a single concurrent inference limit. All 26 Python tests and the simulated DOM checks passed on Linux. A local HTTP simulator verified aggregate-only prompt data, redirect refusal, invalid JSON, unmatched Unicode, incomplete and oversized responses and successful recovery. Concurrent application requests returned busy while the first request ran and succeeded after release. A real model, Windows and actual browser tests are outstanding. No remote push, installer or sign-off. Next verify private access and run the Windows workflow against the synced revision.

## 2026-12-13 11:45 UTC · historical analytics · OPEN

Local source f15ff6a. Linux synthetic checks passed (28 Python tests and simulated DOM). Tested rolling-window boundaries, overlapping writes, permission gaps, zero versus absent readings and demo isolation. Extended keyboard and narrow-screen checks for 24 hourly rows. Chromium unavailable here, so browser layout and interactions remain unverified. GitHub repository lookup returned 404. Next confirm private access, reconcile remote history, push and run Windows packaging and QA. No installer or final sign-off.
