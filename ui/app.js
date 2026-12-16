const el = id => document.getElementById(id);
const put = (id, value) => { el(id).textContent = value; };
const utc = ts => new Date(ts * 1000).toISOString();
function table(id, rows) {
  el(id).replaceChildren(...rows.map(values => {
    const tr = document.createElement("tr");
    values.forEach(value => { tr.insertCell().textContent = value; });
    return tr;
  }));
}
function render(d) {
  const changed = el("panel").dataset.revision !== d.revision;
  el("panel").dataset.revision = d.revision;
  if (changed) put("note", "");
  put("source", d.demo ? "Synthetic demo" : "Local device");
  put("stamp", "Through " + utc(d.end).slice(0,16).replace("T"," ") + " UTC · completed minutes");
  put("status", d.state === "OK" ? "" : d.state + " · Security counts may be incomplete or unavailable.");
  const count = key => d[key] == null ? "unknown" : (d.partial ? "At least " : "") + d[key];
  for (const key of ["failed","locked"]) put(key, count(key));
  el("timeline").hidden = !d.minutes.length;
  el("coverage").hidden = !!d.minutes.length;
  put("coverage", d.partial ? "Only the newest 2,000 events were returned. Minute totals are unavailable and history excludes this sample." : "No security log reading available.");
  put("links", d.links ? d.links.join(" / ") : "Unknown");
  put("alerts", d.alerts.join(" ") || (d.state === "OK" ? "No thresholds reached." : "Incomplete coverage."));
  el("explain").hidden = !d.ai || d.state !== "OK";
  el("pdf").href = "/report.pdf?revision=" + encodeURIComponent(d.revision);
  el("pdf").hidden = d.failed === null;
  put("storage", d.storage);
  put("handoff", (d.demo ? "[Synthetic demo] " : "") + "Sentinel AI · 15 minutes ending " + utc(d.end) + " · " + d.state + " · Failed sign-ins " + count("failed") + " · Lockouts " + count("locked") + ". Please review authentication activity.");
  table("minutes", d.minutes.map(([t,f,l]) => [utc(t).slice(11,16),f,l]));
  table("events", d.events.map(([t,k]) => [utc(t).slice(11,19),k,k===4625?"Failed sign-in":"Account lockout"]));
  table("days", d.days.map(([t,...rest]) => [utc(t).slice(0,10),...rest]));
  bars("chart", d.minutes);
  el("trend").hidden = !d.hours.length;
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
async function refresh() {
  if (el("refresh").disabled) return;
  el("refresh").disabled = true;
  try {
    const res = await fetch("/snapshot", {signal:AbortSignal.timeout(18000)});
    if (!res.ok) throw Error();
    render(await res.json());
  } catch {
    el("panel").hidden = true;
    put("source","Disconnected");
    put("status","Local service unavailable. Restart Sentinel and refresh.");
  } finally { el("refresh").disabled = false; }
}
el("pdf").onclick = async event => {
  event.preventDefault();
  const url = event.currentTarget.href;
  try {
    const response = await fetch(url, {signal:AbortSignal.timeout(15000)});
    if (!response.ok) throw Error();
    const file = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.href = file;
    link.download = "sentinel.pdf";
    link.click();
    setTimeout(() => URL.revokeObjectURL(file), 30000);
    put("exportStatus", "PDF prepared.");
  } catch {
    put("exportStatus", "Report unavailable. Refresh and try again.");
  }
};
el("refresh").onclick = refresh;
el("explain").onclick = async () => {
  el("explain").disabled = true;
  const revision = el("panel").dataset.revision;
  put("note","Generating a local explanation…");
  try {
    const r = await fetch("/explain?revision="+encodeURIComponent(revision),{method:"POST",headers:{"X-Sentinel":"local"},signal:AbortSignal.timeout(25000)});
    if (r.status === 429) {
      if (revision === el("panel").dataset.revision) put("note","Another explanation is running. Try again shortly.");
      return;
    }
    if (!r.ok) throw Error();
    const answer = await r.json();
    if (revision === el("panel").dataset.revision) put("note","Verify independently. "+answer.text);
  } catch { if (revision === el("panel").dataset.revision) put("note","Explanation unavailable. Refresh and try again."); }
  finally { el("explain").disabled = false; }
};
refresh();
setInterval(() => { if (!document.hidden) refresh(); },60000);
document.addEventListener("visibilitychange", () => { if (!document.hidden) refresh(); });
