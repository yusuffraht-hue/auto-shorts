import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';

const spec = await fetch('/spec.json').then(response => response.json());
const scene = new T.Scene();
const camera = new T.PerspectiveCamera(41, spec.width / spec.height, 0.1, 90);
const renderer = new T.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
renderer.setSize(spec.width, spec.height);
renderer.toneMapping = T.NeutralToneMapping;
document.body.append(renderer.domElement);

const world = new T.Group();
scene.add(world);
const moving = new T.Group();
scene.add(moving);
const sky = new T.HemisphereLight(0xb5d5ff, 0x817174, 2.1);
const sun = new T.DirectionalLight(0xffe4bd, 2.0);
sun.position.set(-7, 11, 8);
scene.add(sky, sun);
const unitBox = new T.BoxGeometry(1, 1, 1);
const roundBox = new RoundedBoxGeometry(1, 1, 1, 2, 0.08);
const materials = new Map();
function mat(color, glow = 0) {
  const key = (color.isColor ? color.getHex() : color) + ':' + glow;
  if (!materials.has(key)) {
    materials.set(key, new T.MeshStandardMaterial({
      color, roughness: 0.66, emissive: color, emissiveIntensity: glow
    }));
  }
  return materials.get(key);
}
function mesh(geometry, parent, color, position, scale, glow = 0) {
  const model = new T.Mesh(geometry, mat(color, glow));
  model.position.set(...position);
  model.scale.set(...scale);
  parent.add(model);
  return model;
}
function box(parent, color, position, size, rounded = false, glow = 0) {
  return mesh(rounded ? roundBox : unitBox, parent, color, position, size, glow);
}

const pool = new T.SphereGeometry(1, 16, 10);
const circle = new T.CylinderGeometry(1, 1, 1, 32);
function house(x, z, wall, roof) {
  box(world, wall, [x, 1.55, z], [3.5, 3.1, 2.65], true);
  box(world, roof, [x - .84, 3.35, z], [2.1, .27, 3.05]).rotation.z = .37;
  box(world, roof, [x + .84, 3.35, z], [2.1, .27, 3.05]).rotation.z = -.37;
  box(world, 0xe9d9cc, [x, .15, z + 1.41], [3.45, .28, .28]);
  box(world, 0x34365d, [x, .71, z + 1.36], [.65, 1.4, .12]);
  for (const dx of [-1.13, 1.13]) {
    for (const y of [1.05, 2.22]) {
      box(world, 0x383854, [x + dx, y, z + 1.34], [.71, .81, .19], true);
      box(world, 0xffba65, [x + dx, y, z + 1.45], [.5, .61, .025], false, .4);
      box(world, 0xffe2a0, [x + dx, y, z + 1.47], [.045, .61, .02]);
      box(world, 0xffe2a0, [x + dx, y, z + 1.47], [.50, .04, .02]);
    }
  }
}
function tree(x, z, c) {
  box(world, 0x6c4254, [x, .83, z], [.35, 1.65, .35], true);
  for (const [dx, y, dz, scale] of [[0,2.55,0,1],[-.39,2.02,.16,.59],[.48,2.13,.08,.65]]) {
    mesh(pool, world, c, [x+dx,y,z+dz], [scale,.91*scale,scale]);
  }
}
function lamp(x, z) {
  box(world, 0x322947, [x, 1.15, z], [.09, 2.3, .09]);
  box(world, 0x483357, [x, .1, z], [.43, .2, .43], true);
  box(world, 0xffbe63, [x, 2.39, z], [.29,.35,.29], true, .7);
  box(world, 0x332b4c, [x, 2.59, z], [.42,.09,.42]);
}
box(world, 0x599581, [0,-.24,0], [86,.46,86]);
box(world, 0x526584, [0,-.008,1], [45,.04,7.6]);
for (let x=-20; x<=20; x+=1.35) {
  box(world, 0x7b8da4, [x,.025,-2.87], [1.28,.09,1.15], true);
  box(world, 0x7b8da4, [x,.025,4.87], [1.28,.09,1.15], true);
  if (x < 15) box(world, 0xf1c685, [x,.021,.8], [.65,.012,.045]);
}
house(-8,-5,0xb86a65,0x422b67);
house(5,-5,0x5faaa1,0x344b76);
house(9.25,-5.6,0xc19571,0x635187);
house(-12,-5.8,0xbba0bd,0x465280);
house(13.5,-6.5,0x9d758e,0x4c3d6d);
for (const [x,z,c] of [[-6,-2.9,0x5f83a1],[7,-2.8,0x477b89],[-15.1,-1.6,0x41957b],[-10.1,-1.3,0x679b89],[-15,-.9,0x547e9b],[-16,1.2,0x5c8ca1],[11,-3,0x698caa]]) tree(x,z,c);
for (const [x,z] of [[-6,-2.5],[3,-2.5],[7,4.6],[-11,4.6],[-15,2.7]]) lamp(x,z);
for (let i=0; i<12; i++) {
  const x=-15.6+(i*1.23)%6;
  const z=1.6+(i*1.67)%3.7;
  box(world, i%2 ? 0xd990aa : 0xffcb8a, [x,.16,z], [.10,.25,.10], true);
}
box(world, 0x692f48, [-14.15,.52,-1.54], [1.7,.13,.49], true);
box(world, 0x754663, [-14.15,.78,-1.67], [1.7,.40,.12], true);
for (const x of [-14.8,-13.50]) box(world, 0x403854, [x,.24,-1.54], [.13,.49,.38]);

