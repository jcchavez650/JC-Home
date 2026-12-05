// 3D realistic scene for the "?real" cut. Rendered with three.js; index.html draws
// this canvas each frame and puts the 2D titles/branding on top.
import * as THREE from 'three';
import { Sky } from 'three/addons/objects/Sky.js';

const W = 1920, H = 1080;
const R = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, a, b) => clamp((t - a) / (b - a));
const ease = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const eOut = x => 1 - Math.pow(1 - x, 3);
const V = (x, y, z) => new THREE.Vector3(x, y, z);

const canvas = document.createElement('canvas'); canvas.width = W; canvas.height = H;
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true });
renderer.setSize(W, H, false);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = .9;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(40, W / H, .1, 600);

/* ---------- procedural textures ---------- */
function canvasTex(w, h, draw, repeat = [1, 1], srgb = true) {
  const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(...repeat);
  if (srgb) t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
function noise(g, w, h, n, a, seed = 1, size = 2) {
  for (let i = 0; i < n; i++) { g.fillStyle = `rgba(${R(i + seed) > .5 ? '255,255,255' : '0,0,0'},${a * R(i * 3 + seed)})`; g.fillRect(R(i * 7 + seed) * w, R(i * 11 + seed) * h, size, size); }
}
// asphalt shingles: 3m x 3m tile, 10 courses of 0.3m, 1m tabs
const shingleTex = canvasTex(1024, 1024, (g, w, h) => {
  g.fillStyle = '#3d3f43'; g.fillRect(0, 0, w, h);
  const rh = h / 10, tw = w / 3;
  for (let r = 0; r < 10; r++) {
    const off = (r % 2) * tw / 2;
    for (let c = -1; c < 4; c++) {
      const s = 52 + R(r * 13 + c) * 22;
      g.fillStyle = `rgb(${s},${s + 2},${s + 6})`; g.fillRect(c * tw + off + 2, r * rh, tw - 4, rh);
      g.fillStyle = 'rgba(0,0,0,.55)'; g.fillRect(c * tw + off, r * rh, 3, rh);
    }
    g.fillStyle = 'rgba(0,0,0,.45)'; g.fillRect(0, r * rh + rh - 7, w, 7);
    g.fillStyle = 'rgba(255,255,255,.06)'; g.fillRect(0, r * rh, w, 3);
  }
  noise(g, w, h, 60000, .25, 3, 2);
}, [13.2 / 3, 6.2 / 3]);
const sidingTex = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#e6dac6'; g.fillRect(0, 0, w, h);
  for (let y = 0; y < h; y += h / 10) {
    const gr = g.createLinearGradient(0, y, 0, y + h / 10); gr.addColorStop(0, 'rgba(255,255,255,.18)'); gr.addColorStop(.85, 'rgba(0,0,0,0)'); gr.addColorStop(1, 'rgba(0,0,0,.28)');
    g.fillStyle = gr; g.fillRect(0, y, w, h / 10);
  }
  noise(g, w, h, 8000, .06, 9);
}, [6, 2.75]);
const grassTex = canvasTex(512, 512, (g, w, h) => {
  g.fillStyle = '#3f6f2e'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 26000; i++) { const s = R(i); g.fillStyle = `rgba(${40 + s * 60},${90 + s * 70},${30 + s * 30},.8)`; g.fillRect(R(i * 3) * w, R(i * 5) * h, 1.5, 3 + R(i * 7) * 4); }
}, [40, 40]);
const asphaltTex = canvasTex(512, 512, (g, w, h) => { g.fillStyle = '#34363a'; g.fillRect(0, 0, w, h); noise(g, w, h, 40000, .35, 5, 2); }, [30, 2]);
const concreteTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#b9b6ae'; g.fillRect(0, 0, w, h); noise(g, w, h, 9000, .18, 7, 2); g.fillStyle = 'rgba(0,0,0,.25)'; g.fillRect(0, 0, w, 2); g.fillRect(0, 0, 2, h); }, [1, 4]);
const brickTex = canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = '#8a8580'; g.fillRect(0, 0, w, h);
  for (let r = 0; r < 8; r++) for (let c = -1; c < 4; c++) { const s = R(r * 9 + c); g.fillStyle = `rgb(${120 + s * 40},${50 + s * 20},${38 + s * 15})`; g.fillRect(c * 80 + (r % 2) * 40 + 3, r * 32 + 3, 74, 26); }
}, [1, 3]);
const plyTex = canvasTex(512, 256, (g, w, h) => {
  g.fillStyle = '#b8915e'; g.fillRect(0, 0, w, h);
  for (let i = 0; i < 70; i++) { g.strokeStyle = `rgba(120,80,40,${.1 + R(i) * .2})`; g.lineWidth = 1 + R(i + 1) * 3; g.beginPath(); g.moveTo(0, R(i + 2) * h); g.bezierCurveTo(w * .3, R(i + 3) * h, w * .6, R(i + 4) * h, w, R(i + 5) * h); g.stroke(); }
});
const rotTex = canvasTex(512, 256, (g, w, h) => {
  g.drawImage(plyTex.image, 0, 0);
  const gr = g.createRadialGradient(w * .5, h * .5, 10, w * .5, h * .5, w * .32); gr.addColorStop(0, 'rgba(25,15,8,1)'); gr.addColorStop(.6, 'rgba(60,38,18,.85)'); gr.addColorStop(1, 'rgba(60,38,18,0)');
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
});
const feltTex = canvasTex(256, 256, (g, w, h) => {
  g.fillStyle = '#26282c'; g.fillRect(0, 0, w, h); noise(g, w, h, 6000, .2, 13);
  g.fillStyle = 'rgba(255,255,255,.25)'; for (let y = 20; y < h; y += 64) g.fillRect(0, y, w, 2);
});
const leafTex = canvasTex(256, 256, (g, w, h) => { g.fillStyle = '#2f5a24'; g.fillRect(0, 0, w, h); for (let i = 0; i < 4000; i++) { const s = R(i); g.fillStyle = `rgba(${30 + s * 50},${70 + s * 70},${20 + s * 25},.9)`; g.beginPath(); g.arc(R(i * 3) * w, R(i * 5) * h, 2 + R(i * 7) * 4, 0, 7); g.fill(); } }, [2, 2]);

