# Sentinel AI release checklist · 2026-12-22 UTC

**OPEN · no release or final sign-off.** SOL v1.0 passed its full 60-minute review and received sign-off on 2026-12-13 at 05:26:13 UTC. The available Windows installer archive digest matched the review record.

## Desktop candidate · December 20 UTC

Use the [run 39 installer archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) from [e3fde10](https://github.com/jacobamason80-lab/Sentinel-AI/commit/e3fde10ea2472a8f692790c1ac1e7cd37fd4408a) for the [desktop procedure](README.md#rc1-preview). Run 33 is historical. Preview 46 is a separate rebuild.

**OPEN** · Interactive Windows client installation, repair and removal, foreground launch with fresh and prepared Edge profiles, physical keyboard focus and audible NVDA still need verification. The candidate is unsigned. A durable release and final UTC sign-off remain pending.

### Run 39 performance evidence

PASS for archive integrity. Rechecked the ZIP and installer hashes, both performance file hashes, and the matching source, run, installer and phase fields. These measurements come from the hosted Windows synthetic checks recorded at 2026-12-20 01:49:57 UTC.

| Setup | Snapshot p95 (100 requests) | Report maximum (5 requests) | Highest sampled server RSS |
| --- | ---: | ---: | ---: |
| Clean | 1.580 ms | 6.367 ms | 60.21 MiB |
| Upgrade from rebuilt 0.1.0 | 1.606 ms | 6.300 ms | 60.13 MiB |

These short samples cannot establish long-term memory use or predict desktop performance.

## Historical candidate evidence as of December 17

[Windows run 33](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102) tested [67dcaf9](https://github.com/jacobamason80-lab/Sentinel-AI/commit/67dcaf958e7d818c09f962344ee9b136e4e2107f). The RC1 entry below records artifact hashes. Repeat affected checks after any build change.

| Requirement | Candidate result | Limits or remaining work |
| --- | --- | --- |
| Dashboard and accessibility | PASS at 320, 375 and 1280 pixels, forced colors, keyboard, Edge and Chrome profiles, UI Automation and NVDA synthesis | OPEN for automatic visible launch with all browsers closed and audible speech |
| Read-only events and analysis | PASS for standard account Security query denial and Windows fixture tests including empty intervals, cutoff and cap | Failed sign-ins and lockouts use synthetic events. No live attack or positive production audit validation |
| Alerts and network health | PASS for simulated adapters, alert transitions, repeat suppression and incomplete responses | No operational network assessment |
| Historical analytics and PDF | PASS for synthetic SQLite preservation during upgrade, reinstall and removal, report exports and invalid PDF retry | Upgrade baseline rebuilt from 0.1.0. PDF tagging unverified |
| Optional AI explanations | PASS for real cold and warm local inference plus simulated timeout and retry | Advice accuracy unverified |
| Optional SOL handoff | PASS for synthetic copy, ticket save and reopen against source and matching installed rebuild | Manual handoff only |
| Privacy, recovery and performance | PASS for hosted Edge page privacy, simulated outage and archived clean and upgrade measurements | Short synthetic workloads only. Source restart test below |
| Packaging and documentation | PASS for hosted setup, duplicate launch handling, removal and 129 Windows tests. Corrected test dependencies and checked offline verification | OPEN for clean interactive Windows setup without Python, durable release and UTC sign-off. RC1 unsigned |

## Historical baseline · December 13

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

## 2026-12-13 12:44 UTC · upgrade preparation · OPEN

Local source a7089d9. Linux synthetic tests passed (29 Python and simulated DOM). Exported the pinned baseline from Git, verified ZIP integrity, app ID, old version, identical requirements and workflow YAML structure. Negative tests rejected changed, identical and same-revision upgrade evidence. No PowerShell or Windows execution. No installer built. Private repository lookup still returned 404. Preserve baseline ancestry during sync, run the private workflow, verify both hashes and perform desktop QA before sign-off.

## 2026-12-13 13:44 UTC · local traffic · OPEN

Source db7aaa2. Passed 34 Linux Python tests and simulated DOM checks. Synthetic adapters exercised rate and error arithmetic, gaps, changes, resets, denial, recovery, demo isolation, repeated reads and adapter-name exclusion from JSON and SQLite. Added a browser assertion for the installed demo. No live adapter validation or Windows run. Private GitHub retrieval still returned 404. Next verify access, sync history and run the Windows preview and desktop checks. No artifact or sign-off.

## 2026-12-13 14:44 UTC · history recovery · OPEN

Source cef09d9. Reproduced an hourly aggregation TypeError with a text count. Added pre-write validation within the SQLite transaction. Linux tests passed (40 Python tests plus simulated DOM checks). Synthetic malformed rows, unexpected schema, future version, unrelated tables and corrupt file remained byte-identical. Current sample and PDF survived invalid history. History resumed on the next sample after fixture correction. Thirty updates over 10,080 synthetic minutes had a median of 7.12 ms on Linux. Windows performance is unverified. GitHub returned 404. Next sync full history privately, run the Windows workflow and complete desktop QA. No release artifact or sign-off.

## 2026-12-13 15:44 UTC · private source transfer · OPEN

Local implementation 2b7876c. Real local bare Git repositories and simulated GitHub metadata tested first transfer, duplicate avoidance, ancestry, conflicting work and rejected public, forked, wrong-owner and unwritable destinations. GitHub lookup returned 404, connected browser unavailable and CLI unsigned in. No live repository creation or verified GitHub push. Next verify private access, transfer the complete bundle and run Windows packaging and desktop QA. Final sign-off pending.

## 2026-12-13 16:44 UTC · refresh accessibility and PDF status · OPEN

Local source 0981f39. Reproduced a previous PDF success message persisting on a newer sample. Simulated DOM regression checks passed for clearing stale messages, delayed failures, pausing during an automatic refresh, explicit refresh and resume. All 43 Linux Python tests passed. Extended Playwright keyboard checks compile but remain unexecuted because Chromium is missing. GitHub returned 404. Next verify private sync and run the installed Windows suite including keyboard navigation. Installer and final QA remain unverified.

## 2026-12-13 17:46 UTC · PDF coverage and network health · OPEN

Local source 0a81e47. All 46 Linux Python tests passed, including parsing a selected synthetic export, capped totals, missing counters, eight dates, omitted account and revision fields and unavailable history. Inspected a rendered synthetic page with seven-digit totals and eight rows. Simulated DOM checks passed. The extended Playwright download checks compile. Chromium executable missing, so browser downloads remain unverified. Private GitHub access remains unavailable. Next verify private sync, build the Windows installer and check downloads at all three widths on Windows. No installer or final sign-off yet.

## 2026-12-13 18:44 UTC · Windows preview verification · OPEN

Local source 5fae0a3. Reproduced acceptance of an extra DLL in a synthetic installation tree. The updated verifier rejects extra DLLs, stale UI scripts and misplaced or duplicate uninstallers while retaining the fixture files. All 47 Linux Python tests and simulated DOM checks passed. Added shortcut mode and uninstall cleanup assertions to the Windows smoke script. PowerShell, real shortcuts, Chromium downloads, the installer lifecycle and final QA remain unverified. GitHub returned 404 and the connected browser was unavailable. Next verify private access, sync history and run Windows preview checks.

## 2026-12-13 19:44 UTC · Performance evidence · OPEN

Source 33546a8. Isolated Linux source process with synthetic data over loopback. One warmup followed by 100 dashboard reads (p95 1.784 ms, maximum 2.120 ms) and five PDFs (maximum 6.587 ms). Total 0.149 s elapsed, 0.11 server CPU seconds. RSS rose from 47,026,176 to a sampled maximum of 47,685,632 bytes. Short run only. All 49 Python tests and simulated DOM checks passed, including refusal of a simulated live sample and invalid PDF. No Windows performance or rendering conclusion. GitHub lookup returned 404 and connected browser unavailable. Next sync private history, execute Windows preview, inspect both performance records and complete installed QA. No sign-off.

## 2026-12-13 20:44 UTC · Overlapping history recovery · OPEN

Local source 029c7e6. Reproduced loss of 11 failures and one lockout on an empty reread in isolated SQLite. Regression cases cover restart, database lock recovery, reduced counts in either category, late arrivals, duplicate reads, PDF warning and suppressed AI advice. Simulated DOM verified the warning and SOL handoff. All 52 Linux Python tests passed. Synthetic events only. Prior overwritten counts cannot be recovered. GitHub returned 404 and the connected browser was unavailable. Next verify private sync, build the updated installer and test upgrade, log coverage and final QA on Windows. No sign-off.

## 2026-12-13 21:44 UTC · Windows shortcut handoff · OPEN

Local implementation 74dfcd4. A real Linux Uvicorn listener accepted HTTP requests for the home page and synthetic snapshot from a simulated browser callback. Five new unit tests cover successful handoff, occupied port, wrong or inactive listener, unavailable browser and manual mode. All 57 Linux Python tests and simulated DOM checks passed. Updated the shortcut assertions for candidate and baseline. Windows shell launch, installed shortcuts, Chromium, upgrades and desktop QA remain unverified. GitHub returned 404 and the connected browser was unavailable. Next sync private history, rebuild on Windows and confirm that the demo shortcut opens synthetic mode and stops cleanly. No final sign-off.

## 2026-12-13 22:44 UTC · Event window accuracy · OPEN

Source 95f2066. Inspection found an end time one millisecond early, excluding finer timestamps before the cutoff. The revised query filters out the exact end before limiting results. Linux tests passed for adjacent synthetic windows and fixture isolation. Overall 59 passed and two Windows PowerShell fixture tests skipped. Simulated DOM tests passed. Pending Windows fixtures cover the last 100 ns tick and a full sample with an additional next-window event. No live log access or Windows execution here. GitHub returned 404 and the connected browser was unavailable. Next sync private history, build and verify on Windows including the two fixtures and installed QA. No final sign-off.

## 2026-12-13 23:44 UTC · History preservation · OPEN

Source 8d56f8f. Two synthetic tests reproduced acceptance of a foreign SQLite application ID and an implicit UNIQUE ON CONFLICT REPLACE index before the fix. Both now reject writes and preserve fixture bytes. The 0.1.0 table definition still accepts new readings alongside saved history. Linux suite 62 passed, two Windows-only tests skipped. Simulated dashboard checks passed. No Windows installer tested or signed off. GitHub returned 404 and connected browser access failed. Next sync private history and run Windows packaging, lifecycle checks and full review.

## 2026-12-14 00:44 UTC · Duplicate launch · OPEN

Source 51ba558. A real Linux subprocess with synthetic data exited with startup code 3 on an occupied ephemeral loopback port. The original test socket still accepted a connection. Simulated browser handoff and dashboard checks passed. Python suite 63 passed, two Windows tests skipped. Packaged duplicate launch, process ownership and subsequent demo reads and PDF exports are scripted for clean setup and upgrade, pending Windows execution. Private GitHub returned 404 and the connected browser was unavailable. Next sync history, run the installer workflow and review the resulting package. No release sign-off.

## 2026-12-14 01:44 UTC · Model response integrity · OPEN

Source 27f03ed. Three synthetic cases reproduced partial advice before the fix (missing completion flag, token cutoff and 901 characters). All now fall back. A stalled loopback fixture using a shortened timeout released the model slot and subsequent explanation and PDF requests passed. Linux 65 passed, two Windows tests skipped. Simulated dashboard checks passed. No real model or packaged Windows test. Private GitHub returned 404 and the connected browser was unavailable. Next sync privately, build on Windows and verify the installer and optional model integration during full QA. No sign-off.

## 2026-12-14 02:43 UTC · Private transfer validation · OPEN

Source 7d80af4. Temporary local Git repositories reproduced a push-only URL rewrite and failure to resume an older checkpoint. The revised helper refuses redirects before transfer, rechecks remote references, advances only verified prior main history, preserves other branches and skips repeat pushes. Seven transfer tests with simulated GitHub metadata passed. Linux suite 69 passed, two Windows tests skipped. Simulated dashboard checks passed. No real push performed. GitHub returned 404, GitHub CLI lacked sign-in and connected browser access failed. Next restore private access and verify the pushed revision, Windows installer and full QA. No sign-off.

## 2026-12-14 03:44 UTC · History lock recovery · OPEN

Source 130c0f8. A second SQLite connection held a real write lock on synthetic history in Linux. Preserved the unavailable label after a regression test caught its omission. Confirmed unchanged database bytes during contention, visible current counts, recovery on the next simulated minute, 17 distinct stored minutes and busy warning on the affected PDF only. Linux 70 passed, two Windows tests skipped. Simulated dashboard checks passed. GitHub returned 404 and the connected browser was unavailable. Next sync privately, build the Windows installer and repeat recovery and full QA on Windows. No sign-off.

## 2026-12-14 04:45 UTC · SOL ticket compatibility · OPEN

Source 46bb5b3. Linux tests passed (70 passed, two Windows skips). Simulated DOM descriptions for normal, capped, denied and conflicting readings matched expected aggregate-only text and survived a real temporary SQLite round trip via SOL 025ce3c tickets.py. No Chromium executable available. GitHub returned 404 and the connected browser was unavailable. Next sync privately, build the Windows preview and verify manual copy and reopen on the installed apps. Full Windows review and release sign-off outstanding.

## 2026-12-14 05:44 UTC · Local explanation display · OPEN

Source 721b10d. Five synthetic replies containing control characters or direction formatting initially returned HTTP 200. After correction all five returned 503 without echoing the input. A valid multiline Unicode reply succeeded immediately afterward. Linux 71 passed, two Windows skips. Simulated DOM error, retry and stale response checks passed. Live Ollama and desktop browser still unverified. GitHub returned 404 and connected browser access failed. Next sync private history, build and test the Windows installer, and complete Windows QA before sign-off.

## 2026-12-14 06:44 UTC · Windows preview evidence · OPEN

Source e047d1f. Four synthetic missing or empty uninstall component cases initially passed incorrectly and now fail verification. Missing, mismatched and inconsistent performance fixtures rejected. Two simulated phases against a Linux demo listener exercised 200 measured reads and ten PDFs with fixture installer metadata. Both report hashes verified. Linux 73 passed, two Windows skips. Simulated DOM and four SOL ticket round trips passed. GitHub returned 404 and connected browser unavailable. Next sync privately, run the actual Windows build and upgrade checks, and complete desktop QA. No Windows artifact or final sign-off verified.

## 2026-12-14 07:44 UTC · Monitoring gaps · OPEN

Source 63d2cf1. Linux 77 passed, two Windows skips. Synthetic tests cover missing vs zero readings, UTC midnight, tied edge gaps, denied reads and SQLite backfill. Verified one-page demo PDF text and bounds between coverage and table header. Simulated DOM passed. Chromium assertion added but unexecuted. GitHub returned 404 and connected browser unavailable. Next sync privately, verify the installed UI and PDF on Windows, then finish desktop QA. No release sign-off.

## 2026-12-14 08:44 UTC · Clock change recovery · OPEN

Source f3d9fe9. A simulated eight-day forward jump after one minute altered SQLite history before the fix. Verified unchanged bytes across forward, backward and mid-sample jumps, PDF warning, blocked model requests, recovery and normal retention with matched elapsed time. Linux 79 passed, two Windows skips. Three-minute tolerance is local to this process and cannot verify startup time. GitHub returned 404 and connected browser unavailable. Next sync privately and test installation, sleep and clock recovery on isolated Windows before final review. No sign-off.

## 2026-12-14 09:44 UTC · Restart time consistency · OPEN

Source cea49a2. Before correction, simulated earlier restarts changed saved history and doubled fixture totals. Verified unchanged SQLite bytes with 60-second and one-hour rollbacks, PDF warnings, permission denial, explanation suppression, recovery and rejection of unfinished minutes. Linux 82 passed, two Windows skips. Forward startup time errors remain indistinguishable from inactivity. GitHub returned 404 and browser unavailable. Next sync privately and test the installed Windows app and restart behavior before final QA. No sign-off.

## 2026-12-14 10:44:03 UTC · Sample expiry regression · OPEN

Source 3f2fcb5. A simulated stalled clock kept an expired PDF available. Linux synthetic tests now verify access one second before expiry, rejection at expiry for PDF and explanation, no model call, and successful refresh. 83 tests passed and two Windows checks skipped. GitHub returned 404 and connected browser access failed. Next sync privately, build and test the Windows installer and verify timing on Windows. Final QA and sign-off remain open.

## 2026-12-14 11:44:17 UTC · PDF export recovery · OPEN

Source d4ef879. Reproduced a successful download of an HTML error in the simulated dashboard. Rejected wrong type, bad header and truncated PDF, then accepted the FastAPI demo PDF. Linux 84 passed, two Windows skips. Browser test compiled only. Chromium launcher lacks its binary. GitHub returned 404 and connected browser unavailable. Next sync privately and verify retry on installed Windows app. Installer and final review pending, no sign-off.

## 2026-12-14 12:44:34 UTC · Performance report privacy · OPEN

Source fed9722. Synthetic tests reproduced acceptance of extra event and account fields before correction. Both simulated phases now accept measured demo reports and reject malformed evidence. Linux 85 passed, two Windows skips. GitHub returned 404 and connected browser unavailable. Next sync privately and validate actual Windows installer performance and upgrade artifacts. No final sign-off.

## 2026-12-14 13:44:18 UTC · Upgrade history compatibility · OPEN

Source d1e124f. Verified against synthetic SQLite created by pinned 5d593b4 source on Linux. Misplaced minute previously passed totals, now rejected. Reopen, replay, UTC midnight and original digest checks passed. 87 passed, two Windows skips. GitHub returned 404 and connected browser unavailable. Next sync privately, run Windows installer upgrade and verify the installed app before final review. No sign-off.

## 2026-12-14 14:44:26 UTC · Security channel completeness · OPEN

Source 030e472. Reproduced false quiet and incomplete samples with mocked PowerShell output. Verified unknown counts, no new SQLite rows, and recovery with 15 confirmed quiet minutes. Linux 89 passed, three Windows PowerShell checks skipped. GitHub returned 404 and connected browser unavailable. Next sync privately and test PowerShell framing and installed dashboard on Windows. Installer and final review outstanding. No sign-off.

## 2026-12-14 15:44:28 UTC · Launch mode selection · OPEN

Source d979d10. Reproduced --l selecting live mode with server execution mocked. Tested default demo, all explicit live and model combinations, six invalid inputs and console privacy. Linux 91 passed, three Windows tests skipped. Added candidate installer argument rejection check pending Windows execution. GitHub returned 404 and connected browser unavailable. Next sync privately, build on Windows and verify installed launch behavior. No final sign-off.

### 2026-12-14 UTC · Window dates

Source 74453ab. Synthetic midnight rollover passed in simulated DOM and extracted PDF text. Disconnect and recovery passed in simulated DOM. Linux suite 92 passed, 3 Windows skips. Chromium layout checks added but unexecuted. Next verify private sync, build the Windows preview and check narrow screens and installed behavior. No final sign-off.

### 2026-12-14 UTC · Download integrity

Source 5f4dfe9. Linux 95 passed, three Windows skips. Synthetic ZIP checks covered matching data, wrong run, revision or digest, changed installer, missing and altered measurements, duplicate JSON keys and unexpected paths. No Windows installer executed. Next sync privately, build on Windows and verify the actual download against Actions metadata before final QA. No final sign-off.

### 2026-12-14 UTC · Event ordering and input checks

Source 6f34e10. Reproduced an omitted lockout in synthetic row 2001 and acceptance of malformed digits. Added timestamp ordering within the capped batch, stable ties and strict field and separator checks. Linux 98 passed, three Windows skips. Older batches remain unobserved. GitHub access still unavailable. Next verify private sync, Windows PowerShell fixtures, installer and desktop QA. No final sign-off.

### 2026-12-14 UTC · History preservation

Source b290042. Reproduced pruning of a synthetic AUTOINCREMENT lookalike. Four schema variants and an orphan SQLite sequence now remain byte-identical. Baseline 5d593b4 Python writer to candidate and reopen passed with 30 minutes, 22 failures and two lockouts. Linux 100 passed, three Windows skips. Exact schema copies cannot be distinguished. Next sync privately and verify installed Windows upgrade and final QA. No final sign-off.

### 2026-12-14 UTC · Local explanation integrity

Source abf2f2d. Reproduced HTTP 206 and conflicting done flags accepted as complete. Synthetic loopback checks reject six malformed response cases, preserve PDF access and recover on valid JSON. Linux 101 passed, three Windows skips. No live model or Windows installer tested. Next sync privately, verify Windows build and test with local Ollama before final QA. No final sign-off.

### 2026-12-14 UTC · Sample expiry

Source 4be7515. A synthetic clock advance of 121 seconds followed by a 100-second rollback revived expired PDF requests in both test paths. Direct expiry and expiry during refresh now reject stale PDF and explanation requests, avoid model calls and allow fresh PDF downloads. Linux 102 passed, three Windows skips. Next verify private GitHub sync, Windows package and live integrations. Final QA remains open.

### 2026-12-14 UTC · Preview evidence validation

Source 22cfc6b. Synthetic archive tests reproduced 16 incorrect acceptances before the fix. All now reject invalid evidence, including missing upgrade coverage, identical baseline and candidate hashes, invalid UTC dates and unexpected approval fields. Linux 103 passed, three Windows skips. No real installer tested. Next sync privately, verify the Windows workflow and live integrations, then complete final QA. Sign-off pending.

### 2026-12-14 UTC · Dashboard response handling

Source 178aa7d. Reproduced a simulated HTTP 206 triggering a PDF download. Simulated DOM checks now reject 206 and 202 across snapshots, PDFs and explanations, check redirect policy and exercise recovery. Linux 103 passed, three Windows skips. Four isolated SOL notes matched. Browser regression added but Chromium unavailable locally. Next sync privately and run the Windows preview, then verify live integrations and final QA. No sign-off.

### 2026-12-15 UTC · Alert accessibility

Source d0e691e. Simulated DOM checks cover source labels, repeated alerts, incomplete coverage and return to normal. CSS luminance ratios for missing-hour stripes increased from 2.63 and 1.95 to 5.95 and 4.398 against the card and grid respectively. Linux 104 passed, three Windows skips. Four isolated SOL handoffs passed. Next verify private GitHub sync, Windows installer, browser and screen reader behavior, live integrations and full QA. No final sign-off.

### 2026-12-15 UTC · Capped readings

Source a2881c0. Synthetic capped samples now distinguish unknown totals from complete zero counts. Inspected rendered one-page PDF with eight date rows. Both missing event types covered in PDF and simulated dashboard tests. Five simulated notes matched in isolated SOL ticket storage. Linux 105 passed, three Windows skips. Next verify private GitHub sync and packaged Windows behavior, live accessibility and Ollama before full review. No sign-off.

### 2026-12-15 UTC · Network readings

Source fafcad6 and ada1bdd. Synthetic tests reproduced an invalid link flag interrupting collection and a rate spanning an active adapter count change. Invalid flags now show unknown and stable readings restore rates after a change. Eight traffic tests passed. Same-count active adapter swaps may be invisible. Next verify private sync, actual Windows packaging and adapter behavior, live accessibility and Ollama, then full QA. No sign-off.

### 2026-12-15 UTC · Dashboard response validation

Source d797b51. Reproduced a download despite incompatible response metadata in a simulated DOM. Added media type, range, count and explanation checks. Both ExportContract tests passed with FastAPI test responses, including synthetic demo, permission denial, capped readings and a generated PDF. No live browser or Windows verification here. Next sync privately, build and test on Windows, verify accessibility and integrations, then complete final QA. No sign-off.

### 2026-12-15 UTC · Preview performance evidence

Source 98ffd8b. Reproduced five truncated HTTP 206 responses counted as successful PDF requests using mock transport. All five performance tests passed after correction, covering incomplete responses, mismatched windows and counts, plus FastAPI demo reads and generated PDFs. Parsing happens after timing. Linux source tests only. Next verify private sync, run the clean and upgrade Windows installer workflow, then complete desktop, integration and final review checks. No sign-off.

### 2026-12-15 UTC · Windows test completeness

Source 777212d. Three local regression tests passed. A synthetic skipped test returned success in ordinary unittest but failed the packaging check. Non-Windows execution correctly refused. Private GitHub sync, real Windows suite, packaged setup and upgrade, browser accessibility, live integrations and final QA still pending. No sign-off.

### 2026-12-16 UTC · Public source migration

Local checkpoint a093a3f reviewed for sensitive material. Public upgrade fixture 4134a6b2fa167581c074415cc8ee4eec27d9ffdc carries the 0.1.0 source from 5d593b4 without its legacy workflow. Only the public history is used for upgrade builds and sync. Windows preview runs on main with read-only repository permissions. Next verify hosted tests, installer, upgrade and evidence, then complete desktop and integration checks. No sign-off.

Linux synthetic rerun on migration source passed 115 tests with three platform skips. Node render checks passed and five simulated handoffs persisted in isolated SOL storage. FastAPI test client emitted an httpx deprecation warning.

### 2026-12-16 UTC · Windows date conversion

[Run 1](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49875784390) on 3cc2569 stopped before packaging. The synthetic dashboard test crossed the Unix epoch, which raised a Windows timestamp conversion error. Switched coverage and PDF rendering to UTC arithmetic and added a dated gap assertion. Linux rerun passed 116 with three Windows skips, plus Node render checks. Windows retest required.

### 2026-12-16 18:51:49 UTC · Hosted Windows preview PASS · final review OPEN

[Candidate 60e975e](https://github.com/jacobamason80-lab/Sentinel-AI/commit/60e975ed009972d04efa287b94ef0b478c29734a) passed [Windows run 2](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49876352719) on Server 2022. All 119 tests ran without failures or skips, including the date regression. Installed synthetic demo checks passed with a restricted PATH, clean install, launch, Chromium UI, PDF, performance, upgrade from rebuilt 0.1.0 (4134a6b), synthetic SQLite preservation, reinstall and uninstall. Downloaded artifact 17037210423 passed check_archive.py including both measurement digests.

* ZIP SHA-256 f6778daf458db3401aca2263c674b61bcfc2c7a57a91520d66d51a56e256bebf
* SentinelAI-Preview.exe SHA-256 640eeeb6718df470108c7850727345a89b98490023a202868a9f0b4ae7ced7e2

Unsigned, temporary preview only. Next verify fresh desktop setup without development tools, Start menu browser launch, accessibility and recovery, permission and offline failures, and optional integrations. Recheck the full feature matrix and final package before sign-off. No live user telemetry was used for acceptance.

### 2026-12-16 UTC · Installed explanation recovery checks

Added synthetic server and keyboard browser coverage for failed and incomplete model replies, successful retry, prompt minimization and PDF availability at 320 CSS pixels. Local Python suite passed 116 with three Windows skips. Local Chromium executable missing. Hosted Windows validation pending. No final sign-off.

[Run 3](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49888205640) passed all 119 Windows source tests and stopped before the new browser test. The copied Windows environment dictionary uses uppercase keys. Corrected the runner lookup to SYSTEMROOT. The installer remains unchanged in source. Retest pending.

### 2026-12-16 19:51:10 UTC · Installed synthetic model recovery PASS · final QA open

[Run 4](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49888837674) at 6fca74c3b0ebe673bb7b96c8bf1d885c47b8bb0a passed all 119 Windows tests and the installed lifecycle checks on Server 2022. Chromium at 320 CSS pixels exercised the installed demo against a loopback stub. HTTP 503 and incomplete output produced retry guidance. PDF export during failure, Enter-key retry, literal rendering of markup, exact aggregate-only prompt, clean setup, rebuilt baseline upgrade, SQLite preservation, reinstall and removal passed. Downloaded artifact 17042705325 passed check_archive.py with both performance reports.

* ZIP SHA-256 7056dba9e99469530b76583319473f9033924a151c20dbcd70ab7ded1f090f06
* SentinelAI-Preview.exe SHA-256 06b43aa3e5fb64b8dea139fd6543bf2578df37f4717ccffddf8e5204f0f04827

No real model or production logs used. Next check installed Start menu launch and permission failures. Desktop accessibility, optional integration review, full final revision QA and release availability remain open.

### 2026-12-16 UTC · Keyboard and shortcut regression coverage

Added an installed Start menu demo shortcut test, simulated permission denial and keyboard recovery, accessible table names and focus checks for Refresh and Explain. Linux passed 116 tests with three platform skips and Node rendering checks passed. Windows checks pending. No sign-off.

### 2026-12-16 20:48:03 UTC · Shortcut and keyboard checks PASS · final QA open

[Windows run 5](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49900556540) on 88f3e226c7b035598d80c99329da103905ef388f passed all 119 source tests and the installed lifecycle checks. The Start menu Synthetic demo shortcut launched the installed executable on Server 2022. Checked the listener owner, loopback binding and synthetic counts. Chromium verified table names, focus retention, unknown counts and unavailable actions during simulated permission denial, then keyboard recovery. Model retry used a stub. Downloaded artifact 17048080874 passed archive, installer and performance verification.

* ZIP SHA-256 96f404c9994867d94dca496c6ee6ee7d3d42873ab4e15bc896326c4a47aecb3c
* SentinelAI-Preview.exe SHA-256 d2ce666589d3fd2bebbed05d7ff9345dacf904deb3b6b635b9ce430c1e7eb54c

Shortcut validation did not observe the default browser window. Permission denial was an intercepted snapshot, not a live Security channel. Next verify standard-user behavior in isolation, desktop accessibility and browser launch, then reconcile integrations and repeat release checks against a durable final package. No sign-off.

### 2026-12-16 UTC · Standard account validation

Added a disposable hosted Windows test for non-administrator setup, synthetic dashboard, removal and a separate read-only permission check using the source query at a fixed pre-VM time. Only pass/fail information is reported. No changes to Security log permissions. Local Linux suite passed 116 with three platform skips. Windows results pending.

[Run 6](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49912478049) passed 119 source tests and the original lifecycle, then stopped at the temporary profile guard before standard-user setup. Changed the guard to resolve the authenticated SID's Windows profile and verify the shell path. Retest pending.

[Run 7](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49913321931) reached the shell path comparison. The secondary logon had a different shell folder. Restart the child shell with verified profile paths before checking folder agreement. Setup remains gated on agreement.

[Run 8](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49914144984) passed 119 source tests and completed standard-user setup, synthetic launch and removal. The separate permission query did not return the expected denial code. The workflow withheld the preview. This result alone does not establish what the account could read.

Revision d48dd7aa6f5db70b397b4f43fceddf8e96a4d4c6 opens the filtered channel before querying and checks nested Windows exceptions for access denial. The hosted check runs the generated script as a file to avoid command-line quoting changes. Synthetic fixtures replace both event sources and include a wrapped denial regression. Local Linux tests passed 116 with four Windows skips.

[Run 9](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49915180503) stopped before packaging at the synthetic cap test. The cause was not established. Reuse the identical in-window fixture object 2,001 times to reduce setup overhead and report only state and row count on assertion failure. Keep the excluded end-boundary event, production timeout and exact expected output unchanged.

### 2026-12-16 UTC · Verified Windows preview, review open

[Run 10](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49915627194) at [f8f6159](https://github.com/jacobamason80-lab/Sentinel-AI/commit/f8f61596c7efbb1339d01e5b311f77937f98a917) passed all 120 tests on hosted Windows Server 2022. The workflow passed clean installation, upgrade, synthetic dashboard shortcut launch, simulated model recovery, reinstall and removal. The disposable standard account passed setup, loopback demo and uninstall. Separately, the actual read-only Security query returned permission denied on this account for a window before the VM existed. This does not test successful live event ingestion or the complete installed UI against the real channel.

The packaged checks recorded 2026-12-16T22:04:11Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49915627194/artifacts/17053332655) and verified archive, revision, installer and performance evidence with check_archive.py. Expires 2026-12-30T22:04:52Z.

* ZIP SHA-256 b501d23f6e0c225b0e89b58d678eba5ccf18e54aced4b7203eed950fec1fb656
* SentinelAI-Preview.exe SHA-256 5ceeefb45ef4c33d96dde3dec67172ce958c5beb0d6eb376ace1a238c74a8da4

Next validate the allowed empty-window path in isolation, desktop browser launch and accessibility. Review privacy, integrations, documentation and all remaining requirements against a durable final installer. No v1.0 sign-off.

### 2026-12-16 UTC · Authorized reader and forced colors

[Run 11](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49924072239) passed 120 Windows tests at [0b0fff2](https://github.com/jacobamason80-lab/Sentinel-AI/commit/0b0fff26acae29cc69556bddb748f744b1567bea). The source reader on hosted Server 2022 confirmed zero matches in a fixed interval before the VM existed, with 15 empty buckets and no alerts. The standard account returned permission denied. No audit setting changes or attack traffic. Positive events remain synthetic.

Installed clean and upgraded demos passed Chromium forced-color emulation at 320 CSS pixels. Checked distinct chart fills, matching legend, keyboard focus, pause, table expansion and horizontal fit. Standard account setup, synthetic launch and removal passed. Local Linux ran 116 passing tests and skipped four Windows checks. JavaScript checks passed locally. Local Chromium was unavailable.

Packaged checks recorded 2026-12-16T22:48:27Z. Downloaded the [preview ZIP](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49924072239/artifacts/17058331192) and verified revision, installer and performance evidence with check_archive.py. Expires 2026-12-30T22:49:00Z.

* ZIP SHA-256 5502edee462d8db543892f10c33fae13a4f974ca1f34a5befcbb29c8280792d3
* SentinelAI-Preview.exe SHA-256 c55eb7934a06e6d1432d12b87556952fc46455df3c8867ecb456ee8143e72356

Review remains open. Next verify desktop browser activation, assistive technology behavior and PDF readability. Reconcile remaining privacy, integration and lifecycle evidence against the final durable installer before sign-off.

### 2026-12-16 UTC · PDF layout and browser checks

[Run 12](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49934573213) at [cff2628](https://github.com/jacobamason80-lab/Sentinel-AI/commit/cff2628a5fd75e47ae8410e759acd2c2ebe2de8b) passed 121 Windows tests. Checked print margins, font sizes and text overlap on synthetic exports, including a maximum-density layout fixture. Visually inspected a rendered demo PDF locally. Linux passed 117 with four Windows skips. JavaScript checks passed.

Clean and upgraded installations passed PDF geometry checks at widths 1280, 375 and 320 and Chromium accessibility tree checks for the main heading, pause control, event table and PDF link. Keyboard and contrast checks passed. These are automated checks. Actual screen-reader use and physical printing were not tested.

The Start menu shortcut launched the synthetic loopback dashboard. A matching browser window was not observed within 15 seconds in the hosted session. This does not establish a desktop launch failure or a pass. Next verify default browser activation and assistive technology on interactive Windows. Remaining privacy, integration, lifecycle and final installer review are open. No release sign-off.

Packaged checks recorded 2026-12-16T23:48:17Z. Verified the [unsigned preview ZIP](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49934573213/artifacts/17060943793), revision, installer and performance evidence with check_archive.py. Expires 2026-12-30T23:48:42Z.

* ZIP SHA-256 0c928d5950f2a780cf6598be541ef006e098437cdde36a6d8a4146dac5c61617
* SentinelAI-Preview.exe SHA-256 cdcbfd4a4ddf6e58d8120f92acf6a5e0b45840aee1489313fb99b16b68e34251

### 2026-12-17 UTC · Windows startup and Edge recovery

[Run 13](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49944262360) at [81c7ba1](https://github.com/jacobamason80-lab/Sentinel-AI/commit/81c7ba16720b43b40e6ddb37cc1ce417904fb5c5) passed 123 Windows tests. Simulated a stalled shell and a failure to start the browser thread. Both preserve server startup and print manual navigation guidance. Local Linux passed 119 tests with four platform skips. JavaScript checks passed.

The installed Start menu shortcut served the synthetic dashboard on loopback. Automatic default browser activation remains unverified. Explicit navigation in a separate non-headless Microsoft Edge session passed on hosted Windows Server 2022. Checked synthetic counts, keyboard refresh and retained focus, pause and the accessible checked state and stale-data message. No real screen reader was used. Clean installation, upgrade, PDF checks, simulated model recovery, standard-user setup and removal passed.

Packaged checks recorded 2026-12-17T00:49:03Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49944262360/artifacts/17066504686) and verified the archive, revision, installer and performance reports using check_archive.py. Expires 2026-12-31T00:49:30Z.

* ZIP SHA-256 d22dc4de37f34c81e7c3016755181c0907f2acbaec49b5bf0c361c12e33d31bc
* SentinelAI-Preview.exe SHA-256 633aa9c1d6f12ea9df24acfda4c29d78afc2833e9539beff5a97aa04c3da5585

Review open. Next check installed privacy and offline behavior, remaining integration evidence and desktop accessibility. Repeat the release checklist against the final installer before sign-off.

### 2026-12-17 UTC · Preview 14 privacy and recovery checks

[Windows run 14](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49953492343) passed 123 tests at [68feb78](https://github.com/jacobamason80-lab/Sentinel-AI/commit/68feb78118bfe36bf4b71662fa4a467ffb0aa6e8). Local Linux passed 119 with four Windows skips. The simulated DOM regression confirmed that a delayed PDF response is discarded even after reconnecting to the same revision.

On the clean Windows installation, Edge displayed synthetic readings. The test intercepted requests to simulate loss of the local service. Refresh removed readings, table rows, the PDF link target and the ticket contents. Reconnecting and refreshing restored counts, the ticket and PDF action. Checked empty local and session storage, no intercepted requests outside loopback, no-store and no-referrer headers and an empty 403 response to an unexpected Origin. This covers the tested page session only. Clean installation, upgrade, standard account and removal checks passed.

Packaged checks recorded 2026-12-17T01:49:45Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49953492343/artifacts/17071570116) and verified the archive, source revision, run ID, installer and performance files with check_archive.py. Expires 2026-12-31T01:50:14Z.

* ZIP SHA-256 94bf4ffa3c36bd7620db5b4bb55f777ce412be2c8ec707ca496e22b3c98398fa
* SentinelAI-Preview.exe SHA-256 bcddb5adf63bcf8fde6c6f3b347db944e9cec47b6d27727ca21974fb766e518c

Review open. The shortcut started the service. Edge navigation was explicit. Verify automatic browser activation and assistive technology on an interactive Windows desktop. Model replies remain simulated and SOL handoff is manual. Complete remaining integration checks and repeat full QA on the final release package before sign-off.

### 2026-12-17 UTC · Preview 15 startup recovery

[Windows run 15](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49961857433) passed 127 tests at [24e3a17](https://github.com/jacobamason80-lab/Sentinel-AI/commit/24e3a1704595c82ec3bf9e441c3ef01908d9285b). Linux passed 123 with four Windows skips. A separate Linux process with a busy loopback socket and redirected input verified guidance, exit code 3 and no browser handoff.

On hosted Windows Server 2022 after clean installation and upgrade, a second installed demo process with --open-browser and redirected input reported startup recovery instructions and exited with code 3 without prompting. The original process retained the listener and served synthetic readings and PDFs. The two port collisions were intentional. Interactive console input, missing input and interruption were simulated in unit tests. The Start menu shortcut started the service. Explicit Edge navigation and simulated offline recovery passed.

Packaged checks recorded 2026-12-17T02:48:27Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49961857433/artifacts/17074842752) and verified the ZIP, revision, run ID, installer and performance reports with check_archive.py. Expires 2026-12-31T02:48:57Z.

* ZIP SHA-256 b5dda44b4a7888951f5296229cff41ed2c8113c50b1d21a37d317054d031a4da
* SentinelAI-Preview.exe SHA-256 fcb252118bafde5fd38996d2fb2635c69830e7b06c2b27b479f8131eb85bdfdd

Review open. Verify default browser activation, visible shortcut failure prompt and assistive technology on an interactive desktop. Finish integration checks and review the full final package before release.

### 2026-12-17 UTC · Preview 16 SOL ticket handoff

[Windows run 16](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49970218851) passed 127 tests at [52c1548](https://github.com/jacobamason80-lab/Sentinel-AI/commit/52c1548c0581314735de23068e1396da310f431c). Linux passed 123 with four Windows skips and five simulated DOM ticket cases. Local Chromium was unavailable.

On hosted Windows Server 2022, the installed demo supplied a synthetic note with 11 failures and one lockout. Headless Chromium copied and pasted it into the SOL v1.0 help desk running from four hash-verified source files on loopback. After saving to disposable SQLite, reloading and reopening, the description matched exactly with Normal priority and Open status. This checks the browser workflow with synthetic data. SOL was launched from source, so simultaneous use of both installed products remains unverified.

Packaged checks recorded 2026-12-17T03:49:06Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49970218851/artifacts/17077623519) and verified the ZIP, revision, run ID, installer and performance reports with check_archive.py. Expires 2026-12-31T03:49:34Z.

* ZIP SHA-256 534995df607959f0778c735953a615dece6ccd6f2b6fba5312776cad1a8d646c
* SentinelAI-Preview.exe SHA-256 40ff8e8b4159ed5cd9929d1238ba3160e3a9d35c6631dde899640518a6cf95de

Review open. Next verify interactive Windows shortcut behavior and assistive technology. Model responses remain simulated. Complete outstanding integration checks and retest the final package before release.

### 2026-12-17 UTC · Preview 17 Windows console recovery

[Windows run 17](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49978058647) passed 127 tests at [488d0e5](https://github.com/jacobamason80-lab/Sentinel-AI/commit/488d0e560be3f7a69a633193167c9319c8194215). Linux passed 123 with four Windows skips. JavaScript regression checks passed.

On hosted Windows Server 2022 the Start menu shortcut started the installed synthetic dashboard. A second installed executable with the same arguments displayed recovery instructions and the Enter prompt in a dedicated Windows console buffer. After checking ownership, the helper submitted a synthetic Enter event. The duplicate exited with code 3 and the original listener remained in place. Explicit Edge navigation, simulated outage recovery, browser handoff to SOL source, simulated model retry, upgrade and standard account checks passed.

Packaged checks recorded 2026-12-17T04:47:20Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49978058647/artifacts/17082121513) and verified the ZIP, revision, run ID, installer and performance reports with check_archive.py. Expires 2026-12-31T04:47:54Z.

* ZIP SHA-256 ff660aee6966d04ff8a512ba5cd248227ba137142788bdb5174772fd97cb0deb
* SentinelAI-Preview.exe SHA-256 754b993d42ae0de5395b377687d7c7b44a145c5129de9540415ff3d00276cc25

Review open. The console test does not establish foreground visibility or assistive technology behavior. Verify automatic browser activation, desktop accessibility, real model behavior and remaining integration checks before reviewing the full final package.

### 2026-12-17 UTC · Preview 18 keyboard recovery and Windows accessibility

[Windows run 18](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49986114165) passed 127 tests at [31a9aeb](https://github.com/jacobamason80-lab/Sentinel-AI/commit/31a9aeba528a3b45326fb08444fffb1be6055fd3). Linux passed 123 with four Windows skips. JavaScript regression checks passed.

On hosted Windows Server 2022, no matching browser window was present before launching the installed Synthetic demo shortcut. A matching dashboard window appeared before explicit Edge navigation. This establishes one successful automatic launch. Earlier runs could not confirm this, so repeat on the final build. Foreground focus was not measured.

In a separate Edge session, Windows UI Automation identified the keyboard-focusable Refresh button, checked Pause automatic refresh checkbox and enabled PDF link. During a simulated request failure with focus on the PDF link, the panel disappeared and focus returned to Refresh. Enter restored synthetic readings after reconnection. Forced colors, console recovery, SOL source handoff, simulated model retry, upgrade and standard account checks passed.

Packaged checks recorded 2026-12-17T05:47:28Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49986114165/artifacts/17085487194) and verified the ZIP, revision, run ID, installer and performance reports with check_archive.py. Expires 2026-12-31T05:47:51Z.

* ZIP SHA-256 94a7e19b92d949a4b7d5b9bb57024e7efcb16917063f693afe1187e1bf3a49b5
* SentinelAI-Preview.exe SHA-256 f184cc45ad36b577ba12b3d127a2937464deb37f227a7a29775e8bfb26d5d1c0

Review open. Verify screen reader announcements and real model behavior, complete remaining integration checks and repeat full QA against the final package.

### 2026-12-17 · Windows preview 0.2.0 · real local inference

[Run 19](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49994903394) returned HTTP 503 with a partial CLI distribution on first inference. The exact cause was not isolated. The revised test uses the complete distribution, checks pinned digests and validates model loading separately. No change to app downloads or timeouts.

[Run 20](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49995521148) at [cc67517](https://github.com/jacobamason80-lab/Sentinel-AI/commit/cc67517671d577015570349fa78f752cac925225) passed 127 Windows tests without skips. Installed synthetic demo on hosted Server 2022 passed keyboard-triggered real loopback Ollama v0.40.23 inference with preloaded llama3.2:3b. A 318-character plain text reply appeared with the verification warning in 6.2 seconds. Simulated model rejection, retry, aggregate prompt and PDF availability passed separately. No response text retained in evidence.

Clean install, upgrade, standard account denial, uninstall, explicit Edge keyboard and UI Automation checks passed. Automatic browser opening was unconfirmed on this run. Packaged checks recorded 2026-12-17T06:55:41Z. Downloaded and verified the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/49995521148/artifacts/17089068543) against the revision, run, digest and performance evidence with check_archive.py. Expires 2026-12-31T06:56:05Z.

* ZIP SHA-256 dd0157eaf5e577c64c0f588bc13a05774154e05466d672e27592cfdb015197ad
* SentinelAI-Preview.exe SHA-256 a0ea920e0a527e3c3253dcc7ee55ddc89f3396b3e321ad4906bd5b2f31aa7904

Review open. Next check cold model startup and timeout handling. Advice accuracy, desktop launch reliability, screen reader announcements, remaining integrations and full final package review remain open.

### 2026-12-17 · Windows preview 0.2.0 · cold start and timeout recovery

[Run 21](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50003387118) at [5bd34b2](https://github.com/jacobamason80-lab/Sentinel-AI/commit/5bd34b27ba0cc6d241c009e4d531e1b1ae57ac48) passed 127 Windows tests without skips. Hosted Server 2022, installed demo, synthetic counts only.

* Real local Ollama with llama3.2:3b initially unloaded returned a displayed explanation in 6.5 seconds. After confirming the loaded model digest, a second request took 4.5 seconds. These are individual observations excluding model download. Advice accuracy remains unverified.
* Simulated stalled service timed out at 20.0 seconds with HTTP 503. PDF download succeeded during the stall. Counts stayed visible and keyboard retry recovered with a valid fixture reply.
* Standard account setup, permission denial and uninstall passed. Explicit Edge keyboard navigation and UI Automation passed. The Start menu launched the server but automatic browser opening was unconfirmed.

Packaged checks recorded 2026-12-17T07:49:27Z. Downloaded and verified the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50003387118/artifacts/17092337611) against revision, run, digest and performance reports with check_archive.py. Expires 2026-12-31T07:49:57Z.

* ZIP SHA-256 120eb3540b0a26a216c09a3fc698c543e1c4396980c94996702b694abadeca8a
* SentinelAI-Preview.exe SHA-256 4a297d86c15fffc2e33a4b571276adec853cb376792963510402f47d0077b545

Review open. Next investigate automatic browser launch and fallback guidance. Screen reader announcements, remaining integration checks and full review of the final package are outstanding.

### 2026-12-17 · Windows preview 0.2.0 · shortcut and manual recovery

[Run 22](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50013237534) at [662534b](https://github.com/jacobamason80-lab/Sentinel-AI/commit/662534b0c4bb1ad44128b704d98d614dc5b558c0) passed all 128 Windows tests. The installed synthetic Start menu shortcut opened an isolated console on hosted Server 2022. The check confirmed the dashboard address, manual fallback and Ctrl+C guidance. A successful same-origin snapshot fetch was observed before explicit Edge navigation. The title check could not confirm a visible browser window. Request metadata alone cannot establish visibility or caller identity.

Explicit Edge navigation, keyboard and Windows UI Automation checks passed. Simulated model timeout and concurrent PDF export, SOL source handoff with synthetic data, upgrade and standard account checks passed. Real inference was last tested in run 21 and must be repeated on the final package.

Packaged checks recorded 2026-12-17T08:49:19Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50013237534/artifacts/17096358113) and verified the ZIP, installer, revision, run ID and performance reports with check_archive.py. Expires 2026-12-31T08:49:48Z.

* ZIP SHA-256 6292ccf30eb70888fa94ff06977355b49118e60d650d2b46cbb696c19c2d35ff
* SentinelAI-Preview.exe SHA-256 4f5c11f3f179f74278e8cd3b5cf1f70dd1ebaacb859c311c64dc6f1fe0413c54

Review open. Next check screen reader announcements and automatic window visibility on an interactive desktop. Remaining integrations and full final package QA still require sign-off.

### 2026-12-17 · Windows preview 0.2.0 · connection announcements

[Run 23](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50023761046) at [962608c](https://github.com/jacobamason80-lab/Sentinel-AI/commit/962608c30116466dbfbc1fe90770d0a1fe0d3fad) passed all 128 Windows tests on hosted Server 2022. The simulated DOM regression test confirmed that consecutive failures write the outage status once. Recovery now reports reconnection and retains incomplete coverage warnings.

In the installed synthetic demo, Edge exposed both outage and recovery messages through its accessibility tree during simulated connection loss. Windows emitted a live region change event during keyboard pause in the dedicated Edge process. This does not verify spoken content. UI Automation, offline recovery, simulated model timeout, SOL source handoff, upgrade and standard account checks passed. Real inference requires a final rerun.

The shortcut produced a dashboard request and manual guidance. Neither the main window check nor enumeration of visible, non-minimized browser windows on a monitor confirmed automatic window visibility. Explicit Edge navigation passed.

Packaged checks recorded 2026-12-17T09:48:56Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50023761046/artifacts/17101437478) and verified the archive, installer, revision, run ID and performance reports with check_archive.py. Expires 2026-12-31T09:49:21Z.

* ZIP SHA-256 6127f935c2cc6111dbd105fbd324b20e8c4c08b6c65704a074da616e93ca57ca
* SentinelAI-Preview.exe SHA-256 96b73f2b4f8eff16e4e93b6069342dec902e0124158eb5424893c08b18995f34

Review open. Next verify spoken output in an isolated screen reader session and test automatic window visibility on an interactive desktop. Final integration and release package review remain outstanding.

### 2026-12-17 · Windows preview 0.2.0 · NVDA speech requests

[Run 24](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50034663092) detected all three requests but failed dispatch verification and encountered a locked temporary library. [Run 25](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50035551296) could not activate the experimental driver. Removed that driver. Cleanup tolerates locked temporary files on the disposable hosted VM. Dispatch remains an open release check.

[Run 26](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50036433848) at [e0b2424](https://github.com/jacobamason80-lab/Sentinel-AI/commit/e0b2424b91889ef7efb670338fc2ad66fdc212df) passed 128 Windows tests. On hosted Server 2022, real portable NVDA received speech requests matching pause, simulated outage and reconnection in the installed Edge demo. Zero of three phrases were confirmed at synthesizer dispatch. Independent Windows synthesis rendered all three fixed phrases in memory. These separate results do not establish end-to-end speech. Automatic browser window visibility also remains unconfirmed.

Packaged checks recorded 2026-12-17T10:59:39Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50036433848/artifacts/17107012873) and verified the archive, installer, revision, run ID and performance reports with check_archive.py. Expires 2026-12-31T11:00:02Z.

* ZIP SHA-256 17d12b10e9cba10d0090d53bea8a272d1207012272362c84c7b83ce376112afe
* SentinelAI-Preview.exe SHA-256 7a87d4fc65c1088436e6d6cd970b25a3bd40dc5d510384c0997867d722f44b8e

Review open. Next verify speech output and automatic window visibility on an interactive Windows desktop, then repeat full integration and final package review.

### 2026-12-17 UTC · Preview 27 · controlled NVDA dispatch

[Run 27](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50045333440) at [c1ba404](https://github.com/jacobamason80-lab/Sentinel-AI/commit/c1ba40495ffbd5e448984a01ef94474298c94285) passed 128 Windows tests. Local Python passed 124 with four Windows skips. JavaScript checks passed.

Portable NVDA in Edge on hosted Windows Server 2022 matched all three synthetic demo transitions at request, dispatch and driver entry. The controlled silent driver simulated completion callbacks and triggered Windows SAPI to render each matched fixed phrase in memory. All three streams exceeded 1,000 bytes. These observations were checked separately from the workflow result. No audible playback or default synthesizer claim.

The Start menu shortcut triggered a dashboard request. A visible non-minimized browser window remained unconfirmed even with delayed title checks. Explicit Edge navigation, keyboard recovery, simulated model timeout with concurrent PDF, SOL source handoff, standard account denial and uninstall passed.

Packaged checks recorded 2026-12-17T11:50:29Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50045333440/artifacts/17110064363) and verified the revision, run ID, archive, installer and performance records with check_archive.py. Expires 2026-12-31T11:50:55Z.

* ZIP SHA-256 35d5c27b68550f606e2ccf93f7686178d5d7f065940285d244a1cea7b23f89df
* SentinelAI-Preview.exe SHA-256 11bf8aa83f42ba3b3953c89e382172fc72bfa9a69faa8d0f6aaf0a16d45bf7cf

Review open. Next verify automatic browser visibility and audible output on an interactive Windows desktop, then repeat integrations and full final package QA.

### 2026-12-17 UTC · Preview 28 · existing browser session

[Windows run 28](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50055770794) at [f3d7cc4](https://github.com/jacobamason80-lab/Sentinel-AI/commit/f3d7cc4ca17b9b2df0d82f5a7bbc4b805cda89fb) passed 128 tests. Local Python passed 124 with four Windows skips. Local JavaScript checks passed.

On disposable Server 2022, blank browser windows were opened with first-run prompts suppressed. The installed Start menu shortcut supplied the synthetic dashboard URL. The automatic request arrived and a non-minimized dashboard window was observed on the monitor. This covers an existing browser session only. No application launch behavior changed.

The workflow now fails if any of the three NVDA messages misses a controlled synthesis stage. All three passed through driver entry and fixed-phrase audio generation in memory. Physical playback remains unverified. Explicit Edge keyboard and accessibility checks, SOL source ticket transfer, simulated model timeout with concurrent PDF export, upgrade, standard account denial and removal passed.

Packaged checks recorded 2026-12-17T12:48:08Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50055770794/artifacts/17117132642) and verified the revision, run ID, archive, installer and performance records with check_archive.py. Expires 2026-12-31T12:48:34Z.

* ZIP SHA-256 d0320e3e17bfa10cd09d26b4487677ebf6ac631df661a8f055f2c61938bce450
* SentinelAI-Preview.exe SHA-256 3b5f8cd8dc7a2681fda60a6ca109341e549ad7b7b76749b6bdfb02e43af6805c

Review open. Next test fresh browser startup separately from the existing session. Interactive audio, both installed applications together, real inference and the full final package review remain outstanding.

### 2026-12-17 UTC · Preview 29 · launch with no browser window

[Windows run 29](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50067158174) at [afed00d](https://github.com/jacobamason80-lab/Sentinel-AI/commit/afed00d74a7e27f4c3e03af3dc64104183f1da04) passed 128 tests. Local Python passed 124 with four Windows skips. Local JavaScript checks passed.

Hosted Server 2022 had no visible browser window before the installed synthetic shortcut launched. The console recorded the automatic dashboard request. Window visibility remained unconfirmed. This observation is a warning and remains open despite workflow success. The state of the default browser profile was unknown.

Separate direct navigation passed in fresh Playwright profiles for Edge and Chrome. Each browser process owned a visible non-minimized dashboard window on a monitor, displayed the synthetic label and accepted keyboard pause. These checks model recovery using the documented address. Controlled NVDA synthesis, SOL source handoff, simulated model timeout, concurrent PDF, upgrade, standard account denial and removal passed.

Packaged checks recorded 2026-12-17T13:49:16Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50067158174/artifacts/17123556312) and verified the revision, run ID, archive, installer and performance records with check_archive.py. Expires 2026-12-31T13:49:40Z.

* ZIP SHA-256 bf35afc5a4a1e835ec83064bb32eafa165765f819e511a2a49bee588e8e69c1e
* SentinelAI-Preview.exe SHA-256 d271c271f466184e25cac148986aef130f373ae3f8a245c27122238cb3a7f15b

Review open. Next check the default browser for a first-run dialog using Windows UI Automation with fixed flags only. Audible playback, both installed applications together, real inference on the final revision and full release QA remain outstanding.

### 2026-12-17 UTC · Preview 30 · hidden tab recovery

[Windows run 30](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50079315448) at [63fb7ec](https://github.com/jacobamason80-lab/Sentinel-AI/commit/63fb7ecb5b55c8d2ab461c484192c489f1f73906) passed 129 tests including console guidance for locating the dashboard tab and opening the address manually. Local Python passed 125 with four Windows skips. JavaScript checks passed.

Hosted Server 2022 launched the installed demo from Start with no initial browser windows. The dashboard requested readings. Windows UI Automation found a browser but no matching welcome text, dashboard tab or visible pause checkbox before explicit navigation. This does not exclude a setup dialog or establish the cause. Automatic visibility remains unverified. Direct navigation with new Edge and Chrome profiles passed visibility and keyboard checks. Controlled NVDA synthesis, SOL source ticket transfer, simulated model timeout with PDF export, upgrade preservation, permission denial and removal passed.

Packaged checks recorded 2026-12-17T14:49:16Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50079315448/artifacts/17129910532) and verified the archive, run, revision, installer and performance records with check_archive.py. Expires 2026-12-31T14:49:40Z.

* ZIP SHA-256 621eb440f9c8d312d4b71170a731b7669790a0cd99e78aa9c696c0361d5c1bee
* SentinelAI-Preview.exe SHA-256 6d773a598af5cb1279e58253cbf3bccf6b5de240baf145be43a57725a59335e9

Review open. Next verify the ticket handoff between installed products in an isolated Windows session. Interactive startup visibility and audible playback, real inference on the final revision and full release QA remain outstanding.

### 2026-12-17 UTC · Preview 32 · installed SOL handoff

[Run 31](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50092415674) timed out in a Node snapshot contract check before integration testing. Increased only the Node test subprocess limits from 10 to 30 seconds. Both contract tests passed locally. The local suite had 125 passes and four Windows skips before that adjustment.

[Run 32](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50092952865) at [d4dcd6f](https://github.com/jacobamason80-lab/Sentinel-AI/commit/d4dcd6f5f472529bf51180073f56a9dee5a48c8f) passed 129 Windows tests. The disposable Server 2022 runner installed Sentinel and a rebuild of SOL. The staged and installed SOL payloads matched the original release manifest (SHA-256 7ae6ac2ca6787946a0771f2e90f435c580798b68aa4d65de7c58e8ec66bae2ea). The installer wrapper was rebuilt. The original SOL installer was not run in this test.

Headless Chromium copied the synthetic note into SOL running on its bundled interpreter with temporary storage. The exact description, Normal priority and Open status survived save, reload and reopen. SOL removal passed. No live event data was transferred. Fresh Edge and Chrome navigation, controlled NVDA synthesis, simulated model timeout with concurrent PDF, upgrade preservation and standard account checks passed.

Packaged checks recorded 2026-12-17T15:54:19Z. Downloaded the [unsigned preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50092952865/artifacts/17134307961) and verified the archive, run, revision, installer and performance records with check_archive.py. Expires 2026-12-31T15:54:53Z.

* ZIP SHA-256 e67e131243b6192b2f668859aca2d037d2e524c953199611cfb0efc1604a1678
* SentinelAI-Preview.exe SHA-256 ad15a430130432dda3e4ab76d6de254b9af3b947bfabbf5a89edb0025689ce67

Review open. Next prepare the release candidate and repeat real local inference and integrated package QA. Automatic browser visibility from a closed desktop and audible playback remain unverified.

## 1.0.0-rc1 · 2026-12-17 · review open

[Run 33](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102) tested [67dcaf9](https://github.com/jacobamason80-lab/Sentinel-AI/commit/67dcaf958e7d818c09f962344ee9b136e4e2107f). Package evidence recorded 2026-12-17T16:52:38Z. Downloaded and verified the [unsigned candidate](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943) with check_archive.py against the run, source, digest and measurement records. Expires 2026-12-31T16:53:03Z.

* ZIP SHA-256 0ab8983ac8be7bf93cb607ff1099c009c66fda9a10fcde3182e7f924e102267c
* SentinelAI-Preview.exe SHA-256 c90672693fb93af09168a5ed949d02f26061cb7fad1fadfa8622962b681b248d

| Candidate check | Result and scope |
| --- | --- |
| Regression | 129 Windows tests passed without skips. Local Python passed 125 with four Windows skips. Dashboard render checks passed. |
| Install and history | Hosted clean install, upgrade from rebuilt 0.1.0, reinstall and uninstall passed with synthetic SQLite integrity and checksum checks. Standard account setup, demo and Security access denial passed. Positive login failures and lockouts remain synthetic. |
| Local AI and PDF | Real Ollama with synthetic totals passed cold in 10.5 s and warm in 8.1 s. Simulated stall timed out in 20 s with concurrent PDF export working. Advice accuracy unverified. |
| SOL | Synthetic ticket saved and reopened in source and installed rebuild matching SOL release payload. |
| Performance | Clean synthetic run measured p95 of 2.232 ms across 100 snapshots and 6.492 ms across five reports. No long-term performance claim. |
| Accessibility and launch | Fresh Edge and Chrome keyboard checks, UI Automation and NVDA generated audio passed. Start menu launched the dashboard and a browser requested it. Window visibility with browsers initially closed and actual audible playback remain unverified. |

Next use an isolated interactive Windows desktop to follow the README from scratch, check cold Start menu visibility and listen for pause, disconnect and recovery announcements. Reconcile the full checklist above and repeat affected tests on any revised build before sign-off. No final UTC sign-off yet.

## RC1 source setup and verification tools · 2026-12-17 UTC

A clean Python 3.12 Linux environment using only the documented runtime dependencies produced four errors and 12 skips. The test suite needs pypdf. Added requirements-test.txt with the same reader version used in run 33. Dependency checks passed and the corrected setup ran 125 passing tests with four Windows-only skips. The runtime, installer and run 33 hashes are unchanged.

Rechecked the downloaded run 33 archive with check_archive.py. The [offline checker and desktop steps](qa/rc1.html) use the two recorded hashes. On Node 24, nine simulated file selection checks passed with real Web Crypto, including corrupt files and a stale result after clearing the selection. Repeat with Node 22 or newer using:

```sh
node qa/check_rc1.cjs preview.zip SentinelAI-Preview.exe
```

The local Chromium executable was unavailable. Browser file selection and printing still need a desktop check. Next verify the installed demo on a clean interactive Windows desktop without Python, including automatic window visibility and audible NVDA feedback. Review remains open.

## RC1 offline verifier · 2026-12-17 UTC

[Verifier revision](https://github.com/jacobamason80-lab/Sentinel-AI/blob/a2bc7356b1f668ee22a837d5df0233ce333babab/qa/rc1.html) tested against the original [run 33 download](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943). Archive metadata, installer digest and measurements passed check_archive.py again. No application or packaging changes.

* PASS in offline headless Chromium 141.0.7390.0 on Linux using [browser_rc1.cjs](qa/browser_rc1.cjs). Automated file input accepted the original ZIP alone and both originals together. Clearing the selection, selecting only the executable, or altering one bit of either file failed verification. No external page requests observed.
* PASS for keyboard focus and no horizontal overflow at 320 CSS pixels. Letter and A4 print-to-PDF text contained the success message, installation and recovery steps and release warning. The nine simulated Node checks also passed.
* Scope excludes native dialogs, paper printing and Windows desktop behavior. Final review remains open. Next check clean Windows setup without Python, automatic visible launch from closed browsers and audible pause, disconnect and recovery announcements.

## Service restart · 2026-12-17 UTC

[Source baseline](https://github.com/jacobamason80-lab/Sentinel-AI/commit/e6d2562a869bed8f554ca0a1afc6a2b648f20488) retains the run 33 application code. Rechecked the RC1 ZIP and reviewed Windows job 154486068406. No installer changes.

[Restart regression](qa/restart.cjs) passed three times in headless Chromium 141 on Linux. A real synthetic-mode process stopped and a second started. The original tab cleared readings and ticket content, kept pause selected, displayed disconnect and recovery messages and downloaded a new PDF. The previous report URL returned HTTP 409. Local Python suite passed 125 tests with four Windows skips.

Next verify RC1 on an isolated interactive Windows desktop without Python, including visible cold launch and audible NVDA feedback. No final sign-off.

## RC1 shortcut with closed browsers · 2026-12-17 UTC

**FAIL for automatic visibility on hosted Windows Server 2022.** [Desktop test](qa/desktop.ps1) uses the original run 33 installer and checks its SHA-256 before installation. The [initial environment check](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50153480188) stopped before installation because a Python command remained discoverable. Removing the Windows root from the test PATH resolved that precondition.

* [First test](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50153635819) and [diagnostic repeat](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50153993931) at [804453f](https://github.com/jacobamason80-lab/Sentinel-AI/commit/804453f362d3f1d8ced5feab33adf785dbf98080) both passed hash, restricted PATH setup, shortcut arguments, installed listener ownership, synthetic counts and uninstall checks. Python was excluded from PATH. The VM still has developer tools installed.
* Both tests opened and closed blank Edge and Chrome windows before invoking the installed Start menu shortcut. Neither found a visible, non-minimized dashboard on a monitor within 30 seconds. UI Automation found no matching dashboard tab, visible pause control or recognized welcome prompt. The diagnostic repeat confirmed Edge as the HTTP preference and observed an Edge window. The cause remains unknown. Neither test establishes a failure on a personal Windows desktop.
* The dedicated workflow depends on the run 33 artifact, expiring 2026-12-31T16:53:03Z. It neither builds nor publishes a replacement. Earlier manual navigation checks remain separate.

Next compare a clean interactive Windows installation without Python against this hosted result. Check which page has focus before manual navigation and verify audible announcements. Release review remains open.

## RC1 Edge first-run comparison · 2026-12-17 UTC

[Initial comparison](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50164863429) stopped during unrelated Chrome initialization. The revised [desktop check](qa/desktop.ps1) verifies Edge as the HTTP handler and closes its blank window before launching the installed Synthetic demo shortcut. Both arms verify the original run 33 installer hash and synthetic listener. Only the disposable comparison account temporarily sets HideFirstRunExperience. Cleanup removed the test value. No changes to Sentinel or its installer.

[Comparison](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50165167499) at 8fed904 and [repeat](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50165448547) at b7f4aae on hosted Windows Server 2022:

| Condition | Automatic window and selected dashboard tab | Remaining uncertainty |
| --- | --- | --- |
| Default Edge | FAIL in both runs. A second shell request in the repeat also failed to show the dashboard. | No recognized welcome prompt. Exact obstruction unknown. |
| Edge welcome suppressed | PASS in both runs. Dashboard title visible on monitor and tab selected. | UI Automation did not confirm the visible pause control in this check. |

The result suggests first-run behavior affects launch. It does not prove the exact cause. Keep the default failure open. Next verify on an interactive Windows desktop without Python, comparing a fresh profile with one where normal setup has been completed. Check keyboard access and audible NVDA feedback. No final sign-off.

## December 17 · Isolate Edge setup from RC1 verification

The [offline guide](qa/rc1.html) now separates file verification and printing from the two Windows test accounts. Opening the guide in Edge could itself initialize the fresh profile. Page two records automatic visibility independently from manual recovery and speech independently from visual changes.

PASS for the guide only. Linux Node 24 passed all nine file selection cases with the original run 33 ZIP and extracted installer as data. Offline headless Chromium 141.0.7390.0 passed keyboard access, narrow layout, file selection and tampering checks with no external page requests. [Print regression](qa/browser_rc1.cjs) confirmed two pages with the expected instructions and comparison fields on Letter and A4. No application or installer changes.

OPEN for RC1. Run both desktop cases on isolated Windows without Python and verify actual NVDA speech. No new Windows result or final sign-off.

## December 17 UTC · Shortcut without browser preparation

[Windows Server 2022 comparison](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50185863343) at [5f7c395](https://github.com/jacobamason80-lab/Sentinel-AI/commit/5f7c395bee151a8e27ff4d106b0d03ebb2d06f23) used the original run 33 installer with Python excluded from PATH. Both disposable machines had an Edge Local State file and no running Edge process before launch. Neither test opened a blank browser window first. The file alone cannot establish whether setup had finished.

* Default FAIL. Correct installed synthetic listener, no visible dashboard or matching tab, and no visible dashboard after the second shell request. This reproduces the failure without a preliminary browser launch.
* Welcome suppressed PASS for visibility and tab selection only. The temporary policy was removed. Even with a five-second settling period UI Automation did not confirm the pause control. Neither case establishes audible speech.
* Linux regression suite passed 125 tests and skipped four Windows PowerShell tests. Original ZIP and executable SHA-256 values matched. Application and installer unchanged.

OPEN. Compare genuinely fresh and normally configured Edge profiles on interactive Windows without Python using the printed guide. Check keyboard operation and audible NVDA output. No release approval.

## 2026-12-18 UTC · New Edge data directories

[Windows Server 2022 run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50195049136) at [524b8ee](https://github.com/jacobamason80-lab/Sentinel-AI/commit/524b8ee7c483c4817199b13475cbc8009bb5120f) tested the original run 33 installer. Both disposable accounts temporarily redirected Edge UserDataDir to a previously absent directory, checked for no running Edge before launch and verified creation of Local State after invoking the installed Synthetic demo shortcut. Both removed the temporary profile policy. Only the comparison account suppressed the welcome experience and removed that setting afterward.

| Welcome setting | New profile launch | Accessibility observation |
| --- | --- | --- |
| Unchanged | PASS, visible dashboard and selected tab, correct synthetic listener | Pause control unconfirmed |
| Suppressed | PASS, visible dashboard and selected tab, correct synthetic listener | Pause control unconfirmed |

Both uninstall checks passed. The local ZIP and installer hashes matched run 33. Linux regression tests passed 125 with four Windows-only skips. No application or installer changes.

OPEN. The earlier default-path failure persists in the record. The new data directory and profile policy changed together, so the cause remains uncertain. Do not change user browser policies as a workaround. Next compare normal fresh and configured accounts on interactive Windows without Python and verify keyboard operation and audible NVDA announcements. Hosted machines excluded Python from PATH only. No final sign-off.

## 2026-12-18 UTC · Installed shortcut relaunch

[Windows Server 2022 run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50203595147) at [26aece2](https://github.com/jacobamason80-lab/Sentinel-AI/commit/26aece2351be36e6258ed5c6d10b8d289d75ec6f) now requires both an on-monitor dashboard and a selected dashboard tab. Both disposable machines created new Edge state in temporary directories. Original run 33 ZIP and installer hashes matched. No product or installer change.

| Welcome setting | Initial shortcut | Reopen with same redirected directory |
| --- | --- | --- |
| Unchanged | FAIL. Correct synthetic listener, no visible dashboard or selected tab. Explicit retry also failed visibility. | Not run because initial launch failed |
| Suppressed | PASS | PASS. Stopped demo process, closed demo window and verified no Edge process before restarting from shortcut. Correct synthetic listener and selected dashboard tab. |

The unchanged welcome case passed in run 50195049136 and failed here. A new directory alone does not reliably resolve the hosted launch problem. Both jobs removed temporary profile redirection. The comparison job removed its welcome policy. UI Automation did not confirm a visible pause control. Linux regression suite passed 125 with four Windows-only skips.

OPEN. Verify both launches on interactive Windows without Python or policy overrides, with keyboard and audible NVDA checks. No final sign-off.

## 2026-12-18 UTC · Pause on automatic shortcut launch

[Hosted Windows Server 2022 run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50211744943) at [f7f1160](https://github.com/jacobamason80-lab/Sentinel-AI/commit/f7f11605ebb8cbea75baec2ae97a6ee75ac16132) used the matching run 33 installer, synthetic demo and temporary Edge directories. No product change. Linux regression suite passed 125 with four Windows-only skips.

* Welcome suppressed — PASS on first launch and reopen. Both selected dashboard tabs passed the visible window check. The initial desktop scan missed Pause both times. A subsequent query scoped to the Edge window found the visible, enabled checkbox on its first attempt both times. Windows UI Automation switched it from off to on and back to off and read each state. This checks accessibility API behavior only. It does not establish the reason for the earlier missed detection, keyboard input, polling behavior or audible feedback.
* Welcome unchanged — FAIL on initial automatic visibility and explicit retry despite a correct synthetic listener. No selected dashboard tab. Pause and reopen were untested in this case.

OPEN. Investigate default browser startup and check both shortcut launches, keyboard controls and audible NVDA feedback on interactive Windows without Python or browser policy changes. No release sign-off.

## 2026-12-18 UTC · Edge startup diagnostics

[Hosted Windows Server 2022 test](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50219506749) at [278a48a](https://github.com/jacobamason80-lab/Sentinel-AI/commit/278a48ae2af0fc954fb1fefd55f9dedfe37bce87) used the unchanged run 33 installer with synthetic data and disposable Edge profiles. Linux regression tests passed 125 with four platform skips.

* Default welcome behavior — FAIL. The local demo service responded, but the initial launch and explicit retry failed the visible dashboard check. Three read-only UI Automation samples found visible Edge controls. None matched the tested setup, account, import, connection error, dashboard document or loopback address patterns. These limited matches cannot exclude other prompts or identify the cause. Reopen untested.
* Welcome suppressed — PASS. Initial launch and reopen both selected the dashboard and passed the visible Pause checkbox toggle and restore check. Both jobs reported cleanup of temporary policies.

OPEN. Next compare browser navigation with dashboard requests using synthetic test data only. Interactive Windows launch and reopen without Python or policy overrides, keyboard input and audible NVDA checks remain outstanding. No final sign-off.

## 2026-12-18 UTC · Shortcut request versus visible dashboard

[Windows Server 2022 verification](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50226872406) at [c252caa](https://github.com/jacobamason80-lab/Sentinel-AI/commit/c252caaeeb137057bfbf52bcb4f5ff0458692783) used the hash-checked run 33 installer and isolated synthetic profiles. The test used Python outside the application PATH to inspect the isolated demo console. Linux regression results were 125 passed and four Windows-only skips.

* Default welcome behavior — FAIL for visibility. Before any retry the app had already served a successful same-origin dashboard-style snapshot request. The separate PowerShell demo probe lacks the required browser fetch headers. The visible window and selected tab checks still failed. A second shell request did not establish visibility. The console marker persists, so its presence after retry cannot prove a second fetch. Reopen untested.
* Welcome suppressed — PASS for launch and reopen. Both showed the dashboard, selected its tab, recorded the snapshot marker and passed Pause toggle and restore through UI Automation.

The marker establishes request handling only. It cannot identify the requesting window or prove rendering. Next inspect all Edge top-level windows for a secondary dashboard or blocking dialog instead of relying on the process main handle alone. Verify launch and reopen on interactive Windows without Python or policy overrides, keyboard input and audible NVDA feedback. OPEN with no release sign-off.

## 2026-12-18 UTC · Hidden Edge dashboard confirmed

[Windows Server 2022 desktop run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50234494609) at [5824f52](https://github.com/jacobamason80-lab/Sentinel-AI/commit/5824f52bf4cee5d279f6498de7bc4b644f060844) used the verified run 33 installer, synthetic data and isolated profiles. The new read-only check enumerated top-level Edge windows without logging titles or identifiers. Linux regression tests passed 125 with four platform skips.

* Default welcome behavior — FAIL. After a successful snapshot request, Windows reported one dashboard window hidden and disabled, with a different Edge window visible in the foreground. The dashboard was neither minimized nor cloaked. No visible Edge popup directly owned by the dashboard was detected. The same state persisted after retry. Reopen untested. The foreground window's purpose remains unknown.
* Welcome suppressed — PASS. On launch and reopen one enabled dashboard window was visible in the foreground. Both selected-tab checks and Pause toggle and restore checks passed. The temporary test policies were removed.

OPEN. Next test the documented recovery with an already open, usable browser before starting the shortcut. Keep the default launch failure separate. Interactive Windows checks without Python or policy overrides, keyboard use and audible NVDA feedback remain outstanding. No release sign-off.

## 2026-12-18 UTC · Existing browser window

[Hosted Windows Server 2022 test](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50242402368) at [0278a77](https://github.com/jacobamason80-lab/Sentinel-AI/commit/0278a7749a6998decf72821baac7f4ca4c83bd3b) used the unchanged hash-verified run 33 installer with synthetic data and isolated Edge profiles. Local Linux tests passed 125 with four Windows-only skips.

* Welcome suppressed — PASS on first launch, reopen and launch with an existing Edge window. The last case started from an enabled foreground window showing an offline test page, with no dashboard window detected. The installed shortcut reused that window. The dashboard was visible, enabled and selected in the foreground, requested readings and passed the UI Automation Pause toggle and restore check.
* Default welcome behavior — FAIL on first launch and retry. The dashboard remained hidden and disabled after requesting readings. This stopped the default case before reopen or existing-window testing. The controlled pass does not establish recovery from this failure.

OPEN. Next isolate the existing-window case from cold startup so it can run independently with default welcome behavior. Verify interactive launch and reopen without Python or browser policy overrides, keyboard use and audible NVDA feedback before sign-off.

## 2026-12-18 UTC · Independent Edge readiness check

[Windows Server 2022 run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50250577029) at [aead030](https://github.com/jacobamason80-lab/Sentinel-AI/commit/aead030d1804aac1bf9ac2e515540394cf0c4cc3) used three disposable machines, isolated Edge profiles and the hash-verified run 33 installer. Linux regression tests passed 125 with four Windows-only skips.

* Default welcome, browser first — readiness FAILED. Edge hid and disabled a standalone offline HTML page before the Sentinel shortcut ran. Another Edge window had focus. The existing-window shortcut case therefore remains UNTESTED with default welcome settings.
* Default welcome, shortcut first — FAIL. The hidden, disabled dashboard requested synthetic readings. A second shell request did not restore visibility.
* Welcome suppressed — PASS. Initial launch, reopen and existing-window launch showed an enabled foreground dashboard with selected tab, snapshot request and successful Pause toggle and restore. The existing-window case reused the offline page window.

This reproduces the visibility problem independently of the running application on hosted Windows. It does not identify the foreground window or establish recovery. OPEN. Next test with a previously initialized browser after removing the temporary welcome override, checking for a full process restart. Interactive Windows verification without Python or policy overrides, keyboard input and audible NVDA feedback remain required. No final sign-off.

## 2026-12-18 UTC · Full Edge restart and foreground checks

[First run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50259455560) at [3f2c1f4](https://github.com/jacobamason80-lab/Sentinel-AI/commit/3f2c1f45a3cac50626f9d531ef59830b37cd71d2) showed a selected but disabled dashboard behind an owned popup. UI Automation could toggle Pause even though the window refused to close. This exposed a false positive in the launch check. The revised check requires a single enabled, visible foreground dashboard with no visible owned popup and rejects a synthetic disabled-window regression case.

[Retest](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50259843787) at [923b5b2](https://github.com/jacobamason80-lab/Sentinel-AI/commit/923b5b27d3ef6c690366b0d3a3613926036794c0) used the unchanged hash-verified run 33 installer, synthetic data and disposable Windows Server 2022 profiles. Local Linux suite passed 125 with four Windows-only skips.

* Temporary welcome suppression — PASS for first launch, reopen and existing window including Pause toggle and restore.
* After full Edge exit and verified removal of the welcome override — FAIL in both runs. The same initialized profile hid and disabled the dashboard even after retry. Subsequent reopen untested. Profile directory redirection remained active.
* Fresh defaults — FAIL on retest. The dashboard stayed hidden. The separate offline document was also hidden before the shortcut could run.

OPEN. Initialization under policy does not establish normal browser setup. Next verify launch with a user-configured browser after ordinary first-run choices, without changing browser preferences. Interactive Windows without Python or policy overrides, keyboard operation and audible NVDA feedback remain unverified. No sign-off.

## 2026-12-18 UTC · Native Edge profile comparison

[Desktop run 18](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50269177330) at [01e8505](https://github.com/jacobamason80-lab/Sentinel-AI/commit/01e8505bef2f0b7e7d12b5a7464b494f5cd67dd1) used the unchanged [run 33 installer](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943) with verified archive and executable hashes. Three isolated hosted Windows Server 2022 sessions used the synthetic demo with Python excluded from the application PATH. Both native profiles had a Local State file before launch. That file alone cannot confirm completed browser setup.

* Native profile without test policies, shortcut first — FAIL. The browser requested readings but the dashboard remained hidden and disabled after retry. Another Edge window held focus.
* Native profile without test policies, offline page first — browser readiness FAILED before starting Sentinel. Existing-window shortcut UNTESTED in this case.
* Redirected control — PASS with welcome suppressed for initial launch, reopen and an existing window including UI Automation Pause and restore. FAIL after full exit and removal of welcome suppression, including retry.

Profile redirection is unnecessary to reproduce this issue. The cause remains unresolved. Linux regression checks passed 125 with four Windows-only skips. Nine simulated file selection checks passed using the original RC1 files.

OPEN. Next compare fresh and normally configured Edge sessions using the [offline worksheet](qa/rc1.html) on an isolated interactive Windows desktop without Python. Verify visible launch, keyboard operation and audible NVDA feedback. No final sign-off.

## 2026-12-18 UTC · Alternate browser after failed launch

[Hosted Windows Server 2022](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50278809133) tested [8095c9e](https://github.com/jacobamason80-lab/Sentinel-AI/commit/8095c9e673df25496cc789b380500ea0b9502c3a) against the unchanged [run 33 RC1](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943). ZIP and installer hashes matched. Isolated synthetic demo, Python excluded from app PATH.

* FAIL. Edge hid and disabled the dashboard on launch and retry. After verifying the same local listener, the test passed the dashboard address directly to Chrome without browser flags. Chrome had a foreground window but no matching dashboard title at the last sample. No stable foreground dashboard was verified in 30 seconds. Chrome Pause was untested. This does not establish what Chrome displayed or how a configured browser behaves.
* Browser-first Edge readiness failed before shortcut invocation. With welcome suppression, UI Automation could toggle and restore Pause. After removing suppression and restarting Edge, visibility failed again.
* Linux passed 125 tests with four Windows skips, nine simulated picker cases, simulated rendering and recovery checks, and five synthetic SOL notes. The local Chromium executable was missing. Offline browser worksheet and source restart retests could not launch.

OPEN. Restore Chromium for Linux retests. Compare ordinary first-run and configured browsers on interactive Windows without Python using the [worksheet](qa/rc1.html). Verify keyboard control and audible NVDA separately. No final sign-off.

## 2026-12-18 UTC · Linux browser retests recovered

[Hosted browser run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50288298969) passed at [d7f409d](https://github.com/jacobamason80-lab/Sentinel-AI/commit/d7f409dbddb5c61119e41acb336d46094f90a70f) on Ubuntu 24.04 with Chrome 158.0.8127.88. This resolves the missing browser test coverage. The original local Chromium launcher remains unavailable.

* PASS · Synthetic source dashboard. In one browser tab, the test paused updates, stopped the service, confirmed stale readings cleared, restarted the service, rejected the old report and downloaded a fresh PDF using keyboard controls.
* PASS · Offline worksheet. The workflow verified the original [run 33 archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943) and installer hashes before testing. Nine simulated selections passed. Chrome accepted the matching files, rejected altered copies and passed keyboard focus, 320 pixel layout and Letter and A4 print text checks. The installer was read as data only.
* Linux unit suite passed 125 with four Windows skips. Simulated dashboard recovery checks and five isolated SOL ticket saves passed.

To repeat while the original archive is available, run RC1 Linux browser regression on main. A replacement candidate requires updated artifact references and verified hashes. No application or installer changes.

OPEN. The Windows launch failure remains unresolved. Next compare fresh and normally configured browser sessions on isolated interactive Windows without Python using the [desktop worksheet](qa/rc1.html). Verify visible launch, keyboard use and audible NVDA feedback. No release sign-off.

## 2026-12-18 UTC · Installed keyboard recovery

[Windows Server 2022](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50298309125) passed at [16cd94e](https://github.com/jacobamason80-lab/Sentinel-AI/commit/16cd94e1cec831b77e5cc8e74ae1e4aba9fa32ae) using the hash-verified [run 33 installer](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943). No candidate changes. The [first attempt](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50297913669) found Python tooling on PATH. The [second](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50298081760) timed out waiting for console text. The final check excluded Python from PATH and verified the executable owned the loopback listener and served synthetic readings on both starts.

* PASS · Playwright drove headed Edge by direct navigation. Tab, Space and Shift+Tab reached Refresh and Pause. After abrupt process termination, Enter cleared stale readings and disabled report access. On restart the previous PDF URL returned 409. Refresh retained focus, Pause stayed checked and keyboard navigation downloaded a replacement PDF with valid header and end marker. Uninstall and directory cleanup passed.
* PASS · Local Linux suite passed 125 with four Windows skips. Five simulated ticket notes persisted in isolated SOL storage.
* PASS · [Linux Chrome](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50298309248) repeated the source restart, offline file checks, narrow layout and Letter and A4 print text tests at the same revision.

OPEN. This measures automated browser input. It cannot confirm physical keyboard operation, audible NVDA feedback or automatic foreground launch. Next compare fresh and configured default browsers using the [worksheet](qa/rc1.html) on isolated interactive Windows without Python installed. No final sign-off.

## 2026-12-18 UTC · Windows Server comparison and audio availability

[Five hosted jobs](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50307711593) at [3b14c85](https://github.com/jacobamason80-lab/Sentinel-AI/commit/3b14c855b5cdb559f3bb7e5f8c73afa796cb0d40) used disposable sessions with Edge 159.0.4402.55, the same hash-verified [RC1 installer](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943) and synthetic data. All five jobs failed. No application or installer changes.

| Check | Server 2022 | Server 2025 |
| --- | --- | --- |
| Default shortcut, then shell retry | FAIL, hidden and disabled both times | FAIL, hidden and disabled both times |
| Existing window | Offline page failed readiness before shortcut, launch untested | Offline page failed readiness before shortcut, launch untested |
| Temporary welcome suppression | Initial, reopen and existing window passed Pause checks. FAIL after override removal and restart | Not run |
| Audible NVDA playback | Untested, no wave output device reported | Untested, no wave output device reported |

The comparison reproduces the failure across two server images with the same Edge version. It cannot establish the cause or predict client Windows behavior. The interactive process flag alone gives no evidence that speech was heard. No audio, captions or device names were collected for the capability check.

Linux passed 125 tests with four Windows skips, simulated rendering and recovery checks and five synthetic SOL ticket saves. [Preview instructions](https://github.com/jacobamason80-lab/Sentinel-AI/commit/d02ce143749e63f93cbd9ea103b945986ffd8293) now distinguish direct navigation from shortcut testing.

OPEN. Next use a clean interactive Windows client with audio output, NVDA and no Python installation. Follow the [worksheet](qa/rc1.html) with fresh and normally configured sessions. Record foreground launch, physical keyboard use and heard speech separately. No sign-off.

## 2026-12-18 UTC · Foreground and keyboard evidence

The [comparison sheet](https://github.com/jacobamason80-lab/Sentinel-AI/commit/5bc076272edc823efeebe7959e2c1d6a5fdb48c5) now separates a visible page, unobstructed foreground launch and Tab focus before manual recovery. Disable print headers and footers to keep local paths off paper.

[Hosted Linux Chrome run 5](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50318602803) passed at [357751d](https://github.com/jacobamason80-lab/Sentinel-AI/commit/357751d576855f4dc58e00681ac1c400d3ff06e6). Verified run 33 artifact 17140172943 and installer hashes as data, offline selection and narrow layout, Letter and A4 text and pagination, and synthetic outage and PDF recovery. Local Linux passed 125 tests with four Windows skips, simulated rendering and nine file selection cases. Hosted Chrome supplied browser coverage because local Chromium was missing.

OPEN. No binary changes or sign-off. Next test the installed shortcut in isolated fresh and prepared Windows client sessions with physical keyboard input and audible NVDA. Neither automatic foreground launch nor spoken feedback has been verified there.

## 2026-12-18 UTC · Paused report after an unseen restart

PASS at [05fc6d6](https://github.com/jacobamason80-lab/Sentinel-AI/commit/05fc6d6223da149facb14e896df988977675a22b) with synthetic data and Playwright keyboard input. [Windows Server 2022 and Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50329859066) installed the hash-checked run 33 RC1 from artifact 17140172943, exercised the demo and verified removal. [Linux Chrome](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50329859174) passed against source. Local Linux passed 125 unit tests with four Windows skips and simulated render checks.

After a second service restart while paused, Enter on the old PDF link returned HTTP 409 with visible retry guidance, retained focus and no download. Keyboard refresh preserved pause, cleared the error and restored the synthetic SOL note counts. Retrying downloaded exactly one file with PDF header and end markers. This check does not assess PDF layout or audible speech.

OPEN. No installer changes or release sign-off. Direct browser navigation leaves automatic foreground launch unresolved. Next verify the installed shortcut, physical keyboard and audible NVDA feedback on isolated Windows client desktops using the [comparison sheet](qa/rc1.html).

## 2026-12-18 UTC · Automatic recovery with the report link focused

PASS at [3cc295b](https://github.com/jacobamason80-lab/Sentinel-AI/commit/3cc295b3dd027ff11e5738222e00475f7d8363f0). [Hosted Windows Server 2022 with Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50341246519) installed the hash-checked run 33 RC1 from artifact 17140172943 and verified removal. [Linux Chrome](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50341246543) exercised source. Local Linux passed 125 tests with four Windows skips and simulated rendering checks.

After resuming updates and tabbing to the PDF link, the test stopped the synthetic service. With the normal 60-second timer and no manual refresh, the dashboard cleared counts, ticket text and export feedback, removed the report URL and returned focus to Refresh. After restart, polling restored 11 synthetic failures, one lockout and a report link without moving focus or triggering another download.

OPEN. Direct navigation and Playwright inputs cover in-page focus and visible status text only. Next verify automatic shortcut foreground launch, physical keyboard input and audible NVDA on isolated Windows client desktops using the [worksheet](qa/rc1.html). No binary change or final sign-off.

## 2026-12-18 UTC · Browser-free RC1 copy verification

PASS. [Windows Server 2022 run](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50352669653) at [5b2e18d](https://github.com/jacobamason80-lab/Sentinel-AI/commit/5b2e18d7b2b694eb6aa0b449165f6a9db6a93646) used the original run 33 archive (artifact 17140172943). For both ZIP and installer, Windows PowerShell rejected a missing file, accepted the original, rejected a one-bit change and accepted restored bytes. Eight verdicts passed. Local Linux verified both hashes and passed 125 tests with four Windows skips.

The [offline check](qa/verify-rc1.ps1) supports rechecking files in a fresh account without opening Edge. Only retrieval required GitHub access. This test read the installer as data. It does not establish publisher identity or desktop readiness. No application or package changes.

OPEN. Verify the shortcut on fresh and configured Windows clients, physical keyboard focus and audible NVDA using the [worksheet](qa/rc1.html). No final sign-off.

## 2026-12-18 UTC · Listener check for manual recovery

PASS on [Windows Server 2022](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50363905288) at [58f42a2](https://github.com/jacobamason80-lab/Sentinel-AI/commit/58f42a25c8d3e6a8a28534241342d08cb6c50be3). The [PowerShell check](qa/check-demo.ps1) rejected an empty port, an unrelated synthetic loopback listener and the stopped demo. It recognized the directly launched demo from the hash-checked run 33 installer, artifact 17140172943. The fixture saw no pending connection. Uninstall and directory cleanup passed.

The [first job](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50363746715) inherited the expected negative test exit code. The corrected job returns success only after assertions and removal checks. No package changes.

OPEN. This point-in-time ownership check cannot verify executable integrity, shortcut visibility, physical keyboard interaction or heard speech. Next use the [worksheet](qa/rc1.html) with fresh and prepared Windows client sessions and audible NVDA. No final sign-off.

## 2026-12-18 UTC · Offline worksheet verification lifetime

PASS in Node 24 with [regression checks](https://github.com/jacobamason80-lab/Sentinel-AI/commit/02ee42596a71882c6007a0931c8cc45fc67ca4be) and the original [run 33 archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943). The ZIP and extracted installer matched the recorded SHA-256 values. Neither was executed. A simulated page exit previously left the success message intact. The worksheet now clears selection and verdict on pagehide, discards pending results and allows rechecking. Existing selection cases passed too.

OPEN. Print styles now omit transient results. Local Chromium was missing, so check print layout and real back/forward navigation outside the fresh profile. No package change. Interactive Windows shortcut launch, physical keyboard and audible NVDA remain open. No final sign-off.

## 2026-12-18 UTC · Offline history and printed verification

PASS on [hosted Ubuntu with Chrome 158](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50384586498) at [50d3fe4](https://github.com/jacobamason80-lab/Sentinel-AI/commit/50d3fe44e32c645b271c3e0bda640e7d37592e92). The [previous regression](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50374622272) incorrectly required a transient hash verdict on Letter paper. Letter and A4 now both pass two-page text checks with a recheck reminder and no success verdict. Two browser history returns showed Unchecked and accepted freshly selected files. Cache reuse was not measured.

Run 33 archive and installer hashes matched. Chrome rejected altered copies and passed offline keyboard and 320 pixel checks. Synthetic source restart, focus recovery, stale report rejection and fresh PDF export passed. No package change or installer execution.

OPEN. Next test the [worksheet](qa/rc1.html) on fresh and prepared Windows clients with physical keyboard input, visible shortcut launch and audible NVDA. No final sign-off.

## 2026-12-18 UTC · Offline verifier consistency

PASS on Linux with [check_pins.py](https://github.com/jacobamason80-lab/Sentinel-AI/commit/23da26e0cf9798858f0c2732f95d9076d7c1b8d9). Run `python qa/check_pins.py preview.zip DIGEST` with Python 3.11+ and the SHA-256 from [Actions artifact 17140172943](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943). Both the HTML worksheet and PowerShell checker matched the archive and installer. Four isolated edits to the expected hashes and one incorrect archive digest were rejected. This checks constants only. Neither the installer nor PowerShell ran locally.

OPEN. Missing-executable repair was not tested. No workflow or package change. Next verify fresh and prepared Windows client launches, physical keyboard focus and audible NVDA using the [worksheet](qa/rc1.html). No final sign-off.

## 2026-12-19 UTC · Offline archive verification

PASS. [Checker change](https://github.com/jacobamason80-lab/Sentinel-AI/commit/dd8175709ef2088065e242275292c0e3559e6631) and [regression test](https://github.com/jacobamason80-lab/Sentinel-AI/commit/50cdf8cab6cdfaad5586ff12caefdb10210861db). The former checker required dashboard dependencies even for help. On Linux with Python 3.12, 14 archive and preview tests passed, including five archive tests repeated without site packages. With just check_archive.py and verify_preview.py, Python -E -S verified run 33 and rejected an incorrect run ID.

[Hosted Windows preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50549546868) succeeded with 130 tests, build, smoke and standard account checks. Independently checked [the new archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50549546868/artifacts/17334458205) and its measurements with the isolated checker. ZIP SHA-256 `53babda3e0252185b79d38bcf1ee3917f9697e0680e00501f5595ba74a83a6c6`. Installer SHA-256 `74c11fa1c515df1def92c5a972a81d4e10dd1412e613c0751e9c0761a4858f97`.

OPEN. This QA rebuild has different bytes. Keep run 33 verification tools tied to run 33. Do not transfer interactive evidence between builds. Missing-executable repair, visible shortcut launch, physical keyboard operation and audible NVDA remain unverified. Next test the chosen package in isolated Windows client sessions. No final sign-off.

## 2026-12-19 UTC · Missing executable repair comparison

[Read-only checker](qa/check_repair.py) at [e4a8f97](https://github.com/jacobamason80-lab/Sentinel-AI/commit/e4a8f975c65d2d727c44a0b29ecf57cc82388308). Linux Python 3.12.16 passed one synthetic restoration and rejected six invalid sequences with and without optimization. The live mode refused Linux. Matched the [run 33 ZIP](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50104904102/artifacts/17140172943) against the Actions digest and rechecked its embedded installer and measurements offline. The checker pins this installer only.

Reproduce with `python -I -S qa/check_repair.py --simulate` on Python 3.12. This creates separate temporary fixture trees. It cannot prove Windows repair.

OPEN. In a disposable Windows client snapshot only, verify run 33 using the README, install normally under a clean standard account and close Sentinel. Keep the verified installer outside the installation folder. With Python 3.12 run `python -I -S qa/check_repair.py --installer .\SentinelAI-Preview.exe`. Leave the checker running. At the first prompt use Explorer to move only the installed SentinelAI.exe into an empty holding folder outside the installation, then press Enter. Stop on any mismatch. At the second prompt reinstall from that same verified installer at the same location. After setup exits successfully, press Enter. Never perform this exercise on a working installation.

The checker compares file names and bytes in memory against the original installed payload. It requires nonempty Inno uninstall files but excludes their changing contents. It does not verify installer execution, shortcuts, permissions or data preservation. After a match, launch Synthetic demo, verify sample totals and complete the [desktop worksheet](qa/rc1.html) in separate fresh and prepared sessions. Record sanitized outcomes with the exact build and UTC times. Actual repair, foreground launch, physical keyboard and audible NVDA remain unverified. No final sign-off.

PASS. [Hosted Windows preview for e4a8f97](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50555507621) passed the build job including suite, accessibility, render, smoke and standard account checks. GitHub lists [archive 17337590618](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50555507621/artifacts/17337590618) with ZIP SHA-256 `8b5ecc77910819733ba1c283d0891b4cf46cfb8d1a5eb52bea68b5810674fc03` (metadata only). This separate preview did not exercise the manual repair procedure. Keep run 33 pins unchanged. Final review remains open.

## 2026-12-20 UTC · Repair checker regression

PASS for simulation. The prior checker accepted an empty directory named SentinelAI.exe at the missing-file checkpoint. [Correction and regression cases](https://github.com/jacobamason80-lab/Sentinel-AI/commit/c75bdf6159f11ba30ea371d632a3f19e35e884f7) track directories, reject that collision and reject an empty baseline executable before prompting. On Linux with Python 3.12, `python -I -S qa/check_repair.py --simulate` and its optimized (-O) repeat each passed one valid and ten invalid cases. A separate temporary fixture passed after moving and restoring a dummy file and correctly failed after adding an empty directory. Rechecked the original run 33 ZIP and measurements offline and matched the installer pin.

PASS for [hosted Windows build](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50560908729) including suite, accessibility, rendering, smoke and standard account steps. [Separate preview archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50560908729/artifacts/17338864356) metadata reports `sha256:49653742a0d38a29f25465301a11965a515c7c4a8b2fdbda7138a722f776344b`. The hosted build did not run the interactive checker. Run 33 remains the pinned desktop candidate.

OPEN. Next run the corrected checker during actual repair on an isolated Windows client and complete the fresh and prepared shortcut, physical keyboard and audible NVDA checks. No final sign-off.

## 2026-12-20 UTC · Installed executable repair on hosted Windows

PASS for the [tested revision](https://github.com/jacobamason80-lab/Sentinel-AI/commit/e3fde10ea2472a8f692790c1ac1e7cd37fd4408a) on [hosted Windows](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/job/156028421434). All 130 tests passed. After upgrade and intact reinstall, the smoke test moved only the installed test executable to runner temporary storage and confirmed its absence. The same installer restored the executable with the frozen build hash. Installed payload, Start menu targets, synthetic demo relaunch, synthetic SQLite checksum and integrity checks passed. Verified the repair success message and subsequent uninstall checks.

Downloaded the [tested archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) and verified its structure, run, commit, installer and performance records with the isolated offline checker. ZIP `sha256:ff95307783d34e165db0751c978e64a4c0222b4e3b69f988476c92eab6b58635`. Installer SHA-256 `fc4d4d088a9c36521a4744151bcfcf5c95b9d3d9b3a76b32dafcd2c5686f76b8`.

OPEN. This was an actual hosted installer test with synthetic data. Run 33 remains a different desktop candidate and its offline checker still matches that original archive. Do not combine acceptance results across binaries. Next verify repair and interactive launch on the same chosen Windows client package, including foreground visibility with fresh and prepared browser profiles, physical keyboard focus and audible NVDA. No final sign-off.

## 2026-12-20 UTC · One RC1 candidate for desktop acceptance

Use [run 39](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) for new checks. This supersedes earlier run 33 instructions. The installed repair test above and the following Windows tests use the same installer. ZIP SHA-256 `ff95307783d34e165db0751c978e64a4c0222b4e3b69f988476c92eab6b58635`, installer SHA-256 `fc4d4d088a9c36521a4744151bcfcf5c95b9d3d9b3a76b32dafcd2c5686f76b8`. Source [e3fde10](https://github.com/jacobamason80-lab/Sentinel-AI/commit/e3fde10ea2472a8f692790c1ac1e7cd37fd4408a). The archive expires 2027-01-03 01:50 UTC.

* PASS · [Verification tools](https://github.com/jacobamason80-lab/Sentinel-AI/commit/582e348a7d1f160b44a67fa3f114cf528d81b911). Rechecked archive metadata and measurements, both offline guide hashes and 11 synthetic repair cases on Linux. The local Chromium launcher lacked its binary. The [hosted browser regression](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50572002012) passed offline selection, changed-file rejection, printing, history return and synthetic source recovery.
* RETEST PASS · The [first identity test](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50572001987) correctly rejected a stale run 33 download. [Updated both Windows jobs](https://github.com/jacobamason80-lab/Sentinel-AI/commit/076549aa574403565e2aaca3cd920122c7c8dafa). [Windows PowerShell](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50572077036) accepted the original and restored ZIP and installer, rejecting missing and changed copies.
* PASS · [Installed Windows Edge recovery](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50572077048) verified automated keyboard navigation, focus return, outage clearing, reconnection, stale report rejection and a fresh PDF using synthetic data. The [separate preview rebuild](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50572002021) passed 130 tests. Its binary is excluded from run 39 acceptance.

OPEN. Use the [updated worksheet](qa/rc1.html) on isolated Windows client desktops with fresh and prepared browser profiles. Check automatic visible foreground launch, physical keyboard focus, audible NVDA and client repair with the same installer. Keep Python-based repair checks separate from clean launch sessions. No final sign-off.

## 2026-12-20 UTC · Repair installer identity regression

PASS · [Verification changes](https://github.com/jacobamason80-lab/Sentinel-AI/commit/9ead95cf0d37335609bd085908e25e54d8b6c197) for the run 39 artifact and source above. The previous cross-check passed even when a temporary copy of the repair checker pointed to a different installer. The new check reads the literal without executing the repair script. Linux Python 3.12 verified the downloaded ZIP against the independent Actions digest and matched all three tools to the package. One valid declaration and six invalid cases passed in both normal and optimized Python. The separate 11 repair simulations and Node worksheet selection test passed. No installer or application changes.

OPEN · The local Chromium executable remains unavailable. No new browser or Windows result is claimed. Follow the [run 39 client instructions](README.md#rc1-preview) for separate repair and clean desktop sessions. Automatic foreground launch, physical keyboard focus, audible NVDA and client repair remain unverified. No final sign-off.

## 2026-12-20 UTC · Synthetic client repair history

PASS for simulation only. [Repair checker and tests](https://github.com/jacobamason80-lab/Sentinel-AI/commit/863ea7adbcc1516e5ed1636490efa8438843e6fc) add an optional byte comparison through repair and uninstall. Linux Python 3.12 passed an intact sequence, seven damaged or incomplete sequences and refusal of an existing profile in normal and optimized modes. The application schema validator from 2fef95c accepted all 15 synthetic rows in memory. Eleven prior payload cases passed. The original run 39 archive and installer matched the verification tools. Application and installer unchanged.

OPEN. Run the [separate Windows client repair and preservation procedure](README.md#rc1-preview) on run 39. Foreground launch, physical keyboard and audible NVDA checks still require interactive Windows sessions. No final sign-off.

## 2026-12-20 UTC · Installed run 39 history preservation

RETEST PASS on [Windows Server 2022](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50587502806/job/156093923835). The [first attempt](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50587439405) stopped before repair because the runner temporary folder was on a different drive. The [corrected workflow](https://github.com/jacobamason80-lab/Sentinel-AI/commit/6cae8943e8e3dffd2cc7eb25ac6c3a6dba6195c4) keeps the moved executable on the installation volume and checks its digest.

The hosted job passed the simulated checkpoint tests, then installed the unchanged [run 39 package](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) after checking the installer hash. The installed payload matched its baseline after repair. All 15 synthetic SQLite rows were preserved byte for byte through executable removal, reinstall and uninstall. The installation directory was gone after removal.

OPEN. Silent installation on a hosted server leaves the [Windows client procedure](README.md#rc1-preview) outstanding. Test standard-user repair and removal, automatic foreground launch with both Edge profiles, physical keyboard focus and audible NVDA on isolated desktops. No final sign-off.

## 2026-12-20 UTC · Standard account repair and shortcut recovery

RETEST PASS on hosted Windows Server 2022. The [original package test](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50592709110) and [first preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50592709142) stopped at stage 22 before repair. That stage grouped several file operations, so the exact failing operation is unknown. The [revised test](https://github.com/jacobamason80-lab/Sentinel-AI/commit/8e10c778bd65cdf1480872566ee7ba2ea3a085e0) uses .NET file operations and separate checkpoints.

* [Run 39 installer retest](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50592842317/job/156110338936) verified the installer hash and used a disposable non-administrator account. Silent reinstall restored the missing executable with matching SHA-256 and recreated the missing demo shortcut. Both shortcut targets and arguments and the registered version matched. Direct synthetic launch returned the expected counts. Removal cleared the install folder, menu and uninstall key. The fixed historical Security query returned access denied.
* [Separate preview rebuild](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50592842386/job/156111363977) passed the 130-test suite, browser checks, packaging, lifecycle and standard account test. Keep the [original run 39 installer](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) for desktop acceptance.

OPEN. Silent server tests do not verify interactive Windows client installation, repair and removal, foreground shortcut launch with fresh and prepared Edge profiles, physical keyboard focus or audible NVDA. Follow the [desktop procedure](README.md#rc1-preview). No final sign-off.

## 2026-12-20 UTC · Installer changes during simulated repair

PASS · Linux simulation only. The run 39 repair checker now has regression tests for a one-bit change in an equal-length synthetic installer before and after simulated reinstall. Each case required rejection before the next prompt. All four history test methods passed in normal and optimized Python. Removing either digest check in separate temporary copies made its corresponding test fail. The 11 payload simulations also passed.

The application and run 39 installer are unchanged. Interactive Windows installation, repair, removal, foreground launch, physical keyboard and audible NVDA checks remain open. No final sign-off.

## 2026-12-20 UTC · Windows retest of installer substitution checks

[Revision b043d25](https://github.com/jacobamason80-lab/Sentinel-AI/commit/b043d255f685502fe2d06963a40dc09633ec0c47) passed both hosted Windows jobs.

* [Repair and history](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50614960966/job/156179554607) passed all four test methods with simulated prompts, including both substitution cases. The separate installed test used the [original run 39 package](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094). Repair restored the payload. Uninstall removed the installation folder. Synthetic SQLite history remained unchanged after both operations.
* [Windows preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50614960914/job/156179554732) passed 130 tests, accessibility and rendering checks, packaging, lifecycle and standard account checks. This separate rebuild does not replace run 39 for desktop testing.

OPEN · Use the [desktop procedure](README.md#rc1-preview) for interactive Windows client install, repair and removal, foreground launch with both Edge profiles, physical keyboard focus and audible NVDA. No final sign-off.

## 2026-12-20 UTC · Immediate detection of history changes

[Regression tests](https://github.com/jacobamason80-lab/Sentinel-AI/commit/d070f9839bbdf90dab8b4ea2e69bf4221a12d81c) · All four methods passed on Linux with synthetic SQLite data and simulated prompts. Removing one history comparison at a time in temporary copies exposed three gaps in the previous tests. A later comparison could mask the missed checkpoint. The revised suite detected all four omissions individually, covering initial copy, missing executable, repair and removal. It also rejects advancing to uninstall with a database sidecar present.

The application and run 39 installer are unchanged. Interactive Windows client installation, repair, removal, foreground launch with both Edge profiles, physical keyboard and audible NVDA remain open. No final sign-off.

## 2026-12-20 UTC · Windows verification of history checkpoints

Both hosted Windows jobs passed at [d070f98](https://github.com/jacobamason80-lab/Sentinel-AI/commit/d070f9839bbdf90dab8b4ea2e69bf4221a12d81c).

* [Repair job](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50639178161/job/156255243545) passed four simulated checkpoint tests. The separate installation test used the [original run 39 installer archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094). Repair restored the payload and synthetic history survived repair and removal.
* [Preview 46](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50639178124/job/156255243062) passed 130 tests, accessibility and rendering checks, packaging, lifecycle and standard account checks. The [rebuilt archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50639178124/artifacts/17371109914) is separate from the desktop candidate.

OPEN · Follow the [run 39 desktop procedure](README.md#rc1-preview) for interactive Windows client installation, repair, removal, foreground launch in both Edge profiles, physical keyboard focus and audible NVDA. No final sign-off.

## 2026-12-20 UTC · Security event window boundaries

PASS in an isolated Linux simulation. The tested [monitor.py](https://github.com/jacobamason80-lab/Sentinel-AI/blob/bcee8ea445112036c5390e45e89ebe42d5cef9b4/monitor.py) matched the run 39 source byte for byte. The run 39 archive SHA-256 matched GitHub artifact 17341752094.

* For each of 4625 and 4740, simulated one record at every integer offset from −901 through 0 seconds relative to the end of the window. All 1,804 cases passed. The reader rejected both outside endpoints for each ID. Every accepted record landed in the expected minute with the correct count and alert state.
* Tested 0, 1, 4, 5, 1,999, 2,000, 2,001 and 2,002 failed logins. Verified the five-failure threshold, limited result at 2,001 and rejection at 2,002. All 52 incomplete count footers returned an unavailable state without partial rows.

These checks substituted process output. They did not execute PowerShell or read a Windows log. Interactive Windows client checks above remain open. No final sign-off.

## 2026-12-21 UTC · Concurrent explanation requests

PASS on Linux with Python 3.12 using an in-process FastAPI client and synthetic data. The [regression test](https://github.com/jacobamason80-lab/Sentinel-AI/blob/cba256d55a4b16f438292810e7d98db2c95db66c/test_explanation_recovery.py) substituted the model call. Eight overlapping requests returned HTTP 429 while one explanation was pending. PDF export remained available. A simulated read timeout returned the generic HTTP 503 message and a retry succeeded. Demo history stayed off disk.

Run `python -m unittest -v test_explanation_recovery` from the source root. No live model or Windows desktop was used. The tested app.py matched run 39. The hosted Windows result follows. Interactive client QA remains open.

## 2026-12-21 UTC · Windows preview 47

PASS on hosted Windows Server 2022. The [build job](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50709461144/job/156476408013) at [cba256d](https://github.com/jacobamason80-lab/Sentinel-AI/commit/cba256d55a4b16f438292810e7d98db2c95db66c) passed all 131 tests in 31.316 seconds, including the simulated explanation timeout and retry. The suite finished at 01:45:46 UTC. Automated accessibility, rendering, packaging, baseline, smoke and standard account steps passed.

The [preview 47 archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50709461144/artifacts/17399463755) has GitHub-reported SHA-256 `5fceac57df5503a9baa2675f919b3caf68cb3ee979f26b0e1aad3f670398f265`. This separate rebuild does not replace the run 39 desktop candidate. The original ZIP still matched the run 39 digest.

OPEN · Use the [desktop procedure](README.md#rc1-preview) to verify installation, repair, removal, foreground launch with both Edge profiles, keyboard focus and audible NVDA on a Windows client. No final sign-off.

## 2026-12-21 UTC · History recovery after a full database

PASS in isolated Linux source tests at [fc21838](https://github.com/jacobamason80-lab/Sentinel-AI/commit/fc218388c1a430c9e53127d0608c70df0bab5ff5). Synthetic event and adapter inputs only. The run 39 installer archive still matched its recorded digest.

For each SQLite journal mode (DELETE and WAL), seed 42 older synthetic minutes in a two-page database with 512-byte pages. Set max_page_count to 2 on the snapshot connection. The next 15-minute write raised SQLITE_FULL. The dashboard API reported unavailable storage and returned no daily totals. All 42 prior rows matched on reopen. Remove the cap and advance the simulated clock one minute. The next snapshot saved all 15 current minutes alongside the original 42. SQLite integrity checks passed after both failure and recovery in each mode.

This simulated a database size limit. Physical disk exhaustion and packaged Windows behavior were outside this test. Interactive Windows client QA remains open. No release sign-off.

## 2026-12-21 UTC · Interrupted history retention

PASS on Linux with synthetic data at [7fb499b](https://github.com/jacobamason80-lab/Sentinel-AI/commit/7fb499bae3896cc558faa35d4edcff98e26de445). The run 39 desktop archive digest still matched. This source test covers abrupt process exit. Power loss and Windows desktop behavior remain unverified by this test.

In both SQLite DELETE and WAL modes, seed 10,080 consecutive minutes ending 1,441 minutes before the sample boundary. Limit the writer cache to three pages. In a child process call history with 15 new completed minutes and exit immediately from the SQL trace callback at the daily summary query, after insertion and pruning but before commit. A nonempty journal or WAL remained in each case.

Reopening recovered all 10,080 original rows exactly. Retrying normally removed 1,440 expired minutes and saved the 15 new minutes. All 8,655 expected rows and the summed daily coverage matched. Integrity checks passed after recovery and retry in both modes.

OPEN · Interactive Windows installation, repair, removal, foreground Edge launch in both profiles, keyboard and audible NVDA checks still need desktop evidence. No sign-off.

## 2026-12-21 UTC · Offline installer verification and browser recovery

PASS on hosted Linux. The [browser job](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50745452337/job/156590093269) at [1e4ff48](https://github.com/jacobamason80-lab/Sentinel-AI/commit/1e4ff481a76631b79520f0eb95812b93aada8bc9) used the original [run 39 archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) as data. It produced no new Windows installer.

* The Node file picker simulation rejected empty, oversized and unreadable inputs. A delayed read failure left a subsequent successful verification intact. The same test passed independently on Linux with the matching run 39 ZIP and extracted installer.
* Chromium 158.0.8127.88 passed offline input, keyboard navigation, narrow layout, two history returns and Letter and A4 print text checks. The last browser result was recorded at 06:48:18 UTC.
* The synthetic dashboard outage and restart tests passed focus recovery, reconnection, stale report rejection and replacement PDF checks.

OPEN · Windows client installation, repair, removal, foreground Edge launch with both profiles, physical keyboard and audible NVDA still require the [desktop procedure](README.md#rc1-preview). No final sign-off.

## 2026-12-21 08:44 UTC · Concurrent dashboard and report requests

PASS on Linux using in-process HTTPX ASGI requests against [source 9e68c51](https://github.com/jacobamason80-lab/Sentinel-AI/commit/9e68c515323d0b37a09b835e5692634fdac9f204). The demo sampler and elapsed clock used simulated time. Each of ten successive minute boundaries brought 24 simultaneous snapshot requests plus four PDF requests per available prior revision, up to two prior revisions.

* All 240 snapshots agreed within each minute. The sampler ran exactly ten times and returned a distinct revision each minute.
* All 36 preceding-minute PDFs passed HTTP status and PDF header and EOF checks. All 32 two-minute-old requests returned HTTP 409. All 308 responses disabled caching. The isolated history directory remained empty.

This check covered request consistency and expiry only. No installer change. OPEN · Complete the Windows client procedure above before sign-off.

## 2026-12-21 09:44 UTC · PDF sample identity

[Regression test](https://github.com/jacobamason80-lab/Sentinel-AI/blob/4c6c30f18875a3405f93d19da3781f540bbe3b5f/qa/test_snapshot_concurrency.py) passed twice on Linux with simulated time and in-process requests. In each 308-request run, all 36 PDF renders received the selected revision and minute. The 32 expired requests never reached the renderer. A separate in-memory negative control deliberately substituted the newest snapshot and the identity assertion caught it.

Run `python -m unittest discover -s qa -p test_snapshot_concurrency.py` from the source root. This checks renderer inputs and PDF framing. It does not inspect page contents. The installer is unchanged. Windows desktop checks remain open.

## 2026-12-21 10:44 UTC · PDF contents across midnight

[Extended concurrency test](https://github.com/jacobamason80-lab/Sentinel-AI/commit/ab83b9172295f983e2b7aae3a8a56399688e2b80) passed twice on Linux with pypdf 6.21.4. Install requirements-test.txt before using the command above. Simulated samples began at 23:58 UTC on December 31, 2026. Each run parsed 36 one-page PDFs and checked the selected 15-minute window across the year boundary, demo label, sign-in and lockout totals, and privacy footer. All 32 expired requests per run were rejected. A separate in-memory control shifted the rendered window one minute forward and failed the expected text assertion.

Text extraction does not verify visual layout. No application or installer change. Interactive Windows desktop checks remain open.

## 2026-12-21 11:51 UTC · Windows test discovery

[Earlier preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50783188639) passed 131 tests but omitted the concurrent PDF test under qa. A [root discovery module](https://github.com/jacobamason80-lab/Sentinel-AI/commit/caffd2770b3c2471a1b97a68a17e0dccdb378d2c) now includes it. The isolated Linux discovery check passed. [Windows Server 2022](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50793278138/job/156748652145) passed 132 tests with the named regression present, followed by successful build, baseline, smoke and standard account steps. Events and rollover times were synthetic.

[Separate preview archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50793278138/artifacts/17433819190) has GitHub-reported digest `sha256:46c8cebf0137821d3c357dfd0b827a60f3fea62d733132a4f7ebf9a03ea26900`. The application modules, three dashboard files and build script match run 39. Binary equivalence was not tested. Run 39 remains the desktop candidate. Interactive Windows client and accessibility checks remain open.

## 2026-12-21 12:43 UTC · Cross-build archive verification

PASS on Linux with the [archive verifier](https://github.com/jacobamason80-lab/Sentinel-AI/blob/ab54197ece5fc8671b5ce1ab0a54cd01e7dbe94e/check_archive.py). The [132-test preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50793278138/artifacts/17433819190) matched the GitHub ZIP digest, source revision, run ID and both performance records. Its installer SHA-256 is `1cb3cb97f69c16d34e221306d6158eb04ef8ba9d679071cc0d5f09d9529bf906`. Run 39 passed its own verification and has a different installer digest.

All five archive unit tests passed. In four temporary copies of the new ZIP, one member at a time was replaced with its run 39 counterpart. With each copy's recalculated ZIP digest supplied to isolate the internal checks, the verifier rejected both installer and manifest substitutions and both mismatched performance reports. These checks detect accidental mixing. They do not establish publisher identity.

No executable was launched in this check. Continue interactive Windows testing with the original run 39 candidate. Final sign-off remains open.

### PDF layout stress check · 2026-12-21 UTC

**48 synthetic layouts passed** on Linux using the report function at 1e45c0a (app.py blob a3c92e3). The matrix combined full and limited coverage, zero or eight UTC day rows, three interface states and four sign-in/lockout count pairs (2000/0, 0/2000, 1000/1000, 0/0). Fixtures deliberately combined independent display extremes, including up to four alerts. They do not model consistent event histories.

PyMuPDF found one page per case with the demo label. Extracted words stayed within the page margins and no pair overlapped by one square point or more. All sixteen large daily counts appeared in populated cases. Limited coverage displayed unknown totals for absent event types. This checks PDF geometry and selected text only. Browser reflow was not retested because the local Chromium executable was unavailable. Interactive Windows review remains open.

### Keyboard and text spacing · December 21, 2026 UTC

[Regression test 4014fda](https://github.com/jacobamason80-lab/Sentinel-AI/commit/4014fda12ed87bdbf1aa55e2e426383c5b0c000e) used synthetic data in both jobs.

* [Hosted Linux Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50825477198/job/156858804767) passed at 14:48:41 UTC with forced colors on and off. At 320 CSS pixels with increased letter, word, line and paragraph spacing, simulated Tab and Space reached seven controls with computed focus outlines, paused refresh and opened three disclosures. The tables contained 15 minute rows and 24 hourly rows without page-level horizontal scrolling. This does not establish that every cell is legible.
* [Hosted Windows Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50825477216/job/156858803697) passed the installed run 39 restart checks at 14:47:31 UTC, including focus recovery, stale PDF rejection and replacement download. The spacing test ran only on Linux.

Desktop acceptance remains open. Next verify interactive installation, repair, removal, Edge foreground launch with both profiles, physical keyboard focus and audible NVDA on a Windows client.

### Installed Edge accessibility checks · 2026-12-21 15:49:47 UTC

**PASS for automated checks.** [Hosted Windows Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50838000074/job/156902319353) used the run 39 installer. [Hosted Linux Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50838000081/job/156902319232) used source. Both tested synthetic readings at 320 CSS pixels with increased spacing, forced colors on and off, expanded tables and forward and reverse keyboard navigation.

The first test at b3e386b6 reported zero column headers through the Playwright role locator. The [revised test](https://github.com/jacobamason80-lab/Sentinel-AI/commit/3d15770f94afce0e99df81f1483c5646e7affa77) compared both methods. In all four cases the locator still returned zero while each browser's accessibility tree exposed the exact three minute and four hourly headers in order under uniquely named tables. Only test code changed.

**OPEN** · Confirm spoken table navigation with NVDA, physical keyboard focus, both Edge launch profiles and interactive install, repair and removal on a Windows client. No final sign-off.

### Desktop worksheet · 2026-12-21 16:46:59 UTC

The [run 39 worksheet](https://github.com/jacobamason80-lab/Sentinel-AI/blob/990581da29b54ff2e5e4bbd4407582e6865dc16f/qa/rc1.html) now separates spoken minute and hourly results for fresh and prepared Edge sessions. Synthetic source checks across 1,440 consecutive minute boundaries confirmed one lockout in the fourth minute row from the end and 11 failures, one lockout and 15 observed minutes in the final hourly row. The UI displays coverage as 15/60. The source files matched run 39.

The offline guide and repair hashes matched the GitHub artifact and extracted installer. Local simulated file selection and pin regression tests passed. [Hosted Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50849408210/job/156942164520) passed two-page Letter and A4 print checks, keyboard input and narrow layout.

**OPEN** · Record actual NVDA speech and physical keyboard behavior in both sessions. Interactive Windows installation, foreground launch, repair and removal remain unverified. The worksheet provides expected results only.

## Accessible demo values · 2026-12-21 17:47:40 UTC

**PASS · automated browser checks.** [Regression test](https://github.com/jacobamason80-lab/Sentinel-AI/commit/48a9c2ad6d7a7583ad5f04773379791ade4a5ad7) passed in [hosted Windows Edge with the run 39 installer](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50861208867/job/156983267513) and [Linux Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50861209660/job/156983268228). At 320 CSS pixels with normal and forced colors, the browser accessibility tree exposed nonempty cell names across all 15 minute rows and 24 hourly rows. The only minute lockout appeared four rows from the end. The last hourly row exposed 11 failures, one lockout and 15/60 coverage. Synthetic demo only. No application or installer changes.

**OPEN** · Complete the [desktop worksheet](qa/rc1.html) on Windows client, including interactive setup, foreground launch, physical keyboard navigation and audible NVDA in both Edge profiles, repair and removal. Final sign-off remains pending.

## Client repair checker · 2026-12-21 18:57:32 UTC

**PASS · checker regression.** A simulated uninstall leaving runtime files behind after removing the executable passed the old client checker. The [fix](https://github.com/jacobamason80-lab/Sentinel-AI/commit/ca41ddf6318c82905d67bda6659dcfeea1853dd4) allows 30 seconds for cleanup and requires the installation directory to disappear. The [regression suite](https://github.com/jacobamason80-lab/Sentinel-AI/commit/50c04c75f6ac106dab09fcf82e5c01691d26334c) passed locally and on Windows. Delayed removal also passed in a local simulation. This was a verification defect. No installer defect was reproduced.

**PASS · hosted Windows Server.** [Run 39 installer retest](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50872528430/job/157023448118) restored the payload during silent repair, removed the installation folder and preserved synthetic SQLite history byte for byte. The [separate preview build](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50872528498/job/157026682255) passed. [Archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50872528498/artifacts/17470365813) SHA-256 `c1fb1937cb9b5afe34ded674670e82d87d55ed664d081cfc19dd5863835ff048`. The desktop candidate remains run 39.

**OPEN** · Use the [updated client procedure](README.md#rc1-preview) for interactive repair and removal. Desktop installation, foreground launch, physical keyboard and audible NVDA checks remain open. No final sign-off.

## Before desktop repair · 2026-12-21 19:51:10 UTC

**PASS · pre-install checks.** The [read-only checker](https://github.com/jacobamason80-lab/Sentinel-AI/commit/418f1a0651327ae521787ab41c5859da6870e67f) matched the run 39 installer bytes locally. Two clean and nine negative synthetic cases passed on Linux and [hosted Windows Server](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50883736260/job/157061786166). The Windows job also confirmed both default folders were unused before silent installation, restored the payload during repair and removed the install folder without altering synthetic history. The [separate Windows preview](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50883710353/job/157061697850) passed. Run 39 remains the desktop candidate.

**OPEN** · Follow the [client steps](README.md#rc1-preview) on disposable Windows client snapshots. The check cannot establish account isolation or rule out a custom installation. Interactive installation, foreground launch, keyboard and NVDA observations, repair and removal still need client evidence. No final sign-off.

## Offline installer verification · 2026-12-21 20:50:47 UTC

**PASS · local Python 3.12.** The [archive checker and regressions](https://github.com/jacobamason80-lab/Sentinel-AI/commit/fe32921403a44bb707539e0cda096811a6a797ab) verified the four expected entries in the original [run 39 ZIP](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50566469479/artifacts/17341752094) against the Actions digest. The worksheet, PowerShell verifier, preflight and repair scripts agreed on installer identity. Twelve synthetic declaration errors and three archive layout errors were rejected, as were an incorrect digest and an alternate preview supplied with the run 39 digest. Preflight and repair simulations also passed. These checks did not launch the installer.

**PASS · hosted Windows.** [Preview build](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50894999159) passed. [Separate archive](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50894999159/artifacts/17478298100) SHA-256 `5306a40f4f9996ad1d883ca48c4e03d8b13d2a2531e6f24eb1d555215623307b`. Run 39 remains the desktop candidate.

**OPEN** · Interactive Windows client setup, foreground launch, physical keyboard, audible NVDA, repair and removal still require [desktop evidence](README.md#rc1-preview). No final sign-off.

## Manual SOL handoff · 2026-12-21 21:47:22 UTC

**PASS · automated synthetic demo.** The [keyboard regression](https://github.com/jacobamason80-lab/Sentinel-AI/commit/f729365c0cde3fc7f9587f6fb04dd4facd484045) passed in [hosted Windows Edge using the installed run 39 candidate](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50906322459/job/157139343058) and [Linux Chromium from source](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50906322222/job/157139343141). After manual and automatic recovery, Ctrl+A selected the entire read-only note, typing left it unchanged and its exact text matched the displayed UTC interval and synthetic counts. During automatic service loss the value cleared and the textbox disappeared from role queries. No clipboard operation or live SOL submission was tested. Application and installer unchanged.

### 2026-12-21 22:46 UTC · Invalid snapshot recovery

**PASS** · Test revision `4a7ab12a9458470612b5fabf426db5c6d799fbb6` passed in [source Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50917433074/job/157177341330) and [installed Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50917432921/job/157177341181). Browser interception simulated broken JSON, a negative failure count, a partial-response header and a wrong media type. Each cleared the displayed failure count, minute and hour rows, SOL note and PDF link. Keyboard refresh restored a synthetic note and a PDF link matching the recovered revision. No application or installer changes.

### 2026-12-21 23:44 UTC · PDF transfer failures

**PASS** · Test revision `817bbd9837bcbf6b96d47eecc90cf8b39cdcf47b` passed in [source Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50927989524/job/157212870928) and [installed Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50927989422/job/157212869436). Browser interception simulated a missing PDF signature, missing end marker, wrong media type, HTTP 206 and a Content-Range header on HTTP 200 using copies of a synthetic report. Each produced error feedback with focus retained and zero downloads. Enter then downloaded one unmodified report successfully. These checks cover transfer handling only. The application and installer are unchanged.

### 2026-12-22 00:46 UTC · Incomplete Security log coverage

**PASS** · Test revision `d27a9b1fbc06bcacb1d8ccf19f35cb263ec27a44` passed in [source Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50937846749/job/157246167525) and [installed Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50937846732/job/157246166541). Synthetic responses simulated denied access and the 2,000-event cap. The dashboard and SOL note showed unknown counts on denial and a lower bound for observed failures with unknown lockouts at the cap. Both hid minute charts and AI controls. PDF export was visible only for the capped case and after recovery. Keyboard refresh restored all 15 minute rows and demo counts after each case. No live permissions changed. Application and installer unchanged.

### 2026-12-22 01:46 UTC · Local explanation responses

**PASS** · Test revision `b56a56bb5f4e515eb51114231164a98c4acbc030` passed in [source Chromium](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50947343146/job/157277976693) and [installed Edge](https://github.com/jacobamason80-lab/Sentinel-AI/actions/runs/50947343138/job/157277976735). Browser interception simulated unavailable and busy services, blank and oversized replies, literal markup and a delayed reply. The dashboard displayed error guidance, rendered markup as text, suppressed repeated Enter during generation and ignored the outdated reply after a new reading. Requests used POST with no body. No live Ollama model was exercised. Application and installer unchanged.

### 2026-12-22 02:44 UTC · Delayed uninstall cleanup

**PASS for checker simulation** · [Regression tests](https://github.com/jacobamason80-lab/Sentinel-AI/commit/854a7f5232f013099074f912169ffd518a63a189) passed all five test methods with isolated Python 3.12.16 on Linux. The simulated clock advanced in half-second steps. Immediate removal needed no wait. Removal at the last allowed step passed with intact synthetic history. History loss during cleanup and a directory left behind at 30 seconds both failed verification as expected. The run 39 ZIP and extracted installer still match both recorded hashes. No Windows process ran in these simulations. Application and installer unchanged.

### 2026-12-22 03:45 UTC · Repair evidence file checks

**PASS in simulation** · The original checker attempted a read in both mocked Windows reparse cases. With the [checker fix](https://github.com/jacobamason80-lab/Sentinel-AI/commit/fec81d6c46bc8a1ef64c05946de1d384da680cc6), a reported reparse attribute on either the synthetic history directory or database stopped verification before opening the database. All six [history tests](https://github.com/jacobamason80-lab/Sentinel-AI/commit/6689bed4dee5381d83a36303a200cfa6d0c4c9f6) and eleven payload cases passed on Linux with isolated Python 3.12.16. Native Windows reparse behavior remains untested. Application and installer unchanged.

### 2026-12-22 04:44 UTC · Installer selection reset

**PASS in simulation** · Reopening the picker previously left a successful result visible. The [worksheet](https://github.com/jacobamason80-lab/Sentinel-AI/commit/6ef52d4d73bbcd992ab005851a5a8560124129d0) now clears the selection and invalidates pending checks on click or cancellation. The [regression](https://github.com/jacobamason80-lab/Sentinel-AI/commit/81ca920c666ca8c607c03f6c4c6d341efd37cbc7) failed before the change and passed afterward on Linux with Node 24 and simulated events. Real run 39 ZIP and installer hashes matched. A changed file with the same name failed verification as expected. No native dialog or installer was run. Application and installer unchanged.

**OPEN** · [Windows client checks](qa/rc1.html) still need interactive setup, foreground launch, physical keyboard, audible NVDA, repair and removal evidence. Final sign-off pending.
