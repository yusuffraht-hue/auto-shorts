const effects=new Set(['letters_take_bag','letters_return_bag','letters_deliver','letters_hesitate']);
export function letterActors({T,box,mesh,circle}) {
  const v=(x,y,z)=>new T.Vector3(x,y,z);
  function bag(parent,blue){
    const b=new T.Group();parent.add(b);
    box(b,blue?0x266967:0x683c29,[0,-.30,0],[.62,.46,.30],true,.08);
    box(b,blue?0x3d8f83:0xa06746,[0,-.22,.153],[.61,.22,.06],true);
    box(b,0xffc16a,[0,-.32,.198],[.115,.104,.023],true,.22);
    for(const sign of [-1,1]) box(b,blue?0x28635b:0x633d2d,[sign*.135,-.048,0],[.054,.128,.089],true);
    box(b,blue?0x28635b:0x633d2d,[0,.001,0],[.30,.058,.087],true);
    if(blue) for(let i=0;i<3;i++) {
      const e=box(b,0xffefc6,[-.06+i*.075,-.098,-.143-i*.022],[.242,.208,.024],true,.15);
      e.rotation.z=.17-i*.14;
      box(b,0xa34b45,[.02+i*.075,-.021,-.129-i*.022],[.030,.026,.01],true,.12);
    }
    return b;
  }
  return {
    matches:e=>effects.has(e),
    create({moving,focusX,shot,actors}){
      if(actors.length!==2)throw new Error('The route handoff needs two actors');
      const finishing=shot.effect==='letters_deliver';
      const taking=shot.effect==='letters_take_bag';
      const pause=shot.effect==='letters_hesitate';
      const room=new T.Group();room.position.x=focusX;moving.add(room);
      box(room,0x8d7267,[0,-.13,-.5],[6.2,.25,5.15],true);
      box(room,0x3d4e67,[0,-.134,-3.95],[5.9,.25,2.55],true);
      for(const [x,w] of [[-2.20,2.20],[1.83,2.61]]) {
        box(room,0x566a73,[x,1.67,-2.12],[w,3.38,.16],true);
        box(room,0x80948c,[x,.47,-2.016],[w,.83,.053],true);
      }
      for(const x of [-1.08,.49]) box(room,0xb2825e,[x,1.35,-2.04],[.15,2.70,.21],true);
      box(room,0xb2825e,[-.29,2.76,-2.04],[1.73,.167,.21],true);
      box(room,0xb39b83,[-.29,.03,-2.07],[1.50,.07,.34],true);
      box(room,0x526278,[-.30,1.45,-3.95],[4.38,2.9,.12],true);
      for(const x of [.99,1.48,1.97]) {
        box(room,0x84664f,[x,1.47,-1.99],[.385,.30,.085],true);
        box(room,0xc6b18a,[x,1.56,-1.935],[.25,.114,.025],true);
      }
      const rain=Array.from({length:45},(_,i)=>box(room,0xabd4ed,[-1.0+(i%9)*.17,0,-2.38-(i%6)*.213],[.015,.14+(i%3)*.04,.015],false,.35));
      const brown=bag(moving,false), teal=bag(moving,true);
      teal.visible=finishing;
      function grip(actor,i){return actor.arms[i].localToWorld(v(0,-.44,.05));}
      return {
        frame(u,seconds){
          rain.forEach((drop,i)=>{
            drop.position.y=2.56*((1+(i*.293-seconds*(.79+(i%3)*.08))%1)%1);
            drop.rotation.z=-.17;
          });
        },
        actor(a,index,u,seconds){
          const walk=finishing&&!index?T.MathUtils.smoothstep(u,.10,.95):0;
          const x=index?.87:-.77+.47*walk;
          a.root.position.set(focusX+x,.023,(index?.08:.06)-walk*2.73);
          a.root.rotation.y=finishing&&!index?-.14-2.88*T.MathUtils.smoothstep(u,.03,.29):0;
          a.rig.position.y=walk>0?.046*Math.abs(Math.sin(seconds*13)):0;
          a.head.rotation.set(pause&&!index?.09+.21*u:.13,index?-.39:.42,0);
          for(const arm of a.arms)arm.rotation.set(-.02,0,0);
          a.legs[0].rotation.x=finishing&&!index?.56*Math.sin(seconds*13):0;
          a.legs[1].rotation.x=-a.legs[0].rotation.x;
          if(!finishing){
            const reaches=pause?0:T.MathUtils.smoothstep(u,.05,.45)*(1-T.MathUtils.smoothstep(u,.60,.94));
            const own = index===0 ? taking : !taking;
            const share=.43*reaches+.10*(own?1:0);
            const direction=v((index?-1:1)*(.10+share),-.82+.29*reaches,.28+.29*reaches).normalize();
            a.arms[index?0:1].quaternion.setFromUnitVectors(v(0,-1,0),direction);
          } else if(!index) {
            a.head.rotation.y=0;
            a.arms[1].rotation.x=-.29;
            a.arms[1].rotation.z=.12;
          }
        },
        afterActors(u){
          const a=grip(actors[0],1), b=grip(actors[1],0);
          if(finishing){
            brown.position.copy(b);
            teal.position.copy(a);
            teal.rotation.y=actors[0].root.rotation.y;
          } else if(pause) {
            brown.position.copy(a);
          } else {
            const handover=T.MathUtils.smoothstep(u,.38,.57);
            brown.position.copy(taking?b.lerp(a,handover):a.lerp(b,handover));
          }
        },
        camera(camera,u){
          const finalShift=finishing?T.MathUtils.smoothstep(u,.27,.90):0;
          camera.position.set(focusX+(pause?-.72:.28),pause?2.19:2.61,(pause?5.26:6.40)-.37*finalShift);
          camera.lookAt(focusX-.01-.20*finalShift,1.16,-.07-.74*finalShift);
        }
      };
    }
  };
}
