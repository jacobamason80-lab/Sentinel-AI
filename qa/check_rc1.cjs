// Node 22+ regression test with a simulated file picker and real Web Crypto.
const fs = require("node:fs");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const html = fs.readFileSync(__dirname + "/rc1.html", "utf8");
const elements = {files: {}, result: {}};
const context = {
  document: {getElementById: key => elements[key]}, crypto: globalThis.crypto
};
vm.runInNewContext(html.split("<script>")[1].split("</script>")[0], context);
const zip = new File([fs.readFileSync(process.argv[2])], "candidate.zip");
const name = "SentinelAI-Preview.exe";
const exe = new File([fs.readFileSync(process.argv[3])], name);
async function choose(files) {
  elements.files.files = files;
  await elements.files.onchange();
  return elements.result.textContent;
}
(async () => {
  assert.match(await choose([zip]), /^ZIP matches/);
  assert.match(await choose([exe, zip]), /^Both hashes/);
  for (const list of [[], [exe], [zip, zip], [zip, exe, exe],
    [new File(["wrong"], "wrong.zip"), exe], [zip, new File(["wrong"], name)]]) {
    assert.match(await choose(list), /^Verification failed/);
  }
  const pending = choose([zip, exe]);
  await choose([]);
  assert.match(await pending, /^Verification failed/);
  // Simulate leaving a page that may be restored from the browser cache.
  assert.match(await choose([zip, exe]), /^Both hashes/);
  context.onpagehide?.();
  assert.match(elements.result.textContent, /^Unchecked/);
  assert.equal(elements.files.value, "");
  const leaving = choose([zip, exe]);
  context.onpagehide?.();
  assert.match(await leaving, /^Unchecked/);
  assert.match(await choose([zip, exe]), /^Both hashes/);
  console.log("RC1 selection, page exit and recheck passed");
})();
