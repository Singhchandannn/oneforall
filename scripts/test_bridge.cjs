const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const code = fs.readFileSync(path.join(__dirname, '../lib/bridge.js'), 'utf8');
function connect(window) {
  vm.runInNewContext(code, {window, document: {readyState:'complete', fonts:{ready:Promise.resolve()}}, performance, setTimeout});
  return window.__oneforallReady;
}
test('film pages expose asynchronous seeks, ordered cuts and synchronized events',async()=>{
  let drawn;
  const w={DUR:2,READY:true,CUTS:[1,.2,1],EV:[{t:1}],render:async t=>{await Promise.resolve();drawn=t;}};
  await connect(w);
  await w.__seek(.6);
  assert.equal(drawn,.6);
  assert.deepEqual([...w.__meta.cuts],[.2,1]);
  assert.equal(w.__events(),w.EV);
  assert.equal(w.__meta.dur,2);
});
test('motion pages wait for assets and can use the native rendering contract', async()=>{
  let resolve, drawn;
  const w={__ready:new Promise(r=>{resolve=r;}),__meta:{dur:3,w:1080,h:1920},__seek:async t=>{drawn=t;},__events:()=>[{t:1.2}]};
  const ready=connect(w);
  assert.equal(w.READY,undefined);
  resolve();
  await ready;
  assert.equal(w.READY,true);
  await w.render(1.5);
  assert.equal(drawn,1.5);
  assert.equal(w.EV[0].t,1.2);
  assert.equal(w.DUR,3);
  assert.equal(w.__meta.w,1080);
});
test('reject ambiguous timings and invalid cuts', async()=>{
  await assert.rejects(connect({DUR:2,__meta:{dur:1},__seek(){}}), /disagree/);
  await assert.rejects(connect({DUR:2,CUTS:[4],READY:true,render(){}}), /cut times/);
});
