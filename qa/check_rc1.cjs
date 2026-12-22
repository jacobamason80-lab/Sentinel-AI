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
  // Fail closed on unreadable inputs and ignore a stale failure after a retry.
  for (const item of [zip, exe]) {
    const select = file => item === zip ? choose([file, exe]) : choose([zip, file]);
    for (const size of [0, 32 * 1024 * 1024 + 1]) {
      let reads = 0;
      const invalid = {name: item.name, size, arrayBuffer() { reads++; }};
      assert.match(await select(invalid), /^Verification failed/);
      assert.equal(reads, 0);
    }
    const unreadable = {name: item.name, size: item.size,
      async arrayBuffer() { throw Error("fixture detail"); }};
    assert.match(await select(unreadable), /^Verification failed/);
    assert.doesNotMatch(elements.result.textContent, /fixture detail/);
    const started = Promise.withResolvers();
    const deferred = Promise.withResolvers();
    const stale = select({...unreadable, arrayBuffer() {
      started.resolve();
      return deferred.promise;
    }});
    await Promise.race([started.promise, stale.then(() => assert.fail("Read skipped"))]);
    assert.match(await choose([zip, exe]), /^Both hashes/);
    deferred.reject(Error("late read failure"));
    assert.match(await stale, /^Both hashes/);
  }
  const pending = choose([zip, exe]);
  await choose([]);
  assert.match(await pending, /^Verification failed/);
  // Reopening the picker must invalidate both completed and outstanding reads.
  for (const event of ["onclick", "oncancel"]) {
    assert.match(await choose([zip, exe]), /^Both hashes/);
    elements.files.value = "selected";
    elements.files[event]?.();
    assert.match(elements.result.textContent, /^Unchecked/);
    assert.equal(elements.files.value, "");
    const active = choose([zip, exe]);
    elements.files[event]?.();
    assert.match(await active, /^Unchecked/);
    assert.match(await choose([zip, new File(["changed"], name)]), /^Verification failed/);
  }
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
