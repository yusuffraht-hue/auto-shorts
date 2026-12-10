import { shadowStage } from './shadow-stage.mjs';
import { marketStage } from './market-stage.mjs';
import { letterActors } from './letter-actors.mjs';
import { letterStage } from './letter-stage.mjs';
import { buttonStage } from './button-stage.mjs';
import { worldStage } from './world-stage.mjs';
import { mysteryStage } from './mystery-stage.mjs';
import { kingdomStage } from './kingdom-stage.mjs';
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
  library: 67, underground: 85, dock: 106, ferry: 104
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

// Reusable original dock built from local primitives.
const dockX = zones.dock;
box(world,0x263c63,[dockX,-.21,-1.5],[28,.25,33]);
for (let plank=0; plank<14; plank++)
  box(world,[0x80596e,0x916579,0x735267][plank%3],[dockX,.017,2.72-plank*.42],[3.85,.12,.40],true);
for (const x of [-1.83,1.83]) for (const z of [-2.78,-.82,1.80]) {
  box(world,0x49384f,[dockX+x,.41,z],[.22,.96,.22],true);
  box(world,0xa37383,[dockX+x,.93,z],[.28,.06,.27],true);
}
for (let i=0; i<18; i++)
  box(world,[0x4d7895,0x426585,0x537f9b][i%3],
      [dockX+(i%2 ? -1 : 1)*(2.07+(i%6)*.68),-.077,2.0-i*.46],[.58+(i%3)*.24,.015,.028],true,.14);
for (let i=0; i<7; i++)
  box(world,0x3a4166,[dockX-6+i*1.9,.08,-11.2-(i%3)*.75],[1.12+(i%2)*.82,.63,1.17],true);
box(world,0x49384f,[dockX+1.53,1.12,-2.89],[.19,2.24,.20],true);
box(world,0x49384f,[dockX+1.27,2.18,-2.89],[.69,.12,.15],true);
box(world,0xf4c480,[dockX+1.02,1.98,-2.86],[.20,.24,.20],true,.65);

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

const keyCabinetStates = new Set(['key_swap','tomorrow_label','trade_wait','key_paid']);
let exchangeLights = [];
let exchangeSignGeometry, exchangeSignMaterial;
function labelTomorrow(parent) {
  if (!exchangeSignMaterial) {
    const canvas = document.createElement('canvas');
    canvas.width = 640;
    canvas.height = 144;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = '#163443';
    ctx.fillRect(0,0,canvas.width,canvas.height);
    ctx.fillStyle = '#fff6dc';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = 'bold 92px sans-serif';
    ctx.fillText('TOMORROW',320,74);
    const texture = new T.CanvasTexture(canvas);
    texture.colorSpace = T.SRGBColorSpace;
    exchangeSignGeometry = new T.PlaneGeometry(.90,.204);
    exchangeSignMaterial = new T.MeshBasicMaterial({map:texture,toneMapped:false});
  }
  const sign = new T.Mesh(exchangeSignGeometry,exchangeSignMaterial);
  sign.position.set(0,1.256,.245);
  parent.add(sign);
}

function makeKey(parent, redTag = false) {
  mesh(new T.TorusGeometry(.13,.04,8,18), parent, 0xffc969, [0,.18,0], [1,1,1], .17);
  box(parent,0xffc969,[0,-.08,0],[.08,.36,.07],true,.17);
  box(parent,0xffc969,[.067,-.23,0],[.16,.064,.07],true,.17);
  if (redTag) box(parent,0xff3f4d,[.16,.22,.032],[.22,.17,.07],true,.20);
}

function makeLunchbox(parent, withCard) {
  box(parent,0xf7bb38,[0,-.10,0],[.54,.08,.40],true);
  for (const side of [-1,1]) {
    box(parent,0xf7bb38,[side*.238,.012,0],[.064,.20,.40],true);
    box(parent,0xf7bb38,[0,.012,side*.174],[.48,.20,.052],true);
  }
  box(parent,0x403850,[0,.021,.207],[.127,.106,.034],true);
  const lid = new T.Group();
  parent.add(lid);
  lid.position.set(0,.139,-.195);
  box(lid,0xffdb62,[0,0,.195],[.55,.08,.41],true);
  box(lid,0x9d6234,[0,.115,.195],[.24,.055,.082],true);
  for (const side of [-1,1])
    box(lid,0x9d6234,[side*.112,.074,.195],[.054,.084,.082],true);
  if (withCard) {
    box(parent,0xfbefe1,[0,-.038,.020],[.374,.018,.236],true);
    box(parent,0x357f69,[0,-.026,-.063],[.344,.008,.057]);
    box(parent,0x51475d,[-.097,-.026,.033],[.092,.007,.067],true);
    for (const z of [.023,.057]) box(parent,0x667484,[.049,-.026,z],[.104,.007,.014]);
  }
  return lid;
}

const cartWheelRadius = .16;
function floorCart(parent, carriesBooks) {
  box(parent,0xa57863,[0,.30,0],[.87,.26,.54],true);
  box(parent,0xc19877,[0,.44,0],[.84,.10,.55],true);
  box(parent,0x765666,[-.36,.39,0],[.11,.23,.54],true);
  const wheels = [];
  for (const x of [-.30,.30]) for (const z of [-.29,.29]) {
    const wheel = new T.Group();
    wheel.position.set(x,cartWheelRadius,z);
    parent.add(wheel);
    mesh(circle,wheel,0x37364d,[0,0,0],[cartWheelRadius,.077,cartWheelRadius]).rotation.x = Math.PI/2;
    mesh(circle,wheel,0xe2b084,[0,0,.047],[.049,.018,.049]).rotation.x = Math.PI/2;
    box(wheel,0x978b9c,[.09,0,.051],[.06,.023,.014],true);
    wheels.push(wheel);
  }
  if (carriesBooks) for (const [i,color] of [0xa95264,0x657d91,0x4e8e79].entries()) {
    const y = .53+i*.072;
    box(parent,color,[.04,y,0],[.52,.072,.32],true);
    box(parent,0xf2dfc5,[.05,y,.157],[.44,.041,.015],true);
  }
  return wheels;
}

function tapeArrow(parent, x, z) {
  const arrow = new T.Group();
  parent.add(arrow);
  arrow.position.set(x,.072,z);
  box(arrow,0xf6ce69,[-.19,0,0],[.51,.012,.13],false,.15);
  for (const sign of [-1,1])
    box(arrow,0xf6ce69,[.103,.002,sign*.088],[.23,.011,.13],false,.15)
      .rotation.y = sign*.67;
  return arrow;
}

