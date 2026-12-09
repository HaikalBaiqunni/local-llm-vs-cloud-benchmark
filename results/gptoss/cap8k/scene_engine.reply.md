```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Inline 4-Cylinder Engine Demo</title>
<style>
  body { margin:0; overflow:hidden; background:#111; }
  #label { position:absolute; top:10px; left:10px; color:#fff; font-family:sans-serif; font-size:24px; z-index:1; }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
</head>
<body>
<div id="label">RPM: 0</div>
<script type="module">
import * as THREE from 'three';

// === Basic setup ===
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x111111);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 1000);
camera.position.set(5, 3, 5);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: false });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(window.devicePixelRatio);
document.body.appendChild(renderer.domElement);

window.addEventListener('resize', onWindowResize);
function onWindowResize() {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

// === Lights ===
const ambient = new THREE.AmbientLight(0x404040, 0.6);
scene.add(ambient);
const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
dirLight.position.set(5, 10, 5);
scene.add(dirLight);

// === Materials ===
const metalMat = new THREE.MeshStandardMaterial({ metalness: 0.8, roughness: 0.2 });
const translucentMat = new THREE.MeshStandardMaterial({ metalness: 0.9, roughness: 0.3, transparent: true, opacity: 0.5 });
const pinMat = new THREE.MeshStandardMaterial({ metalness: 0.9, roughness: 0.1 });

// === Engine block ===
const blockGeom = new THREE.BoxGeometry(1.2, 0.6, 0.6);
const blockMesh = new THREE.Mesh(blockGeom, metalMat);
scene.add(blockMesh);

// === Cylinder chambers ===
const chamberGeom = new THREE.CylinderGeometry(0.15, 0.15, 0.3, 32);
const chamberMeshes = [];
const chamberOffsets = [-0.35, -0.15, 0.15, 0.35];
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(chamberGeom, metalMat);
  m.rotation.z = Math.PI / 2; // align along X
  m.position.set(chamberOffsets[i], 0, 0);
  chamberMeshes.push(m);
  scene.add(m);
}

// === Pistons ===
const pistonGeom = new THREE.CylinderGeometry(0.14, 0.14, 0.2, 32);
const pistonMeshes = [];
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(pistonGeom, translucentMat);
  m.rotation.z = Math.PI / 2;
  pistonMeshes.push(m);
  scene.add(m);
}

// === Connecting rods ===
const rodLength = 0.25;
const rodGeom = new THREE.CylinderGeometry(0.025, 0.025, rodLength, 16);
const rodMeshes = [];
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(rodGeom, metalMat);
  rodMeshes.push(m);
  scene.add(m);
}

// === Crankshaft and pins ===
const crankshaftGeom = new THREE.CylinderGeometry(0.05, 0.05, 1.0, 32);
const crankshaftMesh = new THREE.Mesh(crankshaftGeom, metalMat);
const crankGroup = new THREE.Group();
crankGroup.add(crankshaftMesh);
scene.add(crankGroup);

const pinGeom = new THREE.CylinderGeometry(0.02, 0.02, 0.05, 16);
const pinMeshes = [];
const crankRadius = 0.1;
for (let i = 0; i < 4; i++) {
  const m = new THREE.Mesh(pinGeom, pinMat);
  pinMeshes.push(m);
  crankGroup.add(m);
}

// === Flywheel ===
const flywheelGeom = new THREE.TorusGeometry(0.2, 0.02, 32, 100);
const flywheelMesh = new THREE.Mesh(flywheelGeom, metalMat);
flywheelMesh.rotation.x = Math.PI / 2;
flywheelMesh.position.set(0, 0, 0.5);
scene.add(flywheelMesh);

// === Animation parameters ===
const rpmTarget = 1200; // desired RPM
const omega = (rpmTarget / 60) * 2 * Math.PI; // rad/s
const startTime = performance.now();
let cameraAngle = 0;

// === Animation loop ===
function animate() {
  requestAnimationFrame(animate);

  const elapsed = (performance.now() - startTime) / 1000; // seconds
  const theta = omega * elapsed; // crank angle

  // Update crankshaft rotation
  crankGroup.rotation.z = theta;
  flywheelMesh.rotation.z = theta;

  // Update pistons, connecting rods, and pins
  for (let i = 0; i < 4; i++) {
    const offset = chamberOffsets[i];
    const pairAngle = (i % 2 === 0) ? theta : theta + Math.PI; // 0&2 same, 1&3 opposite

    // Piston position
    const sinP = Math.sin(pairAngle);
    const cosP = Math.cos(pairAngle);
    const sqrtTerm = Math.sqrt(rodLength * rodLength - crankRadius * crankRadius * sinP * sinP);
    const pistonX = offset + crankRadius * cosP + sqrtTerm - rodLength;
    pistonMeshes[i].position.set(pistonX, 0, 0);

    // Crank pin position
    const pinX = crankRadius * cosP;
    const pinY = crankRadius * sinP;
    pinMeshes[i].position.set(pinX, pinY, 0);

    // Connecting rod
    const pistonPos = new THREE.Vector3(pistonX, 0, 0);
    const pinPos = new THREE.Vector3(pinX, pinY, 0);
    const rodVec = new THREE.Vector3().subVectors(pinPos, pistonPos);
    const rodLen = rodVec.length();
    const rodMid = new THREE.Vector3().addVectors(pistonPos, pinPos).multiplyScalar(0.5);

    const quat = new THREE.Quaternion().setFromUnitVectors(
      new THREE.Vector3(0, 1, 0),
      rodVec.clone().normalize()
    );

    rodMeshes[i].position.copy(rodMid);
    rodMeshes[i].quaternion.copy(quat);
    rodMeshes[i].scale.set(1, rodLen / rodLength, 1);
  }

  // Camera orbit
  cameraAngle += 0.005;
  const camRadius = 5;
  camera.position.set(camRadius * Math.cos(cameraAngle), 3, camRadius * Math.sin(cameraAngle));
  camera.lookAt(0, 0, 0);

  // Update RPM label
  const currentRpm = Math.round((omega * 60) / (2 * Math.PI));
  document.getElementById('label').textContent = 'RPM: ' + currentRpm;

  renderer.render(scene, camera);
}
animate();
</script>
</body>
</html>
```