const el = id => document.getElementById(id);
const put = (id, value) => { el(id).textContent = value; };
const utc = ts => new Date(ts * 1000).toISOString();
const minuteUTC = ts => utc(ts).slice(0,16).replace("T"," ");
function table(id, rows) {
  el(id).replaceChildren(...rows.map(values => {
    const tr = document.createElement("tr");
    values.forEach(value => { tr.insertCell().textContent = value; });
    return tr;
  }));
}
function announceAlerts(source, message, quiet) {
  const region = el("alertChanges");
  if (quiet && !region.textContent) return;
  const next = source + ". " + message;
  if (region.textContent !== next) region.textContent = next;
}
function render(d) {
  const changed = el("panel").dataset.revision !== d.revision;
  el("panel").dataset.revision = d.revision;
  if (changed) {
    put("note", "");
    put("exportStatus", "");
  }
  const restored = el("source").textContent === "Disconnected";
  put("source", d.demo ? "Synthetic demo" : "Local device");
  put("stamp", minuteUTC(d.end - 900) + " to " + minuteUTC(d.end) + " UTC · end excluded");
  const warning = d.state === "OK" ? "" : d.state + " · Security counts may be incomplete or unavailable.";
  const status = restored ? ("Local service reconnected. " + warning).trim() : warning;
  if (el("status").textContent !== status) put("status", status);
  const count = key => {
    if (d[key] == null || (d.partial && d[key] === 0)) return "unknown";
    return (d.partial ? "At least " : "") + d[key];
  };
  for (const key of ["failed","locked"]) put(key, count(key));
  el("timeline").hidden = !d.minutes.length;
  el("coverage").hidden = !!d.minutes.length;
  put("coverage", d.partial ? "Only the newest 2,000 events were returned. A missing event type has an unknown total. Minute totals are unavailable and history excludes this sample." : "No security log reading available.");
  put("links", d.links ? d.links.join(" / ") : "Unknown");
  const net = d.traffic;
  put("traffic", net.reason || ("Received " + net.receive + " KiB/s · Sent " +
    net.send + " KiB/s · Packet errors " + net.errors + " · Last " + net.seconds + " s"));
  put("alerts", d.alerts.join(" ") || (d.state === "OK" ? "No thresholds reached." : "Incomplete coverage."));
  announceAlerts(el("source").textContent, el("alerts").textContent,
                 !d.alerts.length && d.state === "OK");
  el("explain").hidden = !d.ai || d.state !== "OK";
  el("pdf").href = "/report.pdf?revision=" + encodeURIComponent(d.revision);
  el("pdf").hidden = d.failed === null;
  put("storage", d.storage);
  put("handoff", (d.demo ? "[Synthetic demo] " : "") + "Sentinel AI · 15 minutes ending " + utc(d.end) + " · " + d.state + " · Failed sign-ins " + count("failed") + " · Lockouts " + count("locked") + ". Please review authentication activity.");
  table("minutes", d.minutes.map(([t,f,l]) => [minuteUTC(t),f,l]));
  table("events", d.events.map(([t,k]) => [utc(t).slice(0,19).replace("T"," "),k,k===4625?"Failed sign-in":"Account lockout"]));
  table("days", d.days.map(([t,...rest]) => [utc(t).slice(0,10),...rest]));
  bars("chart", d.minutes);
  el("trend").hidden = !d.hours.length;
  put("gap", d.hours.length ? d.gap : "");
  const observed = d.hours.reduce((n,row) => n + row[3], 0);
  put("observed", observed + " of 1,440 minutes observed · oldest first");
  table("hours", d.hours.map(([t,f,l,n]) =>
    [utc(t).slice(5,16).replace("T"," "), f ?? "—", l ?? "—", n + "/60"]));
  bars("hourChart", d.hours);
  el("panel").hidden = false;
}
function bars(id, rows) {
  const peak = Math.max(1,...rows.map(([,f,l]) => f+l));
  el(id).replaceChildren(...rows.map(([,f,l,n]) => {
    const bar = document.createElement("div");
    if (n === 0) {
      bar.className = "missing";
      return bar;
    }
    if (n < 60) bar.className = "partial";
    for (const value of [l,f]) {
      const piece = document.createElement("i");
      piece.style.height = (100*value/peak)+"%";
      bar.append(piece);
    }
    return bar;
  }));
}
function requireComplete(response, type) {
  if (response.status !== 200 || response.headers.has("content-range") ||
      response.headers.get("content-type")?.split(";")[0].trim().toLowerCase() !== type)
    throw Error("Incomplete or unexpected response");
}
function validateReading(d) {
  const count = n => Number.isSafeInteger(n) && n >= 0 && n <= 2000;
  const missing = d.failed === null && d.locked === null;
  if (typeof d.revision !== "string" || !d.revision.trim() ||
      typeof d.demo !== "boolean" || typeof d.ai !== "boolean" ||
      typeof d.partial !== "boolean" || typeof d.state !== "string" || !d.state.trim() ||
      !Number.isSafeInteger(d.end) || d.end % 60 !== 0 ||
      !Array.isArray(d.alerts) || !d.alerts.every(a => typeof a === "string") ||
      (missing ? d.state === "OK" || d.partial :
        !count(d.failed) || !count(d.locked) || d.failed + d.locked > 2000))
    throw Error("Invalid reading");
}
let connection = 0;
let automaticRequest = null;
async function refresh(automatic = false) {
  if (automatic && (document.hidden || el("pause").checked)) return;
  if (el("refresh").ariaDisabled === "true") return;
  el("refresh").ariaDisabled = "true";
  const request = {discard:false};
  if (automatic) automaticRequest = request;
  try {
    const res = await fetch("/snapshot", {redirect:"error",signal:AbortSignal.timeout(18000)});
    requireComplete(res, "application/json");
    const data = await res.json();
    if (!request.discard) { validateReading(data); render(data); }
  } catch {
    if (request.discard) return;
    delete el("panel").dataset.revision;
    const restoreFocus = document.activeElement && el("panel").contains(document.activeElement);
    el("panel").hidden = true;
    connection++;
    for (const id of ["failed","locked","links","traffic","coverage","alerts","note",
                      "storage","observed","gap","exportStatus","handoff","alertChanges"])
      put(id, "");
    for (const id of ["chart","hourChart","minutes","hours","events","days"])
      el(id).replaceChildren();
    el("pdf").removeAttribute("href");
    el("pdf").hidden = el("explain").hidden = true;
    if (restoreFocus) el("refresh").focus();
    put("source","Disconnected");
    put("stamp","No current sample");
    const unavailable = "Local service unavailable. Restart Sentinel and refresh.";
    if (el("status").textContent !== unavailable) put("status", unavailable);
  } finally {
    automaticRequest = null;
    el("refresh").ariaDisabled = "false";
    if (request.discard && !el("pause").checked) refresh(true);
  }
}
let exporting = false;
el("pdf").onclick = async event => {
  event.preventDefault();
  if (exporting || !el("panel").dataset.revision) return;
  exporting = true;
  const started = connection;
  const revision = el("panel").dataset.revision;
  const url = event.currentTarget.href;
  put("exportStatus", "Preparing PDF…");
  try {
    const response = await fetch(url, {redirect:"error",signal:AbortSignal.timeout(15000)});
    requireComplete(response, "application/pdf");
    const body = await response.blob();
    // Catch error pages and incomplete transfers before starting a download.
    if (body.type.split(";")[0] !== "application/pdf" ||
        await body.slice(0,5).text() !== "%PDF-" ||
        !(await body.slice(-32).text()).trimEnd().endsWith("%%EOF")) throw Error();
    if (started !== connection) return;
    const file = URL.createObjectURL(body);
    const link = document.createElement("a");
    link.href = file;
    link.download = "sentinel.pdf";
    link.click();
    setTimeout(() => URL.revokeObjectURL(file), 30000);
    if (started === connection && revision === el("panel").dataset.revision) put("exportStatus", "PDF prepared.");
  } catch {
    if (started === connection && revision === el("panel").dataset.revision) put("exportStatus", "Report unavailable. Refresh and try again.");
  } finally { exporting = false; }
};
el("refresh").onclick = () => refresh();
el("pause").onchange = () => {
  const paused = el("pause").checked;
  if (paused && automaticRequest) automaticRequest.discard = true;
  put("paused", paused ? "Paused. Readings may be stale. Use Refresh for a new sample before exporting." : "");
  if (!paused) refresh(true);
};
el("explain").onclick = async () => {
  if (el("explain").ariaDisabled === "true") return;
  el("explain").ariaDisabled = "true";
  const started = connection;
  const revision = el("panel").dataset.revision;
  put("note","Generating a local explanation…");
  try {
    const r = await fetch("/explain?revision="+encodeURIComponent(revision),{redirect:"error",method:"POST",headers:{"X-Sentinel":"local"},signal:AbortSignal.timeout(25000)});
    if (r.status === 503) {
      if (started === connection && revision === el("panel").dataset.revision) put("note","No usable reply. Check local Ollama and the installed model, then try again.");
      return;
    }
    if (r.status === 429) {
      if (started === connection && revision === el("panel").dataset.revision) put("note","Another explanation is running. Try again shortly.");
      return;
    }
    requireComplete(r, "application/json");
    const answer = await r.json();
    if (typeof answer.text !== "string" || !answer.text.trim() ||
        Array.from(answer.text).length > 900) throw Error();
    if (started === connection && revision === el("panel").dataset.revision) put("note","Verify independently. "+answer.text);
  } catch { if (started === connection && revision === el("panel").dataset.revision) put("note","Explanation unavailable. Refresh and try again."); }
  finally { el("explain").ariaDisabled = "false"; }
};
refresh();
setInterval(() => refresh(true),60000);
document.addEventListener("visibilitychange", () => refresh(true));