/* ---------- materials ---------- */
const M = {
  grass: new THREE.MeshStandardMaterial({ map: grassTex, roughness: 1 }),
  asphalt: new THREE.MeshStandardMaterial({ map: asphaltTex, roughness: .9 }),
  concrete: new THREE.MeshStandardMaterial({ map: concreteTex, roughness: .95 }),
  siding: new THREE.MeshStandardMaterial({ map: sidingTex, roughness: .8 }),
  roof: new THREE.MeshStandardMaterial({ map: shingleTex, roughness: .85 }),
  trim: new THREE.MeshStandardMaterial({ color: '#f4f2ee', roughness: .5 }),
  glass: new THREE.MeshPhysicalMaterial({ color: '#1b2630', roughness: .04, metalness: .2, reflectivity: .9 }),
  door: new THREE.MeshStandardMaterial({ color: '#8e1016', roughness: .45 }),
  brick: new THREE.MeshStandardMaterial({ map: brickTex, roughness: .9 }),
  ply: new THREE.MeshStandardMaterial({ map: plyTex, roughness: .8 }),
  rot: new THREE.MeshStandardMaterial({ map: rotTex, roughness: .9 }),
  felt: new THREE.MeshStandardMaterial({ map: feltTex, roughness: .7 }),
  trunk: new THREE.MeshStandardMaterial({ color: '#4a3424', roughness: 1 }),
  leaf: new THREE.MeshStandardMaterial({ map: leafTex, roughness: .9 }),
  paint: new THREE.MeshPhysicalMaterial({ color: '#7a0209', metalness: .05, roughness: .42, clearcoat: .5, clearcoatRoughness: .2, envMapIntensity: .2, specularIntensity: .3 }),
  black: new THREE.MeshStandardMaterial({ color: '#111214', roughness: .6 }),
  tire: new THREE.MeshStandardMaterial({ color: '#151515', roughness: .95 }),
  chrome: new THREE.MeshStandardMaterial({ color: '#d6d9de', metalness: 1, roughness: .18 }),
  alu: new THREE.MeshStandardMaterial({ color: '#c4c8ce', metalness: .8, roughness: .35 }),
  light: new THREE.MeshStandardMaterial({ color: '#fff6d8', emissive: '#fff1c4', emissiveIntensity: 2 }),
  tail: new THREE.MeshStandardMaterial({ color: '#600', emissive: '#f11', emissiveIntensity: 1 }),
};
function box(w, h, d, mat, x = 0, y = 0, z = 0, parent = scene, cast = true) {
  const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), mat); m.position.set(x, y, z);
  m.castShadow = cast; m.receiveShadow = true; parent.add(m); return m;
}

