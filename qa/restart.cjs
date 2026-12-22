// Synthetic source or installed RC1. Only the disposable Windows job runs the executable.
const installed = process.argv[2] === "--installed";
if (installed && (process.platform !== "win32" || process.env.RUNNER_ENVIRONMENT !== "github-hosted"))
  throw Error("Installed test requires isolated hosted Windows");
const { chromium } = require("playwright-core");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const { resolve } = require("node:path");
const assert = require("node:assert/strict");
const origin = "http://127.0.0.1:8765";
let server;

async function start() {
  const command = installed ? resolve(process.env.LOCALAPPDATA, "Programs", "SentinelAI", "SentinelAI.exe")
                            : process.env.PYTHON || "python";
  server = spawn(command, installed ? [] : ["-B", "app.py"], {
    cwd: resolve(__dirname, ".."), stdio: ["ignore", "ignore", "pipe"]
  });
  if (installed) {
    // Frozen builds can omit Uvicorn's startup message. Verify ownership before HTTP.
    const { execFile } = require("node:child_process");
    const inspect = require("node:util").promisify(execFile);
    const shell = resolve(process.env.SystemRoot, "System32", "WindowsPowerShell", "v1.0", "powershell.exe");
    assert(Number.isSafeInteger(server.pid));
    server.stderr.resume();
    await inspect(shell, ["-NoProfile", "-NonInteractive", "-Command", `
      $ErrorActionPreference = 'Stop'
      foreach ($attempt in 1..40) {
        $listeners = @(Get-NetTCPConnection -State Listen -LocalPort 8765 -ErrorAction SilentlyContinue)
        if ($listeners.Count) {
          if ($listeners.Count -ne 1 -or $listeners[0].LocalAddress -ne '127.0.0.1' -or
              $listeners[0].OwningProcess -ne ${server.pid}) { exit 2 }
          $sample = Invoke-RestMethod 'http://127.0.0.1:8765/snapshot' -TimeoutSec 5
          if (!$sample.demo -or $sample.ai -or $sample.failed -ne 11 -or $sample.locked -ne 1) { exit 3 }
          exit 0
        }
        Start-Sleep -Milliseconds 250
      }
      exit 4
    `], {timeout:35000}).catch(e => { throw Error("Installed listener check failed, code " + e.code); });
    console.log("Verified child-owned synthetic listener");
    return;
  }
  await new Promise((ok, fail) => {
    const timer = setTimeout(() => fail(Error("Startup timeout")), 15000);
    let output = "";
    server.once("error", fail);
    server.once("exit", () => {
      clearTimeout(timer);
      fail(Error("Demo failed to bind. Check port availability."));
    });
    server.stderr.on("data", chunk => {
      output = (output + chunk).slice(-1024);
      if (output.includes("Uvicorn running on " + origin)) {
        clearTimeout(timer);
        ok();
      }
    });
  });
}

async function stop() {
  if (!server?.pid || server.exitCode !== null || server.signalCode !== null) return;
  const done = once(server, "exit");
  // Windows terminates the child abruptly. This tests outage recovery only.
  assert(server.kill(installed ? "SIGKILL" : "SIGINT"));
  const timer = setTimeout(() => server.kill("SIGKILL"), 5000);
  try {
    const [code, signal] = await done;
    if (installed) assert(signal === "SIGKILL" || code === 1);
    else assert(code === 0 || signal === "SIGINT");
  } finally { clearTimeout(timer); }
}

