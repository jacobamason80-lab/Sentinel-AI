# Sentinel AI · development preview

A private, local dashboard for a single trusted Windows user. The default mode uses synthetic events and adapters. No Windows installer has been verified. See REVIEW.md for evidence and outstanding work.

## Run from source

Use 64-bit Python 3.12 on Windows. From this folder in PowerShell run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python app.py
```

Open http://127.0.0.1:8765/ in a modern browser. Stop with Ctrl+C before changing modes. If the port is occupied, stop and check which program owns it. Do not expose this server through a proxy. Local processes can read the API. There is no user authentication.

* Add `--live` only on your own authorized Windows computer. The fixed PowerShell query reads Security events 4625 and 4740. No audit policy or permission changes are made. Missing audit records, domain events logged elsewhere and inaccessible logs can limit coverage. A read error shows unknown counts. Empty results alone cannot verify auditing.
* Add `--ollama` only with a trusted local Ollama installation and llama3.2:3b already installed. Clicking Explain sends two counts with a fixed prompt to loopback port 11434. No automatic downloads, proxy use or redirects. Verify suggestions independently.
* Alerts appear on the dashboard at five failed sign-ins or one lockout across all accounts in 15 completed minutes, or when every reported interface is down. These are review prompts. Network status includes virtual and loopback interfaces and cannot establish internet access.
* The dashboard samples on demand, cached per minute. Visible tabs refresh every minute. No background service. The latest 10 events show times and IDs only. A capped window of 2,000 events is partial and excluded from history. Missing intervals are unknown.
* Live mode stores minute counts only in `%LOCALAPPDATA%\SentinelAI\history.sqlite`. Seven-day retention is enforced on subsequent successful database access. Overlapping minutes are replaced. Demo never opens that database. Keep the database, PDFs and copied notes private. Stop the app before backing up data. No automatic deletion on uninstall.
* Export a PDF for the current window and observed UTC day totals. To hand off to SOL, expand the help desk note, review it and copy it into a new ticket manually. No automatic ticket creation or access to SOL data.

## Windows preview build

On a disposable Windows 2022 runner with Python 3.12, Inno Setup 6 installed under Program Files (x86), and requirements installed, install PyInstaller 6.16.0 and run `./windows/build.ps1` with that Python on PATH. The expected unsigned output is dist/SentinelAI-Preview.exe. Start menu shortcuts start a console, then open the dashboard URL manually. The bundled program uses the same arguments as app.py.

The private manual Windows preview workflow also installs Playwright 1.55.0 and Chromium. It is designed to exercise the installed demo with a restricted PATH, reinstall and uninstall with a synthetic SQLite fixture, and upload only after passing. Use only a disposable GitHub-hosted runner. Reinstalling the same build does not establish cross-version upgrade compatibility. Test on a clean Windows VM without Python before sign-off.

### Refresh and recovery

The dashboard links each PDF and local explanation to the sample on screen. The server keeps up to two successive samples in memory. A request for an old sample expires two minutes after the displayed window ends or when the server restarts. Refresh before retrying. Direct API requests without a revision use the latest cached window.

If SQLite is busy, live counts can still appear. History retries at the next sampled minute. Leave unreadable files intact and back them up with the application stopped. Gaps longer than the query window may leave missing minutes. The PDF includes the storage status so an unavailable history is distinguishable from a quiet period.

### Reading partial results

When the Security log returns more than 2,000 events, the dashboard, SOL note and PDF show minimum counts. The dashboard hides minute totals for that window, including potentially misleading zeros. Threshold alerts can still fire from observed events. A later complete sample can restore overlapping minutes. Missing adapter statistics produce a separate warning. No interface names are stored.

For an optional simulated rendering check, run `node check_render.cjs` with Node 22 from the source folder. This does not test CSS or a real browser.

### Checking a future private preview

The Windows job compares every installed application file with its frozen build, checks that the launched process owns the dashboard port and runs the demo browser checks twice. It seeds the actual totals schema with synthetic events between runs. It verifies the database checksum and integrity after same-version reinstall, relaunch and uninstall. The smoke script refuses to run on an existing Sentinel profile or outside the hosted test environment.

After a successful job, extract the private artifact and compare its evidence with the Actions run before launching anything. In PowerShell from the extracted folder run

```powershell
$record = Get-Content .\checks.json -Raw | ConvertFrom-Json
$record | Select-Object source, run_id, checked_utc, coverage, limitations
if ((Get-FileHash .\SentinelAI-Preview.exe -Algorithm SHA256).Hash -ne $record.sha256) { throw "Installer mismatch" }
```

Compare the full source revision and run ID with GitHub. A matching digest checks file consistency only. The preview remains unsigned and still requires a separate, isolated cross-version test and Windows desktop review.

### Local explanation limits

Only one explanation runs at a time per Sentinel process. If another tab is using the model, wait for it to finish and retry. Sentinel requests uncompressed JSON, accepts up to 64 KiB and shows up to 900 characters. Malformed, incomplete or oversized replies show the local service unavailable message. Check the local model installation and retry. The rest of the dashboard operates independently.

The test suite starts a temporary HTTP simulator on a random loopback port for synthetic responses. It does not need an installed model or touch your normal Ollama service.

### Reading the 24-hour chart

Each bar covers 60 minutes counting back from the displayed sample end. Read left to right. Striped bars have no readings. Dotted tops indicate partial coverage. An empty, unmarked bar means all 60 minutes were observed and no matching events occurred. Open Hourly totals and coverage for exact UTC start times and observed minutes. Counts are never extrapolated. In demo mode only the latest 15 synthetic minutes appear. Daily totals and the PDF use UTC calendar days for saved history.
