// Coordinates in authored path space, independent of common renderer lighting.
const clamp=n=>Math.min(1,Math.max(0,n));
const ease=u=>u*u*(3-2*u);
const phases=Object.freeze([
 'gate_hook','one_replay','father_shadow','brother_falls','hold_back','choose_touch','replay_run','replay_lift','shadow_gone','real_kite'
]);
const origin=Object.freeze({x:0,z:.10});
export function shadowFrame(cue,u) {
 if(!phases.includes(cue)||!Number.isFinite(u)||u<0||u>1)throw new RangeError('Unsupported shadow state or frame');
 const dad={...origin,weight:0,steps:0,arm:0,floorKiteRise:0};
 const result={gateTurn:0,gateShadowPinned:false,stoolOpacity:0,stoolTilt:0,
  dad,contact:false,kite:'hidden',kiteHeight:0,realSteps:0};
 const smooth=(a,b)=>ease(clamp((u-a)/(b-a)));
 if(cue==='gate_hook'){result.gateTurn=.1+1.45*smooth(.015,.31); result.gateShadowPinned=true; }
 if(cue==='one_replay'){result.stoolTilt=.72*smooth(.20,.64);result.stoolOpacity=1-smooth(.55,.94);}
 if(['father_shadow','brother_falls','hold_back','choose_touch','replay_run','replay_lift','shadow_gone'].includes(cue))dad.weight=1;
 if(cue==='choose_touch')result.contact=u>=.49;
 if(cue==='replay_run'){dad.steps=3*smooth(.09,.92);dad.x=origin.x+.92*dad.steps/3;dad.arm=.35*dad.steps/3;}
 if(cue==='replay_lift'||cue==='shadow_gone'){
   dad.steps=3;dad.x=origin.x+.92;
   dad.arm=cue==='shadow_gone'?.78:.35+.43*smooth(.13,.77);
   dad.floorKiteRise=cue==='shadow_gone'?.87:.87*smooth(.23,.86);
 }
 if(cue==='shadow_gone')dad.weight=1-smooth(.13,.82);
 if(cue==='brother_falls'){result.kite='real';result.kiteHeight=.84*(1-smooth(.10,.75));}
 if(cue==='real_kite'){result.kite='real';result.kiteHeight=.14+2.52*smooth(.27,.89);result.realSteps=3*smooth(.06,.86);}
 return result;
}
