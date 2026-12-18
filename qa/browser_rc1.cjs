// Run with trusted run 33 inputs. The installer is read as data only.
const { chromium } = require("playwright-core");
const assert = require("node:assert/strict");
const { execFileSync } = require("node:child_process");
const { pathToFileURL } = require("node:url");
const { resolve } = require("node:path");
const [zip, exe] = process.argv.slice(2);
assert(zip && exe, "Supply the RC1 ZIP and extracted installer");

async function exercise(browser) {
  const context = await browser.newContext({ offline: true, viewport: {width: 320, height: 700} });
  const page = await context.newPage();
  const errors = [];
  page.on("pageerror", () => errors.push("script error"));
  page.on("request", req => {
    if (!req.url().startsWith("file:")) errors.push("external request");
  });
  await page.goto(pathToFileURL(resolve(__dirname, "rc1.html")).href);
  const picker = page.getByLabel("Select the original Actions ZIP", {exact: false});
  const result = page.getByRole("status");
  const pick = async (files, prefix) => {
    await picker.setInputFiles(files);
    await page.waitForFunction(p => document.querySelector("output").textContent.startsWith(p),
      prefix, {timeout: 5000});
    assert(await result.isVisible());
    assert(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth),
      "Horizontal overflow at 320 pixels");
  };
  await page.keyboard.press("Tab");
  assert(await picker.evaluate(el => el === document.activeElement));
  await pick([zip], "ZIP matches");
  await pick([exe, zip], "Both hashes match");
  await pick([], "Verification failed");
  await pick([exe], "Verification failed");
  const fs = require("node:fs");
  const {tmpdir} = require("node:os");
  const dir = fs.mkdtempSync(resolve(tmpdir(), "rc1-"));
  try {
    for (const [source, name, other] of [[zip, "altered.zip", exe], [exe, "SentinelAI-Preview.exe", zip]]) {
      const changed = resolve(dir, name);
      const bytes = fs.readFileSync(source);
      bytes[bytes.length - 1] ^= 1;
      fs.writeFileSync(changed, bytes);
      await pick([zip, exe], "Both hashes match");
      await pick([changed, other], "Verification failed");
    }
  } finally { fs.rmSync(dir, {recursive: true, force: true}); }
  await pick([zip, exe], "Both hashes match");
  for (const format of ["Letter", "A4"]) {
    const pdf = await page.pdf({format, margin: {top:"12mm", bottom:"12mm", left:"12mm", right:"12mm"}});
    const pages = execFileSync("pdftotext", ["-", "-"], {input:pdf})
      .toString().trim().split("\f").map(p => p.replace(/\s+/g," "));
    assert.equal(pages.length, 2, format + " expected two sheets");
    assert(pages[0].includes("Disable print headers and footers"));
    assert(pages[0].includes("Verify and print outside the test accounts"));
    for (const label of ["RC1 launch comparison", "Fresh", "Prepared", "Automatic visible demo",
      "physical keyboard", "In front without a dialog", "Tab focus before recovery",
      "Manual recovery", "Spoken stale warning", "Spoken outage", "Spoken recovery", "Uninstall",
      "Record speech only when heard"]) assert(pages[1].includes(label), format + " missing " + label);
    assert(!pages.join(" ").includes("Both hashes match"), "Printed a transient verdict");
    for (const phrase of ["Verify the actual files again after copying", "Installed apps", "Synthetic demo", "Readings may be stale",
      "Local service unavailable", "Local service reconnected", "cannot authorize release"]) {
      assert(pages[0].includes(phrase), format + " missing " + phrase);
    }
    console.log(format, "print text passed");
  }
  // Navigate away and back twice, allowing either reload or cache restoration.
  const worksheet = page.url();
  const other = pathToFileURL(resolve(__dirname, "..", "README.md")).href;
  for (const round of [1, 2]) {
    await page.goto(other);
    await page.goBack();
    assert.equal(page.url(), worksheet);
    assert.match(await result.innerText(), /^Unchecked/);
    await pick([zip, exe], "Both hashes match");
    console.log("History return and recheck passed", round);
  }
  assert.deepEqual(errors, []);
  console.log(browser.version(), "offline file input, keyboard and narrow layout passed");
}

(async () => {
  const browser = await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try { await exercise(browser); } finally { await browser.close(); }
})().catch(error => { console.error(error.message); process.exitCode = 1; });