/* ---------- ground & street ---------- */
const ground = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), M.grass); ground.rotation.x = -Math.PI / 2; ground.receiveShadow = true; scene.add(ground);
const road = new THREE.Mesh(new THREE.PlaneGeometry(400, 9), M.asphalt); road.rotation.x = -Math.PI / 2; road.position.set(0, .02, 18.5); road.receiveShadow = true; scene.add(road);
for (let x = -200; x < 200; x += 6) box(3, .01, .15, new THREE.MeshStandardMaterial({ color: '#e8d27a', roughness: .6 }), x, .03, 18.5, scene, false);
box(400, .12, 2, M.concrete, 0, .06, 13);                                  // sidewalk
box(400, .18, .25, M.concrete, 0, .09, 14.05);                             // curb
box(4, .05, 8.4, M.concrete, 2.2, .03, 8.6);                               // front walk
box(5, .05, 8.4, M.concrete, 9, .03, 8.6);                                 // driveway

/* ---------- house ---------- */
const house = new THREE.Group(); scene.add(house);
const BW = 12, BD = 9, BH = 5.6;
box(BW, BH, BD, M.siding, 0, BH / 2, 0, house);
box(BW + .3, .5, BD + .3, M.brick, 0, .25, 0, house);                      // foundation
// gables
const ridgeY = BH + 3.1;
const gShape = new THREE.Shape(); gShape.moveTo(-BD / 2, 0); gShape.lineTo(BD / 2, 0); gShape.lineTo(0, ridgeY - BH); gShape.closePath();
[-1, 1].forEach(s => { const gm = new THREE.Mesh(new THREE.ShapeGeometry(gShape), M.siding); gm.rotation.y = s * Math.PI / 2; gm.position.set(s * BW / 2, BH, 0); gm.castShadow = gm.receiveShadow = true; house.add(gm); });
// roof planes
const run = BD / 2 + .7, rise = ridgeY - BH + .45, slope = Math.hypot(run, rise), ang = Math.atan2(rise, run);
function roofPlane(side) {
  const g = new THREE.Group(); g.position.set(0, ridgeY - rise / 2 + .08, side * run / 2); g.rotation.x = side * ang; house.add(g);
  const m = box(BW + 1.2, .14, slope, M.roof, 0, 0, 0, g);
  box(BW + 1.25, .22, .12, M.trim, 0, -.04, side * slope / 2, g);           // fascia/gutter
  return g;
}
const roofFront = roofPlane(1); roofPlane(-1);
box(BW + 1.3, .2, .35, new THREE.MeshStandardMaterial({ color: '#2b2d31', roughness: .8 }), 0, ridgeY + .1, 0, house); // ridge cap
const chimney = box(1.2, 3.4, 1.2, M.brick, -3.6, ridgeY + .2, -1.6, house);
box(1.4, .2, 1.4, M.concrete, -3.6, ridgeY + 1.95, -1.6, house);
// windows & door (front z = BD/2)
function windowAt(x, y, w = 1.4, h = 1.5, z = BD / 2) {
  box(w + .24, h + .24, .12, M.trim, x, y, z + .02, house);
  box(w, h, .06, M.glass, x, y, z + .08, house, false);
  box(.08, h, .08, M.trim, x, y, z + .12, house, false); box(w, .08, .08, M.trim, x, y, z + .12, house, false);
  box(w + .4, .1, .25, M.trim, x, y - h / 2 - .15, z + .12, house);
}
[[-3.9, 1.9], [3.9, 1.9], [-3.9, 4.3], [0, 4.3], [3.9, 4.3]].forEach(([x, y]) => windowAt(x, y));
box(1.5, 2.6, .15, M.trim, 0, 1.4, BD / 2 + .02, house); box(1.2, 2.35, .1, M.door, 0, 1.3, BD / 2 + .1, house);
box(.08, .08, .12, M.chrome, .4, 1.3, BD / 2 + .18, house);
box(3, .3, 1.6, M.concrete, 0, .15, BD / 2 + .8, house); box(3, .15, .5, M.concrete, 0, .08, BD / 2 + 1.8, house);
box(3.4, .12, 2, M.trim, 0, 3.0, BD / 2 + 1, house);                         // porch roof
[-1.5, 1.5].forEach(x => { const c = new THREE.Mesh(new THREE.CylinderGeometry(.09, .09, 2.75, 16), M.trim); c.position.set(x, 1.5, BD / 2 + 1.85); c.castShadow = true; house.add(c); });
// garage
const gar = new THREE.Group(); gar.position.set(9, 0, 1); scene.add(gar);
box(6, 3.4, 7, M.siding, 0, 1.7, 0, gar); box(6.6, .25, 7.6, M.roof, 0, 3.5, 0, gar);
box(4.6, 2.6, .1, M.trim, 0, 1.3, 3.53, gar);
for (let i = 0; i < 4; i++) box(4.4, .04, .08, new THREE.MeshStandardMaterial({ color: '#d9d6cf' }), 0, .4 + i * .62, 3.6, gar, false);

