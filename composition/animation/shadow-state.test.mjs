import {test} from 'node:test';
import assert from 'node:assert/strict';
import {shadowFrame} from './shadow-state.mjs';
test('a fixed gate shadow does not move when the gate opens',()=>{
 const a=shadowFrame('gate_hook',0), b=shadowFrame('gate_hook',1);
 assert.ok(a.gateShadowPinned && b.gateShadowPinned && b.gateTurn-a.gateTurn>1.4);
 assert.equal(shadowFrame('gate_hook',.33).gateTurn,b.gateTurn);
});
test('shadow remains until touch then replays and disappears once',()=>{
 const before=shadowFrame('hold_back',1), touch=shadowFrame('choose_touch',1), run=shadowFrame('replay_run',1);
 assert.equal(before.dad.steps,0);assert.equal(before.contact,false);assert.equal(touch.contact,true);
 assert.equal(run.dad.steps,3);
 assert.equal(shadowFrame('replay_lift',0).dad.x,run.dad.x);
 assert.equal(shadowFrame('shadow_gone',0).dad.floorKiteRise,shadowFrame('replay_lift',1).dad.floorKiteRise);
 assert.equal(shadowFrame('shadow_gone',1).dad.weight,0);
 assert.equal(shadowFrame('real_kite',1).dad.weight,0);
});
test('the boy’s real flight echoes the shadow, without replaying Dad',()=>{
 const a=shadowFrame('brother_falls',1), b=shadowFrame('real_kite',1);
 assert.equal(a.kiteHeight,0);assert.equal(b.realSteps,3);
 assert.ok(b.kiteHeight>2 && b.dad.weight===0);
 assert.throws(()=>shadowFrame('generic',.5));
});