const tower = new T.Group();
world.add(tower);
tower.position.set(-.9,0,-4.4);
box(tower, 0xb89099, [0,2.95,0], [2.4,5.9,2.2], true);
for (const y of [.21,3.16,5.6,5.98]) box(tower,0x625277,[0,y,0],[2.72,.18,2.47],true);
box(tower,0x343c69,[0,6.34,0],[2.34,.57,2.17],true);
mesh(new T.ConeGeometry(1,1,4),tower,0x514a80,[0,6.94,0],[1.7,.85,1.7]).rotation.y=Math.PI/4;
mesh(pool,tower,0xffc373,[0,7.43,0],[.13,.13,.13],.4);
box(tower,0x4d3656,[0,.89,1.11],[.92,1.78,.045],true);
box(tower,0xffbc67,[0,1.53,1.145],[.26,.14,.04],true,.3);
function dialDisc(color, z, scale, glow=0) {
  const obj=mesh(circle,tower,color,[0,4.29,z],[scale,.095,scale],glow);
  obj.rotation.x=Math.PI/2;
}
dialDisc(0x463558,1.13,.92);
dialDisc(0xffce84,1.194,.79,.22);
for(let i=0;i<12;i++) {
  const theta=i*Math.PI/6;
  box(tower,0x724850,[Math.sin(theta)*.65,4.29+Math.cos(theta)*.65,1.254],[.048,.135,.025]).rotation.z=-theta;
}
const hands=new T.Group();
tower.add(hands);
hands.position.set(0,4.29,1.286);
box(hands,0x433455,[0,.25,0],[.066,.52,.037],true);
box(tower,0x433455,[0,4.47,1.28],[.107,.36,.041],true);


// Distinct sets stay in one world so repeated locations retain their layout.
const zones = {
  street: .2, park: -13, market: 12, classroom: 31, house: 49,
  library: 67, underground: 85, ferry: 104
};
for (const x of [10.8, 13.8, 16.2]) {
  box(world, 0x81556b, [x,.73,-2.98], [1.60,1.40,.82], true);
  box(world, 0xd9a583, [x,.13,-2.22], [1.7,.14,1.5], true);
  for (const side of [-.66,.66]) box(world, 0x684f64, [x+side,1.24,-2.46], [.096,2.47,.096]);
  for (let stripe=0; stripe<6; stripe++) {
    box(world, stripe%2 ? 0xf2c697 : 0xa15375, [x-.75+stripe*.30,2.43,-2.76], [.30,.12,1.64]);
  }
}