/* ---------- landscaping & neighbors ---------- */
function tree(x, z, s = 1, seed = 1) {
  const g = new THREE.Group(); g.position.set(x, 0, z); g.scale.setScalar(s); scene.add(g);
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(.18, .3, 3, 10), M.trunk); tr.position.y = 1.5; tr.castShadow = true; g.add(tr);
  for (let i = 0; i < 5; i++) {
    const geo = new THREE.IcosahedronGeometry(1.4 + R(seed + i) * .8, 4); const p = geo.attributes.position;
    for (let k = 0; k < p.count; k++) { const v = V(p.getX(k), p.getY(k), p.getZ(k)); v.multiplyScalar(1 + (R(seed * 31 + k) - .5) * .12); p.setXYZ(k, v.x, v.y, v.z); }
    geo.computeVertexNormals();
    const f = new THREE.Mesh(geo, M.leaf); f.position.set((R(seed + i * 3) - .5) * 2.2, 3.6 + R(seed + i * 5) * 1.8, (R(seed + i * 7) - .5) * 2.2); f.castShadow = f.receiveShadow = true; g.add(f);
  }
}
function bush(x, z, s = 1) { const b = new THREE.Mesh(new THREE.IcosahedronGeometry(.7 * s, 2), M.leaf); b.position.set(x, .45 * s, z); b.scale.y = .75; b.castShadow = b.receiveShadow = true; scene.add(b); }
[-5.2, -3.2, 3.2, 5.2].forEach(x => bush(x, 5.2)); bush(-6.3, 3, 1.2);
tree(-11, 7, 1.15, 3); tree(15, 9.5, 1, 7); tree(-30, 4, 1.3, 11); tree(30, 6, 1.2, 13); tree(-18, -14, 1.4, 17); tree(6, -16, 1.5, 19);
function neighbor(x, col, roofCol, rot = 0) {
  const g = new THREE.Group(); g.position.set(x, 0, -1); g.rotation.y = rot; scene.add(g);
  box(10, 5, 8, new THREE.MeshStandardMaterial({ color: col, roughness: .85 }), 0, 2.5, 0, g);
  const sh = new THREE.Shape(); sh.moveTo(-4.6, 0); sh.lineTo(4.6, 0); sh.lineTo(0, 2.8); sh.closePath();
  const rm = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 11, bevelEnabled: false }), new THREE.MeshStandardMaterial({ color: roofCol, roughness: .9 }));
  rm.rotation.y = Math.PI / 2; rm.position.set(-5.5, 5, 0); rm.castShadow = true; g.add(rm);
  [[-2.5, 1.8], [2.5, 1.8], [-2.5, 3.8], [2.5, 3.8]].forEach(([wx, wy]) => box(1.3, 1.3, .1, M.glass, wx, wy, 4.05, g, false));
}
neighbor(-24, '#c9d2d8', '#4b4f57'); neighbor(28, '#d8c9b4', '#5a4a40'); neighbor(-50, '#bfc9b8', '#444'); neighbor(54, '#e0d8cc', '#3d4148');
// fence & mailbox
for (let x = -12; x < 13; x += 1.2) box(.1, 1.1, .1, M.trim, x, .55, -10, scene);
box(25, .1, .06, M.trim, 0, .95, -10); box(25, .1, .06, M.trim, 0, .45, -10);
box(.12, 1.1, .12, M.alu, 5, .55, 12.6); box(.5, .35, .7, M.black, 5, 1.2, 12.6);

