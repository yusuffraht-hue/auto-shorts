export function buttonStage({T,box,mesh,circle,pool}) {
  const presets=new Set([
    'coat_unpick','coat_rule','coat_touch_rule','coat_unpick_close','coat_name',
    'coat_father','coat_return','coat_last_knot','coat_last_touch','coat_winter'
  ]);
  function label(parent,labelText,y,z){
    const canvas=document.createElement('canvas');canvas.width=512;canvas.height=192;
    const ctx=canvas.getContext('2d');ctx.fillStyle='#ead9a5';ctx.fillRect(0,0,512,192);
    ctx.fillStyle='#8e7564';ctx.font='bold 85px sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
    ctx.fillText(labelText,256,96);
    ctx.strokeStyle='#7a5c59';ctx.lineWidth=9;ctx.setLineDash([21,12]);ctx.strokeRect(16,16,480,160);
    const texture=new T.CanvasTexture(canvas);texture.colorSpace=T.SRGBColorSpace;
    const m=new T.Mesh(new T.PlaneGeometry(.76,.285),
      new T.MeshBasicMaterial({map:texture,side:T.DoubleSide}));
    parent.add(m);m.position.set(-.08,y,z);m.rotation.x=-Math.PI/2;
    return m;
  }
  function hand(group,hue,sleeve,reflect) {
    box(group,sleeve,[reflect*.50,.014,0],[.76,.26,.32],true);
    box(group,hue,[0,.005,0],[.34,.17,.26],true,.14);
    for(let i=0;i<4;i++)
      box(group,hue,[-reflect*.19,.004,-.089+i*.057],[.225,.113,.042],true,.06);
    box(group,hue,[reflect*.10,.091,.149],[.24,.112,.068],true,.11).rotation.y=reflect*.32;
  }
  function coat(group,y,z) {
    const navy=0x386092, seam=0x9cbac5;
    box(group,navy,[0,y,z],[1.46,.13,1.53],true);
    for(const side of [-1,1]){
      box(group,navy,[side*.78,y,z-.10],[.45,.126,1.17],true).rotation.y=side*.17;
      box(group,0x597ea3,[side*.15,y+.077,z-.46],[.25,.022,.53],true).rotation.y=-side*.41;
      for(let i=0;i<12;i++)
        box(group,seam,[side*.568,y+.071,z-.59+i*.109],[.043,.013,.021],true,.1);
    }
    box(group,0x335484,[0,y+.076,z+.257],[.073,.029,1.01],true);
    const button=new T.Group();
    group.add(button);
    button.position.set(.10,y+.107,z-.025);
    mesh(circle,button,0xd7a758,[0,0,0],[.111,.052,.111],.42);
    mesh(circle,button,0xe7bd72,[0,.031,0],[.101,.017,.101],.39);
    for(const j of [-.033,.033]) mesh(circle,button,0x695951,[j,.044,0],[.013,.006,.013]);
    return button;
  }
  function stage(moving,focusX,shot) {
    const world=new T.Group();
    world.position.x=focusX; moving.add(world);
    box(world,0x8b6e6c,[0,1.50,-2.69],[8.80,4.12,.26],true);
    box(world,0xa27c72,[0,-.23,.0],[8.60,.46,7.60],true);
    const entry=new T.Group();world.add(entry);
    entry.position.set(-1.56,0,-2.47);
    box(entry,0x634b60,[0,1.28,-.031],[1.24,2.56,.09],true);
    box(entry,0x9e746c,[0,2.57,.02],[1.44,.15,.20],true);
    const door=new T.Group();entry.add(door);door.position.set(-.54,0,.11);
    box(door,0xb4876e,[.54,1.25,0],[1.08,2.50,.13],true);
    box(door,0xe0c49a,[.54,1.76,.076],[.76,.65,.028],true);
    box(door,0x6f4e57,[.96,.98,.09],[.098,.13,.076],true);
    for(let i=0;i<17;i++){
      box(world,0x82616a,[-4.10+i*.53,.005,0],[.016,.017,7.25],true,.02);
    }
    box(world,0x5b5c75,[1.80,2.15,-2.52],[1.54,1.43,.095],true);
    box(world,0x7ea5ad,[1.80,2.15,-2.45],[1.28,1.18,.041],true,.13);
    box(world,0xdcbba1,[1.80,2.15,-2.41],[.055,1.18,.023],true);
    box(world,0xdcbba1,[1.80,2.15,-2.409],[1.28,.054,.026],true);
    const snowfall=new T.Group();world.add(snowfall);
    for(let i=0;i<30;i++){
      box(snowfall,0xe0f9f2,[1.24+(i%8)*.154,1.61+(i%6)*.192,-2.408],[.044,.043,.008],true,.32);
    }
    const table=new T.Group();world.add(table);
    box(table,0xbd9277,[0,.82,0],[3.44,.18,2.63],true);
    for(const x of [-1.52,1.52]) for(const z of [-1.10,1.10])
      box(table,0x89645d,[x,.39,z],[.19,.79,.19],true);
    const cup=mesh(circle,world,0xb67773,[-1.23,1.03,-.69],[.162,.23,.162],.09);
    mesh(circle,world,0x644c55,[-1.23,1.159,-.69],[.134,.01,.134]);
    const spool=mesh(circle,world,0xe7bf95,[-1.03,.99,.38],[.11,.14,.11],.23);
    mesh(circle,world,0xab8279,[-1.03,1.076,.38],[.135,.03,.135],.16);
    const silhouette = new T.Group();world.add(silhouette);
    // A recognizable ghost behind the gloved hand in the opening; still stylized.
    const spectral=new T.MeshStandardMaterial({color:0x8fbdec,emissive:0x597dad,emissiveIntensity:.28,transparent:true,opacity:.64,depthWrite:true});
    const body=box(silhouette,0x8ba3cd,[-.17,1.40,-.49],[.69,1.02,.41],true,.15);
    body.material=spectral;
    const face=box(silhouette,0xb3e6e6,[-.13,2.00,-.50],[.56,.53,.44],true,.31);
    const hair=box(silhouette,0xd2eff1,[-.11,2.28,-.51],[.59,.18,.49],true,.37);
    for(const dx of [-.106,.106]){
      box(silhouette,0x58798d,[-.13+dx,1.99,-.273],[.035,.058,.017],true);
    }
    box(silhouette,0x698996,[-.13,1.91,-.273],[.10,.021,.016],true);
    silhouette.rotation.y=.13;
    const cloth=new T.Group(); world.add(cloth);
    const button=coat(cloth,1.02,.13);
    const nameTag=label(cloth,'MALIK',1.147,.12);
    const thread=new T.Group();
    world.add(thread);
    const string=Array.from({length:30},()=>box(thread,0xffd79a,[0,0,0],[.04,.013,.014],true,.49));
    const ghost=new T.Group();
    const living=new T.Group();
    world.add(ghost,living);
    hand(ghost,0xade2e5,0x8ba3cd,-1);
    hand(living,0xba8e70,0x365d93,1);
    const haze=new T.Group();world.add(haze);
    for(let i=0;i<9;i++) {
      const p=mesh(pool,haze,0x9bdddf,[0,0,0],[.031,.025,.028],.65);
      p.userData.phase=i;
    }
    return {world,entry,door,snowfall,table,cloth,button,nameTag,cup,spool,string,ghost,living,haze,silhouette};
  }
  function strand(segments,start,end,sag) {
    const a=new T.Vector3(), b=new T.Vector3(), delta=new T.Vector3(), axis=new T.Vector3(1,0,0);
    segments.forEach((part,i)=>{
      const n=segments.length, t=i/n, next=(i+1)/n;
      a.copy(start).lerp(end,t); b.copy(start).lerp(end,next);
      a.y+=sag*Math.sin(t*Math.PI); b.y+=sag*Math.sin(next*Math.PI);
      delta.copy(b).sub(a);
      part.position.copy(a).addScaledVector(delta,.5);
      part.scale.x=delta.length()*1.09;
      part.quaternion.setFromUnitVectors(axis,delta.normalize());
    });
  }
  return {
    matches:effect=>presets.has(effect),
    create({moving,focusX,shot,actors}) {
      const rig=stage(moving,focusX,shot);
      const opening=shot.effect==='coat_father';
      const returnToTable=shot.effect==='coat_return';
      const winter=shot.effect==='coat_winter';
      actors.forEach(a=>{a.root.visible=opening||returnToTable||winter;});
      if(winter&&actors[0]){
        const fastener=mesh(circle,actors[0].rig,0xd7a758,[.10,1.52,.260],[.069,.038,.069],.47);
        fastener.rotation.x=Math.PI/2;
      }
      return {
        frame(u,seconds) {
          const kind=shot.effect;
          const touch=kind==='coat_last_touch';
          const tie=kind==='coat_last_knot';
          const pass=kind==='coat_rule';
          const unable=kind==='coat_touch_rule';
          const revealName=kind==='coat_name';
          const undo=kind==='coat_unpick'||kind==='coat_unpick_close';
          const sewing=undo||tie;
          const work=T.MathUtils.smoothstep(u,.16,.79);
          const pulse=touch?T.MathUtils.smoothstep(u,.24,.78):0;
          rig.living.visible=touch||unable;
          rig.ghost.visible=sewing||touch||pass||unable;
          rig.haze.visible=rig.ghost.visible;
          rig.silhouette.visible=kind==='coat_unpick';
          rig.nameTag.visible=revealName;
          rig.cloth.visible=!winter&&!unable;
          rig.button.visible=!revealName;
          rig.snowfall.visible=winter;
          rig.entry.visible=opening;
          rig.table.visible=!winter;
          rig.cup.visible=rig.spool.visible=!winter;
          rig.door.rotation.y=opening?1.43*work:0;
          rig.cloth.rotation.y=revealName?-.36+.36*work:0;
          rig.living.position.set(.33,1.164,.24);
          rig.living.rotation.y=-.09;
          const away=touch?.41*(1-pulse):.09+.22*work;
          rig.ghost.position.set(touch?-.20-away:-.13-away,touch?1.198+.032*(1-pulse):1.25+.045*Math.sin(u*Math.PI),touch?.235:-.16);
          rig.ghost.rotation.y=touch?.12:-.32;
          if(pass){
            rig.ghost.position.set(-1.77+1.14*work,1.087,-.69);
            rig.ghost.rotation.y=0;
          } else if(unable){
            rig.ghost.position.set(-.52+.25*work,1.18,.235);
            rig.living.position.set(.41,1.164,.24);
          }
          rig.button.position.y=touch?1.127:1.127+(!tie?.163*work:.096*(1-work));
          rig.button.rotation.z=!tie&&!touch?-.32*work:0;
          const joint=touch?new T.Vector3(.10,1.167,.105):rig.button.position.clone().add(new T.Vector3(-.015,.065,0));
          const end=rig.ghost.position.clone().add(new T.Vector3(.11,.019,-.09));
          rig.string.forEach((part,i)=>{part.visible=sewing&&(!tie||work<.86||i<11);});
          strand(rig.string,joint,end,.07+.08*Math.sin(u*Math.PI));
          rig.haze.children.forEach(p=>{
            const t=p.userData.phase;
            p.position.set(rig.ghost.position.x-.23+Math.sin(seconds*5+t)*.19,
              rig.ghost.position.y+.10+((seconds*.59+t*.29)%1)*.36,rig.ghost.position.z+Math.cos(t)*.15);
            p.scale.setScalar(.028*(touch?1-pulse*.6:1));
          });
        },
        actor(actor,index,u){
          const progress=T.MathUtils.smoothstep(u,.06,.76);
          actor.root.scale.setScalar(.89);
          if(opening){
            actor.root.position.set(focusX-1.54+.19*progress,.038,-2.28+.81*progress);
            actor.root.rotation.y=.46;
            actor.arms[1].rotation.x=-.72+.48*progress;
            actor.head.rotation.y=.39;
          } else if(returnToTable){
            actor.root.position.set(focusX+(index?-.76:.67),.035,-.97-index*.29);
            actor.root.rotation.y=index?.28:-.30;
            actor.arms[0].rotation.x=-.86*progress;
            actor.arms[1].rotation.x=-.93*progress;
            actor.head.rotation.x=.19;
          } else if(winter){
            actor.root.position.set(focusX+1.48,.035,-1.10);
            actor.root.rotation.y=.23;
            actor.arms[0].rotation.x=-.63*(1-progress);
            actor.arms[1].rotation.x=-.76*(1-progress);
            actor.head.rotation.y=.33;
          }
        },
        camera(camera,u) {
          const e=shot.effect;
          if(opening){
            camera.position.set(focusX-.20,2.74,4.78-u*.19);
            camera.lookAt(focusX-.91,1.41,-.53);
          } else if(returnToTable){
            camera.position.set(focusX+.24,2.94,5.06-u*.22);
            camera.lookAt(focusX,1.32,-.42);
          } else if(winter){
            camera.position.set(focusX+1.55,2.59,3.73-u*.18);
            camera.lookAt(focusX+1.53,1.51,-1.15);
          } else if(e==='coat_rule'){
            camera.position.set(focusX-1.24,2.87,3.53-u*.19);
            camera.lookAt(focusX-1.04,1.03,-.45);
          } else if(e==='coat_unpick'){
            camera.position.set(focusX+.23,2.77,4.31-u*.22);
            camera.lookAt(focusX-.12,1.46,.04);
          } else if(e==='coat_name'||e==='coat_unpick_close'){
            camera.position.set(focusX+.12,3.74,2.93-u*.23);
            camera.lookAt(focusX,1.11,.11);
          } else {
            camera.position.set(focusX+.25,e==='coat_last_touch'?2.88:3.37,3.76-.23*u);
            camera.lookAt(focusX,1.16,.23);
          }
        }
      };
    }
  };
}