let actors = [], shot, prop, orb, lunchLid, details = [], cartWheels = [];
let routeMarker, tapeFlap, routeHand, pairPanels, scarfTail, gateHinge, returnLeaf, returnGlow, returnLight, returnLock;

function knottedScarf(parent) {
  const red = 0xb93457, hem = 0xe67a80;
  for (const side of [-1,1])
    box(parent,red,[side*.087,.03,.01],[.18,.15,.14],true).rotation.z = side*.28;
  box(parent,0xe06478,[0,.02,.065],[.14,.13,.115],true);
  const tail = new T.Group();
  parent.add(tail);
  tail.position.set(.04,.02,.044);
  box(tail,red,[.085,-.25,.023],[.21,.50,.085],true).rotation.z = .26;
  box(tail,hem,[.139,-.463,.053],[.19,.064,.037],true).rotation.z = .26;
  for (const dx of [-.053,0,.053])
    box(tail,hem,[.143+dx,-.511,.048],[.022,.086,.032],true).rotation.z = .26;
  return tail;
}

function returnDoor(parent, x, y, z) {
  const blue = 0x407bbe;
  box(parent,0x689ace,[x- .60,y+1.33,z],[.16,2.53,.16],true,.22);
  box(parent,0x689ace,[x+ .60,y+1.33,z],[.16,2.53,.16],true,.22);
  box(parent,0x8ecaff,[x,y+2.61,z],[1.37,.16,.18],true,.30);
  box(parent,0x456593,[x,y+.085,z],[1.35,.16,.81],true);
  const glowMaterial = new T.MeshBasicMaterial({color:0xffdb99,transparent:true,opacity:0,depthWrite:false,toneMapped:false});
  const glow = new T.Mesh(new T.PlaneGeometry(1.0,2.39),glowMaterial);
  parent.add(glow);
  glow.position.set(x,y+1.35,z-.11);
  const hinge = new T.Group();
  parent.add(hinge);
  hinge.position.set(x-.51,y+.16,z+.05);
  box(hinge,blue,[.51,1.15,0],[1.02,2.29,.14],true,.09);
  box(hinge,0xa2c9fc,[.51,1.53,.079],[.69,.59,.035],true,.17);
  box(hinge,0xf4c675,[.89,1.13,.12],[.15,.10,.12],true,.23);
  const bulb = mesh(pool,parent,0xffd68b,[x,y+2.605,z+.12],[.123,.079,.040],.88);
  bulb.visible = false;
  return [hinge,glow,bulb];
}

function roomDoorPair(parent, focusX) {
  const panels = [];
  const z = -1.65;
  box(parent,0x5a4b65,[focusX,1.49,z-.35],[3.45,2.98,.29],true);
  box(parent,0x866671,[focusX,.13,z-.10],[3.35,.24,.80],true);
  for (const [dx,color,recess,accent] of [[-.76,0xd39b55,0xf0bd71,0xffd696],[.76,0x3878b5,0x38306b,0x7da8ee]]) {
    const x = focusX+dx;
    box(parent,recess,[x,1.28,z-.16],[1.07,2.30,.052],true,.35);
    if (dx > 0) {
      for (const [i,tint] of [0x6ec6db,0x419abe,0x315884].entries())
        box(parent,tint,[x,1.51-i*.34,z-.129],[.99,.30,.022],false,.23);
    }
    for (const side of [-1,1]) box(parent,accent,[x+side*.55,1.27,z],[.12,2.42,.135],true,.24);
    box(parent,accent,[x,2.45,z],[1.20,.13,.15],true,.24);
    box(parent,accent,[x,2.69,z-.08],[.44,.18,.15],true,.46);
    const hinge = new T.Group();
    parent.add(hinge);
    hinge.position.set(x-.50,.144,z+.053);
    box(hinge,color,[.50,1.09,0],[1.00,2.19,.13],true);
    box(hinge,accent,[.50,1.46,.072],[.69,.56,.038],true,.12);
    box(hinge,0x46354c,[.84,.99,.092],[.17,.055,.096],true);
    panels.push(hinge);
  }
  return panels;
}
const fog = new T.FogExp2(0x79a3cf, .05);
scene.fog = fog;

const episodeStages=[worldStage,mysteryStage,kingdomStage,buttonStage,letterStage,letterActors,marketStage,shadowStage].map(make=>make({T,box,mesh,pool,circle}));
let episodeStage=null;

