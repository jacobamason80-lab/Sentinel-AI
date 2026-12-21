# Sentinel AI · development preview

A local dashboard for a single trusted Windows user. The default mode uses synthetic events and adapters. The unsigned 1.0.0-rc1 installer is a test candidate. **Release review is open.** The Start menu shortcut can leave the dashboard hidden on hosted Windows. See the [release checklist](REVIEW.md) for current results.

For a first test, use an isolated Windows desktop and the [RC1 verification instructions](#rc1-preview). Choose only **Synthetic demo**. If the dashboard does not appear, follow [the launch checks](#checking-the-installed-demo) before opening a local address.

## Run from source

Use 64-bit Python 3.12 on Windows. For the full test suite put Node.js on PATH and use requirements-test.txt, which includes the PDF reader. The application alone needs only requirements.txt. From this folder in PowerShell run

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements-test.txt
.\.venv\Scripts\python -m unittest -v
.\.venv\Scripts\python app.py
```

Open http://127.0.0.1:8765/ in a modern browser. Stop with Ctrl+C before changing modes. If the port is occupied, stop and check which program owns it. Do not expose this server through a proxy. Local processes can read the API. There is no user authentication.

* Use full option names. Sentinel starts in synthetic mode by default. Abbreviated or unknown options stop startup with exit code 2. Use `python app.py --help` or `SentinelAI.exe --help` to list supported options.
* Add `--live` only on your own authorized Windows computer. The fixed PowerShell query reads Security events 4625 and 4740. No audit policy or permission changes are made. Missing audit records, domain events logged elsewhere and inaccessible logs can limit coverage. A read error shows unknown counts. Empty results alone cannot verify auditing.
* Add `--ollama` only with a trusted local Ollama installation and llama3.2:3b already installed. Clicking Explain sends two counts with a fixed prompt to loopback port 11434. No automatic downloads, proxy use or redirects. Verify suggestions independently.
* Alerts appear on the dashboard at five failed sign-ins or one lockout across all accounts in 15 completed minutes, or when every reported interface is down. These are review prompts. Network status includes virtual and loopback interfaces and cannot establish internet access.
* The dashboard samples on demand, cached per minute. Visible tabs refresh every minute unless paused. No background service. The latest 10 events show times and IDs only. When more than 2,000 events match, Sentinel keeps a partial sample of 2,000 and excludes it from history. Counts in that sample are minimums. Event types absent from it show as unknown on the dashboard, in PDFs and in SOL notes. A complete reading can still show zero. Missing intervals are unknown.
* Live mode stores minute counts only in `%LOCALAPPDATA%\SentinelAI\history.sqlite`. Seven-day retention is enforced on subsequent successful database access. Overlapping minutes update only when neither count falls. Demo never opens that database. Keep the database, PDFs and copied notes private. Stop the app before backing up data. No automatic deletion on uninstall.
* Export a PDF for the current window and observed UTC day totals. To hand off to SOL, expand the help desk note, review it and copy it into a new ticket manually. No automatic ticket creation or access to SOL data.

## Windows preview build

On a disposable Windows 2022 runner with Python 3.12, Inno Setup 6 installed under Program Files (x86), and requirements installed, install PyInstaller 6.16.0 and run `./windows/build.ps1` with that Python on PATH. The expected unsigned output is dist/SentinelAI-Preview.exe. Both Start menu shortcuts request the default browser after Sentinel binds its local port. Synthetic demo uses fixtures. Local monitoring requests read-only access to local events and adapter statistics. Leave the console open while using the dashboard. Closing the browser does not stop the server. Press Ctrl+C in the console to stop it. The bundled program uses the same arguments as app.py.

The Windows preview workflow runs on main source changes or manual dispatch and also installs Playwright 1.55.0 and Chromium. It is designed to exercise the installed demo with a restricted PATH, reinstall and uninstall with a synthetic SQLite fixture, and upload only after passing. Use only a disposable GitHub-hosted runner. The upgrade job needs full Git history including commit 4134a6b2fa167581c074415cc8ee4eec27d9ffdc. Preserve that history when syncing the public repository. Test on a clean Windows VM without Python before sign-off.

### Refresh and recovery

The dashboard links each PDF and local explanation to the sample on screen. The server keeps up to two successive samples in memory. A request for an old sample expires two minutes after the displayed window ends or when the server restarts. An independent elapsed timer also enforces the original remaining lifetime if the computer clock stalls or moves backward. Refresh before retrying. Direct API requests without a revision use the latest cached window.

If SQLite is busy, live counts can still appear. History retries at the next sampled minute. Leave unreadable files intact and back them up with the application stopped. Gaps longer than the query window may leave missing minutes. The PDF includes the storage status so an unavailable history is distinguishable from a quiet period.

### Reading partial results

When the Security log returns more than 2,000 events, the dashboard, SOL note and PDF show minimum counts. The dashboard hides minute totals for that window, including potentially misleading zeros. Threshold alerts can still fire from observed events. A later complete sample can restore overlapping minutes. Missing adapter statistics produce a separate warning. No interface names are stored.

For an optional simulated rendering check, run `node check_render.cjs` with Node 22 from the source folder. This does not test CSS or a real browser.

### Checking a Windows preview

The Windows job compares every installed application file with its frozen build, requires both nonempty Inno uninstall files, checks that the launched process owns the dashboard port and exercises the demo in Chromium. It first tests a clean 1.0.0-rc1 install and removal. It then installs a rebuilt 0.1.0 preview, seeds synthetic data using that revision, upgrades to 1.0.0-rc1, reinstalls, tests repair and uninstalls. For repair the disposable runner moves the installed test executable outside the installation, verifies it is missing and runs the same installer again. The restored executable must match the frozen build. The job rechecks the full payload, shortcuts, synthetic demo and preserved history before removal. Checks cover registered versions, startup, database checksum and SQLite integrity. Only the candidate installer and evidence are uploaded. The baseline is rebuilt with the same dependencies and is not a historical signed binary. The smoke script refuses to run on an existing Sentinel profile or outside the hosted test environment.

Before extracting the preview, use Python 3.12 on a separate verification machine. Keep the clean Windows test desktop free of Python. For run 39, the current checker needs only check_archive.py and verify_preview.py together from the same trusted revision of this repository. Use the candidate's source revision for the --revision argument even when using the updated checker. Obtain the complete commit SHA, numeric run ID and artifact ZIP SHA-256 independently from the successful GitHub Actions run. Use the original ZIP, since repacking changes its digest. Replace each placeholder below.

```powershell
python check_archive.py preview.zip --revision FULL_COMMIT_SHA --run-id RUN_ID --digest sha256:ARTIFACT_DIGEST
if ($LASTEXITCODE) { throw "Stop before extraction" }
```

Use the run ID from the run URL, not its display number. The checker streams the installer without running it and validates the two performance reports in temporary storage. It accepts only the four expected files, with a 512 MiB installer limit and 64 KiB per JSON file. A match confirms consistency with the supplied metadata. It cannot prove the source is trustworthy or that QA passed.

The preview record must include the expected test coverage, upgrade path, limitations, a valid UTC timestamp and a distinct baseline SHA-256. The baseline binary is absent from the ZIP, so the checker cannot independently verify its digest. The timestamp records preview checks only.

After successful verification, extract the artifact and compare its evidence with the Actions run before launching anything. In PowerShell from the extracted folder run

```powershell
$record = Get-Content .\checks.json -Raw | ConvertFrom-Json
$record | Select-Object source, run_id, checked_utc, coverage, upgrade, baseline_source, baseline_sha256, limitations
if ((Get-FileHash .\SentinelAI-Preview.exe -Algorithm SHA256).Hash -ne $record.sha256) { throw "Installer mismatch" }
foreach ($file in "performance-clean.json", "performance-upgrade.json") {
    if ((Get-FileHash -LiteralPath $file -Algorithm SHA256 -ErrorAction Stop).Hash -ne $record.performance_sha256.$file) {
        throw "Performance report mismatch"
    }
}
```

Compare the full source revision and run ID with GitHub. A matching digest checks file consistency only. The preview remains unsigned and still requires verified Windows workflow results and Windows desktop review.

### Local explanation limits

Only one explanation runs at a time per Sentinel process. If another tab is using the model, wait for it to finish and retry. Sentinel requests uncompressed JSON, accepts up to 64 KiB and requires a completed reply of at most 900 characters. Sentinel accepts HTTP 200 with application/json, including a charset parameter. It rejects partial responses, duplicate JSON keys, nonstandard numeric constants and replies cut off at the model token limit. A 20-second deadline covers the HTTP exchange. A timeout stops waiting for the reply, though Ollama may still be finishing work locally. Sentinel rejects explicit bidirectional overrides, embeddings and isolates, plus control characters except tabs and line breaks. Malformed, incomplete, oversized or unavailable replies return HTTP 503 from the explanation endpoint. The dashboard shows a retry message and keeps the counts visible. Check the local model installation and retry. The rest of the dashboard operates independently.

The test suite starts a temporary HTTP simulator on a random loopback port for synthetic responses. It does not need an installed model or touch your normal Ollama service.

### Reading the 24-hour chart

Each bar covers 60 minutes counting back from the displayed sample end. Read left to right. Striped bars have no readings. Dotted tops indicate partial coverage. An empty, unmarked bar means all 60 minutes were observed and no matching events occurred. Open Hourly totals and coverage for exact UTC start times and observed minutes. Counts are never extrapolated. In demo mode only the latest 15 synthetic minutes appear. Daily totals and the PDF use UTC calendar days for saved history.

### Local traffic

Live mode reads local OS counters without sending probes. After two samples the dashboard displays combined receive and send rates in KiB/s and the total reported inbound and outbound packet errors over the displayed interval. A zero error count only reflects what drivers report. Only adapters with reported counters contribute. Virtual adapters can double-count traffic. A change in which adapters are active can go unnoticed if the counts and counter identities stay the same. These numbers cannot establish internet connectivity or identify an incident.

One baseline of counters keyed by process-local hashes stays in memory. Adapter names and per-adapter readings stay out of the response, history, SOL note and model prompt. Missing readings, changes in active or total adapter counts or counter identities, decreasing counters or intervals outside 1–150 seconds require another sample. Demo mode uses fixed synthetic values.

### When history is unavailable

Sentinel checks the history schema, version, minute alignment and event counts before replacing or pruning saved readings. Both previews create the same totals table with a zero SQLite application ID. The current reader requires the exact stored table definition and no other schema objects. Even an equivalent manually recreated table or added SQLite statistics can pause history. This protects unfamiliar files from automatic pruning. An unrelated file with the identical schema and valid values is indistinguishable, so reserve this path for Sentinel. Sentinel skips history if it finds another application ID, an unexpected index (including an implicit uniqueness constraint), or any other failed check. Current readings and PDF export remain available if the Security log is readable. The PDF flags missing history. No new samples are saved during the failure.

Stop Sentinel before inspecting the data folder. Make a private backup of the entire folder, including any SQLite sidecar files. Check available space and permissions. For an incompatible database, use the matching application version. For damaged history, restore a known-good backup with Sentinel stopped. Keep the original separately. Never delete the only copy. Restart and confirm the observed minutes in the dashboard. Missing intervals beyond the latest 15 minutes cannot be recovered from a new sample.

### Source and recovery

Clone https://github.com/jacobamason80-lab/Sentinel-AI with full history. The GPL license from the original repository remains in place. The public upgrade fixture is a snapshot of local revision 5d593b4 without its obsolete workflow. Earlier review entries reference local development commits retained in the offline bundle.

Use only reviewed public-history bundles with sync_public.py --sync-existing. This optional helper requires Git and authenticated GitHub CLI. It expects Sentinel-AI.bundle one directory above the script and refuses unrelated remote history. Never publish local history, private logs, reports or credentials. Check every commit before sharing.

### Pause the dashboard

Use Tab to reach **Pause automatic refresh** and Space to toggle it. While paused, a pending automatic response cannot replace the displayed sample. Refresh still works manually. Clearing the checkbox requests a current sample. Other tabs continue independently. Pausing can leave gaps in saved history if no tab requests readings for over 15 minutes.

Check the UTC timestamp before copying a ticket note. PDF and explanation requests can expire two minutes after the sample end or sooner if the server restarts. Refresh to use a current sample. A download already requested may finish after the display changes. Its contents reflect the sample selected when you clicked.

### Reading the single-page PDF

Network health includes aggregate interface availability, throughput, packet errors and the sampling interval when available. Virtual adapters can double-count traffic. Authentication history shows observed minutes over the preceding 24 hours separately from UTC calendar day totals. Gaps are unknown. If storage fails, check the printed history status before interpreting totals.

For PDF text tests install the test-only dependency with `python -m pip install pypdf==6.21.4` before running the Python suite, check_performance.py or check_ui.py. The Windows preview workflow includes this step.

### Windows preview acceptance

On the disposable runner, the candidate installation must match the frozen files exactly, apart from the two Inno Setup uninstall files. Unexpected files fail verification without being deleted. The smoke script inspects both Start menu targets and arguments without starting live monitoring. After each uninstall it checks removal of the menu folder, installation directory and registration. The upgrade fixture must retain its synthetic history.

### Performance evidence

The Windows preview workflow runs check_performance.py after checking that the installed process owns the loopback listener. It saves performance-clean.json and performance-upgrade.json with the installer. Each measures 100 sequential synthetic dashboard reads and five PDF responses after warmup. Redirects and environment proxies are disabled. The benchmark requires complete HTTP 200 responses of the expected type. It holds five synthetic PDFs in memory (up to 1 MiB each) and parses them after timing ends. Each must have one page with the demo label, requested UTC window, expected authentication totals and OK coverage. A mismatch prevents the measurement file from being saved. Alongside timing, counts and server resource measurements, the job records the phase, revision, run ID and installer SHA-256. The verifier checks those fields, request counts and latency consistency before including both report hashes in checks.json. These checks do not set performance thresholds.

Latency includes the local HTTP round trip and response checks. The nearest-rank 95th percentile for five PDFs equals the maximum. RSS is sampled between requests and may miss peaks. CPU seconds cover the server process. These observations exclude startup, browser rendering, live Windows log collection and Ollama. Compare repeated runs on equivalent hardware before drawing conclusions.

### When counts fall on reread

The current panel shows what the latest query returned. If a completed minute loses failed sign-ins or lockouts on a later query, history keeps the previously observed pair for that minute. A later reading can replace it when both values meet or exceed the saved counts. Other minutes continue updating. Seven-day retention still applies.

The dashboard, PDF and manual SOL note flag the discrepancy on the affected sample. Local AI explanations pause for that sample. Check log coverage before interpreting a zero. Log rotation or a clear could remove records, and Sentinel cannot determine the cause. A correction that genuinely lowers a count can leave the older value in history until it expires. This change cannot reconstruct previously overwritten data.

### Browser launch troubleshooting

Run the executable directly without arguments for a synthetic demo with manual browser navigation. Add `--open-browser` on Windows for the shortcut behavior. If browser launch fails after startup, open the printed local URL manually. If startup fails because the port is busy, verify which process is listening before opening any dashboard. Stop a previous instance before changing modes. The shortcut opens the browser on a separate thread so a delayed Windows prompt cannot hold up dashboard startup. The hosted test also navigates directly to the installed demo in Edge. A Windows desktop test must still confirm the default browser opens and that the selected mode is correct.

### Event window boundaries

Each query covers 15 completed minutes in UTC. The start is included. An event exactly at the end belongs to the following minute. Sentinel filters that boundary before taking up to 2,001 matching records in Windows log order. If 2,001 arrive, Sentinel counts the newest 2,000 of those records by UTC timestamp. Ties within a second keep log order. Records outside that batch remain unknown, including any that arrived out of order. Malformed numeric fields or incomplete responses leave the window unavailable until a successful read. Events may appear in successive overlapping views. History keeps one aggregate per minute.

The Windows tests in test_window.py substitute an in-memory event source for Get-WinEvent. They exercise the PowerShell time comparison and cap without reading a real Security log. The hosted standard-account test checks the real denial path with a pre-VM time window. The hosted authorized reader checks the same empty interval. All positive event cases remain synthetic.

### Duplicate launch checks

Only one Sentinel instance can listen on 127.0.0.1 port 8765. A second launch should exit with startup code 3. Stop the first instance with Ctrl+C before switching between demo and monitoring.

The source regression test reserves a temporary loopback port, starts a synthetic child process and verifies that the original listener still accepts connections. The Windows smoke script separately checks the installed demo on its actual port after clean installation and upgrade. It requires the original process to keep the listener and continue serving demo readings and PDFs. Windows execution is pending.

### History busy

If another writer holds the database lock for more than two seconds, the dashboard and PDF flag the unsaved sample. Current readings remain visible. Close any database editor when safe and refresh after the minute changes. The first request for a new minute retries storage. A successful read can recover overlapping minutes from the latest 15-minute window. Earlier gaps may remain. Never delete the database or its sidecar files to clear a lock.

## Optional SOL compatibility check

From the Sentinel source directory with Node 20+ and Python 3.12, run
`python check_handoff.py /path/to/SOL/tickets.py` using the SOL v1.0 source from
commit 025ce3c424c45043a6d05cfe1823475fce0ac07a. The test checks the module hash
before executing it, renders five synthetic descriptions in a simulated DOM
and uses SOL's save and read functions with a disposable SQLite file. It does
not run SOL, use the clipboard or access existing tickets. For desktop acceptance,
copy a synthetic description into a new SOL ticket in an isolated Windows profile,
enter a title, choose Normal and Open, save, reopen and compare the full text.

### Monitoring gaps

The 24-hour chart and PDF identify the longest stretch without saved minute readings. Times are UTC. The first timestamp is included and the second is excluded. Equal gaps show the most recent one. The window includes time before first launch, so a gap alone cannot establish an outage. A subsequent complete reading can fill missing minutes in its 15-minute window. An observed minute with zero events counts toward coverage. Coverage cannot establish that Windows auditing was enabled. Demo mode uses just the current synthetic sample, leaving 1,425 minutes unobserved.

### Clock changes and history

Starting at the first live snapshot, Sentinel compares system time with elapsed time in the running process. A discrepancy of three minutes or more pauses SQLite access, including seven-day cleanup. The current reading is flagged, saved charts are hidden and local explanations pause. Verify the system date and time. Refresh after correcting the clock. If the original time was wrong, restart Sentinel after verifying the correct time.

The three-minute tolerance allows small adjustments. The elapsed-time check cannot establish whether the initial clock is correct. Clock differences after sleep can also trigger the warning. No external time service is contacted.

On restart, Sentinel also compares the latest saved minute with the current window. If a saved minute has not yet ended according to the local clock, Sentinel leaves the database untouched, hides historical totals and pauses explanations. Available current counts remain visible with a warning. Verify the date and time before relying on them. History can resume once the last saved minute has ended. If correcting the clock triggers the elapsed-time warning, restart after verifying the time. This safeguard cannot distinguish a forward clock error at startup from a real absence, so seven-day cleanup still depends on an accurate startup clock.

### PDF download checks

The dashboard checks the response type, PDF header and end marker before downloading. This catches common error pages and interrupted responses. These checks cannot verify every page or detect all corruption. If the report is unavailable, refresh the sample and retry. Run `python -m unittest test_report` with Node 20 or later and pypdf installed to exercise the demo report through the simulated dashboard and inspect its content.

### Performance report privacy

Before the Windows preview upload, both performance files must contain only the expected build references, request counts, timing and memory measurements. Missing, duplicate and extra fields stop the job, including unexpected fields inside request summaries. Regenerate invalid reports in a fresh isolated run. The local schema test measures synthetic requests in process and cannot establish installed Windows performance.

### Upgrade history check

The preview workflow compares every minute of the synthetic baseline with the known demo readings. It copies the fixture into a temporary directory, appends the next 15 synthetic minutes through the candidate Python code and repeats the write after reopening. Both daily and hourly summaries must show 22 failed sign-ins and two lockouts over 30 observed minutes. The original database must retain its SHA-256 digest. This tests source compatibility. The installed Windows app still needs separate desktop review.

### Missing Security readings

The Windows reader confirms the number of returned records, including zero matches. Missing output, a missing final count or a count mismatch produces “Security log unavailable.” Sentinel leaves the current counts unknown and saves no new minutes from that response. A later complete sample can fill gaps within its 15-minute window. A matching count only confirms receipt of the query output. It cannot establish whether Windows auditing captured every event.

### Interpreting UTC dates

The dashboard and PDF include the start of the 15-minute interval and exclude its end. For example, a window from 23:50 to 00:05 UTC includes 00:04:59 on the second date. Events and minute totals show their individual dates. If the connection fails, refresh after restarting Sentinel to restore the current interval.

Once Sentinel observes a sample outside its time window, it discards that revision. Correcting the clock cannot restore an expired PDF or explanation request. Refresh the dashboard to obtain a new sample.

Dashboard requests for readings, explanations and PDF downloads require a direct HTTP 200 response with the expected media type and no Content-Range header. Invalid source flags, missing sample identifiers or invalid authentication counts hide the reading until a successful refresh. If a partial or pending response interrupts a request, refresh the dashboard and retry.

The dashboard provides a polite screen-reader status region for changes to local alerts. It identifies synthetic or local readings, suppresses identical messages across refreshes and reports incomplete coverage or a return to normal. Exact counts remain on the dashboard. Stripes and the hourly table identify missing readings.

### Windows preview test requirements

Run `python check_suite.py` from the repository root on Windows with the test dependencies installed. The preview workflow stops before packaging if discovery is empty or a test skips, fails, errors or has an expected failure. Use `python -m unittest` for partial development checks on other platforms. A passing suite still requires installer and desktop review.

<a id="rc1-preview"></a>

### Windows preview 1.0.0-rc1 · 2026-12-20 UTC

Use run 39 for all new desktop checks. It passed hosted repair testing. Earlier worksheets and downloads refer to different binaries. Download the updated verification tools separately and record the run number on both printed pages.

- Source `e3fde10ea2472a8f692790c1ac1e7cd37fd4408a`
- ZIP SHA-256 `ff95307783d34e165db0751c978e64a4c0222b4e3b69f988476c92eab6b58635`
- Installer SHA-256 `fc4d4d088a9c36521a4744151bcfcf5c95b9d3d9b3a76b32dafcd2c5686f76b8`

On the preparation computer with Python 3.12, run `python -I -S qa/test_pins.py` for synthetic regression coverage. Then run `python -I -S qa/check_pins.py preview.zip SHA256_FROM_ACTIONS` with the independent archive digest from run 39. This checks the four expected archive entries and compares the worksheet, PowerShell verifier, preflight and repair checker hashes against the same package. Stop on mismatch. It does not run the installer.

For client repair use a separate disposable Windows snapshot with Python 3.12 and a clean standard account. Keep the verified installer outside the installation folder. Before installing in each clean snapshot, place the verified installer in the checkout root and run `python -I -S qa/preflight.py --installer .\SentinelAI-Preview.exe` with Python 3.12. Require MATCH. On STOP or any error, leave existing files untouched and investigate in a fresh snapshot. This read-only check verifies the run 39 file and absence of the two default Sentinel folders at that moment. It cannot confirm account isolation, detect custom installations or authorize a release. Use `python -I -S qa/preflight.py --simulate` for generated test cases only.

Install run 39, close Sentinel and run `python -I -S qa/check_repair.py --installer .\SentinelAI-Preview.exe` from the checkout with the installer in its root. At the first prompt move only the installed SentinelAI.exe into an empty folder outside the installation, then press Enter. At the second prompt reinstall from the same installer to the same location. Press Enter only after successful setup. Stop on error. Record payload restoration separately from synthetic launch and data preservation. Discard the snapshot. Never test repair on a working installation.

For a separate **synthetic history preservation** test, start from another clean snapshot with Python 3.12 and SQLite serialization support. Run `python -I -S qa/test_repair_history.py` first to simulate the prompts. For the installed test, repeat the client repair procedure above with `--with-history` added to the installer check command. Keep Sentinel closed and local monitoring off throughout.

1. At the extra copy prompt, copy the generated SentinelAI folder from the temporary location shown into `%LOCALAPPDATA%`. Stop if that destination folder already exists. Never merge, replace or use a real profile. Keep paths private.
2. Follow the missing executable and reinstall prompts above. At the last prompt uninstall via Installed apps before pressing Enter. The checker compares the synthetic database byte for byte after copying, moving the executable, reinstalling and uninstalling. After uninstall it allows up to 30 seconds for cleanup and requires the entire installation folder to disappear. A missing executable alone is insufficient. If files remain, record a failed check and discard the snapshot without manually cleaning up to obtain a pass.
3. Confirm removal of shortcuts and the Installed apps entry separately. Record only run number, platform versions, UTC time and outcomes. Discard the snapshot. Test launch in separate clean sessions.

For a desktop without Python, download [the offline RC1 verification page](qa/rc1.html) using Download raw file. Open the saved HTML locally in Edge or Chrome. Check the original ZIP before extraction and both files before installation. Verify and print both pages outside the test accounts so opening the guide cannot initialize the fresh Edge profile. This page is specific to run 39.

[Download the preview ZIP](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) while signed into GitHub. The artifact expires January 3, 2027 at 01:50 UTC. Check [run 39](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479) and REVIEW.md for verification details. Extract the verified ZIP, run SentinelAI-Preview.exe in an isolated Windows environment, then choose Sentinel AI → Synthetic demo from Start. The installer is unsigned. Keep Local monitoring off during demo testing. Final v1.0 review remains open.

#### Recheck copies without opening Edge

On the preparation computer, review [verify-rc1.ps1](qa/verify-rc1.ps1) against the published hashes. Transfer a trusted copy of this script separately from the candidate. In the isolated Windows account, place the script and original archive renamed preview.zip in a new empty folder. From that folder in Windows PowerShell run

```powershell
powershell.exe -NoProfile -File .\verify-rc1.ps1 -Archive
```

Only after MATCH for preview.zip, extract to a new folder and put a trusted copy of the script beside SentinelAI-Preview.exe. From the extracted folder run

```powershell
powershell.exe -NoProfile -File .\verify-rc1.ps1
```

Require MATCH for SentinelAI-Preview.exe before installing. Stop on any error, policy restriction or missing confirmation. Do not bypass security controls. The check reads only the selected file beside the script and confirms identity only. It neither launches Edge nor signs the installer. Keep the fresh test account offline and follow the printed worksheet.

### Optional explanation recovery test

The hosted Windows smoke test runs check_model_ui.py after the clean install. It starts the installed demo with --ollama and a temporary simulated model on loopback port 11434. The fixture checks the exact aggregate prompt, service failure, incomplete response, keyboard retry, literal text rendering and PDF availability. No model download or real event data is required. Use a disposable runner with ports 8765 and 11434 free. This fixture runs independently of real inference.

On manual workflow dispatch or changes to check_real_model.py or windows/setup.iss in the latest commit, the disposable hosted Windows runner also downloads the full Ollama CLI distribution and llama3.2:3b into temporary storage (several GB). It checks pinned SHA-256 digests, verifies an empty model list in memory, requests an explanation for synthetic totals through the installed dashboard and checks the loaded digest before repeating the request. A failed download or validation blocks that preview. The installer includes neither the model nor the download script. This check covers cold and warm responses and plain text rendering. Advice accuracy remains unverified. The separate simulated service holds a request open to check that PDF export works during inference and that the dashboard allows retry after the 20-second timeout.

### Keyboard use and permission recovery

Use Tab to reach Refresh and Enter to refresh. Refresh and Explain keep keyboard focus while waiting and ignore repeated activation until ready. Each table has an accessible name. If Security log access is denied, the dashboard shows unknown counts and hides the PDF and explanation actions. After authorized access is restored, refresh for a new sample after the next minute boundary. Use Synthetic demo to explore without log access.

### Contrast themes and chart patterns

In forced-color mode, solid bars show failed sign-ins and horizontal lines show lockouts. Diagonal lines mark gaps in the hourly chart. Use Tab to reach the minute or hourly totals and Enter to expand the table for exact counts. The hosted browser test emulates forced colors at 320 CSS pixels after installation and upgrade.

### Checking the installed demo

On hosted Windows Server 2022 the dashboard requested readings even when Edge kept the window hidden and disabled. The [controlled shortcut test](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50269177330) passed with the browser welcome screen temporarily suppressed. The failure returned when the test removed that override. Leave your browser policies unchanged.

The [installed recovery test](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50298309125) opened the dashboard directly in an isolated Edge session. Automated keyboard input reached Refresh and Pause, recovered after a service interruption and downloaded a new PDF. This test bypasses the Start menu. Physical keyboard use and audible NVDA feedback still need interactive verification.

If Edge opens a setup screen, finish or dismiss it according to your preferences. Leave an ordinary browser window open before starting the demo. On hosted Windows, repeating the automatic open request alone did not reliably bring the dashboard into view. Sentinel does not change browser policies or choose setup options for you.

Choose Synthetic demo in the Sentinel AI Start menu folder. If the dashboard is hidden, look for the Sentinel AI tab in your default browser. If you cannot find it, check that the Sentinel console displays the dashboard address and remains open. Before entering the address manually, check the listener as described below. Only after confirming the running demo, open http://127.0.0.1:8765/ in your browser and confirm the Synthetic demo label. If startup fails or another application owns the port, stop and resolve the conflict before opening that address. Press Ctrl+C in the console when finished.

**Before manual recovery on a disposable Windows desktop**, use a trusted copy of [check-demo.ps1](qa/check-demo.ps1) in a separate PowerShell window. After recording any launch failure, run `powershell.exe -NoProfile -File .\check-demo.ps1` from the script folder. Leave the browser address unopened on STOP, missing confirmation, a policy restriction or a console error. Do not change execution policy. A MATCH checks the single IPv4 loopback listener, current session, standard install path and demo arguments at that moment. It cannot authenticate the binary or prevent ownership changing afterward. Verify the installer separately and repeat the check if the service restarts. The check sends no traffic and does not test foreground launch.

“Browser request sent to Windows” means Windows accepted the open request. “Dashboard requested readings” appears once when Sentinel serves a successful snapshot with same-origin browser fetch headers. Neither message guarantees a visible window. Check existing tabs or use the manual address above. Older browsers may omit those headers. This diagnostic stores no request details and cannot authenticate a browser.

The one-page PDF uses US Letter paper and a minimum 10-point text size. Use the dashboard tables for an accessible alternative. The PDF has no verified screen-reader tagging. Keep exported files private.

### Screen reader checks

The disposable Windows build downloads portable NVDA 2025.3.3 with a pinned checksum. It checks for three fixed phrases in speech requests while the installed synthetic demo is paused, disconnected and reconnected in Edge. Preview 28 requires all three matches at request, dispatch, driver entry and in-memory synthesis. It checks dispatch through a controlled silent driver with simulated completion callbacks. Each matched phrase triggers Windows SAPI synthesis of the fixed text in memory. This does not exercise the default audio device. An independent Windows speech check renders the same short phrases in memory. Neither check verifies audible playback. The test stores only match flags, with no speech transcripts or audio files. NVDA is excluded from the installer.

### Recovering from a lost connection

Sentinel updates the connection status once per outage. The first successful refresh reports reconnection alongside any remaining coverage warning. A connection message does not guarantee complete event coverage.

When a refresh fails, Sentinel clears the readings, explanation and ticket text from the page and discards pending PDF responses. Previously saved downloads, clipboard contents and SQLite history remain. Pausing automatic refresh keeps the last sample displayed until a manual refresh or resume. After restoring the local service, press Refresh and check the source and UTC time before exporting.

### When the shortcut reports a startup failure

Both modes use port 8765. If you already have Sentinel running and want to change modes, press Ctrl+C in the original Sentinel console first. Close the failed shortcut with Enter and launch the desired mode again. If you cannot identify the program using the port, leave the address unopened and investigate the conflict first. A startup error can have other causes. Redirected input and ordinary command-line launches without --open-browser skip the Enter prompt.

### Browser test for the SOL help desk

In Synthetic demo, pause automatic refresh and expand Prepare a SOL help desk note. Review the time and counts, select the description with Ctrl+A inside the text box and copy with Ctrl+C. In SOL Help desk choose New ticket, enter a title, paste into Description and save. Reopen the ticket to verify the text. Resume automatic refresh in Sentinel. Clipboard history and saved tickets can retain copied data.

The disposable Windows workflow runs check_sol_ui.py through check_desktop.py. It checks both source and installed SOL. The disposable runner rebuilds the pinned SOL revision with NSIS 3.11, verifies the staged and installed files against the original release manifest, launches the bundled runtime and removes SOL after the test. The test uses a fresh browser and temporary storage. It copies a synthetic note into the actual SOL help desk page and checks it after saving and reloading. This test requires network access to obtain the fixtures. The installed dashboard does not download SOL or send tickets.

### Checking the recovery prompt

The hosted Windows check runs the installed executable with the synthetic shortcut arguments in a new console while the original demo owns the port. It checks the recovery text in the console buffer, verifies that only the test helper and duplicate own the console, submits Enter and checks that the original demo keeps its listener. No console contents are saved. This automated check does not assess screen reader output or whether a desktop window receives focus.

### Keyboard recovery

If a refresh fails while you are using a control inside the readings panel, focus returns to Refresh when the panel closes. Once the local service is available, press Enter to reload. Controls outside the panel retain focus. Windows UI Automation checks the accessible names and roles of Refresh, Pause automatic refresh and Download PDF summary in Edge. Screen reader speech and announcement timing still require separate testing.

### RC1 offline browser regression

For maintainers on Linux, use Node 24 with playwright-core 1.62.1 available to Node, a trusted Chromium executable and Poppler pdftotext on PATH. Set CHROMIUM_PATH to the executable. In a disposable environment, after verifying the run 39 archive with check_archive.py and extracting the installer, run

```sh
node qa/browser_rc1.cjs preview.zip SentinelAI-Preview.exe
```

The test reads both files without launching the installer. It checks the local page offline, changes one bit in each temporary copy separately and checks that a previous success is replaced by a failure. It also checks keyboard focus, horizontal overflow at 320 pixels and key phrases in Letter and A4 PDF output. It does not test the native Windows file dialog, physical printing or speech.

### Restart regression

With the same Linux browser environment and the Python source dependencies above, leave port 8765 free and run `node qa/restart.cjs`. Set PYTHON to your virtual environment interpreter if needed. The test starts four successive synthetic servers and keeps one browser tab open. It checks keyboard controls, clearing of stale content, rejection of an expired report and a fresh PDF download. It also tests a restart while paused and automatic outage recovery over two real polling intervals. Allow several minutes. It stops only its own processes. It does not test Start menu behavior or audible speech.