async function exercise(browser) {
  await start();
  const page = await browser.newPage();
  page.setDefaultTimeout(10000);
  const unexpected = [];
  page.on("pageerror", () => unexpected.push("script error"));
  await page.route("**/*", route => {
    if (new URL(route.request().url()).origin === origin) return route.continue();
    unexpected.push("unexpected request");
    return route.abort();
  });
  await page.goto(origin);
  const panel = page.locator("#panel");
  const pdf = page.locator("#pdf");
  await panel.waitFor({state:"visible"});
  assert.equal(await page.locator("#source").innerText(), "Synthetic demo");
  const prior = await pdf.getAttribute("href");
  assert.match(prior, /^\/report\.pdf\?revision=/);
  const pause = page.getByRole("checkbox", {name:"Pause automatic refresh"});
  const focused = locator => locator.evaluate(el => el === document.activeElement);
  await page.keyboard.press("Tab");
  assert(await focused(page.locator("#refresh")));
  await page.keyboard.press("Tab");
  assert(await focused(pause));
  await page.keyboard.press("Space");
  assert.match(await page.locator("#paused").innerText(), /Readings may be stale/);
  await stop();
  const refresh = page.getByRole("button", {name:"Refresh", exact:true});
  await page.keyboard.press("Shift+Tab");
  assert(await focused(refresh));
  await page.keyboard.press("Enter");
  await panel.waitFor({state:"hidden"});
  assert.match(await page.locator("#status").innerText(), /Local service unavailable/);
  assert.equal(await pdf.getAttribute("href"), null);
  for (const id of ["failed","locked","handoff","events","days","note"])
    assert.equal(await page.locator("#" + id).textContent(), "");
  await start();
  assert.equal((await page.request.get(origin + prior, {maxRedirects:0})).status(), 409);
  assert(await focused(refresh));
  await page.keyboard.press("Enter");
  await panel.waitFor({state:"visible"});
  assert.match(await page.locator("#status").innerText(), /Local service reconnected/);
  assert(await pause.isChecked());
  assert.notEqual(await pdf.getAttribute("href"), prior);
  // A paused user can miss an entire outage and still have a report link.
  const tabTo = async (target, key) => {
    for (let n = 0; n < 12 && !(await focused(target)); n++) await page.keyboard.press(key);
    assert(await focused(target));
  };
  // Exercise the manual SOL handoff without touching the clipboard or opening SOL.
  const summary = page.locator("details:has(#handoff) summary");
  const ticket = page.getByRole("textbox", {name:"Ticket description", exact:true});
  async function selectTicket() {
    await tabTo(ticket, "Tab");
    assert(await ticket.evaluate(el => el.readOnly && el.autocomplete === "off"));
    const end = (await page.locator("#stamp").innerText()).split(" to ")[1].split(" UTC")[0];
    const expected = "[Synthetic demo] Sentinel AI · 15 minutes ending " +
      end.replace(" ", "T") + ":00.000Z · OK · Failed sign-ins 11 · Lockouts 1. Please review authentication activity.";
    assert.equal(await ticket.inputValue(), expected);
    await page.keyboard.press("Control+a");
    assert.equal(await ticket.evaluate(el => el.value.slice(el.selectionStart, el.selectionEnd)), expected);
    await page.keyboard.press("x");
    assert.equal(await ticket.inputValue(), expected);
  }
  await tabTo(summary, "Tab");
  await page.keyboard.press("Space");
  await selectTicket();
  const stale = await pdf.getAttribute("href");
  let downloads = 0;
  page.on("download", () => downloads++);
  await tabTo(pdf, "Tab");
  await stop();
  await start();
  assert(await focused(pdf));
  const rejection = page.waitForResponse(response => response.url() === origin + stale);
  await page.keyboard.press("Enter");
  assert.equal((await rejection).status(), 409);
  const feedback = page.locator("#exportStatus");
  assert.equal(await feedback.getAttribute("role"), "status");
  await page.getByText("Report unavailable. Refresh and try again.", {exact:true}).waitFor();
  assert(await focused(pdf));
  assert.equal(downloads, 0);
  await tabTo(refresh, "Shift+Tab");
  await page.keyboard.press("Enter");
  await page.waitForFunction(old => document.querySelector("#pdf").getAttribute("href") !== old &&
    document.querySelector("#refresh").ariaDisabled === "false", stale);
  assert(await pause.isChecked());
  assert.equal(await feedback.textContent(), "");
  assert.match(await page.locator("#handoff").inputValue(), /^\[Synthetic demo\].*Failed sign-ins 11 .*Lockouts 1\./);
  await tabTo(pdf, "Tab");
  assert.equal(downloads, 0);
  // Corrupt copies of the current synthetic report only in the browser.
  const reportUrl = origin + await pdf.getAttribute("href");
  const original = await page.request.get(reportUrl);
  assert.equal(original.status(), 200);
  const full = await original.body();
  const trailer = full.lastIndexOf("%%EOF");
  assert(trailer > 5);
  for (const fault of [
    {body:full.subarray(5)},
    {body:full.subarray(0, trailer)},
    {contentType:"text/html"},
    {status:206},
    {headers:{"content-range":"bytes 0-" + (full.length - 1) + "/" + full.length}}
  ]) {
    await page.route(url => url.href === reportUrl, route => route.fulfill({
      status:200, contentType:"application/pdf", body:full, ...fault
    }), {times:1});
    const received = page.waitForResponse(r => r.url() === reportUrl);
    await page.keyboard.press("Enter");
    assert.equal((await received).status(), fault.status || 200);
    await page.getByText("Report unavailable. Refresh and try again.", {exact:true}).waitFor();
    assert(await focused(pdf));
    assert.equal(downloads, 0);
  }
  console.log("Five simulated PDF transfer errors rejected before download");
  const download = page.waitForEvent("download");
  assert(await focused(pdf));
  await page.keyboard.press("Enter");
  const report = await download;
  assert.equal(await report.failure(), null);
  const bytes = require("node:fs").readFileSync(await report.path());
  assert.equal(bytes.subarray(0,5).toString(), "%PDF-");
  assert(bytes.toString("latin1").trimEnd().endsWith("%%EOF"));
  assert.equal(downloads, 1);
  assert.equal(await feedback.innerText(), "PDF prepared.");

  // Use the real polling interval, with no synthetic visibility events or clock changes.
  await tabTo(pause, "Shift+Tab");
  const resumed = page.waitForResponse(r => r.url() === origin + "/snapshot");
  await page.keyboard.press("Space");
  assert.equal((await resumed).status(), 200);
  await page.waitForFunction(() => document.querySelector("#refresh").ariaDisabled === "false");
  assert.equal(await pause.isChecked(), false);
  await tabTo(pdf, "Tab");
  assert.equal(await page.evaluate(() => document.visibilityState), "visible");
  const status = page.locator("#status");
  assert.equal(await status.getAttribute("role"), "status");
  await stop();
  await panel.waitFor({state:"hidden", timeout:90000});
  assert(await focused(refresh));
  assert.match(await status.innerText(), /Local service unavailable/);
  assert.equal(await pdf.getAttribute("href"), null);
  assert.equal(await page.locator("#handoff").inputValue(), "");
  assert.equal(await ticket.count(), 0);
  assert.equal(await feedback.textContent(), "");
  assert.equal(await page.locator("#failed").textContent(), "");
  assert.equal(await page.locator("#locked").textContent(), "");
  await start();
  await panel.waitFor({state:"visible", timeout:90000});
  assert(await focused(refresh));
  assert.match(await status.innerText(), /Local service reconnected/);
  assert.equal(await page.locator("#source").innerText(), "Synthetic demo");
  assert.equal(await page.locator("#failed").innerText(), "11");
  assert.equal(await page.locator("#locked").innerText(), "1");
  assert.match(await pdf.getAttribute("href"), /^\/report\.pdf\?revision=/);
  assert.equal(downloads, 1);
  console.log("Automatic outage clearing, focus return and reconnection passed");
  await selectTicket();
  console.log("Read-only SOL selection, outage hiding and exact recovery text passed");
  assert.deepEqual(unexpected, []);
  console.log("Demo restart, stale report rejection, keyboard recovery and new PDF passed");
}


