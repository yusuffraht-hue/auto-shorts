export function kingdomStage({T,box,mesh,pool,circle}) {
  const ferryEffects = new Set([
    'ferry_empty_trip','ferry_bell_lost','ferry_tired','ferry_far_wave','ferry_lamp',
    'ferry_pole_install','ferry_signal_raise','ferry_answer_signal','ferry_signal_lower','ferry_boards'
  ]);
  const ferryNear=2.22, ferryFar=-3.46, ferryLane=.64;
  function makeFerryDock(parent, x) {
    const set = new T.Group();
    set.position.x=x;
    parent.add(set);
    box(set,0x447f83,[0,-.28,-.62],[36,.55,22],true,.16);
    for(const [i,z] of [.96,.15,-.77,-1.82,-2.73,-3.48].entries())
      for(let j=0;j<8;j++) box(set,i%2?0x74a3a0:0x82b1a8,[-6.25+j*1.81+(i%3)*.27,.009,z],[.52+.28*((i+j)%4),.008,.033],true,.30);
    const trees=[];
    for(const [z,side] of [[4.18,1],[-5.61,-1]]) {
      box(set,0x68746d,[0,.04,z],[14,.64,2.92],true);
      box(set,0x8c9b7e,[0,.399,z],[13.94,.18,2.91],true);
      for(let i=0;i<8;i++){
        const x0=(i-3.6)*1.79,z0=z+side*(.58+.16*(i%3));
        box(set,0x756761,[x0,.84,z0],[.15,.85,.15],true);
        const pine=mesh(new T.ConeGeometry(1,1,5),set,0x60796f,[x0,1.52,z0],[.55,1.45,.49],.10);
        trees.push(pine);
      }
      const landing=side===1?ferryNear:ferryFar;
      for(let i=0;i<8;i++){
        const zi=landing+side*i*.22;
        box(set,i%2?0xb28871:0xb8977e,[0,.502,zi],[2.35,.115,.21],true);
      }
      for(const s of [-1,1]){
        box(set,0x8d6754,[s*1.075,.56,landing],[.16,1.18,.18],true);
        box(set,0xcbb598,[s*1.075,1.15,landing],[.20,.08,.20],true);
      }
    }
    for(const [i,x0] of [-8.6,-5.3,-2.0,1.4,4.7,8.0].entries()){
      const turn=mesh(new T.ConeGeometry(1,1,3),set,i%2?0x819997:0x768d90,[x0,1.48,-9.5-(i%2)*1.03],[2.72,2.95+(i%3)*.45,1.30],.20);
      turn.rotation.y=.53;
    }
    function pierBell(z) {
      const post=new T.Group();set.add(post);
      post.position.set(-.53,0,z);
      box(post,0x775a4f,[-.38,1.17,0],[.13,1.42,.13],true);
      box(post,0x98715a,[-.14,1.86,0],[.58,.11,.14],true);
      const bell=new T.Group();post.add(bell);
      bell.position.set(.04,1.68,.01);
      mesh(new T.ConeGeometry(.18,.30,18,1,true),bell,0xe4b376,[0,-.06,0],[1,1,1],.25);
      mesh(circle,bell,0xe4b376,[0,-.199,0],[.176,.047,.176],.22);
      mesh(pool,bell,0x8e675c,[0,-.241,0],[.055,.048,.049],.08);
      return {post,bell};
    }
    const nearBell=pierBell(ferryNear+.41), farBell=pierBell(ferryFar-.34);
    const fallingSplash=new T.Mesh(new T.RingGeometry(.35,.42,44),new T.MeshBasicMaterial({
      color:0xd0eeec,side:T.DoubleSide,transparent:true,opacity:0,depthWrite:false,
    }));
    set.add(fallingSplash);
    fallingSplash.position.set(-.34,.018,ferryFar+.03);
    fallingSplash.rotation.x=-Math.PI/2;
    // The return signal sits on the far pier, not on the moving ferry.
    const pole=new T.Group();
    pole.position.set(-.74,0,ferryFar-.40);
    set.add(pole);
    box(pole,0x775a4f,[0,1.48,0],[.109,1.99,.107],true);
    box(pole,0xd1aa6b,[0,2.49,0],[.195,.108,.181],true,.17);
    const string=box(pole,0xddc8a1,[.078,1.70,.098],[.027,1.54,.027],true,.25);
    const handhold=box(pole,0xc2a886,[.078,1.35,.095],[.09,.125,.077],true);
    const flag=new T.Group();
    pole.add(flag);
    flag.rotation.y=Math.PI;
    const cloth=Array.from({length:8},(_,i)=>box(flag,i<5?0xeb844c:0xf3ad57,[i*.104,0,0],
        [.111,.48-.22*Math.max(0,(i-3)/4),.037],true,.23));
    const boat=new T.Group();
    set.add(boat);
    box(boat,0x774d4d,[0,.216,0],[1.12,.33,1.99],true);
    box(boat,0xc39268,[0,.399,0],[1.02,.096,1.89],true);
    for(const side of [-1,1]){
      box(boat,0x9b6e59,[side*.51,.467,0],[.093,.21,1.77],true);
      box(boat,0xc5956b,[side*.49,.543,0],[.093,.045,1.70],true);
    }
    for(const side of [-1,1])
      box(boat,0x7f5554,[0,.311,side*.935],[.91,.31,.16],true);
    box(boat,0xb99a78,[0,.535,.07],[.88,.093,.31],true);
    box(boat,0x6c514d,[-.43,1.02,-.62],[.057,1.03,.056],true);
    box(boat,0x67605a,[-.43,1.42,-.62],[.15,.05,.16],true);
    box(boat,0xffbe72,[-.43,1.34,-.62],[.10,.13,.10],true,.60);
    const lanternGlow=mesh(pool,boat,0xffcf86,[-.43,1.34,-.62],[.13,.15,.13],1.02);
    const oars=[];
    for(const side of [-1,1]){
      const oar=new T.Group(); boat.add(oar);oar.position.set(side*.51,.56,.08);
      box(oar,0xa27965,[side*.32,0,0],[.83,.04,.05],true);
      box(oar,0x926750,[side*.72,0,0],[.29,.039,.16],true);
      oars.push(oar);
    }
    const pears=new T.Group();
    set.add(pears);
    box(pears,0x9b7045,[0,0,0],[.38,.19,.30],true);
    box(pears,0xcd9d65,[0,.08,0],[.41,.027,.33],true);
    for(const [i,p] of [[-.10,.05],[.095,.07],[.02,-.086]].entries()){
      mesh(pool,pears,i%2?0xeece66:0xc4ae62,[p[0],.132,p[1]],[.06,.075,.061],.12);
    }
    return {pole,string,handhold,flag,cloth,boat,oars,pears,nearBell,farBell,fallingSplash,lanternGlow};
  }

  function animateFerryDock(rig,e,u,seconds) {
    const docking=e==='ferry_signal_lower', boarding=e==='ferry_boards', answering=e==='ferry_answer_signal';
    const installing=e==='ferry_pole_install', tired=e==='ferry_tired', lost=e==='ferry_bell_lost';
    const hoist=e==='ferry_signal_raise'?T.MathUtils.smoothstep(u,.16,.72):
       answering?1:docking?1-T.MathUtils.smoothstep(u,.43,.83):0;
    const fall=lost?T.MathUtils.smoothstep(u,.22,.79):0;
    rig.farBell.post.visible=lost;
    rig.farBell.bell.visible=fall<.95;
    rig.farBell.bell.position.set(.04+.19*fall,1.68-2.04*fall,.01+.48*fall);
    rig.farBell.bell.rotation.set(fall*2.04,0,-fall*1.59);
    rig.fallingSplash.visible=fall>.68&&fall<.97;
    rig.fallingSplash.scale.setScalar(.48+fall*.72);
    rig.fallingSplash.material.opacity=.71*(1-T.MathUtils.smoothstep(fall,.74,.97));
    rig.pole.visible=['ferry_pole_install','ferry_signal_raise','ferry_answer_signal','ferry_signal_lower','ferry_boards'].includes(e);
    rig.pole.rotation.z=installing?.74*(1-T.MathUtils.smoothstep(u,.08,.81)):0;
    rig.flag.visible=!installing;
    rig.flag.position.set(.12,.85+hoist*1.30,.085);
    rig.handhold.position.y=1.47-.74*hoist;
    rig.cloth.forEach((p,i)=>{
      p.position.z=Math.sin(seconds*8-i*.67)*i*.013;
      p.rotation.y=.15*Math.sin(seconds*8-i*.67);
    });
    const progress=T.MathUtils.smoothstep(u,.08,.95);
    const travel=e==='ferry_empty_trip'?ferryNear-.85-progress*3.96:
      answering?ferryNear-.88-progress*3.80:
      docking?ferryFar+1.66-progress*.63:
      boarding||installing?ferryFar+1.03:ferryNear-.91;
    rig.boat.position.set(ferryLane,.024+.018*Math.sin(seconds*5),travel);
    rig.boat.rotation.z=.036*Math.sin(seconds*5);
    rig.boat.rotation.y=e==='ferry_empty_trip'||answering?Math.PI:0;
    rig.lanternGlow.visible=e==='ferry_lamp';
    rig.oars.forEach((o,i)=>{
      const rowing=e==='ferry_empty_trip'||answering;
      o.rotation.y=rowing?(.22+.50*Math.sin(seconds*7))*(i?1:-1):.47*(i?1:-1);
      o.rotation.z=rowing?.18*Math.cos(seconds*7)*(i?-1:1):tired?-.29*progress*(i?-1:1):0;
    });
    rig.pears.visible=false;
    return hoist;
  }


  return {
    matches: effect=>ferryEffects.has(effect),
    create({moving,focusX,shot}) {
      const ferryDock=makeFerryDock(moving,focusX);
      let raised=0;
      return {
        frame(u,seconds){raised=animateFerryDock(ferryDock,shot.effect,u,seconds);},
        actor(actor,index,u,seconds) {
          if (ferryDock) {
            const e=shot.effect;
            actor.root.scale.setScalar(.65);
            if(['ferry_empty_trip','ferry_answer_signal','ferry_tired'].includes(e)||
                  (e==='ferry_boards'&&index===1)||(e==='ferry_signal_lower'&&index===1)){
              actor.root.position.set(focusX+ferryLane-(e==='ferry_boards'?.25:0),.43+ferryDock.boat.position.y,
                ferryDock.boat.position.z+(e==='ferry_boards'?.52:.06));
              const rowing=e==='ferry_empty_trip'||e==='ferry_answer_signal';
              actor.root.rotation.y=rowing?2.80:2.55;
              actor.rig.position.y=.022*Math.sin(seconds*4);
              if(e==='ferry_tired'){
                const slump=T.MathUtils.smoothstep(u,.22,.71);
                actor.rig.rotation.x=.26*slump;
                actor.head.rotation.x=.17+.31*slump;
                actor.arms[0].rotation.set(-.76+.67*slump,0,.15);
                actor.arms[1].rotation.set(-.65+.55*slump,0,-.18);
              } else {
                actor.arms[0].rotation.set(-.95-.22*Math.sin(seconds*7),0,.43);
                actor.arms[1].rotation.set(-.95-.22*Math.sin(seconds*7),0,-.43);
              }
            } else if(e==='ferry_signal_raise'||e==='ferry_signal_lower') {
              actor.root.position.set(focusX-.24,.559,ferryFar-.73);
              actor.root.rotation.y=-.60;
              const hand = actor.arms[0];
              const hook = ferryDock.handhold.getWorldPosition(new T.Vector3());
              hand.parent.worldToLocal(hook);
              hand.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),hook.sub(hand.position).normalize());
              actor.head.rotation.x=-.18-.33*raised;
            } else if(e==='ferry_far_wave') {
              if (index===0){
                actor.root.position.set(focusX-.04,.555,ferryFar-.82);
                actor.root.rotation.y=.20;
                actor.arms[0].rotation.set(-2.22,0,1.01+.27*Math.sin(seconds*8));
              } else {
                actor.root.position.set(focusX+.59,.555,ferryNear+.33);
                actor.root.rotation.y=2.91;
                actor.head.rotation.y=.24*Math.sin(seconds*2.1);
              }
            } else if(e==='ferry_lamp'){
              actor.root.position.set(focusX+(index?.75:-.68),.555,ferryNear+(index?.56:.38));
              actor.root.rotation.y=index?2.87:2.45;
              actor.head.rotation.x=-.24;
              if(!index){
                const arm=actor.arms[1], lamp=ferryDock.lanternGlow.getWorldPosition(new T.Vector3());
                arm.parent.worldToLocal(lamp);
                arm.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),lamp.sub(arm.position).normalize());
              }
            } else if(e==='ferry_pole_install'){
              actor.root.position.set(focusX-.25+index*.82,.555,ferryFar-.58-index*.25);
              actor.root.rotation.y=-.57;
              const hand=actor.arms[0], aim=ferryDock.pole.localToWorld(new T.Vector3(0,1.29-index*.26,.07));
              hand.parent.worldToLocal(aim);
              hand.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),aim.sub(hand.position).normalize());
            } else if(e==='ferry_boards') {
              const step=T.MathUtils.smoothstep(u,.12,.89);
              const gait=Math.sin(step*5*Math.PI);
              actor.root.position.set(focusX+ferryLane+.24,.55-.08*step,ferryFar-.72+step*1.29);
              actor.root.rotation.y=.18;
              actor.rig.position.y=.063*Math.abs(gait);
              actor.legs[0].rotation.x=.47*gait;
              actor.legs[1].rotation.x=-actor.legs[0].rotation.x;
              actor.arms[0].rotation.x=-.99;
              ferryDock.pears.visible=true;
              const carry=actor.arms[0].localToWorld(new T.Vector3(0,-.54,.04));
              ferryDock.pears.parent.worldToLocal(carry);
              ferryDock.pears.position.copy(carry);
              ferryDock.pears.rotation.y=.18;
            }
          }
        },
        camera(camera,u) {
          if(ferryDock){
            const e=shot.effect;
            if(e==='ferry_signal_raise'||e==='ferry_pole_install'){
              camera.position.set(focusX+.23,3.10,2.21-u*.26);
              camera.lookAt(focusX-.63,1.50,ferryFar-.42);
            } else if(e==='ferry_boards'||e==='ferry_signal_lower'){
              camera.position.set(focusX+4.12,3.32,1.86-u*.24);
              camera.lookAt(focusX+.62,.88,ferryFar+.27);
            } else if(e==='ferry_bell_lost'){
              camera.position.set(focusX-.09,2.63,1.65-u*.26);
              camera.lookAt(focusX-.64,1.13,ferryFar);
            } else if(e==='ferry_far_wave'){
              camera.position.set(focusX+1.14,3.00,4.91-u*.21);
              camera.lookAt(focusX+.27,1.29,-.42);
            } else if(e==='ferry_lamp'){
              camera.position.set(focusX+.28,3.13,7.30-u*.20);
              camera.lookAt(focusX+.07,1.27,1.76);
            } else if(e==='ferry_tired'){
              camera.position.set(focusX+2.97,2.56,5.29-u*.39);
              camera.lookAt(focusX+.28,.97,1.53);
            } else {
              camera.position.set(focusX+3.90,5.08,6.97);
              camera.lookAt(focusX+.30,.58,ferryDock.boat.position.z*.74);
            }
          }
        }
      };
    }
  };
}
