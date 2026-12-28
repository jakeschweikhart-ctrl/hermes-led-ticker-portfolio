// Execute the actual standalone script in a controlled DOM/Canvas/clock harness.
// Unlike the original smoke checks, this verifies visible motion and elapsed time.
const fs = require("node:fs");
const vm = require("node:vm");
const assert = require("node:assert/strict");
const source = fs.readFileSync("docs/offline-demo.html", "utf8").split("<script>")[1].split("</script>")[0];
const nodes = {}, painted = [], rectangles = [];
let clock=0;
const canvas = new Proxy({
  measureText: text=>({width:text.length*8}),
  fillText: (text,x,y)=>painted.push({text,x,y}),
  fillRect(x,y,w,h){rectangles.push({x,y,w,h,color:this.fillStyle})}
},{get:(target,key)=>key in target?target[key]:()=>{}});
for(const id of ["screen","form","mode","message","duration","duration-label","message-label","submit","badge","error","caption","pause-scroll"]){
  nodes[id]={value:"",textContent:"",disabled:false,hidden:false,handlers:{},
    addEventListener(name,handler){this.handlers[name]=handler;}};
}
nodes.screen.getContext=()=>canvas;nodes.mode.value="market";nodes.message.value="HELLO FROM HERMES";nodes.duration.value="60";
let animation;
const sandbox={document:{querySelector:id=>nodes[id.slice(1)]},performance:{now:()=>clock},
  requestAnimationFrame:fn=>{animation=fn;},window:{matchMedia:()=>({matches:false})},
  fetch:()=>{throw new Error("Offline export must never fetch.");},
  setInterval:()=>{throw new Error("Offline export must not need a network refresh timer.");}};
vm.runInNewContext(source,sandbox);
function tick(ms){clock=ms;painted.length=0;rectangles.length=0;animation(clock);return [...painted]}
assert.match(nodes.caption.textContent,/CINCY DEMO.*PG.*KR.*FITB.*CTAS.*CINF/);
assert.equal(nodes.badge.textContent,"OFFLINE SIMULATION");
const first=tick(0).find(x=>x.text.includes("PG +1.24%")&&x.y===13);
const second=tick(1000).find(x=>x.text.includes("PG +1.24%")&&x.y===13);
assert.ok(first&&second&&second.x<first.x,"Market ticker must move visibly");
nodes.mode.value="scoreboard";nodes.mode.handlers.change();
assert.match(nodes.caption.textContent,/BENGALS.*REDS.*BEARCATS.*FC CINCINNATI.*SIMULATED/);
nodes.mode.value="countdown";nodes.mode.handlers.change();
assert.match(nodes.caption.textContent,/00H 01M 00S/);
tick(3000);assert.match(nodes.caption.textContent,/00H 00M 58S/);
nodes.duration.value="3";nodes.form.handlers.submit({preventDefault(){}});
tick(4000);assert.match(nodes.caption.textContent,/00H 00M 02S/);
tick(9000);assert.match(nodes.caption.textContent,/00H 00M 00S/);
tick(10000);assert.match(nodes.caption.textContent,/00H 00M 00S/);
nodes.duration.value="0";nodes.form.handlers.submit({preventDefault(){}});
assert.match(nodes.error.textContent,/whole seconds/);
nodes.mode.value="message";nodes.mode.handlers.change();
nodes.message.value="RECRUITER DEMO";nodes.form.handlers.submit({preventDefault(){}});
assert.match(nodes.caption.textContent,/RECRUITER DEMO/);
const m1=tick(10000).find(x=>x.text==="RECRUITER DEMO"&&x.y===13);
const m2=tick(11000).find(x=>x.text==="RECRUITER DEMO"&&x.y===13);
assert.ok(m1&&m2&&m2.x<m1.x,"Even short custom messages should scroll");
nodes["pause-scroll"].handlers.click();
const paused1=tick(12000).find(x=>x.text==="RECRUITER DEMO"&&x.y===13);
const paused2=tick(13000).find(x=>x.text==="RECRUITER DEMO"&&x.y===13);
assert.equal(paused1.x,paused2.x);
nodes["pause-scroll"].handlers.click();
const resumed=tick(14000).find(x=>x.text==="RECRUITER DEMO"&&x.y===13);
assert.notEqual(resumed.x,paused2.x);
nodes.message.value="";nodes.form.handlers.submit({preventDefault(){}});
assert.match(nodes.error.textContent,/printable ASCII/);
assert.equal(nodes.submit.disabled,false);
const samples={};
for(const ambient of ["aquarium","riverfront"]){
  nodes.mode.value=ambient;nodes.mode.handlers.change();
  assert.match(nodes.caption.textContent,ambient==="aquarium"?/AQUARIUM/:/RIVERFRONT/);
  const t=clock;
  tick(t);const a=rectangles.slice();
  tick(t+3000);const b=rectangles.slice();
  // Ambient art must render many native pixel primitives and change with time.
  assert.ok(a.length>80&&a.length<2500,ambient+" should render bounded scene geometry");
  assert.notDeepEqual(a,b,ambient+" needs visible animation at distinct timestamps");
  assert.ok(a.every(r=>Number.isFinite(r.x)&&Number.isFinite(r.y)&&r.w>0&&r.h>0&&r.x>=0&&r.y>=0&&r.x+r.w<=512&&r.y+r.h<=32&&/^#[0-9a-f]{6}$/i.test(r.color)),ambient+" has valid rects");
  nodes["pause-scroll"].handlers.click();
  tick(t+5000);const c=rectangles.slice();
  tick(t+6500);assert.deepEqual(c,rectangles,ambient+" pause should freeze frame");
  nodes["pause-scroll"].handlers.click();
  tick(t+8000);const d=rectangles.slice();
  assert.notDeepEqual(c,d,ambient+" resume should move");
  samples[ambient]=[a,b,d];
}
if(process.argv.includes("--capture-ambient"))process.stdout.write(JSON.stringify(samples));
else console.log("Offline UI motion, timer, Cincinnati sports and ambient animations passed.");
