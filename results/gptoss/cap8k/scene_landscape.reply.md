```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Animated 3D Landscape</title>
<style>body{margin:0;overflow:hidden;}</style>
<script type="importmap">
{
  "imports":{
    "three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<script type="module">
import * as THREE from 'three';

/* ---------- Constants ---------- */
const WIDTH = 200;
const HEIGHT = 200;
const SEGMENTS = 128;
const WATER_LEVEL = 2;
const TREE_COUNT = 15;
const SUN_RADIUS = 100;
const ANIM_DURATION = 20; // seconds for full sun cycle

/* ---------- Noise Functions ---------- */
function noise(x, y) {
  const n = Math.sin(x * 12.9898 + y * 78.233) * 43758.5453;
  return n - Math.floor(n);
}
function fbm(x, y, octaves = 5, persistence = 0.5) {
  let total = 0, amplitude = 1, frequency = 1, max = 0;
  for (let i = 0; i < octaves; i++) {
    total += noise(x * frequency, y * frequency) * amplitude;
    max += amplitude;
    amplitude *= persistence;
    frequency *= 2;
  }
  return total / max;
}
function getHeightAt(x, z) {
  const scale = 0.05;
  return fbm(x * scale, z * scale) * 20;
}

/* ---------- Scene Setup ---------- */
const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0x87ceeb, 0.01);

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 500);
camera.position.set(0, 80, 200);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(window.devicePixelRatio);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
document.body.appendChild(renderer.domElement);

/* ---------- Lights ---------- */
const ambientLight = new THREE.AmbientLight(0x404040);
scene.add(ambientLight);

const sun = new THREE.DirectionalLight(0xffffff, 1);
sun.castShadow = true;
sun.shadow.mapSize.width = 1024;
sun.shadow.mapSize.height = 1024;
sun.shadow.camera.left = -50;
sun.shadow.camera.right = 50;
sun.shadow.camera.top = 50;
sun.shadow.camera.bottom = -50;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 200;
scene.add(sun);

/* ---------- Terrain ---------- */
const terrainGeom = new THREE.PlaneGeometry(WIDTH, HEIGHT, SEGMENTS, SEGMENTS);
const pos = terrainGeom.attributes.position.array;
const colors = [];
for (let i = 0; i < pos.length; i += 3) {
  const x = pos[i];
  const y = pos[i + 1]; // original y before rotation
  const z = pos[i + 2];
  const h = getHeightAt(x, y);
  pos[i + 1] = h; // set height

  // Color based on height
  const c = new THREE.Color();
  if (h < 5) c.set(0x228B22);          // grass
  else if (h < 15) c.set(0x808080);    // rock
  else c.set(0xffffff);                // snow
  colors.push(c.r, c.g, c.b);
}
terrainGeom.attributes.position.needsUpdate = true;
terrainGeom.computeVertexNormals();
terrainGeom.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
terrainGeom.rotateX(-Math.PI / 2); // lay flat in XZ plane

const terrainMat = new THREE.MeshLambertMaterial({ vertexColors: true, side: THREE.DoubleSide });
const terrain = new THREE.Mesh(terrainGeom, terrainMat);
terrain.castShadow = true;
terrain.receiveShadow = true;
scene.add(terrain);

/* ---------- Lake ---------- */
const waterGeom = new THREE.PlaneGeometry(WIDTH, HEIGHT, SEGMENTS, SEGMENTS);
waterGeom.rotateX(-Math.PI / 2); // flat in XZ
const waterMat = new THREE.MeshPhongMaterial({
  color: 0x3399ff,
  transparent: true,
  opacity: 0.7,
  side: THREE.DoubleSide,
  flatShading: true
});
const water = new THREE.Mesh(waterGeom, waterMat);
water.position.y = WATER_LEVEL;
water.receiveShadow = true;
scene.add(water);

/* ---------- Trees ---------- */
function createTree() {
  const trunkGeom = new THREE.CylinderGeometry(0.2, 0.2, 2, 8);
  const trunkMat = new THREE.MeshLambertMaterial({ color: 0x8B4513 });
  const trunk = new THREE.Mesh(trunkGeom, trunkMat);
  trunk.castShadow = true;
  trunk.receiveShadow = true;
  trunk.position.y = 1; // half height

  const foliageGeom = new THREE.ConeGeometry(1, 2, 8);
  const foliageMat = new THREE.MeshLambertMaterial({ color: 0x228B22 });
  const foliage = new THREE.Mesh(foliageGeom, foliageMat);
  foliage.castShadow = true;
  foliage.receiveShadow = true;
  foliage.position.y = 3; // top of trunk

  const tree = new THREE.Group();
  tree.add(trunk);
  tree.add(foliage);
  return tree;
}

for (let i = 0; i < TREE_COUNT; i++) {
  let x, z, h;
  do {
    x = (Math.random() - 0.5) * WIDTH;
    z = (Math.random() - 0.5) * HEIGHT;
    h = getHeightAt(x, z);
  } while (h <= WATER_LEVEL + 0.5); // avoid water

  const tree = createTree();
  tree.position.set(x, h + 1, z); // 1 = half trunk height
  scene.add(tree);
}

/* ---------- Resize Handling ---------- */
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

/* ---------- Animation Loop ---------- */
let angle = 0;
function animate() {
  requestAnimationFrame(animate);
  const time = performance.now() / 1000; // seconds

  /* Sun movement */
  const sunT = (time % ANIM_DURATION) / ANIM_DURATION; // 0-1
  const sunAngle = sunT * Math.PI; // 0 to π
  sun.position.set(
    0,
    SUN_RADIUS * Math.sin(sunAngle),
    SUN_RADIUS * Math.cos(sunAngle)
  );
  const sunCol = new THREE.Color(0xffffff).lerp(new THREE.Color(0xffa500), sunT);
  sun.color.copy(sunCol);

  /* Sky color */
  const skyCol = new THREE.Color(0x87ceeb).lerp(new THREE.Color(0xffa500), sunT);
  scene.fog.color.copy(skyCol);
  renderer.setClearColor(skyCol);

  /* Water waves */
  const waterPos = water.geometry.attributes.position.array;
  for (let i = 0; i < waterPos.length; i += 3) {
    const x = waterPos[i];
    const z = waterPos[i + 2];
    const wave = 0.3 * Math.sin(time * 2 + (x + z) * 0.1);
    waterPos[i + 1] = WATER_LEVEL + wave;
  }
  water.geometry.attributes.position.needsUpdate = true;
  water.geometry.computeVertexNormals();

  /* Camera orbit */
  angle += 0.004;
  camera.position.set(
    150 * Math.sin(angle),
    80,
    150 * Math.cos(angle)
  );
  camera.lookAt(0, 0, 0);

  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```