for (const [name, wall, floor] of [
  ['classroom',0x85a6a8,0xc59c72], ['house',0xd9a28e,0xac7c71],
  ['library',0xa0818b,0x9b6a60], ['underground',0x464d66,0x60617c]
]) {
  const x = zones[name];
  box(world, floor, [x,0,0], [15,.12,16]);
  box(world, wall, [x,2.7,-4], [15,5.4,.38], true);
  box(world, wall, [x-7.4,2.7,-1], [.36,5.4,6]);
  box(world, wall, [x+7.4,2.7,-1], [.36,5.4,6]);
  if (name === 'classroom') {
    box(world, 0x284b44, [x,2.55,-3.78], [4.4,1.7,.11], true);
    for (const offset of [-2.6,2.6]) {
      box(world, 0xb38165, [x+offset,.96,-2.0], [1.55,.15,1.0], true);
      box(world, 0x766177, [x+offset,.46,-2.0], [1.05,.92,.57], true);
    }
  } else if (name === 'house') {
    box(world, 0xb74c63, [x-1.3,.42,-2.5], [2.4,.84,1.35], true);
    box(world, 0xd97e72, [x-1.3,.92,-2.98], [2.4,.71,.40], true);
    box(world, 0x728fa8, [x+1.6,2.5,-3.77], [1.6,1.48,.13], true, .36);
  } else if (name === 'library') {
    for (const offset of [-2,2]) {
      box(world, 0x594358, [x+offset,1.54,-3.5], [2.55,3.06,.48], true);
      for (const level of [.52,1.35,2.18]) {
        for (let book=0; book<7; book++) {
          box(world, [0xb67965,0xe4b282,0x7faaa5,0x947ca2][book%4],
              [x+offset-1+book*.29,level,-3.20], [.19,.48+.10*(book%3),.15]);
        }
      }
    }
  } else {
    for (const offset of [-2.5,2.5]) {
      box(world, 0x373d58, [x+offset,1.48,-3.74], [.60,2.93,.39], true);
      box(world, 0x9adcdd, [x+offset,1.95,-3.5], [.20,.34,.11], true, .65);
    }
  }
}

const pulseOrigin = new T.Vector3(-.9, 3.7, -3.15);
world.updateMatrixWorld(true);
const colorVariants = new Map();
if (spec.colorStory) world.traverse(object => {
  if (!object.isMesh) return;
  const p = object.getWorldPosition(new T.Vector3());
  const distance = Math.hypot(p.x - pulseOrigin.x, (p.z - pulseOrigin.z) * .75);
  const band = object.scale.x > 50 || object.scale.z > 15 ? 2 : Math.min(12, Math.floor(distance / 1.5));
  const key = object.material.id + ':' + band;
  if (!colorVariants.has(key)) {
    const material = object.material.clone();
    const original = material.color.clone();
    const gray = original.r * .2126 + original.g * .7152 + original.b * .0722;
    const drained = original.clone().lerp(new T.Color(gray, gray, gray), .89).multiplyScalar(.75);
    colorVariants.set(key, {material, original, drained, band});
  }
  object.material = colorVariants.get(key).material;
});

const ripple = new T.Mesh(
  new T.RingGeometry(.91, 1, 64),
  new T.MeshBasicMaterial({color:0x70ffe4, transparent:true, opacity:0, depthWrite:false,
    blending:T.AdditiveBlending, side:T.DoubleSide})
);
ripple.rotation.x = -Math.PI/2;
ripple.position.set(pulseOrigin.x, .14, pulseOrigin.z);
scene.add(ripple);
const orbLamp = new T.PointLight(0x74ffe9, 0, 5.2, 2);
scene.add(orbLamp);
const lantern = new T.Mesh(
  new T.CircleGeometry(1, 32),
  new T.ShaderMaterial({
    transparent:true, depthWrite:false, blending:T.AdditiveBlending,
    uniforms:{strength:{value:0}},
    vertexShader:'varying vec2 p; void main(){p=uv*2.0-1.0; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}',
    fragmentShader:'varying vec2 p; uniform float strength; void main(){float a=max(0.0,1.0-length(p));gl_FragColor=vec4(0.28,0.92,0.78,pow(a,2.1)*strength);}'
  })
);
scene.add(lantern);