/* ---------- damage patch (front roof, local coords) ---------- */
const PATCH = { x0: 1.2, cols: 4, z0: -1.3, rows: 6, tab: 1.0, exp: .3 };
const pX = c => PATCH.x0 + c * PATCH.tab, pZ = r => PATCH.z0 + r * PATCH.exp;
const patchW = PATCH.cols * PATCH.tab + .5, patchL = PATCH.rows * PATCH.exp + .2, patchCX = PATCH.x0 + (PATCH.cols - 1) * PATCH.tab / 2, patchCZ = PATCH.z0 + (PATCH.rows - 1) * PATCH.exp / 2 + .06;
const deck = box(patchW, .02, patchL, M.ply, patchCX, .075, patchCZ, roofFront, false);
const rotSpot = box(patchW * .6, .022, patchL * .7, M.rot, patchCX, .078, patchCZ, roofFront, false);
const newPly = box(patchW * .7, .03, patchL * .8, M.ply, patchCX, .09, patchCZ, roofFront); newPly.visible = false;
const feltGeo = new THREE.BoxGeometry(patchW, .012, patchL); feltGeo.translate(patchW / 2, 0, 0);
const felt = new THREE.Mesh(feltGeo, M.felt); felt.position.set(patchCX - patchW / 2, .108, patchCZ); felt.receiveShadow = true; roofFront.add(felt);
const oldSh = [], newSh = [];
for (let r = 0; r < PATCH.rows; r++) for (let c = 0; c < PATCH.cols; c++) {
  const x = pX(c) + (r % 2 ? .5 : 0) - .25, z = pZ(r), k = r * PATCH.cols + c;
  const missing = [5, 6, 10, 14].includes(k);
  if (!missing) {
    const s = Math.round(70 + R(k * 3) * 30), mat = new THREE.MeshStandardMaterial({ color: `rgb(${s + 20},${s + 12},${s})`, roughness: .95, transparent: true });
    const m = box(.97, .03, .42, mat, x, .1, z, roofFront);
    m.rotation.y = (R(k) - .5) * .18; m.rotation.x = R(k + 5) > .6 ? -.12 : 0;
    m.userData = { x, z, k, ry: m.rotation.y, rx: m.rotation.x }; oldSh.push(m);
  }
  const s2 = Math.round(46 + R(k * 7) * 12), nm = box(.97, .03, .42, new THREE.MeshStandardMaterial({ color: `rgb(${s2},${s2 + 2},${s2 + 7})`, roughness: .8 }), x, .125, z, roofFront);
  nm.userData = { x, z, r, c }; nm.visible = false; newSh.push(nm);
}
newSh.sort((a, b) => b.userData.z - a.userData.z || a.userData.x - b.userData.x); // bottom course first
const ring = new THREE.Mesh(new THREE.TorusGeometry(1.7, .05, 12, 80), new THREE.MeshStandardMaterial({ color: '#ff2a2a', emissive: '#ff1010', emissiveIntensity: 2 }));
ring.rotation.x = Math.PI / 2; ring.position.set(patchCX, .4, patchCZ); ring.visible = false; roofFront.add(ring);
scene.updateMatrixWorld(true);
const PATCH_W = roofFront.localToWorld(V(patchCX, .1, patchCZ));
const ROOF_N = V(0, 1, 0).applyQuaternion(roofFront.getWorldQuaternion(new THREE.Quaternion())).normalize();

/* ---------- ladder ---------- */
const ladder = new THREE.Group(); scene.add(ladder);
{ const L = 7.2; [-.25, .25].forEach(x => box(.07, L, .1, M.alu, x, L / 2, 0, ladder)); for (let y = .3; y < L; y += .3) box(.5, .04, .05, M.alu, 0, y, 0, ladder, false); }
ladder.position.set(4.6, 0, BD / 2 + 2.15); ladder.rotation.x = -.29; ladder.visible = false;

