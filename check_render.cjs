// Simulated DOM contract test. Browser layout is covered separately in check_ui.py.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
function element() {
  return {dataset:{},style:{},insertCell:element,append(){},
    replaceChildren(...children) { this.children=children; }};
}
const html=fs.readFileSync("ui/index.html","utf8");
const ids=Object.fromEntries([...html.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],element()]));
const context={
  document:{getElementById:id=>ids[id], createElement:element,addEventListener(){}},
  setInterval(){},fetch:()=>new Promise(()=>{}),AbortSignal
};
vm.runInNewContext(fs.readFileSync("ui/app.js","utf8"),context);
const sample={end:900, demo:false, ai:true, hours:[],days:[], events:[], minutes:[], links:null,
  failed:2000, locked:0, partial:true, revision:"one",state:"Limited",alerts:["Network health is unknown."]};
context.render(sample);
assert.equal(ids.failed.textContent,"At least 2000");
assert.match(ids.handoff.textContent,/At least 2000/);
assert.equal(ids.timeline.hidden,true);
assert.equal(ids.explain.hidden,true);
assert.equal(ids.coverage.hidden,false);
assert.match(ids.alerts.textContent,/unknown/);
context.render({...sample,revision:"two",state:"Permission denied",failed:null,locked:null,partial:false});
assert.equal(ids.failed.textContent,"unknown");
assert.equal(ids.pdf.hidden,true);
assert.equal(ids.timeline.hidden,true);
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
context.render({...sample,hours:[[0,null,null,0],[3600,0,0,60],[7200,5,2,10]]});
assert.equal(ids.trend.hidden,false);
assert.equal(ids.hourChart.children[0].className,"missing");
assert.equal(ids.hourChart.children[1].className,undefined);
assert.equal(ids.hourChart.children[2].className,"partial");
assert.match(ids.observed.textContent,/^70 of/);
assert.equal(ids.hours.children.length,3);
