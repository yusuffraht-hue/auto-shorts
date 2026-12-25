export function mysteryStage({T,box,mesh,pool,circle}) {
  const mysteryBellStates = new Set([
    'bell_after_hours','paper_loop_evidence','paper_rises','open_heater_vent','scrap_lifts',
    'pressure_test','pencil_balanced','paper_tips_pencil','pencil_rings_bell','quiet_cup'
  ]);

  function makeMysteryBell(parent, x) {
    const host = new T.Group();
    host.position.x = x;
    parent.add(host);
    box(host,0x675968,[0,1.90,-2.23],[9.8,4.1,.27],true);
    for (const h of [.56,1.67,2.77,3.87]) {
      box(host,0x725665,[0,h,-1.99],[8.6,.10,.59],true);
      for (let i=0;i<23;i++) {
        const bx=-3.85+i*.34;
        const ht=.34+((i*7+Math.round(h*100))%8)*.062;
        const colors=[0x777288,0x8b645f,0x9e8070,0x5c7881,0x627788];
        const book=box(host,colors[(i*3+Math.round(h*10))%5],[bx,h+.09+ht/2,-1.86],[.26,ht,.28],true);
        book.rotation.z=i%5===0?.12:0;
      }
    }
    box(host,0x8c6362,[-.03,.205,0],[3.52,.41,1.57],true);
    box(host,0xc6a294,[-.03,.425,0],[3.55,.15,1.59],true);
    box(host,0x6e4b58,[-.03,-.39,.32],[3.31,1.16,1.16],true);
    box(host,0x846174,[-.03,-.40,.916],[1.40,.80,.076],true);
    const copper=0xcc9354;
    const brass = new T.Group();
    brass.position.set(.61,.512,.27);
    host.add(brass);
    mesh(circle,brass,0x654143,[0,.047,0],[.52,.067,.52]);
    mesh(circle,brass,copper,[0,.10,0],[.47,.061,.47],.15);
    mesh(pool,brass,copper,[0,.245,0],[.416,.362,.416],.17);
    mesh(circle,brass,0x764e47,[0,.627,0],[.107,.096,.107]);
    const button=mesh(circle,brass,0xffd786,[0,.69,0],[.133,.081,.133],.56);
    // This geometry will stay fixed across clue and reveal; the hook doesn't expose the cause.
    const shelf=new T.Group();
    host.add(shelf);
    box(shelf,0x714d58,[-.67,.99,-.135],[.14,1.00,.16],true);
    box(shelf,0xc7a58a,[-.58,1.49,.20],[1.42,.10,.57],true);
    box(shelf,0x925e58,[-.58,1.453,.495],[1.40,.10,.065],true);
    const pencil=new T.Group();
    host.add(pencil);
    box(pencil,0xe2aa42,[0,0,0],[1.11,.118,.13],true,.12);
    box(pencil,0xa5a4a1,[-.60,0,0],[.12,.123,.13],true);
    box(pencil,0x9e526c,[-.70,0,0],[.13,.129,.137],true);
    mesh(new T.ConeGeometry(.074,.27,6),pencil,0xe2be94,[.655,0,0],[1,1,1],.12).rotation.z=-Math.PI/2;
    mesh(new T.ConeGeometry(.038,.096,6),pencil,0x35364d,[.804,0,0],[1,1,1]).rotation.z=-Math.PI/2;
    const strip=new T.Group();
    host.add(strip);
    const segments=Array.from({length:15},()=>box(strip,0xf9dfa5,[0,0,0],[.104,.02,.185],true,.16));
    const vent=new T.Group();
    host.add(vent);
    box(vent,0x554a56,[-1.03,.535,.37],[.51,.076,.36],true);
    for(let i=0;i<5;i++) box(vent,0xc1906a,[-1.22+i*.093,.58,.37],[.024,.024,.283],true,.11);
    const ventLid=new T.Group();
    vent.add(ventLid);
    ventLid.position.set(-1.03,.61,.19);
    box(ventLid,0x786168,[0,.01,.18],[.53,.068,.36],true);
    box(ventLid,0xcc9e79,[0,.065,.28],[.18,.048,.07],true);
    const cup=new T.Group();
    host.add(cup);
    cup.position.set(1.24,.505,.23);
    mesh(circle,cup,0x4b9d94,[0,.17,0],[.199,.32,.199],.06);
    mesh(circle,cup,0x33566a,[0,.34,0],[.164,.028,.164]);
    box(cup,0x91d3b6,[0,.20,.190],[.20,.09,.032],true,.1);
    const hand=new T.Group();
    host.add(hand);
    box(hand,0x3c8695,[0,.08,.17],[.26,.26,.43],true);
    box(hand,0xb48e70,[0,.06,-.12],[.255,.16,.26],true);
    for(let i=0;i<4;i++) box(hand,0xc6a083,[-.09+i*.061,.017,-.26],[.050,.085,.15],true);
    const probePaper=box(hand,0xffdba0,[0,-.006,-.397],[.235,.014,.29],true,.14);
    const warmth=[];
    for(let i=0;i<10;i++) {
      const p=box(vent,0xf7c67f,[-1.05,.6,.37],[.024,.085,.024],true,.66);
      warmth.push(p);
    }
    const ripple=new T.Mesh(new T.RingGeometry(.44,.47,54),new T.MeshBasicMaterial({
      color:0xffda9b,transparent:true,opacity:0,depthWrite:false,side:T.DoubleSide
    }));
    ripple.rotation.x=-Math.PI/2;
    ripple.position.set(.61,.78,.27);
    host.add(ripple);
    return {shelf,pencil,strip,segments,vent,ventLid,cup,hand,probePaper,warmth,ripple,button,brass};
  }

  function animateMysteryBell(rig, effect, u) {
    const hook=effect==='bell_after_hours', tipped=effect==='paper_tips_pencil';
    const open=effect==='open_heater_vent', scrap=effect==='scrap_lifts';
    const evidence=effect==='paper_loop_evidence', rising=effect==='paper_rises';
    const test=effect==='pressure_test', balanced=effect==='pencil_balanced';
    const quiet=effect==='quiet_cup';
    const curl=tipped||rising||scrap?T.MathUtils.smoothstep(u,.10,.83):.30;
    const curve=effect==='pencil_rings_bell'?1:curl;
    const slide=tipped?.29*T.MathUtils.smoothstep(u,.52,.90):balanced?0:.29;
    const impact=hook?.39:.58;
    const fall=effect==='pencil_rings_bell'?T.MathUtils.smoothstep(u,.07,impact):0;
    const ringing=(hook||effect==='pencil_rings_bell'?1:0)*T.MathUtils.smoothstep(u,impact,impact+.025)*
        (1-T.MathUtils.smoothstep(u,impact+.055,impact+.18));
    rig.shelf.visible=!hook&&!scrap&&!test;
    rig.pencil.visible=tipped||balanced||quiet||effect==='pencil_rings_bell';
    rig.strip.visible=evidence||rising||scrap||tipped||effect==='pencil_rings_bell';
    rig.vent.visible=!hook&&!quiet;
    rig.cup.visible=quiet;
    rig.hand.visible=open||test;
    rig.probePaper.visible=test;
    const lift=open?T.MathUtils.smoothstep(u,.17,.67):rig.vent.visible?.92:0;
    rig.ventLid.rotation.x=-1.59*lift;
    if(open) {
      const reach=T.MathUtils.smoothstep(u,.02,.26);
      const t=rig.ventLid.localToWorld(new T.Vector3(0,.065,.30));
      rig.hand.parent.worldToLocal(t);
      rig.hand.position.set(t.x+.06,t.y+.015,t.z+.30+(1-reach)*.34);
      rig.hand.rotation.x=-.35*lift;
    } else if(test) {
      const press=T.MathUtils.smoothstep(u,.14,.57)*(1-T.MathUtils.smoothstep(u,.72,.95));
      rig.hand.position.set(.61+.47+.17*(1-press),1.25+.10*(1-press),.34);
      rig.hand.rotation.set(.02,1.40,-.07);
    }
    if(quiet) {
      rig.pencil.position.set(1.20,1.16,.24);
      rig.pencil.rotation.z=1.36;
    } else {
      rig.pencil.position.set(-.55+slide+.225*fall,1.60+.075*fall,.33);
      rig.pencil.rotation.z=-.09*curve-.57*fall;
    }
    rig.button.position.y=.69-.067*ringing;
    rig.ripple.scale.setScalar(1+1.22*T.MathUtils.smoothstep(u,impact,impact+.22));
    rig.ripple.material.opacity=ringing*.63;
    rig.brass.rotation.z=.017*ringing*Math.sin(u*190);
    rig.strip.position.set(scrap?.05:0,0,0);
    rig.strip.scale.setScalar(scrap?.67:1);
    let px=-1.17, py=.571;
    for(const [i,p] of rig.segments.entries()) {
      const direction=.06+i*(.068+curve*.139);
      const dx=Math.cos(direction)*.098, dy=Math.sin(direction)*.098;
      p.position.set(px+dx*.5,py+dy*.5,.35);
      p.rotation.z=direction;
      px+=dx; py+=dy;
    }
    rig.warmth.forEach((p,i)=>{
      const lift=(u*2.05+i*.19)%1;
      p.position.set(-1.03+.23*Math.sin(i*2.21+lift*2.87),.59+.83*lift,.30+.14*Math.cos(i));
      p.visible=lift>.08&&lift<.91&&(tipped||open||rising||scrap);
      p.scale.set(.025,.025+.052*(1-lift),.026);
    });
  }


  return {
    matches: effect=>mysteryBellStates.has(effect),
    create({moving,focusX,shot,actors}) {
      const mysteryBell=makeMysteryBell(moving,focusX);
      actors.forEach(actor=>actor.root.visible=false);
      return {
        frame(u){animateMysteryBell(mysteryBell,shot.effect,u);},
        camera(camera,u) {
          if (mysteryBell) {
            if (shot.effect==='bell_after_hours') {
              camera.position.set(focusX+.91,1.85,3.39-u*.18);
              camera.lookAt(focusX+.61,.86,.29);
            } else if (['open_heater_vent','scrap_lifts','paper_loop_evidence','paper_rises'].includes(shot.effect)) {
              camera.position.set(focusX-1.14,2.08,4.25-u*.19);
              camera.lookAt(focusX-.69,.92,.29);
            } else if (shot.effect==='quiet_cup'||shot.effect==='pressure_test') {
              camera.position.set(focusX+(shot.effect==='pressure_test'?.44:1.24),2.14,4.12-u*.19);
              camera.lookAt(focusX+.71,1.02,.26);
            } else {
              camera.position.set(focusX+.43,2.31,6.25-u*.24);
              camera.lookAt(focusX-.20,1.04,.14);
            }
          }
        }
      };
    }
  };
}
