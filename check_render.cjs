// Simulated DOM contract test. Browser layout is covered separately in check_ui.py.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
function element() {
  return {dataset:{},style:{},cells:[],insertCell(){const cell=element();this.cells.push(cell);return cell;},append(){},
    removeAttribute(name){ delete this[name]; },
    replaceChildren(...children) { this.children=children; }};
}
const html=fs.readFileSync("ui/index.html","utf8");
const ids=Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],element()]));
const jsonHeaders=new Headers({"Content-Type":"application/json; charset=utf-8"});
const pdfHeaders=new Headers({"Content-Type":"application/pdf"});
const context={
  document:{getElementById:id=>ids[id], createElement:element,addEventListener(){}},
  setInterval(){},fetch:()=>new Promise(()=>{}),AbortSignal
};
vm.runInNewContext(fs.readFileSync("ui/app.js","utf8"),context);
const sample={traffic:{reason:"Unavailable"},end:900, demo:false, ai:true, hours:[],days:[], events:[], minutes:[], links:null,
  failed:2000, locked:0, partial:true, revision:"one",state:"Limited",alerts:["Network health is unknown."]};
if(process.argv.includes("--snapshot-stdin")) {
  const {headers,body}=JSON.parse(fs.readFileSync(0,"utf8"));
  const response=new Response(body,{headers});
  context.requireComplete(response,"application/json");
  const reading=JSON.parse(body);
  context.validateReading(reading);
  context.render(reading);
  assert.equal(ids.panel.hidden,false);
  assert.equal(ids.panel.dataset.revision,reading.revision);
} else if(process.argv.includes("--handoff")) {
  const samples = JSON.parse(fs.readFileSync(0,"utf8"));
  const notes = samples.map(data=>{
    context.render({...sample,...data});
    return ids.handoff.textContent;
  });
  process.stdout.write(JSON.stringify(notes));
} else {
  runChecks();
}
function runChecks(){
assert.match(html, /id="alertChanges" role="status" aria-atomic="true"/);
const announcements=[];
Object.defineProperty(ids.alertChanges,"textContent",{
  get(){return announcements.at(-1) ?? "";},
  set(message){announcements.push(message);}
});
const quiet={...sample,partial:false,failed:0,state:"OK",alerts:[]};
context.render(quiet);
assert.equal(announcements.length,0);
const active={...quiet,failed:5,alerts:["Repeated sign-in failures."]};
context.render(active);
context.render({...active,revision:"new",failed:6});
assert.deepEqual(announcements,["Local device. Repeated sign-in failures."]);
context.render({...active,demo:true});
assert.equal(announcements.at(-1),"Synthetic demo. Repeated sign-in failures.");
context.render({...quiet,demo:true,state:"Permission denied",failed:null});
assert.match(announcements.at(-1),/Incomplete coverage/);
context.render({...quiet,demo:true});
assert.match(announcements.at(-1),/No thresholds reached/);
assert.equal(announcements.length,4);
console.log("Alert transitions and repeat suppression passed");
context.render({...sample,end:86700,events:[[86401,4740],[86399,4625]],
  minutes:[[86340,1,0],[86400,0,1]]});
assert.equal(ids.stamp.textContent,"1970-01-01 23:50 to 1970-01-02 00:05 UTC · end excluded");
const times=id=>ids[id].children.map(row=>row.cells[0].textContent).join(",");
assert.equal(times("events"),"1970-01-02 00:00:01,1970-01-01 23:59:59");
assert.equal(times("minutes"),"1970-01-01 23:59,1970-01-02 00:00");
console.log("UTC midnight date checks passed");
context.render(sample);
assert.equal(ids.failed.textContent,"At least 2000");
assert.match(ids.handoff.textContent,/At least 2000/);
assert.equal(ids.locked.textContent,"unknown");
context.render({...sample,failed:0,locked:2000});
assert.equal(ids.failed.textContent,"unknown");
assert.equal(ids.locked.textContent,"At least 2000");
context.render({...sample,failed:0,locked:0,partial:false,state:"OK"});
assert.equal(ids.failed.textContent,"0");
assert.equal(ids.locked.textContent,"0");
context.render(sample);
assert.equal(ids.timeline.hidden,true);
assert.equal(ids.explain.hidden,true);
assert.equal(ids.coverage.hidden,false);
assert.match(ids.alerts.textContent,/unknown/);
context.render({...sample,revision:"two",state:"Permission denied",failed:null,locked:null,partial:false});
assert.equal(ids.failed.textContent,"unknown");
assert.equal(ids.pdf.hidden,true);
assert.equal(ids.timeline.hidden,true);
context.render({...sample,revision:"conflict",state:"Counts fell on reread",partial:false,
  failed:0,storage:"Earlier readings retained",alerts:["Check Security log coverage."]});
assert.match(ids.status.textContent,/Counts fell/);
assert.match(ids.handoff.textContent,/Counts fell/);
assert.match(ids.storage.textContent,/retained/);
assert.equal(ids.explain.hidden,true);
assert.equal(ids.pdf.hidden,false);
context.render({...sample,revision:"three",state:"OK",partial:false,failed:0,alerts:[],
  links:[1,1],minutes:Array.from({length:15},(_,i)=>[i*60,0,0])});
assert.equal(ids.timeline.hidden,false);
assert.equal(ids.chart.children.length,15);
assert.equal(ids.coverage.hidden,true);
assert.equal(ids.pdf.hidden,false);
assert.equal(ids.explain.hidden,false);
assert.equal(ids.failed.textContent,"0");
console.log("Simulated capped, denied and recovered views passed");

assert.equal(ids.trend.hidden,true);
context.render({...sample,gap:"Longest gap: 90 min",hours:[[0,null,null,0],[3600,0,0,60],[7200,5,2,10]]});
assert.equal(ids.trend.hidden,false);
assert.equal(ids.hourChart.children[0].className,"missing");
assert.equal(ids.hourChart.children[1].className,undefined);
assert.equal(ids.hourChart.children[2].className,"partial");
assert.match(ids.observed.textContent,/^70 of/);
assert.equal(ids.hours.children.length,3);
assert.equal(ids.gap.textContent,"Longest gap: 90 min");
context.render({...sample,hours:[]});
assert.equal(ids.gap.textContent,"");

assert.equal(ids.traffic.textContent, "Unavailable");
context.render({...sample,traffic:{receive:0,send:2,errors:1,seconds:60}});
assert.match(ids.traffic.textContent,/Received 0 KiB.s .*Sent 2 KiB.s .*Packet errors 1/);

async function transitions() {
  ids.refresh.ariaDisabled="false";
  ids.exportStatus.textContent="PDF prepared.";
  context.render({...sample,revision:"current"});
  assert.equal(ids.exportStatus.textContent,"");
  let finish;
  context.fetch=()=>new Promise(resolve=>{finish=resolve;});
  const pending=context.refresh(true);
  ids.pause.checked=true;
  ids.pause.onchange();
  finish({ok:true,status:200,headers:jsonHeaders,json:async()=>({...sample,revision:"late"})});
  await pending;
  assert.match(ids.paused.textContent,/Paused/);
  assert.equal(ids.panel.dataset.revision,"current");
  let calls=0;
  context.fetch=async()=>({ok:true,status:200,headers:jsonHeaders,json:async()=>({...sample,revision:String(++calls)})});
  await context.refresh(true);
  assert.equal(calls,0);
  await ids.refresh.onclick();
  assert.equal(ids.panel.dataset.revision,"1");
  ids.pause.checked=false;
  ids.pause.onchange();
  await new Promise(resolve=>setImmediate(resolve));
  assert.equal(ids.panel.dataset.revision,"2");
  context.fetch=()=>new Promise(resolve=>{finish=resolve;});
  const click={preventDefault(){},currentTarget:ids.pdf};
  const download=ids.pdf.onclick(click);
  assert.match(ids.exportStatus.textContent,/Preparing/);
  context.render({...sample,revision:"next"});
  finish({ok:false});
  await download;
  assert.equal(ids.exportStatus.textContent,"");
  context.fetch=async()=>({ok:false});
  await ids.pdf.onclick(click);
  assert.match(ids.exportStatus.textContent,/unavailable/);
  let downloads=0, revoked=0;
  context.URL={createObjectURL:()=>"blob:fixture",revokeObjectURL:()=>revoked++};
  context.setTimeout=callback=>callback();
  context.document.createElement=tag=>tag==="a"?{click(){downloads++;}}:element();
  const pdf=new Blob(process.argv.includes("--pdf-stdin") ? [fs.readFileSync(0)] : ["%PDF-1.4\nfixture\n%%EOF\n"],{type:"application/pdf"});
  // Even complete-looking bodies cannot establish success for partial responses.
  const policies = [];
  const simulated = response => (_, options) => {
    policies.push(options.redirect);
    return Promise.resolve(response);
  };
  for (const status of [206, 202]) {
    context.fetch=simulated({ok:true,status,blob:async()=>pdf});
    await ids.pdf.onclick(click);
    assert.equal(downloads,0);
    assert.match(ids.exportStatus.textContent,/unavailable/);
    context.render({...sample,revision:"partial",partial:false,state:"OK"});
    context.fetch=simulated({ok:true,status,json:async()=>({text:"Incomplete"})});
    await ids.explain.onclick();
    assert.match(ids.note.textContent,/Explanation unavailable/);
    context.fetch=simulated({ok:true,status,json:async()=>sample});
    await context.refresh();
    assert.equal(ids.panel.hidden,true);
    assert.equal(ids.panel.dataset.revision,undefined);
    context.fetch=async()=>({ok:true,status:200,headers:jsonHeaders,json:async()=>sample});
    await context.refresh();
    assert.equal(ids.panel.hidden,false);
  }
  assert.deepEqual(policies,Array(6).fill("error"));
  console.log("Partial and pending response rejection passed");
  for (const body of [new Blob(["<html>error</html>"],{type:"text/html"}),
      new Blob(["garbage\n%%EOF"],{type:"application/pdf"}),
      new Blob(["%PDF-1.4\ntruncated"],{type:"application/pdf"})]) {
    context.fetch=async()=>({ok:true,status:200,headers:pdfHeaders,blob:async()=>body});
    await ids.pdf.onclick(click);
    assert.equal(downloads,0);
    assert.match(ids.exportStatus.textContent,/unavailable/);
  }
  context.fetch=async()=>({ok:true,status:200,headers:pdfHeaders,blob:async()=>pdf});
  await ids.pdf.onclick(click);
  assert.equal(downloads,1);
  assert.equal(revoked,1);
  assert.equal(ids.exportStatus.textContent,"PDF prepared.");
  console.log("Invalid PDF rejection and retry passed");
  for (const headers of [new Headers({"Content-Type":"text/plain"}),
      new Headers({"Content-Type":"application/pdf","Content-Range":"bytes 0-19/200"})]) {
    context.fetch=async()=>({status:200,headers,blob:async()=>pdf});
    await ids.pdf.onclick(click);
    assert.equal(downloads,1);
  }
  for (const headers of [new Headers({"Content-Type":"text/plain"}),
      new Headers({"Content-Type":"application/json","Content-Range":"bytes 0-19/200"})]) {
    context.fetch=async()=>({status:200,headers,json:async()=>sample});
    await context.refresh();
    assert.equal(ids.panel.hidden,true);
    context.render(quiet);
    context.fetch=async()=>({status:200,headers,json:async()=>({text:"Incomplete"})});
    await ids.explain.onclick();
    assert.match(ids.note.textContent,/Explanation unavailable/);
  }
  for (const patch of [{revision:undefined},{failed:-1},{locked:"0"},{demo:"false"},
                       {failed:null,partial:false,state:"OK"},{end:901},{alerts:[null]}]) {
    context.fetch=async()=>({status:200,headers:jsonHeaders,json:async()=>({...sample,...patch})});
    await context.refresh();
    assert.equal(ids.panel.hidden,true);
    assert.equal(ids.panel.dataset.revision,undefined);
  }
  for (const text of [null, {}, "  ", "x".repeat(901)]) {
    context.render(quiet);
    context.fetch=async()=>({status:200,headers:jsonHeaders,json:async()=>({text})});
    await ids.explain.onclick();
    assert.match(ids.note.textContent,/Explanation unavailable/);
  }
  console.log("Response metadata and malformed reading checks passed");
  context.render({...sample,revision:"model",partial:false,state:"OK"});
  context.fetch=async()=>({ok:false,status:503});
  await ids.explain.onclick();
  assert.match(ids.note.textContent,/^No usable reply/);
  assert.equal(ids.explain.ariaDisabled,"false");
  context.fetch=async()=>({ok:true,status:200,headers:jsonHeaders,json:async()=>({text:"Check counts."})});
  await ids.explain.onclick();
  assert.equal(ids.note.textContent,"Verify independently. Check counts.");
  context.fetch=()=>new Promise(resolve=>{finish=resolve;});
  const pendingModel=ids.explain.onclick();
  assert.equal(ids.explain.ariaDisabled,"true");
  assert.equal(ids.explain.disabled,undefined);
  context.render({...sample,revision:"changed"});
  finish({ok:false,status:503});
  await pendingModel;
  assert.equal(ids.note.textContent,"");
  context.fetch=async()=>({ok:false});
  await context.refresh();
  assert.equal(ids.panel.hidden,true);
  assert.equal(ids.stamp.textContent,"No current sample");
  context.fetch=async()=>({ok:true,status:200,headers:jsonHeaders,json:async()=>sample});
  await context.refresh();
  assert.equal(ids.panel.hidden,false);
  assert.match(ids.stamp.textContent,/UTC/);
  console.log("Model failure, retry and stale response checks passed");
  context.render({...quiet,events:[[840,4625]],minutes:[[840,1,0]]});
  assert.ok(ids.handoff.textContent);
  assert.equal(ids.events.children.length,1);
  context.fetch=()=>new Promise(resolve=>{finish=resolve;});
  const messages=[];
  Object.defineProperty(ids.status,"textContent",{
    get(){return messages.at(-1);}, set(value){messages.push(value);}
  });
  const delayed=ids.pdf.onclick(click);
  context.fetch=async()=>{throw Error("offline");};
  await context.refresh();
  for (const id of ["failed","locked","traffic","handoff","alerts","note","exportStatus"])
    assert.equal(ids[id].textContent,"");
  for (const id of ["events","minutes","chart","hours","hourChart","days"])
    assert.equal(ids[id].children.length,0);
  assert.equal(ids.pdf.href,undefined);
  await context.refresh();
  assert.deepEqual(messages,["Local service unavailable. Restart Sentinel and refresh."]);
  context.render(quiet); // Reconnect with the same cached revision.
  assert.equal(ids.status.textContent,"Local service reconnected.");
  context.render(quiet);
  assert.equal(ids.status.textContent,"");
  await context.refresh();
  context.render(sample);
  assert.match(ids.status.textContent,/reconnected.*Limited.*incomplete/);
  console.log("Repeated disconnect suppression and recovery announcements passed");
  finish({status:200,headers:pdfHeaders,blob:async()=>pdf});
  await delayed;
  assert.equal(downloads,1);
  assert.equal(ids.exportStatus.textContent,"");
  console.log("Offline clearing and delayed PDF suppression passed");
  console.log("Paused, manual, resumed and delayed export checks passed");
}
transitions().catch(err=>{console.error(err);process.exitCode=1;});
}
