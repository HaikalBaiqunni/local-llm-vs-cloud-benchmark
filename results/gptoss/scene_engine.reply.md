```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Inline-4 Engine Demo</title>
<style>
  body { margin:0; overflow:hidden; font-family:sans-serif;}
  #label { position:absolute; top:10px; left:10px; color:#fff; background:rgba(0,0,0,0.5); padding:5px 10px; border-radius:5px; }
</style>
<script type="importmap">
{
  "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"
  }
}
</script>
<script type="module">
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x222222);

const camera = new THREE.PerspectiveCamera(45, window.innerWidth/window.innerHeight, 0.1, 100);
camera.position.set(10, 10, 10);
camera.lookAt(0,0,0);

const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth/window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

const ambient = new THREE.AmbientLight(0x404040, 1.5);
scene.add(ambient);
const dirLight = new THREE.DirectionalLight(0xffffff, 1);
dirLight.position.set(5,10,7.5);
scene.add(dirLight);

const rpm = 2000; // engine speed
const radPerSec = rpm * Math.PI / 30; // rpm -> rad/s

// Engine parameters
const crankRadius = 0.5;
const rodLength = 2.0;
const cylinderSpacing = 1.5;
const engineLength = cylinderSpacing * 4;
const startX = -engineLength/2 + cylinderSpacing/2;

// Materials
const metalMat = new THREE.MeshStandardMaterial({ metalness:1, roughness:0.2, color:0x888888 });
const translucentMat = new THREE.MeshStandardMaterial({ color:0x5555ff, opacity:0.3, transparent:true, metalness:0, roughness:0.2 });
const rodMat = new THREE.MeshStandardMaterial({ metalness:1, roughness:0.3, color:0x888888 });

// Crankshaft
const crankshaft = new THREE.Group();
const crankGeom = new THREE.CylinderGeometry(0.1,0.1,5,16);
const crankMesh = new THREE.Mesh(crankGeom, metalMat);
crankMesh.rotation.z = Math.PI/2;
crankshaft.add(crankMesh);

// Crank pins
const pinRadius = 0.05;
const pinHeight = 0.1;
const pinGeom = new THREE.CylinderGeometry(pinRadius, pinRadius, pinHeight, 12);
const pinPositions = [];
const pinMeshes = [];
for(let i=0;i<4;i++){
  const angle = i * Math.PI/2; // 0,90,180,270
  const pin = new THREE.Mesh(pinGeom, metalMat);
  pin.rotation.x = Math.PI/2;
  pin.position.set(crankRadius*Math.cos(angle), crankRadius*Math.sin(angle), 0);
  crankshaft.add(pin);
  pinMeshes.push(pin);
  pinPositions.push(new THREE.Vector3(crankRadius*Math.cos(angle), crankRadius*Math.sin(angle), 0));
}
scene.add(crankshaft);

// Cylinders
const cylGeom = new THREE.CylinderGeometry(0.5,0.5,1.5,32);
const cylinders = [];
for(let i=0;i<4;i++){
  const cyl = new THREE.Mesh(cylGeom, translucentMat);
  cyl.rotation.x = Math.PI/2;
  cyl.position.set(startX + i*cylinderSpacing, 0, 0);
  scene.add(cyl);
  cylinders.push(cyl);
}

// Pistons
const pistonGeom = new THREE.CylinderGeometry(0.2,0.2,0.5,32);
const pistons = [];
for(let i=0;i<4;i++){
  const p = new THREE.Mesh(pistonGeom, metalMat);
  p.rotation.z = Math.PI/2;
  p.position.set(startX + i*cylinderSpacing, 0, 0);
  scene.add(p);
  pistons.push(p);
}

// Connecting rods
const rodGeom = new THREE.CylinderGeometry(0.05,0.05,1,12);
const rods = [];
for(let i=0;i<4;i++){
  const r = new THREE.Mesh(rodGeom, rodMat);
  r.rotation.x = Math.PI/2;
  scene.add(r);
  rods.push(r);
}

// Flywheel
const flywheelGeom = new THREE.TorusGeometry(1.5,0.1,16,100);
const flywheel = new THREE.Mesh(flywheelGeom, metalMat);
flywheel.rotation.x = Math.PI/2;
flywheel.position.set(-2.5,0,0);
scene.add(flywheel);

// Label
const labelDiv = document.createElement('div');
labelDiv.id='label';
labelDiv.textContent = `RPM: ${rpm}`;
document.body.appendChild(labelDiv);

let startTime = null;
function animate(time){
  if(!startTime) startTime = time;
  const elapsed = (time - startTime)/1000; // seconds
  const crankAngle = radPerSec * elapsed;

  // Rotate crankshaft
  crankshaft.rotation.z = crankAngle;

  // Update each cylinder/piston/rod
  for(let i=0;i<4;i++){
    const phase = i * Math.PI/2; // 0,90,180,270
    const theta = crankAngle + phase;
    const sinT = Math.sin(theta);
    const cosT = Math.cos(theta);
    const s = crankRadius*(1 - cosT) + Math.sqrt(Math.max(rodLength*rodLength - crankRadius*crankRadius*sinT*sinT,0));
    const pistonX = startX + i*cylinderSpacing + s;
    pistons[i].position.x = pistonX;

    // Crank pin world position
    const localPin = pinPositions[i].clone();
    localPin.applyAxisAngle(new THREE.Vector3(0,0,1), crankAngle);
    const pinWorld = localPin.clone();

    // Piston pin world position
    const pistonPin = new THREE.Vector3(pistonX,0,0);

    // Rod
    const dir = new THREE.Vector3().subVectors(pistonPin, pinWorld);
    const len = dir.length();
    rods[i].position.copy(pinWorld).add(pistonPin).multiplyScalar(0.5);
    rods[i].scale.set(1, len, 1);
    const quat = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0), dir.normalize());
    rods[i].quaternion.copy(quat);
  }

  // Camera orbit
  const camRadius = 10;
  const camAngle = elapsed * 0.1;
  camera.position.set(camRadius*Math.cos(camAngle), camRadius*Math.sin(camAngle), 5);
  camera.lookAt(0,0,0);

  renderer.render(scene, camera);
  requestAnimationFrame(animate);
}
requestAnimationFrame(animate);
</script>
</body>
</html>
```