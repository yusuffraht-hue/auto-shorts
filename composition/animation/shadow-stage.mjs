import {shadowFrame} from './shadow-state.mjs';
const supported=new Set(['gate_hook','one_replay','father_shadow','brother_falls','hold_back','choose_touch',
  'replay_run','replay_lift','shadow_gone','real_kite']);
export function shadowStage({T,box,mesh,circle,pool}){
  const v=(x,y,z)=>new T.Vector3(x,y,z);
  const shape=(points)=>{
    const paper=new T.Shape();
    for(const [i,[x,y]] of points.entries()) paper[i?'lineTo':'moveTo'](x,y);
    paper.closePath();return new T.ShapeGeometry(paper);
  };
  const quad=shape([[0,.41],[.32,.11],[0,-.41],[-.32,.11]]);
  const hue=0x40324f;
  function shadowLayer(parent, x=0,z=0){
    const group=new T.Group();group.position.set(x,.082,z);parent.add(group);
    const material=new T.MeshBasicMaterial({color:hue,transparent:true,opacity:1,depthWrite:false,side:T.DoubleSide});
    function line(width){
      const o=new T.Mesh(new T.BoxGeometry(1,1,1),material);o.renderOrder=6;group.add(o);
      return (a,b)=>{
        const dx=b[0]-a[0],dz=b[1]-a[1];
        o.position.set((a[0]+b[0])/2,.000,(a[1]+b[1])/2);
        o.scale.set(width,.001,Math.hypot(dx,dz)+width*.36);
        o.rotation.y=Math.atan2(dx,dz);
      };
    }
    function disc(x,z,sx,sz){
      const o=new T.Mesh(new T.CircleGeometry(1,24),material);
      o.rotation.x=-Math.PI/2;o.position.set(x,-.001,z);o.scale.set(sx,sz,1);
      o.renderOrder=5;group.add(o);return o;
    }
    function kite(){
      const k=new T.Mesh(quad,material);k.rotation.x=-Math.PI/2;k.renderOrder=7;group.add(k);return k;
    }
    return {group,material,line,disc,kite};
  }
  function gateRig(room){
    const posts=new T.Group();room.add(posts);
    for(const sign of [-1,1]){
      box(posts,0x5f6362,[sign*1.06,.84,-.70],[.22,1.68,.23],true);
      mesh(pool,posts,0xa5aa86,[sign*1.06,1.71,-.70],[.145,.105,.145],.1);
    }
    const metal=new T.Group();metal.position.set(-.97,.06,-.70);room.add(metal);
    for(let i=0;i<8;i++)box(metal,0x496a65,[.13+i*.23,.79,0],[.059,1.49,.06],true,.06);
    for(const y of [.29,1.37])box(metal,0x67807a,[.94,y,0],[1.88,.077,.073],true,.09);
    const layer=shadowLayer(room,-.96,-.59);
    for(let i=0;i<8;i++)layer.line(.075)([.13+i*.23,-.10],[.13+i*.23,1.35]);
    for(const z of [.24,1.20])layer.line(.092)([.07,z],[1.86,z]);
    return {metal,layer,posts};
  }
  function dadLayer(room){
    const s=shadowLayer(room,-.16,.25);
    const head=s.disc(.22,-.88,.206,.197);
    const body=s.line(.42), arm=s.line(.172), arm2=s.line(.154), other=s.line(.148), l=s.line(.183), r=s.line(.179);
    const shoeL=s.line(.18),shoeR=s.line(.18);
    const string=s.line(.035), k=s.kite(), tail=s.line(.042);
    return {s,body,arm,arm2,other,l,r,shoeL,shoeR,head,k,string,tail};
  }
  function kiteRig(room){
    const g=new T.Group();room.add(g);
    const paper=new T.Mesh(quad,new T.MeshBasicMaterial({color:0xe68036,side:T.DoubleSide}));
    g.add(paper);
    box(g,0xffce7a,[0,0,.009],[.035,.76,.015],true,.25);
    box(g,0xb83f3a,[0,.104,.012],[.56,.033,.018],true,.17);
    box(g,0xfdb965,[0,-.56,.010],[.042,.28,.014],true,.13);
    const tail=box(g,0xbd4840,[.039,-.70,.009],[.077,.09,.015],true,.18);tail.rotation.z=.44;
    const line=new T.BufferGeometry().setAttribute('position',new T.BufferAttribute(new Float32Array(6),3));
    const cord=new T.Line(line,new T.LineBasicMaterial({color:0x8d5948}));
    cord.frustumCulled=false;room.add(cord);
    return {g,cord,line};
  }
  return {
    matches:e=>typeof e==='string'&&e.startsWith('world_shadow_')&&supported.has(e.slice(13)),
    create({moving,focusX,shot,actors}){
      const cue=shot.effect.slice(13), room=new T.Group();room.position.x=focusX;moving.add(room);
      box(room,0x7f9b62,[0,-.08,-.14],[12,.17,10],true,.10);
      box(room,0xd8bd99,[0,-.01,.1],[3.71,.17,6.55],true,.16);
      for(const z of [-2.81,-1.52,-.21,1.09,2.41])box(room,0xbe9b78,[0,.074,z],[3.69,.014,.019],true);
      for(const sign of [-1,1]){
        for(let i=0;i<3;i++){
          const bx=sign*(2.11+i*.67), bz=-1.6+i*.20;
          box(room,0x8d674a,[bx,.53,bz],[.14,.97,.14],true);
          mesh(pool,room,0x5a855d,[bx,1.37,bz],[.46,.70,.49],.06);
        }
        for(let i=0;i<6;i++) {
          const z=-2.15+i*.61;
          box(room,0xb3916c,[sign*1.98,.24,z],[.055,.48,.051],true);
          if(i<5)box(room,0xc2a685,[sign*1.98,.27,z+.28],[.046,.084,.61],true);
        }
      }
      const gate=gateRig(room);
      gate.metal.visible=false;
      gate.layer.group.visible=false;
      gate.posts.visible=cue==='gate_hook';
      const stool=new T.Group();stool.position.set(-.59,0,-.29);room.add(stool);
      box(stool,0x85634f,[0,.51,0],[.58,.12,.48],true);
      for(const x of [-.22,.22])for(const z of [-.17,.17])box(stool,0x946d54,[x,.25,z],[.055,.48,.055],true);
      const floorStool=shadowLayer(room,-.51,.35);
      const stoolSeat=floorStool.disc(0,0,.31,.19);
      const stoolShadow=[...Array(4)].map(()=>floorStool.line(.055));
      const dad=dadLayer(room), kite=kiteRig(room);
      const closeHand=['one_replay','hold_back','choose_touch'].includes(cue);
      const specialHand=new T.Group();room.add(specialHand);
      box(specialHand,0xe4bb30,[-.34,.10,0],[.43,.21,.26],true,.11);
      box(specialHand,0xf0d360,[-.16,.10,0],[.073,.23,.29],true,.16);
      box(specialHand,0xa97752,[-.055,.066,0],[.225,.133,.217],true,.095);
      for(let i=0;i<4;i++)box(specialHand,0xbd8e68,[.093,.031,(i-1.5)*.046],[.111,.067,.042],true,.10);
      specialHand.visible=closeHand;
      if(closeHand)actors.forEach(actor=>actor.root.visible=false);
      const touchRing=new T.Mesh(new T.RingGeometry(.085,.11,32),
        new T.MeshBasicMaterial({color:0xf5d89c,transparent:true,opacity:0,depthWrite:false,side:T.DoubleSide}));
      touchRing.rotation.x=-Math.PI/2;
      touchRing.position.set(.65,.085,-.21);room.add(touchRing);
      function hands(a,i){return room.worldToLocal(a.arms[i].localToWorld(v(0,-.44,.07)));}
      function aim(a,i,target){
        const d=a.rig.worldToLocal(room.localToWorld(target.clone())).sub(a.arms[i].position).normalize();
        a.arms[i].quaternion.setFromUnitVectors(v(0,-1,0),d);
      }
      let frame;
      const floorDad=['father_shadow','brother_falls','hold_back','choose_touch','replay_run','replay_lift','shadow_gone','real_kite'].includes(cue);
      return {
        frame(u){
          frame=shadowFrame(cue,u);
          gate.metal.visible=cue==='gate_hook';
          gate.layer.group.visible=frame.gateShadowPinned;
          gate.metal.rotation.y=frame.gateTurn;
          stool.visible=cue==='one_replay';floorStool.group.visible=stool.visible;
          floorStool.material.opacity=frame.stoolOpacity;
          stoolSeat.position.x=.19*frame.stoolTilt;
          stoolSeat.rotation.z=frame.stoolTilt;
          for(let i=0;i<4;i++){
            const x=i<2?-.19:.19,z=i%2?-.11:.12;
            stoolShadow[i]([x+.17*frame.stoolTilt,z],[x+.58*frame.stoolTilt,z+.48]);
          }
          if(closeHand) {
            const tap=cue==='choose_touch'?T.MathUtils.smoothstep(u,.06,.49):
              cue==='one_replay'?T.MathUtils.smoothstep(u,.01,.18)*(1-T.MathUtils.smoothstep(u,.28,.54)):0;
            const spot=cue==='one_replay'?v(-.51,.096,.35):v(.65,.084,-.21);
            specialHand.position.set(spot.x-.149-.21*(1-tap),spot.y+.32*(1-tap)+.004,spot.z);
            specialHand.rotation.z=.24*(1-tap);
            touchRing.position.set(spot.x,.086,spot.z);
            const ping=cue==='choose_touch'?T.MathUtils.smoothstep(u,.49,.57)*(1-T.MathUtils.smoothstep(u,.68,.91)):0;
            touchRing.material.opacity=ping*.52;
            touchRing.scale.setScalar(1+2.7*T.MathUtils.smoothstep(u,.49,.86));
          }
          const s=frame.dad;
          dad.s.group.visible=floorDad&&s.weight>.001;
          dad.s.material.opacity=s.weight*.93;
          dad.s.group.position.x=-.16+s.x;
          const motion=Math.sin(s.steps*Math.PI*2), lift=s.arm;
          dad.head.position.set(.23,-.001,-.80+motion*.035);
          dad.body([.12,-.54],[-.04,.10]);
          dad.other([.07,-.49],[-.44-motion*.16,-.17]);
          const palm=[.81+lift*.17,-.46-lift*.23];
          dad.arm([.14,-.49],[.53,-.32-lift*.15]);
          dad.arm2([.53,-.32-lift*.15],palm);
          const left=[.26+motion*.27,.66], right=[-.43-motion*.26,.60];
          dad.l([-.04,.08],left);
          dad.r([-.13,.06],right);
          dad.shoeL(left,[left[0]+.18,left[1]-.055]);
          dad.shoeR(right,[right[0]+.18,right[1]-.055]);
          const kx=1.02+s.floorKiteRise*.31, kz=-.66-s.floorKiteRise*.58;
          dad.k.position.set(kx,-.002,kz);
          dad.k.scale.setScalar(.78);
          dad.string(palm,[kx,kz]);
          dad.tail([kx,kz+.28],[kx+.19,kz+.55]);
          kite.g.visible=kite.cord.visible=frame.kite==='real';
          if(kite.g.visible){
            kite.g.position.set(cue==='real_kite'?.63+frame.realSteps*.29:.76,.10+frame.kiteHeight,-.05-frame.kiteHeight*.28);
            kite.g.rotation.set(-1.20+Math.min(1.20,frame.kiteHeight),-.23,.12*Math.sin(u*11));
          }
        },
        actor(a,i,u){
          const replayKid=cue==='real_kite', onlyBrother=cue==='brother_falls'||replayKid;
          const kneel=['one_replay','father_shadow','hold_back','choose_touch'].includes(cue)&&!i;
          const run=replayKid?(frame?.realSteps??0):0, stride=Math.sin(run*Math.PI*2);
          let x=i?1.10:-1.03;
          if(onlyBrother)x=-.34+run*.19;
          const besideReplay=cue==='replay_run'||cue==='shadow_gone';
          if(besideReplay)x=i?-1.21:-1.41;
          else if(cue==='father_shadow')x=-1.35;
          const z=besideReplay?(i?.39:1.23):kneel?.36:1.22-run*.38;
          a.root.position.set(focusX+x,kneel?-.25:.023,z);
          a.root.rotation.y=kneel?.48:replayKid?.54:i?-.33:.24;
          a.rig.position.set(0,replayKid?Math.abs(stride)*.09:0,0);
          a.rig.rotation.set(kneel?.60:0,0,0);
          a.head.rotation.set(kneel?.26:replayKid?-.30:.16,i?-.37:.29,0);
          a.arms.forEach(p=>p.rotation.set(0,0,0));
          a.legs.forEach((p,j)=>p.rotation.set(kneel?-1.10:replayKid?(j?-.61:.61)*stride:0,0,0));
          if(kneel){
            const reach=cue==='hold_back'?.25:cue==='choose_touch'?T.MathUtils.smoothstep(u,.10,.56):.78;
            const touch=cue==='one_replay'?v(-.50,.092,.35):v(.65,.09,-.21);
            aim(a,1,v(-.67,.54,.54).lerp(touch,reach));
          } else if(onlyBrother)aim(a,1,v(.55,1.26+Math.min(.84,frame?.kiteHeight??0),.34));
        },
        afterActors(){
          if(!kite.g.visible||!actors.length)return;
          const a=hands(actors[0],1), b=kite.g.position.clone();b.y-=.13;
          const q=kite.line.attributes.position;
          q.setXYZ(0,a.x,a.y,a.z);q.setXYZ(1,b.x,b.y,b.z);q.needsUpdate=true;
        },
        camera(camera,u){
          if(cue==='gate_hook'){camera.position.set(focusX+.12,5.78,4.09);camera.lookAt(focusX,.48,.38);}
          else if(cue==='real_kite'){camera.position.set(focusX+.16,3.3,6.92);camera.lookAt(focusX+.34,1.41,.32);}
          else if(cue==='hold_back'||cue==='choose_touch'){
            camera.position.set(focusX+.26,2.96,2.43);
            camera.lookAt(focusX+.29,.10,-.32);
          }
          else if(cue==='one_replay'){
            camera.position.set(focusX-.65,3.70,2.88);
            camera.lookAt(focusX-.64,.17,.26);
          }
          else if(['replay_run','replay_lift','shadow_gone'].includes(cue)){
            camera.position.set(focusX+.53,7.22,4.40);
            camera.lookAt(focusX+.39,.17,-.18);
          }
          else {camera.position.set(focusX+.08,5.72,3.51);camera.lookAt(focusX,.46,.22);}
        }
      };
    }
  };
}