function setup(next) {
  moving.clear();
  shot = next;
  actors = shot.chars.map(character);
  prop = new T.Group();
  details = [];
  moving.add(prop);
  orb = shot.prop === 'orb';
  lunchLid = null;
  cartWheels = [];
  routeMarker = tapeFlap = routeHand = pairPanels = scarfTail = gateHinge = returnLeaf = returnGlow = returnLight = returnLock = null;
  const matches=episodeStages.filter(stage=>stage.matches(shot.effect));
  if (matches.length>1) throw new Error('Ambiguous episode scene effect: '+shot.effect);
  episodeStage=matches[0]?.create({moving,focusX:zones[shot.setting],shot,actors})??null;
  world.visible=!episodeStage;
  if (episodeStage) {
    prop.visible=false;
  } else if (shot.prop === 'scarf' && shot.effect === 'shared_scarf') {
    box(prop,0xb93457,[0,0,0],[1.36,.11,.18],true);
    for (const side of [-1,1]) {
      box(prop,0xe67a80,[side*.60,0,.004],[.07,.12,.19],true);
      for (const z of [-.058,0,.058])
        box(prop,0xe67a80,[side*.70,-.035,z],[.105,.052,.026],true);
    }
  } else if (shot.prop === 'scarf') {
    scarfTail = knottedScarf(prop);
    const x = zones[shot.setting]+.76;
    box(moving,0x4b3b54,[x,.69,.39],[.29,1.24,.28],true);
    box(moving,0xa37383,[x,1.32,.39],[.36,.075,.36],true);
  } else if (shot.prop === 'empty_bed') {
    const x = zones[shot.setting]+.62;
    box(moving,0x5f455b,[x,.35,-.46],[1.33,.44,2.23],true);
    box(moving,0xe3d9df,[x,.64,-.46],[1.27,.21,2.15],true);
    box(moving,0x62819b,[x,.77,-.12],[1.29,.11,1.46],true);
    box(moving,0xf2e3d5,[x,.81,-1.24],[.85,.17,.53],true);
    box(moving,0xb93457,[x+.12,.85,.44],[.44,.076,.39],true).rotation.y = -.22;
    for (const dx of [-.11,-.03,.05,.13])
      box(moving,0xe67a80,[x+.12+dx,.86,.66],[.041,.041,.09],true).rotation.y = -.22;
  } else if (shot.prop === 'door' && shot.effect === 'dream_return_ending') {
    const x = zones[shot.setting], bed = x+.77;
    box(moving,0x57475d,[bed,.36,-.64],[1.27,.45,2.29],true);
    box(moving,0xded5d6,[bed,.64,-.64],[1.24,.21,2.11],true);
    box(moving,0x62819b,[bed,.76,-.12],[1.27,.12,1.21],true);
    box(moving,0xf4e1d2,[bed,.78,-1.42],[.91,.14,.63],true);
    box(moving,0x716080,[bed,.96,-1.79],[1.30,.55,.15],true);
    [returnLeaf,returnGlow,returnLight] = returnDoor(moving,x-.80,.07,-1.74);
    returnLock = new T.Group();
    returnLock.position.set(.87,1.37,.12);
    returnLeaf.add(returnLock);
    box(returnLock,0xefbc70,[0,0,0],[.21,.05,.06],true,.22);
    scarfTail = knottedScarf(prop);
  } else if (shot.prop === 'door' && ['return_door_dawn','return_door_release'].includes(shot.effect)) {
    [returnLeaf,returnGlow,returnLight] = returnDoor(moving,zones[shot.setting]+.38,.09,-.91);
  } else if (shot.prop === 'door_pair') {
    const x = zones[shot.setting];
    pairPanels = roomDoorPair(moving,x);
    if (shot.effect === 'door_birthday') {
      box(moving,0x896371,[x-.33,.94,.87],[.98,.10,.70],true);
      box(moving,0x5f4358,[x-.33,.44,.87],[.20,.88,.18],true);
      mesh(circle,moving,0xe4b68a,[x-.33,1.09,.87],[.33,.22,.33]);
      mesh(circle,moving,0xf9dfbd,[x-.33,1.21,.87],[.33,.045,.33]);
      box(moving,0x6aaeac,[x-.33,1.32,.87],[.051,.18,.054],true);
      mesh(pool,moving,0xffd082,[x-.33,1.44,.87],[.044,.072,.046],.85);
    }
  } else if (orb) {
    mesh(new T.IcosahedronGeometry(1,1), prop, 0x81fff1, [0,0,0], [.23,.23,.23], 1);
    for (let i=0;i<7;i++) {
      mesh(pool, prop, 0xc6fff8, [.39*Math.cos(i*.9),.11*Math.sin(i*2),.31*Math.sin(i*.9)], [.025,.025,.025], 1);
    }
  } else if (shot.prop === 'locked_gate' && ['tagged_key_open','gate_rattle','empty_key_hook'].includes(shot.effect)) {
    const x = zones[shot.setting], gateZ = -.72;
    for (const dx of [-.81,.81]) {
      box(moving,0x526477,[x+dx,1.31,gateZ],[.18,2.62,.23],true);
      box(moving,0xbc8e71,[x+Math.sign(dx)*1.64,1.42,gateZ-.10],[1.48,2.84,.24],true);
    }
    box(moving,0x526477,[x,2.63,gateZ],[1.76,.17,.23],true);
    box(moving,0x8fdaad,[x,.075,gateZ-.60],[1.46,.08,1.18],true,.20);
    gateHinge = new T.Group();
    moving.add(gateHinge);
    gateHinge.position.set(x-.72,.09,gateZ);
    for (const i of [0,1,2,3,4,5])
      box(gateHinge,0x526b8c,[.10+i*.24,1.14,0],[.072,2.26,.085],true);
    for (const y of [.11,1.02,2.27])
      box(gateHinge,0x5c7794,[.73,y,0],[1.45,.085,.11],true);
    box(moving,0xcf965e,[x+.81,1.46,gateZ+.15],[.24,.24,.15],true,.18);
    box(moving,0x352437,[x+.81,1.46,gateZ+.235],[.07,.08,.025],true);
    box(moving,0xcf965e,[x+.81,1.46,gateZ-.14],[.24,.24,.15],true,.18);
    if (shot.effect === 'tagged_key_open') makeKey(prop,true);
    if (shot.effect === 'empty_key_hook') {
      box(moving,0xe14958,[x+1.07,1.76,gateZ+.295],[.31,.30,.08],true,.24);
      mesh(new T.TorusGeometry(.073,.018,8,20,Math.PI*1.45),moving,0xffd392,
        [x+1.07,1.754,gateZ+.352],[1,1,1],.18).rotation.z=.63;
      box(moving,0xffbf78,[x+1.071,1.83,gateZ+.353],[.046,.09,.064],true,.18);
    }
  } else if (shot.prop === 'key_exchange' && keyCabinetStates.has(shot.effect)) {
    const cabinet = new T.Group();
    const x = zones[shot.setting];
    moving.add(cabinet);
    cabinet.position.set(x,0,0);
    box(cabinet,0x37536b,[0,.88,-.22],[1.62,1.76,.77],true);
    for (const y of [1.63,1.00]) {
      box(cabinet,0xc49158,[0,y,.20],[1.13,.29,.12],true);
      box(cabinet,0x141522,[0,y,.27],[.88,.16,.045],true);
      box(cabinet,0x9cbdc1,[0,y-.104,.54],[1.00,.052,.64],true);
    }
    box(cabinet,0x72b8c1,[0,1.88,-.20],[1.65,.25,.80],true);
    labelTomorrow(cabinet);
    exchangeLights = [1.62,1.00].map(y=>{
      const color = y>1.4 ? 0xffca55 : 0xff4c5e;
      return mesh(pool,cabinet,color,[.67,y,.22],[.077,.077,.077],.9);
    });
    for (let i=0;i<2;i++) {
      const key = new T.Group();
      prop.add(key);
      makeKey(key,i===1);
      key.rotation.set(-Math.PI/2,0,i===1 ? .31 : -.25);
    }
  } else if (shot.prop === 'key') {
    makeKey(prop, ['key_handoff_red','key_through_gate'].includes(shot.effect));
    if (shot.effect === 'key_through_gate') {
      const x = zones[shot.setting], z = -.12;
      for (const dz of [-.95,-.71,-.47,-.23,.41,.65])
        box(moving,0x526b8c,[x,1.27,z+dz],[.082,2.28,.074],true);
      for (const y of [.16,.95,2.41])
        box(moving,0x5c7794,[x,y,z-.15],[.11,.085,1.65],true);
      box(moving,0x526477,[x,1.29,z-.99],[.19,2.54,.17],true);
    }
  } else if (shot.prop === 'lunchbox') {
    lunchLid = makeLunchbox(prop, shot.effect === 'card_reveal');
    if (shot.effect === 'return_slide') {
      const chute = new T.Group();
      moving.add(chute);
      chute.position.set(zones[shot.setting]+.49,0,-.85);
      box(chute,0x43536d,[0,.52,0],[1.15,1.04,.66],true);
      box(chute,0x73829a,[0,1.54,0],[1.15,.16,.66],true);
      for (const side of [-1,1])
        box(chute,0x73829a,[side*.50,1.281,0],[.16,.46,.66],true);
      box(chute,0x24273c,[0,1.281,-.31],[.89,.51,.055]);
      box(chute,0xbbc9d2,[0,1.004,.72],[.89,.12,1.74],true);
    } else {
      box(moving,0x755368,[zones[shot.setting]+.32,1.015,.05],[1.66,.11,1.15],true);
      for (const side of [-1,1])
        box(moving,0x5c4359,[zones[shot.setting]+.32+side*.62,.49,.38],[.136,1.02,.15],true);
    }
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
    if (shot.effect === 'dock_bell_warning') {
      const x = zones[shot.setting]+1.83;
      box(moving,0x49384f,[x+.40,1.55,-1.48],[.19,3.04,.22],true);
      box(moving,0x49384f,[x+.03,2.99,-1.48],[.96,.15,.22],true);
      box(moving,0xbb916c,[x-.10,2.76,-1.48],[.066,.42,.067],true);
      const profile = [[.23,-.13],[.23,-.10],[.19,-.08],[.15,.07],[.12,.14],[.06,.18]]
        .map(([r,h]) => new T.Vector2(r,h));
      mesh(new T.LatheGeometry(profile,20),prop,0xffcd6d,[0,0,0],[1,1,1],.24);
      mesh(pool,prop,0xd78e53,[0,-.135,0],[.042,.076,.042]);
    } else {
      mesh(new T.ConeGeometry(.23,.34,24,1,true),prop,0xf0bc65,[0,.05,0],[1,1,1],.11);
      mesh(pool,prop,0x9c674f,[0,-.13,0],[.067,.067,.067]);
    }
  } else if (shot.prop === 'pencil') {
    const stem = box(prop,0xdd9f53,[0,0,0],[.41,.057,.060],true);
    stem.rotation.z = .16;
    mesh(new T.ConeGeometry(.043,.13,8),prop,0x845b56,[.24,.039,0],[1,1,1]).rotation.z = -1.43;
  } else if (shot.prop === 'route_arrow') {
    const x = zones[shot.setting];
    actors.forEach(actor => actor.root.visible = false);
    routeMarker = tapeArrow(moving,x+.04,.13);
    box(moving,0x806055,[x-.015,.11,-.80],[.66,.10,.41],true);
    const lunch = new T.Group();
    moving.add(lunch);
    lunch.position.set(x,.30,-.80);
    makeLunchbox(lunch,false);
    box(moving,0x806055,[x+.70,.11,.04],[.58,.10,.48],true);
    for (const [i,color] of [0xa95264,0x657d91,0x4e8e79].entries())
      box(moving,color,[x+.70,.20+i*.065,.04],[.42,.062,.34],true);
    if (shot.effect === 'arrow_correct') {
      routeHand = new T.Group();
      moving.add(routeHand);
      const shirt = new T.Color().setRGB(...shot.chars[0].shirt,T.SRGBColorSpace);
      const skin = new T.Color().setRGB(...shot.chars[0].skin,T.SRGBColorSpace);
      box(routeHand,shirt,[-.46,.08,.04],[.76,.20,.21],true);
      box(routeHand,skin,[-.085,.022,0],[.195,.13,.177],true);
    }
  } else if (shot.prop === 'cart' && ['cart_route','cart_books','cart_tape'].includes(shot.effect)) {
    const carriesBooks = shot.effect === 'cart_books';
    cartWheels = floorCart(prop,carriesBooks);
    if (shot.effect === 'cart_tape') {
      actors.forEach(actor => actor.root.visible = false);
      tapeFlap = new T.Group();
      moving.add(tapeFlap);
      tapeFlap.position.set(zones[shot.setting]-.02,.077,.88);
      box(tapeFlap,0xf6ce69,[.13,0,0],[.29,.028,.14],true,.14);
      tapeArrow(moving,zones[shot.setting]+.39,.88).scale.setScalar(.70);
    } else if (!carriesBooks) for (const dx of [-.84,-.17,.50,1.17]) {
      const x = zones[shot.setting]+dx;
      box(moving,0xf6ce69,[x,.064,.82],[.28,.008,.075],false,.22);
      for (const sign of [-1,1])
        box(moving,0xf6ce69,[x+.12,.065,.82+sign*.055],[.14,.007,.074],false,.22)
          .rotation.y = sign*.66;
    }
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
  } else if (shot.prop === 'door' && shot.effect === 'home_locked_out') {
    const x = zones[shot.setting], z = -.94;
    prop.position.set(x,0,z);
    box(prop,0x453752,[0,1.48,-.39],[3.8,2.99,.22],true);
    box(prop,0xc09180,[.37,1.35,-.16],[1.25,2.58,.22],true);
    box(prop,0x5f526f,[.37,1.32,-.015],[1.07,2.39,.13],true);
    box(prop,0xffbb71,[.37,1.86,.06],[.60,.63,.04],true,.65);
    for (const off of [-.75,.75])
      box(prop,0x968793,[.37+off,1.33,.06],[.13,2.42,.16],true);
    box(prop,0xefbc77,[.72,1.03,.104],[.14,.19,.13],true,.21);
    box(prop,0x2d293a,[.72,1.005,.183],[.048,.065,.035],true);
    box(prop,0x968793,[.03,.22,.32],[2.48,.27,.80],true);
    box(prop,0x8d716f,[.03,.078,.64],[2.56,.16,.85],true);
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
  episodeStage?.frame(u,seconds);

  const dockScarf = shot.setting === 'dock' && shot.effect === 'dock_scarf';
  const returnRelease = shot.effect === 'return_door_release';
  const bedroomWake = shot.effect === 'dream_return_ending';
  const awake = bedroomWake ? T.MathUtils.smoothstep(u,.09,.54) : 0;
  const returnOpen = returnLeaf ? (returnRelease
    ? 1-T.MathUtils.smoothstep(u,.76,.97) : bedroomWake ? 1-T.MathUtils.smoothstep(u,.42,.78)
    : T.MathUtils.smoothstep(u,.17,.72)) : 0;
  const sisterCross = returnRelease ? T.MathUtils.smoothstep(u,.20,.78) : 0;
  if (returnLeaf) returnLeaf.rotation.y = 1.67*returnOpen;
  const birthdayDoor = shot.effect === 'door_birthday';
  const emptyBed = shot.effect === 'sleep_absence';
  const siblingHush = shot.effect === 'sibling_hush';
  const keySwap = shot.effect === 'key_swap';
  const keyCabinet = shot.prop === 'key_exchange' && keyCabinetStates.has(shot.effect);
  const gateHandoff = shot.effect === 'key_through_gate';
  const homeLocked = shot.effect === 'home_locked_out';
  const goldPalm = shot.effect === 'gold_key_palm';
  const present = T.MathUtils.smoothstep(u,.10,.53);
  const keyHandoff = ['key_handoff','key_handoff_red','key_through_gate'].includes(shot.effect) && actors.length === 2;
  const gateRattle = shot.effect === 'gate_rattle';
  const gateHook = shot.effect === 'empty_key_hook';
  const gateUnlock = shot.effect === 'tagged_key_open';
  const grip = gateRattle ? T.MathUtils.smoothstep(u,.03,.29) : 0;
  const shake = grip*Math.sin(u*38)*Math.sin(Math.PI*u);
  const gateOpen = gateUnlock ? T.MathUtils.smoothstep(u,.45,.71) : 0;
  const gateWalk = gateUnlock ? T.MathUtils.smoothstep(u,.64,.95) : 0;
  const gateInsert = gateUnlock ? T.MathUtils.smoothstep(u,.06,.32) : 0;
  const gateTurn = gateUnlock ? T.MathUtils.smoothstep(u,.32,.45) : 0;
  const offer = T.MathUtils.smoothstep(u,.12,.53);
  const accept = T.MathUtils.smoothstep(u,.31,.53);
  const retract = T.MathUtils.smoothstep(u,.61,.91);
  const bellWarning = shot.effect === 'dock_bell_warning';
  const hush = siblingHush ? T.MathUtils.smoothstep(u,.07,.48) : 0;
  const indicate = bellWarning ? T.MathUtils.smoothstep(u,.14,.62) : 0;
  const scarfPull = shot.setting === 'dock' && shot.effect === 'shared_scarf';
  const grab = scarfPull ? T.MathUtils.smoothstep(u,.06,.63) : 0;
  const tug = scarfPull ? .055*Math.sin(seconds*11)*T.MathUtils.smoothstep(u,.60,.92) : 0;
  const returning = shot.prop === 'lunchbox' && shot.effect === 'return_slide';
  const opening = lunchLid && shot.effect === 'open_lid';
  const cardReveal = lunchLid && shot.effect === 'card_reveal';
  const openingProgress = opening ? T.MathUtils.smoothstep(u,.25,.69) : cardReveal ? 1 : 0;
  const rollingCart = cartWheels.length !== 0;
  const snag = shot.effect === 'cart_tape';
  const cartTravel = snag
    ? .69*T.MathUtils.smoothstep(u,.04,.44)-.13*T.MathUtils.smoothstep(u,.50,.83)
    : 2.2*T.MathUtils.smoothstep(u,.03,.92);
  const choosingBlue = pairPanels && shot.effect === 'choose_blue_door';
  const offeringGold = pairPanels && shot.effect === 'offer_gold_door';
  const doorWalk = choosingBlue ? T.MathUtils.smoothstep(u,.11,.55) : 0;
  const reachDoor = choosingBlue ? T.MathUtils.smoothstep(u,.50,.74) : 0;
  const running = shot.pose === 'run' && !lunchLid && !rollingCart && !pairPanels;
  const focusX = zones[shot.setting];
  const x = focusX + (running ? -1.25 + 2.5*u : 0);
  const z = -.47;
  const group = actors.length > 1;
  actors.forEach((actor, index) => {
    const side = index % 2 === 1 ? 1 : -1;
    const runningActor = running && index === 0;
    const pointing = index === 0 && shot.pose === 'point' && !bellWarning;
    const reaction = returning && index === 0 ? T.MathUtils.smoothstep(u,.23,.54) : 0;
    const startled = index === 0 && (shot.pose === 'surprised' || shot.emotion === 'shock' || reaction > .4);
    const stride = Math.sin(seconds*15);
    actor.root.position.set(x+(lunchLid ? -.73 : 0)+(index ? side*1.4 : 0),.028,z-index*.38);
    actor.root.rotation.y = runningActor ? .73 : -.10-index*.22;
    actor.rig.position.y = runningActor ? Math.abs(stride)*.10 : Math.sin(seconds*4+index)*.02;
    actor.head.rotation.y = Math.sin(seconds*2.1+index)*.12 + reaction*.37;
    actor.arms[0].rotation.x = runningActor ? -.57*stride : (startled ? -1.22 : .09*Math.sin(seconds*4));
    const reach = opening && index === 0 ? T.MathUtils.smoothstep(u,.10,.29) : 0;
    actor.arms[1].rotation.z = reach*.86;
    actor.arms[1].rotation.x = reach ? -.82*reach-openingProgress*.52 : pointing ? -1.47 : orb && !index ? -1.02 : runningActor ? .57*stride : -.1*Math.sin(seconds*4);
    actor.legs[0].rotation.x = runningActor ? .65*stride : 0;
    actor.legs[1].rotation.x = -actor.legs[0].rotation.x;
    if (pairPanels) {
      if (index === 0 && choosingBlue) {
        actor.root.position.set(focusX-.62+1.05*doorWalk,.026,.47-doorWalk*1.58);
        actor.root.rotation.y = 2.40+doorWalk*.64;
        const walkCycle = Math.sin(seconds*12)*(1-T.MathUtils.smoothstep(u,.50,.60));
        actor.legs[0].rotation.x = .44*walkCycle;
        actor.legs[1].rotation.x = -.44*walkCycle;
        actor.arms[0].rotation.x = -.99*reachDoor-.40*walkCycle;
        actor.arms[1].rotation.x = .40*walkCycle;
      } else if (index === 0 && birthdayDoor) {
        actor.root.position.set(focusX+.49,.026,.03);
        actor.root.rotation.y = -2.56;
      } else if (index === 0 && offeringGold) {
        actor.root.position.set(focusX+.61,.026,.24);
        actor.root.rotation.y = -2.38;
      } else if (index === 1 && offeringGold) {
        actor.root.position.set(focusX-1.23,.026,-.91);
        actor.root.rotation.y = .52;
        actor.arms[1].rotation.x = -1.06;
      } else {
        actor.root.position.set(focusX+index*.50,.026,.39+index*.11);
        actor.root.rotation.y = 2.85;
      }
    }
    if (emptyBed && index === 0) {
      actor.root.position.set(focusX-.63,.080,-.11);
      actor.root.rotation.y = .55;
      actor.head.rotation.y = .22;
      actor.head.rotation.x = .13+.20*T.MathUtils.smoothstep(u,.14,.75);
    }
    if (dockScarf && index === 0) {
      actor.root.position.set(focusX-.56,.080,.02);
      actor.root.rotation.y = .43;
      actor.head.rotation.y = .29+.07*Math.sin(seconds*2.1);
    }
    if (scarfPull && index < 2) {
      const facing = index ? 1 : -1;
      actor.root.position.set(focusX+facing*(1.22-.125*grab),.080,.02);
      actor.root.rotation.y = -facing*.18;
      actor.head.rotation.y = -facing*.18;
      const hand = actor.arms[index ? 0 : 1];
      hand.rotation.z = -facing*.86*grab;
      hand.rotation.x = -.92*grab;
    }
    if ((siblingHush || bellWarning) && index < 2) {
      actor.root.position.set(focusX+(index ? .44 : -.57)-(bellWarning ? .55 : 0),.081,index ? -.07 : .29);
      actor.root.rotation.y = index ? .10 : .35;
      actor.head.rotation.y = bellWarning ? .15+.39*indicate : index ? -.18 : .25;
      if (index === 1 && siblingHush) {
        actor.arms[0].rotation.set(-2.64*hush,0,1.12*hush);
      }
      if (index === 1 && bellWarning)
        actor.arms[1].rotation.set(-1.94*indicate,0,.94*indicate);
    }
    if (bedroomWake && index === 0) {
      actor.root.position.set(focusX+.77,.39-.45*awake,-.05);
      actor.root.rotation.y = -.12-.16*awake;
      actor.rig.position.y = 0;
      actor.rig.rotation.x = -1.24*(1-awake);
      actor.head.rotation.y = -.11-.46*awake;
      actor.arms[1].rotation.set(-.42-1.14*awake,0,-.22*awake);
      actor.legs.forEach(leg=>leg.rotation.x=-.12-1.46*awake);
    } else if (returnLeaf && index < 2) {
      if (index === 0) {
        actor.root.position.set(focusX-(returnRelease ? .74 : 1.00),.086,.10);
        actor.root.rotation.y = .73;
        actor.head.rotation.y = .32;
        if (returnRelease) {
          const grip = new T.Vector3(.91,1.15,.13);
          returnLeaf.localToWorld(grip);
          const arm = actor.arms[1];
          const aim = arm.parent.worldToLocal(grip).sub(arm.position).normalize();
          const keep = 1-T.MathUtils.smoothstep(u,.74,.91);
          arm.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),aim);
          arm.quaternion.slerp(new T.Quaternion(),1-keep);
        }
      } else if (returnRelease) {
        const stride = Math.sin(u*73)*Math.sin(Math.PI*sisterCross);
        actor.root.position.set(focusX+1.18-.79*sisterCross,.086+Math.abs(stride)*.04,.17-1.90*sisterCross);
        actor.root.rotation.y = -2.47-.35*sisterCross;
        actor.legs[0].rotation.x = .47*stride;
        actor.legs[1].rotation.x = -.47*stride;
        actor.root.visible = sisterCross < .71;
      } else {
        actor.root.position.set(focusX+1.16,.086,.13);
        actor.root.rotation.y = -.39;
        actor.head.rotation.y = -.25;
      }
    }
    if (gateRattle && index === 0) {
      actor.root.position.set(focusX+.11+.043*shake,.028,-1.31+.14*grip);
      actor.root.rotation.y = .06*shake;
      actor.rig.position.y = .033*shake;
      actor.head.rotation.y = -.09+.08*shake;
      actor.arms.forEach((arm,i)=>{
        const handTarget = new T.Vector3(focusX+(i ? .34 : -.37),1.49+.027*shake,-.70);
        const aim = arm.parent.worldToLocal(handTarget).sub(arm.position).normalize();
        arm.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),aim);
        arm.quaternion.slerp(new T.Quaternion(),1-grip);
      });
    } else if (gateHook && index === 0) {
      actor.root.position.set(focusX+.24,.029,.08);
      actor.root.rotation.y = 2.31;
      actor.head.rotation.y = -.16;
      const hand = actor.arms[0];
      const reach = T.MathUtils.smoothstep(u,.13,.62);
      const target = hand.parent.worldToLocal(new T.Vector3(focusX+1.02,1.70,-.28));
      hand.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),target.sub(hand.position).normalize());
      hand.quaternion.slerp(new T.Quaternion(),1-reach);
    } else if (gateUnlock && index === 0) {
      const walk = Math.sin(u*79)*Math.sin(Math.PI*gateWalk);
      actor.root.position.set(focusX+.80-.60*gateWalk,.032+.03*Math.abs(walk),-1.33+1.76*gateWalk);
      actor.root.rotation.y = .55*(1-gateWalk)+.13*gateWalk;
      actor.head.rotation.y = -.16*(1-gateWalk);
      actor.legs[0].rotation.x = .55*walk;
      actor.legs[1].rotation.x = -.55*walk;
      const arm = actor.arms[0];
      const lock = arm.parent.worldToLocal(new T.Vector3(focusX+.79,1.46,-.79));
      const aim = lock.sub(arm.position).normalize();
      arm.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),aim);
      arm.quaternion.slerp(new T.Quaternion(),gateWalk);
    }
    if (goldPalm && index === 0) {
      actor.root.position.set(focusX-.28,.035,.07);
      actor.root.rotation.y = .12;
      actor.head.rotation.x = .25*present;
      actor.head.rotation.y = .28*present;
      actor.arms[1].rotation.set(-1.32*present,0,.26*present);
    }
    if (homeLocked && index === 0) {
      const settle = T.MathUtils.smoothstep(u,.04,.45);
      actor.root.position.set(focusX-.55,.18-.36*settle,-.09+.12*settle);
      actor.root.rotation.y = .17;
      actor.legs.forEach(leg=>leg.rotation.x=-1.36*settle);
      actor.arms[1].rotation.set(-1.30*present,0,.18*present);
      actor.head.rotation.x = .17+.14*present;
      actor.head.rotation.y = .21;
    }
    if (keyCabinet) actor.root.visible = false;
    if (keyHandoff) {
      actor.root.position.set(focusX+(index ? .95 : -.95),.028,gateHandoff && index ? -.09 : .05);
      actor.root.rotation.y = 0;
      actor.rig.position.y = 0;
      actor.head.rotation.y = index ? -.41 : .41;
      actor.head.rotation.x = .16;
      const hand = actor.arms[index ? 0 : 1];
      const progress = (index ? accept : offer)*(1-retract);
      const direction = new T.Vector3(
        (index ? -1 : 1)*(.11+.74*progress),
        index ? -.66+.55*progress+.30*retract : -.48+.37*progress-.18*retract,
        .54-.16*progress+.24*retract
      ).normalize();
      hand.quaternion.setFromUnitVectors(new T.Vector3(0,-1,0),direction);
    }
    episodeStage?.actor?.(actor,index,u,seconds);
    const blink = Math.abs((seconds+.15*index)%3.1-2.77)<.056;
    actor.eyes.forEach(eye => eye.scale.y = blink ? .014 : .084);
    actor.mouth.scale.y = startled ? .084 : .048;
  });

  if (gateHinge) {
    gateHinge.rotation.y = gateRattle ? .039*shake : 1.41*gateOpen;
    prop.position.set(focusX+.66+.105*gateInsert,1.49,-1.10+.33*gateInsert);
    prop.rotation.set(1.20+.37*gateInsert,.45+gateTurn*1.04,.18+.40*gateInsert);
    prop.visible = gateUnlock && u<.68;
  } else if (goldPalm) {
    prop.position.copy(actors[0].arms[1].localToWorld(new T.Vector3(0,-.49,.14)));
    prop.position.z += .10;
    prop.rotation.set(.24,0,-.56);
  } else if (bedroomWake) {
    prop.position.copy(actors[0].arms[1].localToWorld(new T.Vector3(0,-.45,.16)));
    prop.position.z += .09;
    scarfTail.rotation.z = -.09+.04*Math.sin(u*10);
  } else if (homeLocked) {
    // The closed door is fixed; don't apply the generic door-opening motion.
  } else if (keyCabinet) {
    prop.position.set(focusX,0,0);
    const deposit = T.MathUtils.smoothstep(u,.06,.43);
    const payout = shot.effect === 'key_paid' ? 1 : T.MathUtils.smoothstep(u,.52,.89);
    prop.children[0].position.set(.03,1.61,.96-.81*deposit);
    prop.children[0].visible = keySwap && u < .40;
    prop.children[1].position.set(-.01,.99,.18+.77*payout);
    prop.children[1].visible = shot.effect === 'key_paid' || (keySwap && u > .55);
    const ready = shot.effect === 'trade_wait' || (keySwap && u < .48);
    const paid = prop.children[1].visible;
    exchangeLights[0].material = mat(ready ? 0xffca55 : 0x635248,ready ? .9 : 0);
    exchangeLights[1].material = mat(paid ? 0xff4c5e : 0x583746,paid ? .9 : 0);
  } else if (keyHandoff) {
    const from = actors[0].arms[1].localToWorld(new T.Vector3(0,-.458,.127));
    const to = actors[1].arms[0].localToWorld(new T.Vector3(0,-.458,.127));
    const transfer = T.MathUtils.smoothstep(u,.53,.61);
    prop.position.copy(from).lerp(to,transfer);
    prop.position.z += .11;
    prop.rotation.set(0,0,-.77+1.45*transfer);
  } else if (bellWarning) {
    prop.position.set(focusX+1.73,2.40,-1.48);
    prop.rotation.set(0,0,0);
  } else if (scarfPull) {
    prop.position.set(focusX+tug,1.28+.15*grab,.44);
    prop.rotation.set(0,.02,-.07+.09*grab+tug);
  } else if (dockScarf) {
    prop.position.set(focusX+.76,1.10,.56);
    prop.rotation.set(0,.16,0);
    scarfTail.rotation.z = .20+.21*Math.sin(seconds*3.4);
    scarfTail.rotation.x = .17*Math.sin(seconds*2.8);
  } else if (returning) {
    // A fixed tray and camera make the direction and landing legible on mute.
    prop.position.set(focusX+.49,1.211,-.85+1.30*T.MathUtils.smoothstep(u,.06,.77));
    prop.rotation.set(0,0,0);
  } else if (opening || cardReveal) {
    prop.position.set(focusX+.48,1.205,.22);
    prop.rotation.set(0,0,0);
    lunchLid.rotation.x = -1.58*openingProgress;
  } else if (rollingCart) {
    // Library floor surface is at y=.06; the wheel radius sets the axle height.
    const lift = snag ? .064*T.MathUtils.smoothstep(u,.37,.50)*(1-T.MathUtils.smoothstep(u,.54,.77)) : 0;
    prop.position.set(focusX-1.0+cartTravel,.061+lift,.58);
    prop.rotation.set(0,0,lift*1.46);
    cartWheels.forEach(wheel => wheel.rotation.z = -cartTravel/cartWheelRadius);
    if (tapeFlap) tapeFlap.rotation.z = .61+lift*8;
  } else if (shot.prop === 'door') {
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
  episodeStage?.afterActors?.(u,seconds);
  if (shot.prop === 'map' && !episodeStage) {
    prop.rotation.x = .45;
    details[0].position.x = -.48+.96*T.MathUtils.smoothstep(u,.15,.83);
  }
  const spotlight = orb || shot.effect === 'glow';
  orbLamp.position.copy(spotlight ? prop.position : pulseOrigin);
  orbLamp.intensity = spotlight ? 3.3+Math.sin(seconds*7)*.85 : reveal*(1-reveal)*12;
  lantern.position.copy(orbLamp.position);
  lantern.scale.setScalar(orb ? .83 : 1.8);
  lantern.material.uniforms.strength.value = spotlight ? .70 : reveal*(1-reveal);
  if (returnLeaf) {
    returnLeaf.rotation.y = 1.67*returnOpen;
    returnGlow.material.opacity = .94*returnOpen;
    returnLight.visible = returnRelease ? u<.79 : bedroomWake ? u<.63 : u>.42;
    if (returnLock) returnLock.rotation.z = 1.57*(1-T.MathUtils.smoothstep(u,.78,.91));
  }
  if (pairPanels) {
    pairPanels[0].rotation.y = offeringGold ? 1.19 : 0;
    pairPanels[1].rotation.y = choosingBlue ? 1.24*T.MathUtils.smoothstep(u,.60,.91) : 0;
  }
  if (routeMarker) {
    const turn = routeHand ? T.MathUtils.smoothstep(u,.42,.72) : 0;
    routeMarker.rotation.y = (1-turn)*Math.PI/2;
    if (routeHand) {
      const reach = T.MathUtils.smoothstep(u,.10,.40)*(1-T.MathUtils.smoothstep(u,.75,.92));
      routeHand.position.set(focusX-1.34+reach*1.32,.173-.077*reach,.15);
      routeHand.rotation.y = .11;
    }
  }
  const cameraKey = group && shot.camera === 'closeup' ? 'medium' : shot.camera;
  const [distance,height,target] = framing[cameraKey];
  const side = (shot.id % 2 ? -1 : 1);
  const establishing = shot.setting === 'street' && cameraKey === 'wide';
  const followingOrb = spec.colorStory && orb && shot.setting === 'street'
    ? T.MathUtils.smoothstep(u,.60,.95) : 0;
  if (episodeStage) {
    episodeStage.camera(camera,u);
  } else if (returnLeaf) {
    if (bedroomWake) {
      camera.position.set(focusX+.39,2.83,6.95-u*.14);
      camera.lookAt(focusX+.10,1.45,-.47);
    } else {
      camera.position.set(focusX+.11,2.68,7.37-u*.18);
      camera.lookAt(focusX+.03,1.46,-.26);
    }
  } else if (gateHinge) {
    if (gateRattle) {
      camera.position.set(focusX+.19,2.20,4.76-u*.32);
      camera.lookAt(focusX+.04,1.47,-.60);
    } else if (gateHook) {
      camera.position.set(focusX+1.18,2.45,3.91-u*.19);
      camera.lookAt(focusX+.79,1.52,-.45);
    } else {
      camera.position.set(focusX-.69,2.37,6.03);
      camera.lookAt(focusX+.26,1.34,-.50);
    }
  } else if (keyCabinet) {
    if (shot.effect === 'tomorrow_label') {
      camera.position.set(focusX+.29,1.71,3.13-u*.10);
      camera.lookAt(focusX,1.28,.19);
    } else if (shot.effect === 'key_paid') {
      camera.position.set(focusX+.62,1.98,3.37);
      camera.lookAt(focusX,.99,.36);
    } else {
      camera.position.set(focusX+.65,2.44,3.73);
      camera.lookAt(focusX,1.35,.26);
    }
  } else if (goldPalm) {
    camera.position.set(focusX+.25,2.29,3.93-u*.18);
    camera.lookAt(focusX+.16,1.47,.11);
  } else if (homeLocked) {
    camera.position.set(focusX+.24,2.11,5.18-u*.14);
    camera.lookAt(focusX+.02,1.24,-.28);
  } else if (keyHandoff) {
    camera.position.set(focusX+(gateHandoff ? 1.71 : .04),2.22,6.12-u*.16);
    camera.lookAt(focusX,1.53,.16);
  } else if (birthdayDoor) {
    camera.position.set(focusX+.19,2.46,5.86-u*.26);
    camera.lookAt(focusX+.03,1.44,-.72);
  } else if (emptyBed) {
    camera.position.set(focusX+.60,2.71,4.48-u*.24);
    camera.lookAt(focusX+.17,1.15,-.21);
  } else if (siblingHush) {
    camera.position.set(focusX+.19,2.39,4.94-u*.20);
    camera.lookAt(focusX+.01,1.53,.11);
  } else if (bellWarning) {
    camera.position.set(focusX+.28,2.86,7.30);
    camera.lookAt(focusX+.24,1.70,-.43);
  } else if (scarfPull) {
    camera.position.set(focusX+.12,2.40,6.80-u*.19);
    camera.lookAt(focusX,1.40,.08);
  } else if (dockScarf) {
    camera.position.set(focusX+.20,2.46,5.01-u*.27);
    camera.lookAt(focusX+.22,1.24,.45);
  } else if (pairPanels) {
    camera.position.set(focusX+.04,2.90,6.08-u*.23);
    camera.lookAt(focusX+.12,1.45,-1.10);
  } else if (returning) {
    camera.position.set(focusX+.34,2.42,5.62-u*.20);
    camera.lookAt(focusX-.10,1.28,-.34);
  } else if (opening) {
    camera.position.set(focusX+.49,2.61,4.88-u*.28);
    camera.lookAt(focusX-.07,1.43,.01);
  } else if (cardReveal) {
    camera.position.set(focusX+.63,3.10,1.21-u*.12);
    camera.lookAt(focusX+.46,1.21,.25);
  } else if (routeMarker) {
    camera.position.set(focusX+.22,3.65,1.64);
    camera.lookAt(focusX+.22,.16,-.23);
  } else if (snag) {
    camera.position.set(focusX+.05,1.30,3.04);
    camera.lookAt(focusX-.07,.36,.68);
  } else if (rollingCart) {
    // Track more slowly than the cart so its movement stays visible in frame.
    const pathCenter = focusX-.86+cartTravel*.84;
    camera.position.set(pathCenter+.09,1.94,4.48);
    camera.lookAt(pathCenter,.91,.25);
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