/* ---------- van ---------- */
const logoImg = await new Promise(r => { const i = new Image(); i.onload = () => r(i); i.src = 'assets/logo.png'; });
const decalTex = canvasTex(1024, 480, (g, w, h) => {
  g.fillStyle = '#0b0b0d'; g.beginPath(); g.roundRect(8, 8, w - 16, h - 16, 40); g.fill();
  g.drawImage(logoImg, 40, 30, w - 80, (w - 80) * 719 / 1521);
  g.fillStyle = '#fff'; g.font = 'bold 50px Anton, sans-serif'; g.textAlign = 'center'; g.fillText((window.CONFIG && CONFIG.phone) || '(408) 500-6871', w / 2, h - 34);
});
const van = new THREE.Group(); scene.add(van);
{
  box(4.4, 2.1, 2.0, M.paint, -.6, 1.55, 0, van);                           // cargo body
  box(1.5, 1.2, 2.0, M.paint, 2.35, 1.1, 0, van);                           // hood/cab lower
  const cab = box(1.2, 1.0, 1.96, M.paint, 2.0, 2.05, 0, van); cab.geometry = new THREE.BoxGeometry(1.2, 1.0, 1.96);
  const ws = new THREE.Mesh(new THREE.PlaneGeometry(1.92, 1.25), M.glass); ws.position.set(2.62, 2.05, 0); ws.rotation.y = Math.PI / 2; ws.rotation.x = 0; ws.rotateX(-.55); van.add(ws);
  [-1, 1].forEach(s => { const sw = new THREE.Mesh(new THREE.PlaneGeometry(.95, .75), M.glass); sw.position.set(2.0, 2.1, s * 1.005); if (s < 0) sw.rotation.y = Math.PI; van.add(sw); });
  box(.12, .5, 2.05, M.black, 3.12, .65, 0, van);                           // bumper
  box(.06, .28, .5, M.light, 3.12, 1.25, .65, van); box(.06, .28, .5, M.light, 3.12, 1.25, -.65, van);
  box(.06, .3, .25, M.tail, -2.82, 1.4, .8, van); box(.06, .3, .25, M.tail, -2.82, 1.4, -.8, van);
  box(.08, .35, 1.5, M.black, 3.1, 1.0, 0, van);                            // grille
  [-1, 1].forEach(s => { const d = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 1.69), new THREE.MeshStandardMaterial({ map: decalTex, roughness: .4 })); d.position.set(-.6, 1.6, s * 1.012); if (s < 0) d.rotation.y = Math.PI; van.add(d); });
  // roof rack + ladder
  [-.7, .7].forEach(z => box(4, .06, .06, M.alu, -.6, 2.72, z, van));
  for (let x = -2.4; x < 1.3; x += .3) box(.04, .04, 1.4, M.alu, x, 2.75, 0, van, false);
  van.userData.wheels = [];
  [[2.1, 1], [2.1, -1], [-1.9, 1], [-1.9, -1]].forEach(([x, s]) => {
    const w = new THREE.Group(); w.position.set(x, .45, s * .9); van.add(w);
    const tire = new THREE.Mesh(new THREE.CylinderGeometry(.45, .45, .32, 40), M.tire); tire.rotation.x = Math.PI / 2; tire.castShadow = true; w.add(tire);
    const rim = new THREE.Mesh(new THREE.CylinderGeometry(.27, .27, .34, 28), M.chrome); rim.rotation.x = Math.PI / 2; w.add(rim);
    van.userData.wheels.push(w);
  });
}
van.traverse(o => { if (o.isMesh) o.castShadow = true; });

/* ---------- sky, lights, rain ---------- */
const sky = new Sky(); sky.scale.setScalar(450); scene.add(sky);
const su = sky.material.uniforms; su.turbidity.value = 6; su.rayleigh.value = 1.6; su.mieCoefficient.value = .004; su.mieDirectionalG.value = .85;
const stormDome = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 16), new THREE.MeshBasicMaterial({
  side: THREE.BackSide, fog: false, transparent: true, map: canvasTex(1024, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#3b4048'); gr.addColorStop(.5, '#6c737d'); gr.addColorStop(1, '#4a5058');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 600; i++) { const y = h * (.15 + R(i) * .35); g.fillStyle = `rgba(${R(i + 1) > .5 ? '40,44,50' : '120,126,134'},${.08 + R(i + 2) * .12})`; g.beginPath(); g.ellipse(R(i + 3) * w, y, 40 + R(i + 4) * 120, 12 + R(i + 5) * 30, 0, 0, 7); g.fill(); }
  }),
}));
scene.add(stormDome);
const hemi = new THREE.HemisphereLight('#bcd4ef', '#4a5a36', .6); scene.add(hemi);
const sun = new THREE.DirectionalLight('#fff2dc', 3); sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048); Object.assign(sun.shadow.camera, { left: -32, right: 32, top: 32, bottom: -32, near: 1, far: 160 }); sun.shadow.bias = -.0004; sun.shadow.normalBias = .03;
scene.add(sun); scene.add(sun.target);
scene.fog = new THREE.Fog('#7d848d', 30, 220);
const pmrem = new THREE.PMREMGenerator(renderer);
function setSunElev(el, az) {
  const p = new THREE.Vector3().setFromSphericalCoords(1, THREE.MathUtils.degToRad(90 - el), THREE.MathUtils.degToRad(az));
  su.sunPosition.value.copy(p); sun.position.copy(p).multiplyScalar(80); return p;
}
const envScene = new THREE.Scene(); const envSky = new Sky(); envSky.scale.setScalar(450); envScene.add(envSky);
Object.assign(envSky.material.uniforms.turbidity, { value: 6 }); envSky.material.uniforms.sunPosition.value.setFromSphericalCoords(1, THREE.MathUtils.degToRad(50), THREE.MathUtils.degToRad(200));
scene.environment = pmrem.fromScene(envScene).texture;

