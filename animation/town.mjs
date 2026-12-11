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
  library: 67, underground: 85, dock: 106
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

let actors = [], shot, prop, orb, details = [], bridgeMap, bridgeLandscape;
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
  bridgeMap = bridgeLandscape = null;
  if (bridgeMapStates.has(shot.effect)) {
    bridgeMap=makeBridgeExchange(moving,zones[shot.setting],shot.effect!=='bridge_exchange_diagram');
  } else if (bridgeLandscapeStates.has(shot.effect)) {
    bridgeLandscape=makeBridgeLandscape(moving,zones[shot.setting]);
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

  world.visible = !(bridgeMap||bridgeLandscape);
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
  if (shot.prop === 'map' && !bridgeMap) {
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
