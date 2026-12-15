```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Inline-4 Engine — Animated 3D Cutaway</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #0b0e13; }
  canvas { display: block; }
  #hud {
    position: fixed; top: 16px; left: 16px; z-index: 10;
    font-family: "Courier New", monospace; color: #cfe8ff;
    background: rgba(10, 18, 30, 0.72); border: 1px solid rgba(120,180,255,0.35);
    border-radius: 8px; padding: 10px 16px; pointer-events: none;
    text-shadow: 0 0 8px rgba(90,170,255,0.6);
  }
  #hud .big { font-size: 26px; font-weight: bold; letter-spacing: 2px; color:#8fd4ff; }
  #hud .small { font-size: 12px; opacity: 0.75; margin-top: 2px; }
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}
</script>
</head>
<body>
<div id="hud">
  <div class="big"><span id="rpmVal">3000</span> RPM</div>
  <div class="small">INLINE-4 &nbsp;·&nbsp; FIRING ORDER 1-3-4-2 &nbsp;·&nbsp; CUTAWAY VIEW</div>
</div>

<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

// ---------- Renderer / Scene / Camera ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0e13);
scene.fog = new THREE.Fog(0x0b0e13, 14, 30);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;

const camera = new THREE.PerspectiveCamera(50, window.innerWidth / window.innerHeight, 0.1, 100);

// ---------- Lights ----------
const hemi = new THREE.HemisphereLight(0xbfd8ff, 0x30281e, 0.5);
scene.add(hemi);
const key = new THREE.DirectionalLight(0xffffff, 2.2);
key.position.set(6, 9, 7);
scene.add(key);
const rim = new THREE.DirectionalLight(0x6fa8ff, 1.1);
rim.position.set(-7, 4, -6);
scene.add(rim);
const warm = new THREE.PointLight(0xffb060, 25, 20);
warm.position.set(0, -1.5, 3);
scene.add(warm);

// ---------- Ground grid ----------
const grid = new THREE.GridHelper(40, 40, 0x2a3a55, 0x18202e);
grid.position.y = -2.2;
scene.add(grid);

// ---------- Materials ----------
const matSteel   = new THREE.MeshStandardMaterial({ color: 0xaab4bd, metalness: 0.95, roughness: 0.32 });
const matCrank   = new THREE.MeshStandardMaterial({ color: 0x6d7681, metalness: 0.95, roughness: 0.42 });
const matPiston  = new THREE.MeshStandardMaterial({ color: 0xd8dde2, metalness: 0.9,  roughness: 0.25 });
const matRod     = new THREE.MeshStandardMaterial({ color: 0x8f9aa6, metalness: 0.95, roughness: 0.3 });
const matFly     = new THREE.MeshStandardMaterial({ color: 0x3c4148, metalness: 0.9,  roughness: 0.5  });
const matRing    = new THREE.MeshStandardMaterial({ color: 0x2b2f36, metalness: 0.85, roughness: 0.4  });
const matGlass   = new THREE.MeshPhysicalMaterial({
  color: 0x9cc4e8, metalness: 0.0, roughness: 0.08,
  transparent: true, opacity: 0.20, side: THREE.DoubleSide, depthWrite: false
});
const matBlock   = new THREE.MeshPhysicalMaterial({
  color: 0x7fa8cc, metalness: 0.1, roughness: 0.35,
  transparent: true, opacity: 0.06, side: THREE.DoubleSide, depthWrite: false
});

// ---------- Engine geometry parameters ----------
const R = 0.5;                 // crank throw radius (half stroke)
const L = 1.6;                 // connecting rod length
const XS = [-2.1, -0.7, 0.7, 2.1];          // cylinder x positions
const PHASES = [0, Math.PI, Math.PI, 0];    // inline-4: throws 1&4 together, 2&3 at 180°

// ---------- Crankshaft (rotating group) ----------
const crankGroup = new THREE.Group();
scene.add(crankGroup);

function xCyl(radiusTop, radiusBottom, len, mat) {
  const g = new THREE.CylinderGeometry(radiusTop, radiusBottom, len, 32);
  g.rotateZ(Math.PI / 2); // align along X axis
  return new THREE.Mesh(g, mat);
}

// main shaft
const mainShaft = xCyl(0.16, 0.16, 6.4, matSteel);
crankGroup.add(mainShaft);

for (let i = 0; i < 4; i++) {
  const p = PHASES[i];
  // webs (counterweight discs) on each side of the throw
  for (const dx of [-0.32, 0.32]) {
    const web = xCyl(0.72, 0.72, 0.14, matCrank);
    web.position.set(XS[i] + dx, 0, 0);
    crankGroup.add(web);
  }
  // crank pin (offset by R at the throw phase)
  const pin = xCyl(0.18, 0.18, 0.52, matSteel);
  pin.position.set(XS[i], R * Math.cos(p), R * Math.sin(p));
  crankGroup.add(pin);
}

// flywheel on the left end
const flywheel = new THREE.Group();
const fwDisc = xCyl(1.35, 1.35, 0.26, matFly);
flywheel.add(fwDisc);
const fwHub = xCyl(0.34, 0.34, 0.7, matSteel);
fwHub.position.x = 0.3;
flywheel.add(fwHub);
const fwRingGeo = new THREE.TorusGeometry(1.38, 0.07, 12, 64);
fwRingGeo.rotateY(Math.PI / 2); // hole axis along X
const fwRing = new THREE.Mesh(fwRingGeo, matRing);
flywheel.add(fwRing);
// bolt circle detail
for (let k = 0; k < 8; k++) {
  const a = (k / 8) * Math.PI * 2;
  const bolt = xCyl(0.07, 0.07, 0.34, matSteel);
  bolt.position.set(0, 0.55 * Math.cos(a), 0.55 * Math.sin(a));
  flywheel.add(bolt);
}
flywheel.position.x = -3.6;
crankGroup.add(flywheel);

// ---------- Pistons ----------
const pistons = [];
for (let i = 0; i < 4; i++) {
  const g = new THREE.Group();

  // piston body: pin at local y=0, crown above
  const body = new THREE.Mesh(new THREE.CylinderGeometry(0.45, 0.45, 0.7, 40), matPiston);
  body.position.y = 0.3;
  g.add(body);

  // compression rings
  for (const ry of [0.52, 0.44]) {
    const ringGeo = new THREE.TorusGeometry(0.455, 0.022, 10, 48);
    ringGeo.rotateX(Math.PI / 2); // hole axis along Y (around piston)
    const ring = new THREE.Mesh(ringGeo, matRing);
    ring.position.y = ry;
    g.add(ring);
  }

  // wrist pin through the piston (along X)
  const wpin = xCyl(0.12, 0.12, 0.74, matSteel);
  g.add(wpin);

  scene.add(g);
  pistons.push(g);
}

// ---------- Connecting rods ----------
const rods = [];
for (let i = 0; i < 4; i++) {
  const g = new THREE.Group(); // origin at big end, extends along +Y to small end at y=L

  // big end around the crank pin (hole axis X)
  const bigEnd = xCyl(0.3, 0.3, 0.4, matRod);
  g.add(bigEnd);

  // tapered shank
  const shankGeo = new THREE.CylinderGeometry(0.09, 0.13, L - 0.25, 20);
  const shank = new THREE.Mesh(shankGeo, matRod);
  shank.position.y = L / 2;
  g.add(shank);

  // small end at the piston pin (hole axis X)
  const smallEnd = xCyl(0.2, 0.2, 0.34, matRod);
  smallEnd.position.y = L;
  g.add(smallEnd);

  scene.add(g);
  rods.push(g);
}

// ---------- Translucent cylinder liners + block (cutaway) ----------
for (let i = 0; i < 4; i++) {
  const linerGeo = new THREE.CylinderGeometry(0.53, 0.53, 1.78, 48, 1, true);
  const liner = new THREE.Mesh(linerGeo, matGlass);
  liner.position.set(XS[i], 1.86, 0);
  scene.add(liner);

  // head cap ring on top of each cylinder
  const cap = xCyl(0.58, 0.58, 0.12, matFly);
  cap.position.set(XS[i], 2.86, 0);
  scene.add(cap);
}

const block = new THREE.Mesh(new THREE.BoxGeometry(6.4, 1.95, 1.6), matBlock);
block.position.set(0, 1.88, 0);
scene.add(block);

// ---------- Animation (slider-crank kinematics) ----------
const rpmLabel = document.getElementById('rpmVal');
let theta = 0;
const clock = new THREE.Clock();

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  // gently varying RPM for realism
  const rpm = 3000 + 140 * Math.sin(t * 0.6) + 60 * Math.sin(t * 1.7);
  theta += (rpm / 60) * Math.PI * 2 * dt;

  crankGroup.rotation.x = theta;

  for (let i = 0; i < 4; i++) {
    const phi = theta + PHASES[i];
    const s = Math.sin(phi);
    const c = Math.cos(phi);

    // slider-crank: piston pin height along Y (crank axis = X, motion in YZ plane)
    const py = R * c + Math.sqrt(L * L - R * R * s * s);

    pistons[i].position.set(XS[i], py, 0);

    // rod big end exactly on the crank pin, small end exactly on the piston pin
    rods[i].position.set(XS[i], R * c, R * s);
    const dy = py - R * c;   // = sqrt(L^2 - R^2 sin^2)
    const dz = 0 - R * s;
    rods[i].rotation.x = Math.atan2(dz, dy);
  }

  rpmLabel.textContent = Math.round(rpm).toString();

  // slow automatic camera orbit
  const a = t * 0.25;
  const camR = 9.5;
  camera.position.set(Math.sin(a) * camR, 4.6 + Math.sin(t * 0.13) * 0.8, Math.cos(a) * camR);
  camera.lookAt(0, 1.2, 0);

  renderer.render(scene, camera);
}

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

animate();
</script>
</body>
</html>
```