const RAIN_N = 5000, rainGeo = new THREE.BufferGeometry(), rainPos = new Float32Array(RAIN_N * 6);
rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
const rainMat = new THREE.LineBasicMaterial({ color: '#c6d2e0', transparent: true, opacity: .55 });
const rain = new THREE.LineSegments(rainGeo, rainMat); rain.frustumCulled = false; scene.add(rain);
function updateRain(t, center, amount) {
  rain.visible = amount > 0; rainMat.opacity = .55 * amount; if (!rain.visible) return;
  for (let i = 0; i < RAIN_N; i++) {
    const sp = 14 + R(i * 3) * 6, y = 28 - ((R(i) * 30 + t * sp) % 30);
    const x = center.x + (R(i * 5) - .5) * 50 - (28 - y) * .12, z = center.z + (R(i * 7) - .5) * 50;
    rainPos.set([x, y, z, x + .06, y + .55, z], i * 6);
  }
  rainGeo.attributes.position.needsUpdate = true;
}
// drips from the eave under the patch (storm scenes)
const dripMat = new THREE.MeshStandardMaterial({ color: '#cfe3f5', roughness: .05, metalness: 0, transparent: true, opacity: .85 });
const drips = []; for (let i = 0; i < 6; i++) { const d = new THREE.Mesh(new THREE.SphereGeometry(.05, 10, 8), dripMat); d.scale.y = 2; scene.add(d); drips.push(d); }
const EAVE = roofFront.localToWorld(V(patchCX, 0, slope / 2));

/* ---------- camera ---------- */
function lookFrom(p, tgt, fov = 40) { camera.position.copy(p); camera.lookAt(tgt); camera.fov = fov; camera.updateProjectionMatrix(); }
const lerpV = (a, b, p) => a.clone().lerp(b, p);