function character(c) {
  const root = new T.Group();
  moving.add(root);
  const rig = new T.Group();
  root.add(rig);
  const color = arr => new T.Color().setRGB(...arr, T.SRGBColorSpace);
  const shirt=color(c.shirt), pants=color(c.pants), skin=color(c.skin), hair=color(c.hair);
  box(rig,shirt,[0,1.21,0],[.83,.82,.48],true);
  box(rig,0xf6c876,[.25,1.38,.251],[.165,.15,.035],true);
  box(rig,0xfde2a2,[0,1.18,.249],[.061,.66,.022],true);
  const head = new T.Group();
  rig.add(head);
  head.position.y=1.91;
  box(head,skin,[0,0,0],[.63,.62,.57],true);
  box(head,hair,[0,.26,-.015],[.69,.22,.62],true);
  box(head,hair,[-.24,.15,.18],[.2,.24,.24],true).rotation.z=.22;
  box(head,hair,[.24,.17,.11],[.2,.23,.38],true).rotation.z=-.12;
  const eyes = [];
  for (const x of [-.115,.115]) {
    eyes.push(box(head,0x392b43,[x,.005,.288],[.051,.084,.026],true));
    box(head,0xf6e4dc,[x+.008,.022,.304],[.014,.023,.008],true);
  }
  const mouth=box(head,0x643d48,[0,-.118,.289],[.146,.046,.025],true);
  const arms = [], legs = [];
  for(const side of [-1,1]) {
    const arm=new T.Group();
    arm.position.set(side*.52,1.54,.01);
    rig.add(arm);
    box(arm,shirt,[0,-.19,0],[.25,.43,.30],true);
    box(arm,skin,[0,-.438,0],[.229,.15,.247],true);
    arms.push(arm);
    const leg=new T.Group();
    leg.position.set(side*.222,.84,0);
    rig.add(leg);
    box(leg,pants,[0,-.31,0],[.36,.62,.39],true);
    box(leg,0xe9b893,[0,-.69,.06],[.37,.24,.52],true);
    box(leg,0xf3e8cf,[0,-.785,.065],[.37,.085,.525],true);
    legs.push(leg);
  }
  const shadow = mesh(circle,root,0x24223f,[0,.035,.05],[.72,.008,.45]);
  shadow.material = new T.MeshBasicMaterial({color:0x24223f,transparent:true,opacity:.26,depthWrite:false});
  return {root,rig,head,eyes,mouth,arms,legs};
}

let actors = [], shot, prop, orb, details = [], ferryDock;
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

const fog = new T.FogExp2(0x79a3cf, .05);
scene.fog = fog;

function setup(next) {
  moving.clear();
  shot = next;
  actors = shot.chars.map(character);
  prop = new T.Group();
  details = [];
  moving.add(prop);
  orb = shot.prop === 'orb';
  ferryDock=ferryEffects.has(shot.effect)?makeFerryDock(moving,zones[shot.setting]):null;
  if (ferryDock) {
    prop.visible=false;
  } else if (orb) {
    mesh(new T.IcosahedronGeometry(1,1), prop, 0x81fff1, [0,0,0], [.23,.23,.23], 1);
    for (let i=0;i<7;i++) {
      mesh(pool, prop, 0xc6fff8, [.39*Math.cos(i*.9),.11*Math.sin(i*2),.31*Math.sin(i*.9)], [.025,.025,.025], 1);
    }
  } else if (shot.prop === 'key') {
    mesh(new T.TorusGeometry(.13,.04,8,18), prop, 0xffc969, [0,.18,0], [1,1,1], .17);
    box(prop,0xffc969,[0,-.08,0],[.08,.36,.07],true,.17);
    box(prop,0xffc969,[.067,-.23,0],[.16,.064,.07],true,.17);
  } else if (shot.prop === 'book') {
    box(prop,0xac605b,[0,0,0],[.36,.46,.13],true);
    box(prop,0xf4dab4,[0,0,.018],[.31,.39,.13],true);
  } else if (shot.prop === 'letter') {
    box(prop,0xffe2bf,[0,0,0],[.45,.30,.048],true);
    box(prop,0xb96771,[0,0,.03],[.095,.095,.02],true);
  } else if (shot.prop === 'bench') {
    box(prop,0x754663,[0,.78,-.19],[1.72,.4,.12],true);
    box(prop,0xb68979,[0,.52,0],[1.72,.13,.57],true);
    for (const x of [-.65,.65]) box(prop,0x403854,[x,.24,0],[.13,.49,.38]);
  } else if (shot.prop === 'bell') {
    mesh(new T.ConeGeometry(.23,.34,24,1,true),prop,0xf0bc65,[0,.05,0],[1,1,1],.11);
    mesh(pool,prop,0x9c674f,[0,-.13,0],[.067,.067,.067]);
  } else if (shot.prop === 'pencil') {
    const stem = box(prop,0xdd9f53,[0,0,0],[.41,.057,.060],true);
    stem.rotation.z = .16;
    mesh(new T.ConeGeometry(.043,.13,8),prop,0x845b56,[.24,.039,0],[1,1,1]).rotation.z = -1.43;
  } else if (shot.prop === 'cart') {
    box(prop,0xa57863,[0,.07,0],[.82,.25,.62],true);
    box(prop,0xc19877,[0,.25,0],[.71,.12,.54],true);
    for (const x of [-.24,.24]) {
      mesh(circle,prop,0x49445f,[x,-.10,.32],[.17,.065,.17]).rotation.x = Math.PI/2;
    }
  } else if (shot.prop === 'map') {
    box(prop,0x45696e,[0,0,0],[1.42,.06,.84],true);
    box(prop,0x6eaccc,[0,.036,0],[.30,.032,.80]);
    box(prop,0xdab08a,[0,.08,0],[.74,.05,.14]);
    for (const x of [-.47,.47]) box(prop,0xd9a17e,[x,.14,.1],[.29,.25,.29],true);
    details.push(mesh(pool,prop,0xffe9a1,[-.48,.17,0],[.065,.065,.065],.75));
  } else if (shot.prop === 'door') {
    box(prop,0x75506b,[0,1.08,0],[1.23,2.16,.19],true);
    box(prop,0xe6b286,[.43,1.08,.12],[.09,.09,.09],true);
  }
  if (shot.effect === 'rain') {
    for (let drop=0; drop<18; drop++) {
      details.push(box(prop,0xa6e1f1,[(drop % 6)*.25-.63,0,(drop % 4)*.14-.18],
        [.015,.10,.015],false,.55));
    }
  }
}

