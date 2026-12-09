```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Procedural Low-Poly Landscape</title>
<style>
  html, body { margin:0; padding:0; width:100%; height:100%; overflow:hidden; background:#0b1220; }
  canvas { display:block; width:100%; height:100%; }
</style>
<script type="importmap">
{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}
</script>
</head>
<body>
<script type="module">
import * as THREE from 'three';

// ---------- Basic setup ----------
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(58, window.innerWidth / window.innerHeight, 0.1, 2000);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

// ---------- Procedural noise helpers ----------
function hash(x, y) {
  const n = Math.sin(x * 127.1 + y * 311.7 + 921.4) * 43758.5453123;
  return n - Math.floor(n);
}

function valueNoise(x, y) {
  const xi = Math.floor(x), yi = Math.floor(y);
  const xf = x - xi, yf = y - yi;
  const u = xf * xf * (3 - 2 * xf);
  const v = yf * yf * (3 - 2 * yf);

  const a = hash(xi, yi);
  const b = hash(xi + 1, yi);
  const c = hash(xi, yi + 1);
  const d = hash(xi + 1, yi + 1);

  return (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v;
}

function fbm(x, y, octaves = 4) {
  let total = 0, amp = 1, freq = 1, max = 0;
  for (let i = 0; i < octaves; i++) {
    total += valueNoise(x * freq, y * freq) * amp;
    max += amp;
    amp *= 0.5;
    freq *= 2.03;
  }
  return total / max;
}

function smoothstep(a, b, x) {
  const t = THREE.MathUtils.clamp((x - a) / (b - a), 0, 1);
  return t * t * (3 - 2 * t);
}

// ---------- Terrain height field ----------
const WATER_LEVEL = 0;

function terrainHeight(x, z) {
  const r = Math.sqrt(x * x + z * z);

  // Land mask: inside lake area has no hills/mountains.
  const landMask = smoothstep(23, 37, r);

  // Gentle rolling base hills on land only.
  let h = (fbm(x * 0.026 + 11.4, z * 0.026 - 5.8, 4) - 0.5) * 9.0 * landMask;

  // Mountains in the outer ring.
  const mountainMask = smoothstep(34, 78, r);
  const m = fbm(x * 0.016 + 23.1, z * 0.016 + 15.9, 5);
  h += Math.pow(m, 1.7) * 44.0 * mountainMask;

  // Secondary ridge variation for more dramatic peaks.
  const ridge = fbm(x * 0.032 - 8.3, z * 0.032 + 6.2, 4);
  h += Math.pow(ridge, 2.5) * 18.0 * smoothstep(42, 90, r);

  // Central lake depression.
  const lakeDepth = -8.5 * (1.0 - smoothstep(0, 26, r));
  h += lakeDepth;

  // Ensure outside the lake is reliably land above water level.
  const minLand = 1.8 + fbm(x * 0.07 + 3.1, z * 0.07 - 2.4, 3) * 2.5;
  h = Math.max(h, minLand * smoothstep(30, 42, r));

  return h;
}

// ---------- Terrain mesh (low-poly faceted with per-face colors) ----------
const TERRAIN_SIZE = 180;
const SEGMENTS = 96;

let terrainGeo = new THREE.PlaneGeometry(TERRAIN_SIZE, TERRAIN_SIZE, SEGMENTS, SEGMENTS);
terrainGeo.rotateX(-Math.PI / 2);
terrainGeo = terrainGeo.toNonIndexed();

{
  const pos = terrainGeo.attributes.position;
  const count = pos.count;
  const colors = new Float32Array(count * 3);

  // Displace vertices by height.
  for (let i = 0; i < count; i++) {
    const x = pos.getX(i);
    const z = pos.getZ(i);
    pos.setY(i, terrainHeight(x, z));
  }

  // Per-face coloring by average height: sand/shore -> grass -> rock -> snow.
  const sand   = new THREE.Color(0xd2b48c);
  const grassA = new THREE.Color(0x3f9b3f);
  const grassB = new THREE.Color(0x76bc4a);
  const rockL  = new THREE.Color(0x756b61);
  const rockH  = new THREE.Color(0xa89e93);
  const snow   = new THREE.Color(0xf8fbff);

  for (let i = 0; i < count; i += 3) {
    const hAvg = (pos.getY(i) + pos.getY(i + 1) + pos.getY(i + 2)) / 3.0;

    const c = new THREE.Color();
    // Base: sand near water -> grass on low land.
    c.copy(sand).lerp(grassA, smoothstep(0.4, 5.0, hAvg));
    // Grass variation upward.
    c.lerp(grassB, smoothstep(3.0, 12.0, hAvg) * 0.7);
    // Rock on higher terrain.
    const rockT = smoothstep(14.0, 28.0, hAvg);
    c.copy(c.clone().lerp(new THREE.Color(rockL.getHex()), rockT * 0.6));
    c.lerp(rockH, smoothstep(20.0, 34.0, hAvg) * 0.5);
    // Snow on peaks.
    c.lerp(snow, smoothstep(31.0, 42.0, hAvg));

    for (let j = 0; j < 3; j++) {
      colors[(i + j) * 3]     = c.r;
      colors[(i + j) * 3 + 1] = c.g;
      colors[(i + j) * 3 + 2] = c.b;
    }
  }

  terrainGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
  terrainGeo.computeVertexNormals();
}

const terrainMat = new THREE.MeshStandardMaterial({
  vertexColors: true,
  flatShading: true,
  roughness: 0.95,
  metalness: 0.0
});
const terrain = new THREE.Mesh(terrainGeo, terrainMat);
terrain.receiveShadow = true;
terrain.castShadow = false; // receiving is enough for terrain
scene.add(terrain);

// ---------- Animated water surface ----------
const WATER_SIZE = 92;
const WATER_SEGMENTS = 56;
const waterGeo = new THREE.PlaneGeometry(WATER_SIZE, WATER_SIZE, WATER_SEGMENTS, WATER_SEGMENTS);
waterGeo.rotateX(-Math.PI / 2);

const waterMat = new THREE.MeshPhongMaterial({
  color: 0x38a7ff,
  transparent: true,
  opacity: 0.72,
  shininess: 140,
  specular: new THREE.Color(0xffffff)
});
const water = new THREE.Mesh(waterGeo, waterMat);
water.position.y = WATER_LEVEL;
water.receiveShadow = true;
scene.add(water);

// Store base XZ for wave animation.
const wPos = waterGeo.attributes.position;
const wBase = [];
for (let i = 0; i < wPos.count; i++) {
  wBase.push([wPos.getX(i), wPos.getZ(i)]);
}

function updateWater(time) {
  const t = time * 1.35;
  for (let i = 0; i < wPos.count; i++) {
    const x = wBase[i][0];
    const z = wBase[i][1];
    let y = 0;
    y += Math.sin(x * 0.28 + t) * 0.22;
    y += Math.cos(z * 0.34 - t * 0.9) * 0.18;
    y += Math.sin((x + z) * 0.18 + t * 0.7) * 0.12;
    wPos.setY(i, y);
  }
  wPos.needsUpdate = true;
  waterGeo.computeVertexNormals();
}

// ---------- Trees (trunk + foliage), placed only on land ----------
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x6b4a2f, roughness: 1.0 });
const leafMats = [
  new THREE.MeshStandardMaterial({ color: 0x2e8b57, flatShading: true }),
  new THREE.MeshStandardMaterial({ color: 0x3cb371, flatShading: true }),
  new THREE.MeshStandardMaterial({ color: 0x2f9e44, flatShading: true })
];

function makeTree(scale) {
  const g = new THREE.Group();

  const trunkH = 2.2 * scale;
  const trunkR = 0.35 * scale;
  const trunk = new THREE.Mesh(new THREE.CylinderGeometry(trunkR * 0.7, trunkR, trunkH, 6), trunkMat);
  trunk.position.y = trunkH / 2;
  trunk.castShadow = true;
  g.add(trunk);

  const foliageLayers = 3;
  for (let i = 0; i < foliageLayers; i++) {
    const r = (1.7 - i * 0.35) * scale;
    const h = (2.4 - i * 0.3) * scale;
    const cone = new THREE.Mesh(new THREE.ConeGeometry(r, h, 6), leafMats[i % leafMats.length]);
    cone.position.y = trunkH + i * 1.35 * scale + h / 2;
    cone.castShadow = true;
    g.add(cone);
  }

  return g;
}

function placeTreeAt(x, z) {
  const h = terrainHeight(x, z);
  if (h <= WATER_LEVEL + 1.0) return false; // never in water
  const s = 0.95 + hash(Math.floor(x * 7.3), Math.floor(z * 9.1)) * 0.8;
  const tree = makeTree(s);
  tree.position.set(x, h - 0.15, z); // sink slightly to avoid floating on faceted terrain
  scene.add(tree);
  return true;
}

{
  let placed = 0;
  let attempts = 0;

  // Deterministic ring placement first: guarantees land outside the lake basin.
  while (placed < 20 && attempts < 500) {
    const i = attempts;
    const angle = (i / 20) * Math.PI * 2 + hash(i, 7) * 0.4;
    const radius = 39 + (i % 6) * 4 + hash(i, 13) * 5;
    const x = Math.cos(angle) * radius;
    const z = Math.sin(angle) * radius;

    if (Math.abs(x) < TERRAIN_SIZE / 2 - 8 && Math.abs(z) < TERRAIN_SIZE / 2 - 8) {
      if (placeTreeAt(x, z)) placed++;
    }
    attempts++;
  }

  // Safety fallback: force at least 15 on known land positions.
  const fallbacks = [
    [46, 0], [-46, 0], [0, 46], [0, -46],
    [32, 32], [-32, 32], [32, -32], [-32, -32],
    [58, 18], [-58, 18], [58, -18], [-58, -18],
    [18, 58], [-18, 58], [18, -58], [-18, -58]
  ];
  for (const [x, z] of fallbacks) {
    if (placed >= 20) break;
    if (Math.abs(x) < TERRAIN_SIZE / 2 - 6 && Math.abs(z) < TERRAIN_SIZE / 2 - 6) {
      if (placeTreeAt(x, z)) placed++;
    }
  }
}

// ---------- Sky dome with animated day -> sunset gradient ----------
const skyGeo = new THREE.SphereGeometry(500, 32, 16);
const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide,
  depthWrite: false,
  uniforms: {
    topColor:    { value: new THREE.Color(0x4aa3ff) },
    bottomColor: { value: new THREE.Color(0xcfe9ff) }
  },
  vertexShader: `
    varying vec3 vWorldPosition;
    void main() {
      vec4 wp = modelMatrix * vec4(position, 1.0);
      vWorldPosition = wp.xyz;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `,
  fragmentShader: `
    uniform vec3 topColor;
    uniform vec3 bottomColor;
    varying vec3 vWorldPosition;
    void main() {
      float h = normalize(vWorldPosition).y;
      float t = smoothstep(-0.15, 0.6, h);
      gl_FragColor = vec4(mix(bottomColor, topColor, t), 1.0);
    }
  `
});
const sky = new THREE.Mesh(skyGeo, skyMat);
scene.add(sky);

// ---------- Sun + lighting ----------
const sunLight = new THREE.DirectionalLight(0xffffff, 1.35);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048, 2048);
sunLight.shadow.camera.left = -110;
sunLight.shadow.camera.right = 110;
sunLight.shadow.camera.top = 110;
sunLight.shadow.camera.bottom = -110;
sunLight.shadow.camera.near = 10;
sunLight.shadow.camera.far = 450;
sunLight.shadow.bias = -0.00025;
scene.add(sunLight);

const hemiLight = new THREE.HemisphereLight(0xbfe3ff, 0x6f8a5c, 0.75);
scene.add(hemiLight);

// Visible sun disc.
const sunMat = new THREE.MeshBasicMaterial({ color: 0xfff2b0 });
const sunMesh = new THREE.Mesh(new THREE.SphereGeometry(10, 24, 16), sunMat);
sunMesh.castShadow = false;
scene.add(sunMesh);

// ---------- Day -> sunset palette ----------
const dayTop     = new THREE.Color(0x3f8cff);
const dayBottom  = new THREE.Color(0xcfe9ff);
const sunsetTop  = new THREE.Color(0x2c4a7a);
const sunsetBot  = new THREE.Color(0xffb36e);

const sunDayColor     = new THREE.Color(0xfff1c4);
const sunSunsetColor  = new THREE.Color(0xff9a56);

const hemiSkyDay      = new THREE.Color(0xbfe3ff);
const hemiSkySunset   = new THREE.Color(0xffd2a8);
const hemiGroundDay   = new THREE.Color(0x708b5e);
const hemiGroundSunset= new THREE.Color(0x6b4f41);

// ---------- Resize handling ----------
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ---------- Animation loop ----------
const clock = new THREE.Clock();
const SUN_DURATION = 20.0; // seconds from day to sunset

function animate() {
  requestAnimationFrame(animate);

  const elapsed = clock.getElapsedTime();

  // Water waves always animate.
  updateWater(elapsed);

  // Sun progression: day -> sunset over ~20 seconds, then hold at sunset.
  const p = THREE.MathUtils.clamp(elapsed / SUN_DURATION, 0, 1);
  const ep = smoothstep(0, 1, p);

  // Sun path across the sky (high left -> low right).
  const theta = THREE.MathUtils.lerp(-Math.PI * 0.62, Math.PI * 0.58, ep);
  const elev  = THREE.MathUtils.lerp(Math.PI * 0.42, Math.PI * 0.13, ep); // elevation from horizon
  const R = 170;

  const hx = Math.cos(elev) * Math.sin(theta);
  const hy = Math.sin(elev);
  const hz = Math.cos(elev) * Math.cos(theta);

  sunMesh.position.set(hx * R, hy * R, hz * R);
  sunLight.position.copy(sunMesh.position);
  sunLight.target.position.set(0, 8, 0);
  sunLight.target.updateMatrixWorld();

  // Lighting colors/intensity.
  const sunColor = new THREE.Color().lerpColors(sunDayColor, sunSunsetColor, ep);
  sunLight.color.copy(sunColor);
  sunLight.intensity = THREE.MathUtils.lerp(1.35, 0.82, ep);

  hemiLight.color.lerpColors(hemiSkyDay, hemiSkySunset, ep);
  hemiLight.groundColor.lerpColors(hemiGroundDay, hemiGroundSunset, ep);
  hemiLight.intensity = THREE.MathUtils.lerp(0.75, 0.58, ep);

  sunMat.color.copy(sunColor).lerp(new THREE.Color(0xffffff), 0.15);

  // Sky gradient day -> sunset.
  skyMat.uniforms.topColor.value.lerpColors(dayTop, sunsetTop, ep);
  skyMat.uniforms.bottomColor.value.lerpColors(dayBottom, sunsetBot, ep);

  // Camera slowly orbits the scene automatically.
  const camAngle = elapsed * 0.12;
  const camRadius = 105;
  camera.position.set(
    Math.sin(camAngle) * camRadius,
    42 + Math.sin(elapsed * 0.25) * 6.0,
    Math.cos(camAngle) * camRadius
  );
  camera.lookAt(0, 10, 0);

  renderer.render(scene, camera);
}

animate();
</script>
</body>
</html>
```