/* ---------- timeline ---------- */
function setWeather(storm) {
  stormDome.visible = storm; sky.visible = !storm;
  scene.fog.color.set(storm ? '#7d848d' : '#c9dcee'); scene.fog.near = storm ? 25 : 60; scene.fog.far = storm ? 200 : 380;
  scene.environmentIntensity = storm ? .35 : 1;
}
function vanAt(x, z, heading, dist) {
  van.position.set(x, 0, z); van.rotation.y = heading;
  van.userData.wheels.forEach(w => { w.rotation.z = -dist / .45; });
}
const lightningAt = [1.15, 4.5, 9.3];
export function render3d(t) {
  // --- reset dynamic state
  ring.visible = false; ladder.visible = t >= 19; newPly.visible = t >= 24.3;
  const storm = t < 12;
  setWeather(storm);
  // lighting
  if (storm) {
    const fl = Math.max(...lightningAt.map(l => t > l && t < l + .35 ? (1 - (t - l) / .35) * (R(Math.floor(t * 30)) > .3 ? 1 : .4) : 0));
    setSunElev(35, 210); sun.intensity = .55 + fl * 4; sun.color.set('#c8d4e6'); hemi.intensity = .55 + fl * 3; hemi.color.set('#9aa8ba');
    renderer.toneMappingExposure = .95 + fl * .6;
  } else {
    const golden = prog(t, 33, 38);
    setSunElev(48 - golden * 38, 205 + golden * 25);
    sun.color.set(new THREE.Color('#fff2dc').lerp(new THREE.Color('#ffb36b'), golden)); sun.intensity = 3.2 - golden * .8;
    hemi.intensity = .55; hemi.color.set('#bcd4ef'); renderer.toneMappingExposure = .82 + golden * .12;
  }
  sun.target.position.set(0, 0, 0);
  // rain & drips
  updateRain(t, camera.position, storm ? 1 : 0);
  drips.forEach((d, i) => {
    const per = .55, ph = ((t + i * per / drips.length * 3) % per) / per;
    d.visible = storm && t > 6.5;
    d.position.set(EAVE.x - .8 + (i % 3) * .8, EAVE.y - ph * ph * 7, EAVE.z + .15);
  });
  // damage patch state
  const removeT = 21.6, installT = 27.0;
  oldSh.forEach((m, i) => {
    const st = removeT + (oldSh.length - 1 - i) * .1, p = prog(t, st, st + .7), u = m.userData;
    m.visible = p < 1;
    m.position.set(u.x + p * (R(i) - .5) * 3, .1 + p * 2.2 - p * p * 1.2, u.z - p * 1.6);
    m.rotation.set(u.rx + p * 4 * (R(i + 3) - .5), u.ry + p * 3, p * 2); m.material.opacity = 1 - p;
  });
  rotSpot.visible = t < 24.6;
  const np = eOut(prog(t, 24.3, 24.9)); newPly.position.y = .09 + (1 - np) * 1.2;
  const fp = ease(prog(t, 25.2, 26.6)); felt.visible = fp > 0; felt.scale.x = Math.max(.001, fp);
  newSh.forEach((m, i) => {
    const st = installT + i * .14, p = prog(t, st, st + .35);
    m.visible = p > 0; m.position.set(m.userData.x, .125 + (1 - eOut(p)) * .9, m.userData.z);
  });
  if (t > 19.4 && t < 21.7) { ring.visible = true; const s = 1 + Math.sin(t * 8) * .06; ring.scale.set(s, s, s); }
  // van
  if (t < 12) vanAt(-200, 16.6, 0, 0);
  else {
    const p = eOut(prog(t, 12.0, 17.6)), x = -70 + p * 72.5;
    vanAt(x, 16.6, 0, x);
  }
  // --- cameras
  let fov = 40;
  if (t < 7) {               // A: storm establishing → push toward damaged roof
    const p = ease(prog(t, 0, 7));
    lookFrom(lerpV(V(-26, 10, 36), V(5.5, 11.5, 15), p), lerpV(V(0, 4.5, 0), PATCH_W, p), lerpV(V(46, 0, 0), V(34, 0, 0), p).x);
  } else if (t < 12) {       // B: close on damage + drips
    const p = prog(t, 7, 12);
    lookFrom(PATCH_W.clone().add(V(2.6 - p * 1.2, 2.2 + p * .4, 4.6 - p * .6)), PATCH_W.clone().add(V(0, -.6, .6)), 38);
  } else if (t < 19) {       // C: tracking the van, ending on the house
    const p = ease(prog(t, 12, 19));
    const vp = van.position.clone();
    const camA = vp.clone().add(V(-7, 1.4, 6.5)), camB = V(-6, 2.2, 27), tgtB = V(1, 2.4, 10);
    lookFrom(lerpV(camA, camB, ease(prog(t, 15.5, 19))), lerpV(vp.clone().add(V(1, 1.2, 0)), tgtB, ease(prog(t, 16, 19))), 38);
  } else if (t < 33) {       // D: repair orbit around the patch
    const p = prog(t, 19, 33), a = -.5 + p * 1.1, r = 4.2;
    const cam = PATCH_W.clone().add(V(Math.sin(a) * r, 2.4 + Math.sin(p * 3) * .2, Math.cos(a) * r + .5));
    lookFrom(cam, PATCH_W.clone().add(V(0, -.2, 0)), 42);
  } else {                   // E: golden-hour drone reveal
    const p = ease(prog(t, 33, 38)), a = -.9 + p * 1.0, r = 30 - p * 4;
    lookFrom(V(Math.sin(a) * r + 2, 4 + p * 10, Math.cos(a) * r + 4), V(1, 4, 2), 40);
  }
  renderer.render(scene, camera);
  return canvas;
}
window.REAL3D = { render3d, canvas };
window.__real3dResolve && window.__real3dResolve();