const palettes = {
  day: [0x9cbfe4,0xffdfb4,2.0],
  dusk: [0xf6ad93,0xffcc9a,1.94],
  night: [0x54678e,0x9eacff,1.30]
};
const framing = {
  wide: [8.6,3.36,1.9], medium: [5.45,2.31,1.36], closeup: [3.66,2.02,1.55],
  low: [5.6,1.14,1.45], over: [5.3,2.76,1.34]
};
const tint = new T.Color();
const lightTint = new T.Color();
const warm = new T.Color(0xffd29b);
const finish = new T.Color(0xf6ad93);

function frame(next, u, seconds) {
  if (shot !== next) setup(next);
  const colorReveal = shot.colorReveal;
  const reveal = colorReveal ? T.MathUtils.smoothstep(u,.12,.73) : 0;
  const [background,sunColor,brightness] = palettes[shot.time];
  scene.background = tint.set(background).lerp(finish,reveal);
  fog.color.copy(tint);
  sun.color.copy(lightTint.set(sunColor).lerp(warm,reveal));
  sun.intensity = brightness + reveal;
  sky.intensity = 1.55 + reveal*.48;

  for (const {material,original,drained,band} of colorVariants.values()) {
    const arrival = .1 + band*.046;
    const amount = colorReveal ? T.MathUtils.smoothstep(u,arrival,arrival+.15) : 0;
    material.color.copy(drained).lerp(original,amount);
    material.emissive.copy(material.color);
  }
  const radius = .15+Math.max(0,u-.09)*22;
  ripple.scale.set(radius,radius,1);
  ripple.material.opacity = colorReveal && u>.09 ? .52*(1-T.MathUtils.smoothstep(u,.37,.84)) : 0;
  hands.rotation.z = -reveal*1.04;

  world.visible=!ferryDock;
  const raised=ferryDock?animateFerryDock(ferryDock,shot.effect,u,seconds):0;
  const running = shot.pose === 'run';
  const focusX = zones[shot.setting];
  const x = focusX + (running ? -1.25 + 2.5*u : 0);
  const z = -.47;
  const group = actors.length > 1;
  actors.forEach((actor, index) => {
    const side = index % 2 === 1 ? 1 : -1;
    const runningActor = running && index === 0;
    const pointing = index === 0 && shot.pose === 'point';
    const startled = index === 0 && (shot.pose === 'surprised' || shot.emotion === 'shock');
    const stride = Math.sin(seconds*15);
    actor.root.position.set(x+(index ? side*1.4 : 0),.028,z-index*.38);
    actor.root.rotation.y = runningActor ? .73 : -.10-index*.22;
    actor.rig.position.y = runningActor ? Math.abs(stride)*.10 : Math.sin(seconds*4+index)*.02;
    actor.head.rotation.y = Math.sin(seconds*2.1+index)*.12;
    actor.arms[0].rotation.x = runningActor ? -.57*stride : (startled ? -1.22 : .09*Math.sin(seconds*4));
    actor.arms[1].rotation.x = pointing ? -1.47 : orb && !index ? -1.02 : runningActor ? .57*stride : -.1*Math.sin(seconds*4);
    actor.legs[0].rotation.x = runningActor ? .65*stride : 0;
    actor.legs[1].rotation.x = -actor.legs[0].rotation.x;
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
    const blink = Math.abs((seconds+.15*index)%3.1-2.77)<.056;
    actor.eyes.forEach(eye => eye.scale.y = blink ? .014 : .084);
    actor.mouth.scale.y = startled ? .084 : .048;
  });

  if (shot.prop === 'door') {
    prop.position.set(focusX+1.03,0,-2.3);
    prop.rotation.set(0,-u*.42,0);
  } else if (shot.prop === 'bench') {
    prop.position.set(x+(group ? -1.4 : 1.12),0,z-.30);
    prop.rotation.set(0,-.30,0);
    if (shot.effect === 'rain') {
      details.forEach((drop, i) => drop.position.y = .15 + ((i*.24 - seconds*2.3 + 120) % .92));
    }
  } else {
    prop.position.set(x+.52,1.56+Math.sin(seconds*4)*.10,z+.55);
    if (shot.effect === 'lift') prop.position.y += T.MathUtils.smoothstep(u,.16,.92)*.86;
    if (spec.colorStory && orb && shot.setting === 'street') {
      prop.position.lerp(pulseOrigin,T.MathUtils.smoothstep(u,.60,.94));
    }
    prop.rotation.set(orb ? seconds*.61 : 0,orb ? seconds*1.66 : Math.sin(seconds)*.15,0);
  }
  if (shot.prop === 'map') {
    prop.rotation.x = .45;
    details[0].position.x = -.48+.96*T.MathUtils.smoothstep(u,.15,.83);
  }
  const spotlight = orb || shot.effect === 'glow';
  orbLamp.position.copy(spotlight ? prop.position : pulseOrigin);
  orbLamp.intensity = spotlight ? 3.3+Math.sin(seconds*7)*.85 : reveal*(1-reveal)*12;
  lantern.position.copy(orbLamp.position);
  lantern.scale.setScalar(orb ? .83 : 1.8);
  lantern.material.uniforms.strength.value = spotlight ? .70 : reveal*(1-reveal);
  const cameraKey = group && shot.camera === 'closeup' ? 'medium' : shot.camera;
  const [distance,height,target] = framing[cameraKey];
  const side = (shot.id % 2 ? -1 : 1);
  const establishing = shot.setting === 'street' && cameraKey === 'wide';
  const followingOrb = spec.colorStory && orb && shot.setting === 'street'
    ? T.MathUtils.smoothstep(u,.60,.95) : 0;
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
  } else if (spec.colorStory && shot.id === 0 && u < .24) {
    camera.position.set(-.18,4.52,1.08-u*.63);
    camera.lookAt(-.9,4.29,-3.2);
  } else {
    const cameraOffset = cameraKey === 'over' ? 2.50 : 1.07;
    camera.position.set(x+side*(cameraOffset-u*.53),height+followingOrb*1.25,z+distance-u*.46);
    camera.lookAt(x+(group ? .29 : .10)-followingOrb*.58,
                  (establishing ? 3.08 : target)+followingOrb*2.1,
                  z-(establishing ? 1.34 : 0)-followingOrb*1.5);
  }
  lantern.quaternion.copy(camera.quaternion);
  renderer.render(scene,camera);
}

window.renderFrame = (index,u,seconds) => {
  frame(spec.shots[index],u,seconds);
  return renderer.domElement.toDataURL('image/jpeg',.91).split(',')[1];
};
frame(spec.shots[0],0,0);
