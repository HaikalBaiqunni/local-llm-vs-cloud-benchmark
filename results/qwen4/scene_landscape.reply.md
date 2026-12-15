```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Animated Low-Poly Landscape</title>
<style>
  html, body { margin: 0; padding: 0; overflow: hidden; background: #000; }
  canvas { display: block; }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>
<script type="module">
import * as THREE from 'three';

// ---------- Renderer / Scene / Camera ----------
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb);
scene.fog = new THREE.Fog(0x87ceeb, 160, 420);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 1000);

// ---------- Procedural noise (value noise + fbm) ----------
function hash(x, y) {
  const n = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return n - Math.floor(n);
}
function smooth(t) { return t * t * (3 - 2 * t); }
function valueNoise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const a = hash(xi, yi), b = hash(xi + 1, yi);
  const c = hash(xi, yi + 1), d = hash(xi + 1, yi + 1);
  const u = smooth(xf), v = smooth(yf);
  return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v;
}
function fbm(x, y) {
  let total = 0, amp = 1, freq = 1, norm = 0;
  for (let i = 0; i < 4; i++) {
    total += valueNoise(x * freq, y * freq) * amp;
    norm += amp;
    amp *= 0.5;
    freq *= 2.1;
  }
  return total / norm; // 0..1
}

const WATER_LEVEL = 0.5;

function terrainHeight(x, z) {
  const base = fbm(x * 0.018 + 13.7, z * 0.018 + 7.3);        // rolling hills
  const ridge = Math.pow(fbm(x * 0.012 + 91.2, z * 0.012 + 45.6), 2.2); // mountains
  let h = (base - 0.48) * 26 + ridge * 34;
  // push edges up into mountains so the lake sits in a basin
  const d = Math.sqrt(x * x + z * z);
  if (d > 70) h += (d - 70) * 0.18;
  return h;
}

// ---------- Terrain ----------
const SIZE = 220, SEGS = 96;
let terrainGeo = new THREE.PlaneGeometry(SIZE, SIZE, SEGS, SEGS);
terrainGeo.rotateX(-Math.PI / 2);
{
  const pos = terrainGeo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), z = pos.getZ(i);
    pos.setY(i, terrainHeight(x, z));
  }
  // non-indexed so each face can have its own flat colour (low-poly look)
  terrainGeo = terrainGeo.toNonIndexed();
  terrainGeo.computeVertexNormals();

  const p2 = terrainGeo.attributes.position;
  const colors = new Float32Array(p2.count * 3);
  const cGrassLow = new THREE.Color(0x4f9e3c);
  const cGrassHigh = new THREE.Color(0x7bbf5a);
  const cSand = new THREE.Color(0xc9b77a);
  const cRock = new THREE.Color(0x8a8a90);
  const cSnow = new THREE.Color(0xf2f4f8);
  const tmp = new THREE.Color();

  for (let f = 0; f < p2.count; f += 3) {
    let avgY = 0;
    for (let k = 0; k < 3; k++) avgY += p2.getY(f + k);
    avgY /= 3;

    if (avgY < WATER_LEVEL - 1.5) tmp.copy(cSand).lerp(cRock, 0.4);        // lake bed
    else if (avgY < WATER_LEVEL + 1.2) tmp.copy(cSand).lerp(cGrassLow, 0.6); // shore
    else if (avgY < 9) tmp.copy(cGrassLow).lerp(cGrassHigh, fbm(p2.getX(f) * 0.05, p2.getZ(f) * 0.05));
    else if (avgY < 16) {
      const t = THREE.MathUtils.clamp((avgY - 9) / 7 + (Math.random() - 0.5) * 0.25, 0, 1);
      tmp.copy(cGrassHigh).lerp(cRock, t);                                  // grass -> rock
    } else {
      const t = THREE.MathUtils.clamp((avgY - 16) / 5 + (Math.random() - 0.5) * 0.3, 0, 1);
      tmp.copy(cRock).lerp(cSnow, t);                                       // rock -> snow
    }
    for (let k = 0; k < 3; k++) {
      colors[(f + k) * 3] = tmp.r;
      colors[(f + k) * 3 + 1] = tmp.g;
      colors[(f + k) * 3 + 2] = tmp.b;
    }
  }
  terrainGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
}

const terrainMat = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true, roughness: 1 });
const terrain = new THREE.Mesh(terrainGeo, terrainMat);
terrain.receiveShadow = true;
terrain.castShadow = true;
scene.add(terrain);

// ---------- Animated water ----------
let waterGeo = new THREE.PlaneGeometry(SIZE + 40, SIZE + 40, 72, 72);
const waterBase = Float32Array.from(waterGeo.attributes.position.array); // keep XY of vertices
const waterMat = new THREE.MeshPhongMaterial({
  color: 0x2e7fae, transparent: true, opacity: 0.82,
  shininess: 120, specular: 0x99ccff, flatShading: true
});
const water = new THREE.Mesh(waterGeo, waterMat);
water.rotation.x = -Math.PI / 2;
water.position.y = WATER_LEVEL;
water.receiveShadow = true;
scene.add(water);

function updateWater(time) {
  const pos = waterGeo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = waterBase[i * 3], y = waterBase[i * 3 + 1];
    const w = Math.sin(x * 0.28 + time * 1.6) * 0.14
            + Math.cos(y * 0.22 + time * 1.1) * 0.12
            + Math.sin((x + y) * 0.13 + time * 0.7) * 0.1;
    pos.setZ(i, w);
  }
  pos.needsUpdate = true;
  waterGeo.computeVertexNormals();
}

// ---------- Trees (never in the water) ----------
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2b, flatShading: true, roughness: 1 });
const leafMats = [
  new THREE.MeshStandardMaterial({ color: 0x2e7d32, flatShading: true, roughness: 1 }),
  new THREE.MeshStandardMaterial({ color: 0x388e3c, flatShading: true, roughness: 1 }),
  new THREE.MeshStandardMaterial({ color: 0x1b5e20, flatShading: true, roughness: 1 })
];

function makeTree(scale) {
  const tree = new THREE.Group();
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.28, 0.42, 2.2, 6), trunkMat);
  trunk.position.y = 1.1;
  const leafMat = leafMats[Math.floor(Math.random() * leafMats.length)];
  const cone1 = new THREE.Mesh(new THREE.ConeGeometry(1.7, 3.0, 7), leafMat);
  cone1.position.y = 3.4;
  const cone2 = new THREE.Mesh(new THREE.ConeGeometry(1.25, 2.4, 7), leafMat);
  cone2.position.y = 4.9;
  tree.add(trunk, cone1, cone2);
  tree.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = true; } });
  tree.scale.setScalar(scale);
  return tree;
}

{
  let placed = 0, attempts = 0;
  const trees = [];
  while (placed < 26 && attempts < 4000) {
    attempts++;
    const x = (Math.random() - 0.5) * (SIZE - 30);
    const z = (Math.random() - 0.5) * (SIZE - 30);
    const h = terrainHeight(x, z);
    if (h < WATER_LEVEL + 1.6 || h > 14) continue;      // keep out of water & above snow line
    let tooClose = false;
    for (const t of trees) {
      if ((t.x - x) ** 2 + (t.z - z) ** 2 < 30) { tooClose = true; break; }
    }
    if (tooClose) continue;
    const tree = makeTree(0.7 + Math.random() * 0.8);
    tree.position.set(x, h - 0.15, z);
    tree.rotation.y = Math.random() * Math.PI * 2;
    scene.add(tree);
    trees.push({ x, z });
    placed++;
  }
}

// ---------- Sun + day/sunset lighting cycle (~20 s loop) ----------
const sunLight = new THREE.DirectionalLight(0xffffff, 1.4);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -130;
sunLight.shadow.camera.right = 130;
sunLight.shadow.camera.top = 130;
sunLight.shadow.camera.bottom = -130;
sunLight.shadow.camera.near = 1;
sunLight.shadow.camera.far = 500;
sunLight.shadow.bias = -0.0005;
scene.add(sunLight);
scene.add(sunLight.target);

const sunMesh = new THREE.Mesh(
  new THREE.SphereGeometry(6, 20, 20),
  new THREE.MeshBasicMaterial({ color: 0xffdd44 })
);
scene.add(sunMesh);

const hemiLight = new THREE.HemisphereLight(0xbfe3ff, 0x5a7a4a, 0.6);
scene.add(hemiLight);

const daySky = new THREE.Color(0x87ceeb);
const sunsetSky = new THREE.Color(0xff9a4d);
const duskSky = new THREE.Color(0xd96b3f);
const daySunCol = new THREE.Color(0xfff2cc);
const sunsetSunCol = new THREE.Color(0xff7a2a);
const tmpColorA = new THREE.Color();
const tmpColorB = new THREE.Color();

function updateSky(t) { // t: 0..1 over the cycle -> sun rises, arcs, sets
  const angle = Math.PI * (0.06 + 0.88 * t);          // low east -> high -> low west
  const elevation = Math.sin(angle);                   // 0 at horizon, 1 overhead
  const R = 240;
  const sx = Math.cos(angle) * R;
  const sy = Math.max(elevation * R, 6);
  sunMesh.position.set(sx, sy, -80);
  sunLight.position.set(sx, sy, -80);

  // lowElev: 1 at horizon (sunset), 0 when high in the sky
  const lowElev = THREE.MathUtils.clamp(1 - elevation * 2.2, 0, 1);

  tmpColorA.copy(daySky).lerp(sunsetSky, lowElev);
  if (lowElev > 0.75) tmpColorB.copy(duskSky), tmpColorA.lerp(tmpColorB, (lowElev - 0.75) * 2);
  scene.background = tmpColorA;
  scene.fog.color.copy(tmpColorA);

  sunLight.color.copy(daySunCol).lerp(sunsetSunCol, lowElev);
  sunLight.intensity = 1.4 * (0.35 + 0.65 * Math.max(elevation, 0));
  hemiLight.intensity = 0.25 + 0.45 * Math.max(elevation, 0);

  tmpColorA.setHex(0xffdd44).lerp(tmpColorB.setHex(0xff5a1f), lowElev);
  sunMesh.material.color.copy(tmpColorA);
}

// ---------- Resize ----------
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- Animation loop ----------
const clock = new THREE.Clock();
let orbitAngle = 0.6;

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.1);
  const elapsed = clock.elapsedTime;

  updateWater(elapsed);
  updateSky((elapsed % 20) / 20);   // full day -> sunset cycle every ~20 s

  orbitAngle += dt * 0.15;          // slow automatic camera orbit
  const radius = 150;
  camera.position.set(Math.cos(orbitAngle) * radius, 62 + Math.sin(orbitAngle * 0.7) * 8, Math.sin(orbitAngle) * radius);
  camera.lookAt(0, 8, 0);

  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```