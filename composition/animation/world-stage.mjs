export function worldStage({T,box,mesh,pool,circle}) {
  const bridgeMapStates=new Set([
    'bridge_rule_reveal','bridge_exchange_diagram','bridge_choice_pause','draw_island_bridge'
  ]);
  function makeBridgeExchange(parent, x, showPencil) {
    const root = new T.Group();
    parent.add(root);
    root.position.set(x,0,0);
    box(root,0x283948,[0,.21,0],[4.9,.39,5.6],true);
    box(root,0x26698a,[0,.425,0],[4.63,.08,5.27],true,.22);
    for (const [z,dx] of [[-.98,.10],[-.65,-.18],[-.30,.02],[.05,.19],[.39,-.25],[.74,.10]]) {
      for (const side of [-1,1])
        box(root,0x5dacc2,[side*1.67+dx,.475,z],[.34,.015,.039],true,.31);
    }
    box(root,0x6b8a6c,[0,.55,1.78],[4.39,.23,1.48],true);
    box(root,0xc9b18b,[0,.674,1.20],[3.93,.046,.25],true);
    box(root,0x8d8c66,[-1.12,.54,-1.80],[1.92,.24,1.50],true);
    box(root,0x7e9e65,[1.12,.54,-1.80],[1.90,.24,1.49],true);
    box(root,0xcaa880,[-1.14,1.025,-1.88],[.71,.72,.62],true);
    box(root,0xa44e46,[-1.14,1.43,-1.88],[.88,.17,.80],true);
    for (const dx of [-.18,.18])
      box(root,0xffd784,[-1.14+dx,1.16,-1.54],[.17,.22,.038],true,.72);
    // Island silhouettes are original map pieces, not the stage's full-size cast.
    for (const [x0,z,c] of [[.90,-1.65,0xf3c86f],[1.22,-1.55,0xaeabe3],[1.53,-1.73,0xe8866b]]) {
      box(root,c,[x0,.82,z],[.16,.25,.14],true);
      box(root,0xf7d9a8,[x0,1.00,z],[.17,.16,.15],true);
    }
    const old = [], next = [];
    for (let i=0;i<8;i++) {
      const z=.99-i*.315;
      const kink=(i<=3 ? i : 7-i)*.087;
      const tile=box(root,0xdc8e4f,[-1.14-kink,.727,z],[.67,.112,.28],true,.20);
      tile.rotation.y=i<4 ? -.23 : .23;
      old.push({tile,x:-1.14-kink,z,yaw:tile.rotation.y});
      const panel=box(root,0x70e4c7,[1.12,.72,z],[.69,.112,.28],true,.36);
      next.push({tile:panel,z});
    }
    const ink=box(root,0xc5fff0,[1.12,.495,1.00],[.035,.019,.02],true,.92);
    const pencil=new T.Group();
    const inkwell=new T.Group();
    if (showPencil) {
      root.add(pencil,inkwell);
      // The nib is the group origin so the ink endpoint follows it exactly.
      const nib=mesh(new T.ConeGeometry(.094,.28,6),pencil,0xc39168,[0,.145,0],[1,1,1],.17);
      nib.rotation.z=Math.PI;
      mesh(new T.ConeGeometry(.035,.10,6),pencil,0x5db3af,[0,.05,0],[1,1,1],.27).rotation.z=Math.PI;
      box(pencil,0xe6ae5b,[0,.645,0],[.177,.79,.16],true,.22);
      box(pencil,0xf8e1a0,[0,.645,.081],[.062,.77,.014],true,.18);
      box(pencil,0x8b9caf,[0,1.052,0],[.184,.102,.17],true);
      box(pencil,0xe47d88,[0,1.148,0],[.175,.116,.17],true);
      box(pencil,0x59386d,[.062,.68,-.09],[.29,.32,.21],true);
      box(pencil,0xc89870,[.046,.48,-.03],[.27,.16,.24],true);
      box(pencil,0xc89870,[-.106,.55,.047],[.21,.29,.13],true).rotation.z=-.19;
      inkwell.position.set(-.47,.68,1.66);
      mesh(circle,inkwell,0x738b96,[0,.085,0],[.21,.16,.21]);
      mesh(circle,inkwell,0x314c60,[0,.185,0],[.18,.091,.18]);
    }
    const pigment=mesh(circle,inkwell,0x85f1d4,[0,.235,0],[.131,.007,.131],.58);
    return {old,next,ink,pencil,pigment};
  }

  const bridgeLandscapeStates = new Set([
    'old_bridge_home','flood_island','rising_steps','old_bridge_folds','new_bridge_crossing','home_isolated'
  ]);
  const bridgeHomeX=-1.70, bridgeIslandX=1.62, bridgeShoreZ=2.37;
  function makeBridgeLandscape(parent, x) {
    const root = new T.Group();
    root.position.x=x;
    parent.add(root);
    const water=new T.Group();
    root.add(water);
    box(water,0x2a799a,[0,-.31,-.35],[22,.55,15],true,.19);
    const ripples=[];
    for (let i=0;i<34;i++) {
      const x0=(i%6)*1.34-3.28+(i%2)*.18, z0=(i%13)*.47-2.90;
      ripples.push({mesh:box(water,i%3?0x5baec3:0x9bd6d3,[x0,-.027,z0],
        [.25+(i%4)*.17,.013,.027],true,.47), x0,z0});
    }
    const terrain=(cx,cz,width,depth,top,color)=>{
      box(root,0x686c63,[cx,top-.46,cz],[width,.87,depth],true);
      box(root,color,[cx,top-.10,cz],[width-.11,.21,depth-.10],true);
    };
    terrain(0,3.84,8.7,2.95,.80,0x78996f);
    terrain(bridgeHomeX,-2.64,2.84,2.22,.80,0x86a16b);
    terrain(bridgeIslandX,-2.77,2.28,1.69,.77,0x718583);
    for (let i=0;i<4;i++) {
      const h=.28+i*.164;
      box(root,i%2?0x98a7a0:0x899d97,[bridgeIslandX,h-.28,-1.32-i*.36],[1.53,.56,.43],true);
    }
    const home = new T.Group();
    home.position.y=.47;
    root.add(home);
    box(home,0xc99170,[bridgeHomeX,.92,-2.74],[1.36,1.19,1.27],true);
    box(home,0xa55353,[bridgeHomeX,1.572,-2.74],[1.62,.21,1.48],true);
    box(home,0x724544,[bridgeHomeX+.38,.65,-2.08],[.27,.60,.045],true);
    box(home,0x844749,[bridgeHomeX-.22,1.14,-2.074],[.57,.49,.074],true);
    box(home,0xffc880,[bridgeHomeX-.22,1.14,-2.029],[.48,.40,.043],true,1.12);
    box(home,0x985649,[bridgeHomeX-.22,1.14,-1.999],[.046,.42,.018],true);
    box(home,0x9e6450,[bridgeHomeX-.22,1.14,-1.996],[.49,.043,.018],true);
    const treeX=bridgeHomeX-.90;
    box(home,0x855443,[treeX,.88,-1.96],[.18,1.11,.19],true);
    mesh(pool,home,0x5b8657,[treeX,1.49,-1.96],[.66,.60,.63]);
    for (const [dx,dy,dz] of [[.27,.08,.21],[-.25,-.14,.11],[.09,-.04,.30]])
      mesh(pool,home,0xd7654d,[treeX+dx,1.48+dy,-1.96+dz],[.09,.10,.094],.19);
    const old=[], next=[];
    for(let i=0;i<12;i++) {
      const z=2.42-i*.36;
      const kink=Math.sin(Math.PI*i/11)*.42;
      const panel=new T.Group();
      root.add(panel);
      box(panel,0xbf7c50,[0,0,0],[1.09,.094,.393],true,.09);
      if (i%2===0) {
        for (const side of [-1,1]) {
          box(panel,0x805040,[side*.48,.18,0],[.073,.36,.083],true);
          box(panel,0xd4945d,[side*.48,.33,-.14],[.092,.077,.69],true);
        }
      }
      old.push({p:panel,x:bridgeHomeX-kink,y:.815,z,yaw:(i<6?-.15:.15)});
    }
    for(let i=0;i<11;i++) {
      const z=-1.35+i*.362;
      const y=.304+Math.max(0,-z-.63)*.11;
      const p=box(root,i%3?0x5dd5bd:0x8eead4,[bridgeIslandX,y,z],[1.10,.101,.375],true,.41);
      next.push({p,z,y});
    }
    return {water,ripples,old,next};
  }

  function animateBridgeLandscape(stage,effect,u,seconds) {
    const flooded=['flood_island','rising_steps','old_bridge_folds','new_bridge_crossing','home_isolated'].includes(effect);
    const level=effect==='rising_steps'?.37+T.MathUtils.smoothstep(u,.09,.86)*.32:
      flooded?(effect==='flood_island'?.37:.69):-.13;
    stage.water.position.y=level;
    stage.ripples.forEach(({mesh,x0,z0},i)=>{
      mesh.position.x=x0+Math.sin(seconds*2.8+i*.93)*.28;
      mesh.position.z=z0+Math.cos(seconds*2.1+i*.31)*.071;
    });
    stage.old.forEach(({p,x,y,z,yaw},i)=>{
      const fall=effect==='old_bridge_folds'?T.MathUtils.smoothstep(u,.11+i*.038,.48+i*.040):0;
      p.visible=!['new_bridge_crossing','home_isolated'].includes(effect)&&fall<.94;
      p.position.set(x-fall*.25,y-fall*1.36,z);
      p.rotation.set((i%2?-.94:1.42)*fall,yaw+.32*fall,-.21*fall);
    });
    stage.next.forEach(({p,y,z},i)=>{
      const roll=effect==='home_isolated'?1:effect==='new_bridge_crossing'?
        T.MathUtils.smoothstep(u,.025+i*.015,.13+i*.018):0;
      p.visible=roll>.02;
      p.position.set(bridgeIslandX,y+.63-(1-roll)*.38,z);
      p.rotation.x=(1-roll)*1.35;
      p.scale.z=.375*Math.max(.04,roll);
    });
  }


  return {
    matches: effect => bridgeMapStates.has(effect)||bridgeLandscapeStates.has(effect),
    create({moving,focusX,shot,actors}) {
      const bridgeMap=bridgeMapStates.has(shot.effect)?
          makeBridgeExchange(moving,focusX,shot.effect!=='bridge_exchange_diagram'):null;
      const bridgeLandscape=bridgeLandscapeStates.has(shot.effect)?makeBridgeLandscape(moving,focusX):null;
      return {
        frame(u,seconds) {
          if (bridgeLandscape) animateBridgeLandscape(bridgeLandscape,shot.effect,u,seconds);
          if (bridgeMap) {
            actors.forEach(actor=>actor.root.visible=false);
            const e=shot.effect, pause=e==='bridge_choice_pause', revealRule=e==='bridge_rule_reveal';
            const diagram=e==='bridge_exchange_diagram', draws=!pause;
            const draw=draws?T.MathUtils.smoothstep(u,revealRule?.07:.21,revealRule?.74:.86):0;
            const hovering=pause?.17+.062*Math.sin(u*Math.PI*2):.35*(1-T.MathUtils.smoothstep(u,.05,.21));
            const reachedZ=1.02-2.33*draw;
            bridgeMap.pencil.position.set(pause?.68+.45*Math.sin(u*Math.PI):1.12,
              .505+hovering+(draws?.34*T.MathUtils.smoothstep(u,.88,.99):0),reachedZ);
            bridgeMap.pencil.rotation.set(-.38,0,-.37);
            const pigment=(pause?.98-.11*u:1-.91*draw);
            bridgeMap.pigment.scale.set(.131*pigment,.007,.131*pigment);
            bridgeMap.ink.visible=draw>.009;
            bridgeMap.ink.scale.z=.025+2.33*draw;
            bridgeMap.ink.position.z=1.02-1.165*draw;
            bridgeMap.old.forEach(({tile,x,z,yaw},i)=>{
              const fall=(diagram||revealRule)?T.MathUtils.smoothstep(u,.34+i*.033,.56+i*.032):0;
              tile.position.set(x-.26*fall,.727-.44*fall,z);
              tile.rotation.set(1.42*fall,yaw+.36*fall,-.53*fall);
              tile.visible=fall<.96;
            });
            bridgeMap.next.forEach(({tile,z},i)=>{
              const growth=draw*8-i;
              const grow=(diagram||revealRule)?T.MathUtils.smoothstep(growth,.12,1.10):0;
              tile.visible=grow>.02;
              tile.position.set(1.12,.49+.237*grow,z);
              tile.scale.set(.69*grow,.112,.28*grow);
            });
          }
        },
        actor(actor,index,u,seconds) {
          if (bridgeLandscape) {
            const e=shot.effect;
            actor.root.visible=['old_bridge_home','flood_island','rising_steps','new_bridge_crossing','home_isolated'].includes(e);
            actor.root.scale.setScalar(.69);
            if (e==='flood_island') {
              actor.root.position.set(focusX+bridgeIslandX+(index?.43:-.36),.795,-2.63-index*.32);
              actor.root.rotation.y=.21-index*.36;
              actor.arms[1].rotation.x=-.58+.28*Math.sin(seconds*4+index);
            } else if (e==='rising_steps') {
              const rise=T.MathUtils.smoothstep(u,.14,.76), stride=Math.sin(Math.PI*5*rise);
              actor.root.position.set(focusX+bridgeIslandX,.46+.32*rise,-1.74-.66*rise);
              actor.root.rotation.y=.42;
              actor.rig.position.y=Math.abs(stride)*.073;
              actor.legs[0].rotation.x=stride*.34;
              actor.legs[1].rotation.x=-stride*.34;
              actor.head.rotation.x=.29;
              actor.arms[0].rotation.x=-.58;
            } else if (e==='new_bridge_crossing') {
              const run=T.MathUtils.smoothstep(u,.22+index*.13,.83+index*.15), stride=Math.sin(run*Math.PI*14);
              actor.root.position.set(focusX+bridgeIslandX+(index?.22:-.16),.81+.20*Math.sin(run*Math.PI)+Math.max(0,1-run*5)*.12,-1.87-index*.54+run*(5.24+index*.40));
              actor.root.rotation.y=.04;
              actor.rig.position.y=Math.abs(stride)*.12;
              actor.legs[0].rotation.x=.62*stride;
              actor.legs[1].rotation.x=-.62*stride;
              actor.arms[0].rotation.x=-.55*stride;
              actor.arms[1].rotation.x=.55*stride;
            } else {
              actor.root.position.set(focusX+bridgeHomeX+.67,.817,3.00);
              actor.root.rotation.y=-2.76;
              actor.head.rotation.y=-.19;
              actor.arms[1].rotation.x=e==='old_bridge_home'?-1.28:-.05;
            }
          }
        },
        camera(camera,u) {
          if (bridgeMap) {
            const pencilFocus=shot.effect==='bridge_choice_pause'||shot.effect==='draw_island_bridge';
            camera.position.set(focusX+(pencilFocus?1.06:.20),pencilFocus?7.97:9.00,(pencilFocus?5.10:7.58)-u*.28);
            camera.lookAt(focusX+(pencilFocus?.48:0),.45,pencilFocus?.22:-.12);
          } else if (bridgeLandscape) {
            const e=shot.effect;
            if (e==='rising_steps') {
              camera.position.set(focusX+4.5,4.2,2.5);
              camera.lookAt(focusX+bridgeIslandX,.94,-1.85);
            } else if (e==='new_bridge_crossing') {
              camera.position.set(focusX+4.25,5.15,5.50-u*.28);
              camera.lookAt(focusX+bridgeIslandX,.78,.28);
            } else if (e==='flood_island') {
              camera.position.set(focusX+3.75,6.32,5.98-u*.42);
              camera.lookAt(focusX+bridgeIslandX,.45,-1.25);
            } else {
              camera.position.set(focusX+.63,6.15,7.56-u*.28);
              camera.lookAt(focusX+bridgeHomeX,.56,.41);
            }
          }
        }
      };
    }
  };
}