// Reuse the synthetic server after recovery, with independent browser contexts.
async function interruptedSamples(browser) {
  const page = await browser.newPage();
  try {
    page.setDefaultTimeout(12000);
    await page.route("**/*", route => new URL(route.request().url()).origin === origin
      ? route.continue() : route.abort());
    const first = page.waitForResponse(origin + "/snapshot");
    await page.goto(origin);
    const sample = await (await first).json();
    assert.equal(sample.demo, true);
    const panel = page.locator("#panel");
    const refresh = page.locator("#refresh");
    await panel.waitFor({state:"visible"});
    await page.locator("#pause").check();
    await refresh.focus();
    // Intercept every explanation request. No local model is required.
    const explain = page.locator("#explain");
    const note = page.locator("#note");
    const mockReading = async revision => {
      await page.route(origin + "/snapshot", route => route.fulfill({
        json:{...sample, ai:true, revision}
      }), {times:1});
      await refresh.press("Enter");
      await page.locator('#panel[data-revision="' + revision + '"]').waitFor();
    };
    let reply;
    const requests = [];
    await page.route(url => url.pathname === "/explain", async route => {
      requests.push(route.request());
      await route.fulfill(await reply);
    });
    await mockReading("first");
    const ready = () => page.locator('#explain[aria-disabled="false"]').waitFor();
    for (const [response, expected] of [
      [{status:503, body:""}, "No usable reply."],
      [{status:429, body:""}, "Another explanation is running."],
      [{json:{text:" "}}, "Explanation unavailable."],
      [{json:{text:"x".repeat(901)}}, "Explanation unavailable."],
      [{json:{text:"<b>Demo</b>"}}, "Verify independently. <b>Demo</b>"]
    ]) {
      reply = response;
      const received = page.waitForResponse(origin + "/explain?revision=first");
      await explain.press("Enter");
      await received;
      await ready();
      assert((await note.textContent()).startsWith(expected));
      assert.equal(await note.locator("*").count(), 0);
    }
    let release;
    reply = new Promise(resolve => { release = resolve; });
    const pending = page.waitForRequest(origin + "/explain?revision=first");
    await explain.press("Enter");
    await pending;
    assert.equal(await explain.getAttribute("aria-disabled"), "true");
    await page.keyboard.press("Enter");
    await mockReading("second");
    release({json:{text:"Old reading"}});
    await ready();
    assert.equal(await note.textContent(), "");
    assert.equal(requests.length, 6);
    for (const request of requests) {
      assert.equal(request.method(), "POST");
      assert.equal(request.headers()["x-sentinel"], "local");
      assert.equal(request.postData(), null);
    }
    console.log("Simulated model errors, literal text, duplicate suppression and stale reply checks passed");
    // Simulate loss of Security log access and a capped reading without changing permissions.
    const limited = {...sample, ai:true, minutes:[], events:[], alerts:[],
      state:"Limited to newest 2000 events", partial:true, revision:"limited",
      failed:2000, locked:0};
    const denied = {...limited, state:"Permission denied", partial:false,
      revision:"denied", failed:null, locked:null};
    for (const reading of [denied, limited]) {
      await page.route(origin + "/snapshot", route => route.fulfill({json:reading}), {times:1});
      await refresh.press("Enter");
      await page.locator('#panel[data-revision="' + reading.revision + '"]').waitFor();
      const failures = reading.partial ? "At least 2000" : "unknown";
      assert.equal(await page.locator("#failed").textContent(), failures);
      assert.equal(await page.locator("#locked").textContent(), "unknown");
      assert((await page.locator("#status").innerText()).includes(reading.state));
      assert(await page.locator("#coverage").isVisible());
      assert(await page.locator("#timeline").isHidden());
      assert.equal(await page.locator("#minutes tr, #events tr").count(), 0);
      assert(await page.locator("#explain").isHidden());
      assert.equal(await page.locator("#pdf").isVisible(), reading.partial);
      assert((await page.locator("#handoff").inputValue()).includes(
        "Failed sign-ins " + failures + " · Lockouts unknown"));
      await refresh.press("Enter");
      await page.locator("#timeline").waitFor({state:"visible"});
      assert.equal(await page.locator("#failed").textContent(), "11");
      assert.equal(await page.locator("#locked").textContent(), "1");
      assert.equal(await page.locator("#minutes tr").count(), 15);
      assert(await page.locator("#pdf").isVisible());
      assert.equal(await page.locator("#status").textContent(), "");
    }
    console.log("Simulated denial and capped readings preserved unknown counts and recovered");
    const cases = [
      {body:"{"},
      {json:{...sample, failed:-1}},
      {json:sample, headers:{"content-range":"bytes 0-1/3"}},
      {body:JSON.stringify(sample), contentType:"text/plain"}
    ];
    for (const fault of cases) {
      assert(await page.locator("#handoff").inputValue());
      assert(await page.locator("#pdf").getAttribute("href"));
      await page.route(origin + "/snapshot", route => route.fulfill({
        contentType:"application/json", ...fault
      }), {times:1});
      await refresh.press("Enter");
      await panel.waitFor({state:"hidden"});
      assert.equal(await panel.getAttribute("data-revision"), null);
      assert.equal(await page.locator("#pdf").getAttribute("href"), null);
      assert.equal(await page.locator("#handoff").inputValue(), "");
      assert.equal(await page.locator("#failed").textContent(), "");
      assert.equal(await page.locator("#minutes tr, #hours tr").count(), 0);
      assert.match(await page.locator("#status").innerText(), /Local service unavailable/);
      await refresh.press("Enter");
      await panel.waitFor({state:"visible"});
      const revision = await panel.getAttribute("data-revision");
      assert(revision);
      assert.equal(await page.locator("#pdf").getAttribute("href"),
        "/report.pdf?revision=" + encodeURIComponent(revision));
      assert.match(await page.locator("#handoff").inputValue(), /Synthetic demo/);
    }
    console.log("Four simulated invalid snapshots cleared stale readings and recovered");
  } finally { await page.close(); }
}

