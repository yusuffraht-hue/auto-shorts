import {test} from 'node:test';
import assert from 'node:assert/strict';
import {wagonFrame} from './wagon-state.mjs';
test('the same identifiable wagon serves as float and produce stall',()=>{
 const original=wagonFrame('parade',0);
 for(const mode of ['undressing','bare','loading','market','single_sale']) {
   const v=wagonFrame(mode,.75);
   assert.equal(v.geometry,original.geometry);
   assert.ok(v.visible);
   if(v.crates) assert.equal(v.crestVisible,false);
 }
 assert.ok(Object.isFrozen(original.geometry));
 assert.equal(original.crestVisible,true);
 assert.equal(wagonFrame('market',0).crates,2);
});
test('take the crest off before loading produce',()=>{
 const a=wagonFrame('undressing',0), b=wagonFrame('undressing',.48), c=wagonFrame('undressing',1);
 assert.ok(a.crestLift===0 && b.crestLift>0 && b.crestLift<1 && c.crestLift===1);
 assert.equal(c.crates,0);
 assert.equal(wagonFrame('bare',1).crestVisible,false);
 assert.equal(wagonFrame('loading',0).crates,0);
 assert.equal(wagonFrame('loading',1).crates,2);
 assert.equal(wagonFrame('single_sale',1).cabbageInHand,true);
});
test('unknown inputs cannot silently get generic market wagon',()=>{
 assert.throws(()=>wagonFrame('generic',0));
 assert.throws(()=>wagonFrame('market',NaN));
});
