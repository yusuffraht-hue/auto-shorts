import {wagonFrame} from './wagon-state.mjs';
const settings={
 king_market_hook:'market', king_market_empty:'parade', king_market_parade:'parade',
 king_market_crest:'undressing', king_market_offer:'bare', king_market_fill:'loading',
 king_market_sale:'market', king_market_last:'single_sale',
 king_market_bank:'away', king_market_gate:'away',
};
export function marketStage({T,box,mesh,pool,circle}){
  function veg(parent,x,y,z,s=.17) {
    const g=new T.Group();parent.add(g);g.position.set(x,y,z);
    mesh(pool,g,0x649642,[0,.05,0],[s,s*.77,s],.12);
    for(const a of [0,2.1,4.2]) {
      const leaf=mesh(pool,g,0x9cb459,[.38*s*Math.cos(a),.091,.38*s*Math.sin(a)],[s*.62,s*.38,s*.46],.14);
      leaf.rotation.y=a;
    }
    return g;
  }
  function departureBoard(parent) {
    const cv=document.createElement('canvas');cv.width=512;cv.height=192;
    const cx=cv.getContext('2d');cx.fillStyle='#233744';cx.fillRect(0,0,512,192);
    cx.strokeStyle='#f4cc7d';cx.lineWidth=13;cx.strokeRect(7,7,498,178);
    cx.fillStyle='#fff1c7';cx.textAlign='center';cx.textBaseline='middle';
    cx.font='bold 56px sans-serif';cx.fillText('BUYERS LEAVE',256,61);
    cx.font='bold 82px sans-serif';cx.fillText('NOON',256,134);
    const tex=new T.CanvasTexture(cv);tex.colorSpace=T.SRGBColorSpace;
    const sign=new T.Mesh(new T.PlaneGeometry(1.49,.559),
      new T.MeshBasicMaterial({map:tex,toneMapped:false}));
    sign.position.set(.00,3.28,-.723);parent.add(sign);
  }
  function makeProp(parent) {
    const frame=wagonFrame('parade',0), c=frame.geometry;
    const wagon=new T.Group();parent.add(wagon);
    box(wagon,0x967143,[0,c.bed-.067,0],[c.length,.134,c.width],true,.14);
    box(wagon,c.trim,[0,c.bed-.09,.678],[c.length,.157,.077],true,.08);
    box(wagon,0xf1c767,[0,c.bed-.033,.724],[c.length*.94,.053,.023],true,.18);
    for(const x of c.axles) for(const sign of [-1,1]) {
      const wheel=new T.Group();wagon.add(wheel);wheel.position.set(x,c.wheel,sign*.76);
      const disc=mesh(circle,wheel,0x49354e,[0,0,0],[c.wheel,.115,c.wheel],.05);
      disc.rotation.x=Math.PI/2;
      mesh(new T.TorusGeometry(c.wheel-.048,.055,9,30),wheel,c.wheelColor,[0,0,sign*.078],[1,1,1],.16);
      for(let i=0;i<7;i++)
        box(wheel,c.wheelColor,[0,0,sign*.085],[.05,(c.wheel-.043)*1.82,.026],true,.08).rotation.z=i*Math.PI/7;
      mesh(pool,wheel,0xffdc83,[0,0,sign*.124],[.076,.075,.045],.22);
    }
    box(wagon,0x6f4931,[-1.33,.64,-.39],[.83,.067,.07],true).rotation.z=-.07;
    box(wagon,0x6f4931,[-1.33,.64,.39],[.83,.067,.07],true).rotation.z=-.07;
    const marquee=new T.Group();wagon.add(marquee);
    for(const x of [-.91,.91]) {
      box(marquee,0xcb984f,[x,1.23,-.49],[.07,1.2,.07],true,.1);
      box(marquee,0xcb984f,[x,1.23,.49],[.07,1.2,.07],true,.1);
    }
    box(marquee,0x8a4d85,[0,1.85,0],[2.08,.12,1.17],true,.08);
    box(marquee,0xddaa6c,[0,1.80,.58],[2.03,.045,.047],true,.18);
    const crest=new T.Group();wagon.add(crest);
    box(crest,0xf6cd63,[0,.012,0],[.43,.085,.075],true,.2);
    for(let i=-1;i<=1;i++){
      box(crest,0xe9b654,[i*.144,.103,0],[.092,.167+(.05*(1-Math.abs(i))),.068],true,.12);
      mesh(pool,crest,0xffdf92,[i*.145,.201+(.025*(1-Math.abs(i))),0],[.049,.047,.039],.27);
    }
    const crates=[], contents=[];
    for (const x of [-.47,.45]) {
      const cr=new T.Group();wagon.add(cr);cr.position.set(x,.65,0);
      box(cr,0x93683c,[0,.074,0],[.80,.151,1.02],true);
      box(cr,0xce9b59,[0,.155,.486],[.82,.136,.093],true,.06);
      const stack=[];
      for(const row of [-.25,.05,.31])for(const k of [-.23,.05,.27])stack.push(veg(cr,k,.19,row));
      contents.push(stack);
      crates.push(cr);
    }
    return {wagon,marquee,crest,crates,contents};
  }
  return {
    matches:e=>Object.hasOwn(settings,e),
    create({moving,focusX,shot,actors}){
      const mode=settings[shot.effect];
      const room=new T.Group();room.position.x=focusX;moving.add(room);
      box(room,0xab917d,[0,-.115,-.5],[8,.21,6.7],true);
      const back=new T.Group();room.add(back);
      box(back,0xe1c9a3,[0,1.84,-2.10],[7.7,3.66,.20],true);
      box(back,0xb98773,[0,.37,-1.99],[7.5,.54,.08],true,.07);
      for(const i of [-2,-1,0,1,2]){
        const x=i*1.23;
        box(back,0x7b9392,[x,1.48,-1.984],[.51,.90,.061],true);
        box(back,0x4c7180,[x,1.51,-1.942],[.38,.79,.071],true);
        box(back,0xbd8b76,[x,1.96,-1.91],[.63,.079,.12],true);
      }
      const rig=makeProp(room);
      const bank=shot.effect==='king_market_bank', gate=shot.effect==='king_market_gate';
      const takingCrest=shot.effect==='king_market_crest', loading=shot.effect==='king_market_fill';
      const offered=shot.effect==='king_market_offer', last=shot.effect==='king_market_last';
      const buyers=["king_market_hook","king_market_sale","king_market_last"].includes(shot.effect);
      const sales=veg(room,0,0,0,.20), lastCoin=mesh(circle,room,0xffc67b,[0,0,0],[.065,.029,.065],.45);
      const clamp=(u,a=.08,b=.86)=>T.MathUtils.smoothstep(u,a,b);
      const vec=(x,y,z)=>new T.Vector3(x,y,z);
      const grip=(a,i)=>room.worldToLocal(a.arms[i].localToWorld(vec(0,-.443,.063)));
      const aim=(a,i,target)=>{
        const direction=a.rig.worldToLocal(room.localToWorld(target.clone())).sub(a.arms[i].position).normalize();
        a.arms[i].quaternion.setFromUnitVectors(vec(0,-1,0),direction);
      };
      const emptyStalls=[];
      if(shot.effect==='king_market_empty') for(const x of [-1.75,1.75]){
        const stand=new T.Group();room.add(stand);stand.position.set(x,0,-.49);
        box(stand,0x8e6250,[0,.81,0],[.91,.106,.79],true);
        for(const k of [-.34,.34])box(stand,0x715443,[k,.41,0],[.105,.76,.61],true);
        for(const k of [-.32,.32])box(stand,0xaa795b,[k,1.36,-.27],[.068,1.08,.068],true);
        box(stand,0x68857b,[0,1.91,-.10],[.94,.103,.71],true);
        emptyStalls.push(stand);
      }
      const banners=[];
      if(shot.effect==='king_market_parade'||takingCrest)for(const x of [-1.72,1.72]) {
        const flag=box(room,0x85417c,[x,2.08,.40],[.33,.68,.025],true,.12);
        box(room,0xa46e50,[x,1.26,.41],[.055,2.53,.055],true);
        banners.push(flag);
      }
      const water=[],gatePair=[],bundles=[];
      if(bank) {
        back.visible=false;
        box(room,0x80925e,[0,-.017,-2.69],[6.55,.14,1.65],true,.14);
        box(room,0x6e9459,[0,-.014,1.24],[6.3,.15,2.23],true,.12);
        box(room,0x419fbb,[0,.064,-1.07],[6.4,.041,1.777],true,.23);
        for(const x of [-1.97,-1.15,.02,1.15,2.04]) {
          if(Math.abs(x)>.25)box(room,0x886344,[x,.24,-.03],[1.1,.44,.57],true);
        }
        for(let i=0;i<9;i++) water.push(box(room,0x75b5c0,[(i%3-1)*.16,.091,-.05],[.13,.031,.32],true,.22));
        for(let i=0;i<3;i++)bundles.push(box(room,0xb59363,[.08+i*.15,.03,.48],[.26,.139,.32],true));
        for(let i=0;i<9;i++)veg(room,(i%3-1)*.36,.035,1.48+Math.floor(i/3)*.44,.11);
      }
      if(gate) {
        departureBoard(room);
        box(room,0x486b83,[0,1.37,-1.85],[4.27,3.14,.18],true);
        for(const x of [-1.17,1.17])box(room,0x8e846d,[x,1.58,-.83],[.25,3.19,.29],true);
        box(room,0xb3956d,[0,2.93,-.83],[2.71,.24,.24],true,.1);
        for(const sign of [-1,1]){
          const panel=new T.Group();room.add(panel);panel.position.set(sign*1.02,.02,-.68);
          box(panel,0x754e3d,[sign*-.47,1.24,0],[.95,2.44,.18],true);
          for(let i=0;i<4;i++)box(panel,0x9a7556,[sign*(-.11-i*.237),1.24,.109],[.024,2.33,.028],true);
          box(panel,0xe3b66c,[-sign*.63,1.25,.154],[.30,.109,.038],true,.13);
          gatePair.push(panel);
        }
        for(const x of [-.49,.41]){
          box(room,0xa7794c,[x,.38,-1.22],[.70,.37,.49],true,.10);
          box(room,0xc7945e,[x,.56,-1.22],[.72,.11,.51],true,.14);
          for(let i=0;i<3;i++)veg(room,x-.21+i*.21,.65,-1.21,.13);
        }
      }
      const secondCrates=loading?rig.crates.map(c=>c.position.clone()):[];
      return {
        frame(u){
          const f=wagonFrame(mode,u);
          rig.wagon.visible=f.visible;
          rig.marquee.visible=f.canopyVisible;
          for(const [i,banner] of banners.entries())banner.rotation.y=.08*Math.sin(u*9+i);
          if(bank) {
            const packed=clamp(u,.17,.85);
            for(const [i,w] of water.entries()){
              const q=(u*1.67+i*.216)%1;
              w.position.z=-.366+q*1.21*(1-.83*packed);
              w.position.y=.088;
              w.visible=i/9>packed*.90;
            }
            bundles[0].position.z=.64-.68*packed;
            bundles[0].position.y=.105+.085*packed;
            bundles[1].position.set(-.15,.115,-.03);
            bundles[2].position.set(.37,.102,.04);
          }
          if(gate)gatePair.forEach((p,i)=>p.rotation.y=(i===0?1:-1)*1.35*(1-clamp(u,.06,.80)));
          lastCoin.visible=false;
          rig.crest.visible=f.crestVisible;
          rig.crest.position.set(.0+f.crestLift*.80,1.84+f.crestLift*.21,.64+.18*f.crestLift);
          rig.crest.rotation.z=.68*f.crestLift;
          rig.crates.forEach((cr,i)=>cr.visible=loading?true:i<f.crates);
          rig.contents.flat().forEach((veg,i)=>veg.visible=!last||i===7&&u<.35);
          sales.visible=buyers;
        },
        actor(a,i,u){
          const tilt=bank?.19:0;
          let x=0,z=.28;
          if(bank){x=i?1.02:-1.07;z=.21;}
          else if(gate){x=-.93;z=-1.17;}
          else if(takingCrest){x=-.63;z=.54;}
          else if(offered){x=[-1.32,-1.28,.87][i];z=[1.16,-.15,-.42][i];}
          else if(loading){x=i?.84:-.70;z=-.50;}
          else if(buyers){x=i?.78:-.67;z=i?.64:-.43;}
          else {x=-.82;z=.62;}
          a.root.position.set(focusX+x,.023,z);
          a.root.rotation.y=gate?.58:bank?-.08:buyers&&i?-.40:.05;
          a.rig.position.set(0,0,0);
          a.head.rotation.set(bank?.32:.07, i?-.39:.38,0);
          a.rig.rotation.x=tilt;
          a.legs[0].rotation.set(0,0,0);
          a.legs[1].rotation.set(0,0,0);
          a.arms.forEach(a=>a.rotation.set(0,0,0));
          if(takingCrest)aim(a,1,vec(.0,1.84-.53*clamp(u,.32,.90),.67+.25*clamp(u,.20,.59)));
          else if(offered)aim(a,i?1:0,vec(i===2?.71:-1.5,.83,i?.40:.45));
          else if(loading)aim(a,i?0:1,vec(i?.42:-.49,.98,.08));
          else if(buyers)aim(a,i?0:1,vec(.05,1.18,.36));
          else if(bank)aim(a,i?0:1,bundles[0].position.clone().add(vec(0,.13,0)));
        },
        afterActors(u){
          if(takingCrest&&actors[0]&&u>.17){
            const t=clamp(u,.17,.54);
            rig.crest.position.lerp(grip(actors[0],1).add(vec(.064,.048,.077)),t);
          }
          if(loading)rig.crates.forEach((c,i)=>{
            if(!actors[i])return;
            const g=grip(actors[i],i?0:1).add(vec(0,-.15,.10));
            c.position.copy(g.lerp(secondCrates[i],clamp(u,i?.36:.14,i?.76:.50)));
          });
          if(buyers&&actors.length===2){
            const from=grip(actors[0],1), to=grip(actors[1],0);
            const seller=last?to.clone():from.clone(), customer=last?from.clone():to.clone();
            if(last&&u<.35)sales.visible=false;
            sales.position.copy(seller.clone().lerp(customer,clamp(u,.35,.66)).add(vec(0,.06,.04)));
            lastCoin.visible=u>.20&&u<.91;
            lastCoin.position.copy(customer.lerp(seller,clamp(u,.22,.48)).add(vec(.05,.04,.16)));
          }
        },
        camera(camera){
          if(bank){camera.position.set(focusX-.36,6.12,4.01);camera.lookAt(focusX,.27,-.04);}
          else if(gate){camera.position.set(focusX+.25,2.89,6.34);camera.lookAt(focusX,1.76,-.65);}
          else if(takingCrest){camera.position.set(focusX+.56,3.50,5.16);camera.lookAt(focusX+.03,1.52,.42);}
          else {
            camera.position.set(focusX+.71,2.73,shot.effect==='king_market_empty'?7.35:6.15);
            camera.lookAt(focusX,1.18,.10);
          }
        }
      };
    }
  };
}
