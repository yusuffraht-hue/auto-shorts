// Reusable authored prop-state track. The exact chassis dimensions, wheels and trim never swap.
const fixed=Object.freeze({bed:.64,length:2.06,width:1.35,wheel:.39,axles:Object.freeze([-.72,.72]),wheelColor:0xe9b654,trim:0x713a73});
const clamp=(n)=>Math.max(0,Math.min(1,n));
const easing=(u)=>(u*u*(3-2*u));
export function wagonFrame(mode,u) {
 if(!Number.isFinite(u)||u<0||u>1) throw new RangeError('Frame fraction outside [0,1]');
 const result={geometry:fixed,visible:true,crestLift:0,crestVisible:false,canopyVisible:false,crates:0,cabbageInHand:false};
 switch(mode){
 case 'away': result.visible=false; break;
 case 'parade': result.crestVisible=true;result.canopyVisible=true;break;
 case 'undressing': {
   result.crestLift=easing(clamp((u-.13)/.73));
   result.crestVisible=true;
   result.canopyVisible=true;
   break;
 }
 case 'bare': break;
 case 'loading': result.crates=u<.30?0:u<.57?1:2;break;
 case 'market': result.crates=2;result.cabbageInHand=true;break;
 case 'single_sale':result.crates=1;result.cabbageInHand=true;break;
 default: throw new RangeError('Unknown wagon state');
 }
 return result;
}
