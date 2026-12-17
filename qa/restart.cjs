// Isolated Linux source test. No live collection, browser profiles or network fixtures.
const { chromium } = require("playwright-core");
const { spawn } = require("node:child_process");
const { once } = require("node:events");
const { resolve } = require("node:path");
const assert = require("node:assert/strict");
const origin = "http://127.0.0.1:8765";
let server;

async function start() {
  server = spawn(process.env.PYTHON || "python", ["-B", "app.py"], {
    cwd: resolve(__dirname, ".."), stdio: ["ignore", "ignore", "pipe"]
  });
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
  server.kill("SIGINT");
  const timer = setTimeout(() => server.kill("SIGKILL"), 5000);
  try {
    const [code, signal] = await done;
    assert(code === 0 || signal === "SIGINT");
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
  await pause.press("Space");
  assert.match(await page.locator("#paused").innerText(), /Readings may be stale/);
  await stop();
  const refresh = page.getByRole("button", {name:"Refresh", exact:true});
  await refresh.press("Enter");
  await panel.waitFor({state:"hidden"});
  assert.match(await page.locator("#status").innerText(), /Local service unavailable/);
  assert.equal(await pdf.getAttribute("href"), null);
  for (const id of ["failed","locked","handoff","events","days","note"])
    assert.equal(await page.locator("#" + id).textContent(), "");
  await start();
  assert.equal((await page.request.get(origin + prior, {maxRedirects:0})).status(), 409);
  await refresh.press("Enter");
  await panel.waitFor({state:"visible"});
  assert.match(await page.locator("#status").innerText(), /Local service reconnected/);
  assert(await pause.isChecked());
  assert.notEqual(await pdf.getAttribute("href"), prior);
  const download = page.waitForEvent("download");
  await pdf.press("Enter");
  const report = await download;
  assert.equal(await report.failure(), null);
  const bytes = require("node:fs").readFileSync(await report.path());
  assert.equal(bytes.subarray(0,5).toString(), "%PDF-");
  assert(bytes.toString("latin1").trimEnd().endsWith("%%EOF"));
  assert.deepEqual(unexpected, []);
  console.log("Demo restart, stale report rejection, keyboard recovery and new PDF passed");
}

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try { await exercise(browser); }
  finally { try { await stop(); } finally { await browser.close(); } }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
