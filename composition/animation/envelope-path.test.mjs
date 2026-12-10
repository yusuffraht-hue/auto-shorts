import {test} from 'node:test';
import assert from 'node:assert/strict';
import {envelope,slideFrame} from './envelope-path.mjs';
const fractions=Array.from({length:101},(_,i)=>i/100);
test('matched dry control, culprit, and corrected attempts use the same letter path',()=>{
  const states=mode=>fractions.map(f=>slideFrame(mode,f));
  const control=states('beforeLift'), reveal=states('afterLift'), fix=states('afterFix');
  assert.deepEqual(control,fix);
  assert.deepEqual(control.map(x=>x.x),reveal.map(x=>x.x));
  assert.ok(control.every(x=>!x.contact && !x.mark));
  const contact=reveal.findIndex(f=>f.contact), stain=reveal.findIndex(f=>f.mark);
  assert.ok(contact>0 && contact===stain);
  assert.ok(!reveal.at(-1).contact && reveal.at(-1).mark);
});
test('stain starts at leading corner, grows at the one edge, and stays on the paper',()=>{
  let last=0;
  for (const f of fractions) {
    const {mark}=slideFrame('afterLift',f);
    if (!mark) { assert.equal(last,0); continue; }
    const length=mark.endX-mark.startX;
    assert.equal(mark.endX,envelope.halfLength);
    assert.equal(mark.maxZ,envelope.halfWidth);
    assert.ok(mark.minZ>0 && mark.startX>=-envelope.halfLength && length>=last-1e-9);
    last=length;
  }
  assert.equal(last,2*envelope.halfLength);
});
test('unknown states and invalid frames fail closed',()=>{
  assert.throws(()=>slideFrame('toString',.5));
  for (const f of [-.1,1.1,NaN,Infinity]) assert.throws(()=>slideFrame('afterLift',f));
});