async function reflow(browser, forcedColors) {
  const page = await browser.newPage({forcedColors, viewport:{width:320,height:680}});
  try {
    await page.route("**/*", route => new URL(route.request().url()).origin === origin
      ? route.continue() : route.abort());
    await page.goto(origin);
    await page.locator("#panel").waitFor({state:"visible", timeout:10000});
    assert.equal(await page.locator("#source").innerText(), "Synthetic demo");
    await page.evaluate(() => {
      for (const item of document.querySelectorAll("body, body *")) {
        item.style.letterSpacing = "0.12em";
        item.style.wordSpacing = "0.16em";
        item.style.lineHeight = "1.5";
        if (item.matches("p")) item.style.marginBottom = "2em";
      }
    });
    assert.equal(await page.evaluate(() => innerWidth), 320);
    assert.equal(await page.evaluate(() => matchMedia("(forced-colors: active)").matches),
      forcedColors === "active");
    const order = ["#refresh","#pause","#timeline summary","#panel article:has(#handoff) summary",
                          "#handoff","#trend summary","#pdf"];
    for (const target of order) {
      await page.keyboard.press("Tab");
      const control = page.locator(target);
      assert(await control.evaluate(el => el === document.activeElement &&
        parseFloat(getComputedStyle(el).outlineWidth) >= 2), "Focus check failed on " + target);
      if (target.endsWith("summary") || target === "#pause") await page.keyboard.press("Space");
    }
    assert(await page.locator("#pause").isChecked());
    assert.equal(await page.locator("details[open]").count(), 3);
    assert.equal(await page.locator("#minutes tr").count(), 15);
    assert.equal(await page.locator("#hours tr").count(), 24);
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      "Horizontal overflow with increased text spacing");
    // Inspect the browser's accessibility tree directly for native table semantics.
    const session = await page.context().newCDPSession(page);
    const {nodes} = await session.send("Accessibility.getFullAXTree");
    await session.detach();
    const byId = new Map(nodes.map(node => [node.nodeId, node]));
    function descendants(node, role) {
      if (node.role.value === role) return [node];
      return (node.childIds || []).flatMap(id => descendants(byId.get(id), role));
    }
    for (const [name, expected, count] of [
      ["Minute totals in UTC", ["Minute","Failed","Locked"], 15],
      ["Hourly totals and coverage", ["Start UTC","Failed","Locked","Minutes"], 24]
    ]) {
      const table = page.getByRole("table", {name, exact:true});
      assert(await table.isVisible());
      const matches = nodes.filter(node => node.role.value === "table" && node.name.value === name);
      assert.equal(matches.length, 1, "Missing or duplicate accessible table " + name);
      assert.deepEqual(descendants(matches[0], "columnheader").map(h => h.name.value), expected, "Browser column headers for " + name);
      const rows = descendants(matches[0], "row")
        .map(row => descendants(row, "cell").map(cell => cell.name.value))
        .filter(cells => cells.length);
      assert.equal(rows.length, count, "Accessible data rows for " + name);
      assert(rows.every(row => row.length === expected.length && row.every(v => v.trim())),
        "Missing accessible cell or name in " + name);
      if (count === 15) {
        assert.deepEqual(rows.map(row => row[2]), Array.from({length:15}, (_, i) => i === 11 ? "1" : "0"));
      } else {
        assert.deepEqual(rows.at(-1).slice(1), ["11", "1", "15/60"]);
      }
      console.log(name + ": synthetic accessible values passed for " + count + " rows");
      console.log(name + ": browser headers " + expected.length +
        ", role locator " + await table.getByRole("columnheader").count());
    }
    for (const target of order.slice(0,-1).reverse()) {
      await page.keyboard.press("Shift+Tab");
      assert(await page.locator(target).evaluate(el => el === document.activeElement),
        "Backward navigation failed on " + target);
    }
    console.log("Named tables, column headers and reverse keyboard navigation passed");
    console.log("320px expanded tables, keyboard and spacing passed, forced colors " + forcedColors);
  } finally { await page.close(); }
}

(async () => {
  const browser = await chromium.launch(installed ? {channel:"msedge", headless:false} : {executablePath:process.env.CHROMIUM_PATH});
  try {
    await exercise(browser);
    await interruptedSamples(browser);
    for (const mode of ["none","active"]) await reflow(browser, mode);
  }
  finally { try { await stop(); } finally { await browser.close(); } }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
