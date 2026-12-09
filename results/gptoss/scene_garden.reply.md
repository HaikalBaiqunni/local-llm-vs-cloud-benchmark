```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Animated 3D Japanese Garden</title>
<style>body{margin:0;overflow:hidden;background:#000;}</style>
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
<script type="module">
import * as THREE from 'three';

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87ceeb); // light sky

// Camera
const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 200);
camera.position.set(0, 10, 30);

// Renderer
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
document.body.appendChild(renderer.domElement);

// Lights
const ambient = new THREE.AmbientLight(0xffffff, 0.4);
scene.add(ambient);

const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
dirLight.position.set(5, 10, 5);
dirLight.castShadow = true;
dirLight.shadow.mapSize.width = 1024;
dirLight.shadow.mapSize.height = 1024;
dirLight.shadow.camera.near = 0.5;
dirLight.shadow.camera.far = 50;
scene.add(dirLight);

// Ground
const groundGeo = new THREE.PlaneGeometry(200, 200, 100, 100);
const groundMat = new THREE.MeshStandardMaterial({ color: 0x3a3a3a, roughness: 0.8, metalness: 0.0 });
const ground = new THREE.Mesh(groundGeo, groundMat);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

// Helper function: create a cherry tree
function createTree(position) {
  const group = new THREE.Group();
  const maxDepth = 4;
  const trunkHeight = 5;
  const trunkRadius = 0.15;

  // Recursive branch function
  function addBranch(parent, depth, start, dir, length, radius) {
    const end = start.clone().add(dir.clone().multiplyScalar(length));
    const geometry = new THREE.CylinderGeometry(radius * 0.7, radius, length, 8);
    const material = new THREE.MeshStandardMaterial({ color: 0x8b4513, roughness: 0.8, metalness: 0.0 });
    const mesh = new THREE.Mesh(geometry, material);
    mesh.castShadow = true;
    // Align cylinder with direction
    const axis = new THREE.Vector3(0, 1, 0).cross(dir).normalize();
    const angle = Math.acos(new THREE.Vector3(0, 1, 0).dot(dir));
    const quaternion = new THREE.Quaternion().setFromAxisAngle(axis, angle);
    mesh.applyQuaternion(quaternion);
    mesh.position.copy(start.clone().add(end).multiplyScalar(0.5));
    parent.add(mesh);

    if (depth < maxDepth) {
      const childCount = Math.floor(Math.random() * 3) + 1;
      for (let i = 0; i < childCount; i++) {
        const newDir = dir.clone();
        newDir.applyAxisAngle(new THREE.Vector3(0, 1, 0), (Math.random() - 0.5) * Math.PI / 4);
        newDir.applyAxisAngle(new THREE.Vector3(1, 0, 0), (Math.random() - 0.5) * Math.PI / 4);
        newDir.normalize();
        const newLen = length * (0.6 + Math.random() * 0.2);
        const newRad = radius * 0.7;
        addBranch(parent, depth + 1, end, newDir, newLen, newRad);
      }
    } else {
      // Leaves / blossom canopy
      const canopyGeo = new THREE.SphereGeometry(0.5, 12, 12);
      const canopyMat = new THREE.MeshBasicMaterial({ color: 0xffc0cb, transparent: true, opacity: 0.8 });
      const canopy = new THREE.Mesh(canopyGeo, canopyMat);
      canopy.position.copy(end);
      canopy.castShadow = false;
      parent.add(canopy);
    }
  }

  // Trunk
  const trunkDir = new THREE.Vector3(0, 1, 0);
  addBranch(group, 0, position.clone(), trunkDir, trunkHeight, trunkRadius);
  return group;
}

// Create three trees
const treePositions = [new THREE.Vector3(-10, 0, -5), new THREE.Vector3(12, 0, 8), new THREE.Vector3(-7, 0, 12)];
treePositions.forEach(pos => {
  const tree = createTree(pos);
  scene.add(tree);
});

// Petals
const petalCount = 200;
const petalPositions = new Float32Array(petalCount * 3);
const petalVelocities = new Float32Array(petalCount * 3);
for (let i = 0; i < petalCount; i++) {
  const idx = i * 3;
  petalPositions[idx] = (Math.random() - 0.5) * 30;      // x
  petalPositions[idx + 1] = Math.random() * 15 + 5;      // y
  petalPositions[idx + 2] = (Math.random() - 0.5) * 30;  // z
  petalVelocities[idx] = 0;
  petalVelocities[idx + 1] = -0.02 - Math.random() * 0.02; // falling speed
  petalVelocities[idx + 2] = 0;
}
const petalGeo = new THREE.BufferGeometry();
petalGeo.setAttribute('position', new THREE.BufferAttribute(petalPositions, 3));
const petalMat = new THREE.PointsMaterial({ color: 0xffb6c1, size: 0.05, transparent: true, opacity: 0.8 });
const petalPoints = new THREE.Points(petalGeo, petalMat);
scene.add(petalPoints);

// Mount Fuji
const fujiGeo = new THREE.ConeGeometry(5, 15, 32);
const fujiMat = new THREE.MeshStandardMaterial({ color: 0x8b4513, roughness: 0.9, metalness: 0.0 });
const fuji = new THREE.Mesh(fujiGeo, fujiMat);
fuji.position.set(0, 7.5, -30);
fuji.castShadow = true;
scene.add(fuji);
const peakGeo = new THREE.SphereGeometry(1.5, 16, 16);
const peakMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 });
const peak = new THREE.Mesh(peakGeo, peakMat);
peak.position.set(0, 15, -30);
peak.castShadow = true;
scene.add(peak);

// Water (Koi Pond)
const pondGeo = new THREE.PlaneGeometry(20, 20, 200, 200);
const pondShader = {
  uniforms: {
    uTime: { value: 0 }
  },
  vertexShader: `
    uniform float uTime;
    void main() {
      vec3 pos = position;
      pos.y += sin(pos.x * 0.5 + uTime) * 0.1;
      pos.y += sin(pos.z * 0.5 + uTime) * 0.1;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(pos, 1.0);
    }
  `,
  fragmentShader: `
    void main() {
      gl_FragColor = vec4(0.0, 0.4, 0.7, 1.0);
    }
  `,
  transparent: false
};
const pondMat = new THREE.ShaderMaterial(pondShader);
const pond = new THREE.Mesh(pondGeo, pondMat);
pond.rotation.x = -Math.PI / 2;
pond.position.set(5, 0.01, -5);
pond.receiveShadow = true;
scene.add(pond);

// Koi Fish
function createKoi() {
  const group = new THREE.Group();
  const bodyGeo = new THREE.SphereGeometry(0.2, 16, 16);
  const bodyMat = new THREE.MeshStandardMaterial({ color: 0xff8c00, roughness: 0.6 });
  const body = new THREE.Mesh(bodyGeo, bodyMat);
  body.castShadow = true;
  group.add(body);

  const tailGeo = new THREE.ConeGeometry(0.1, 0.2, 8);
  const tailMat = new THREE.MeshStandardMaterial({ color: 0xff8c00, roughness: 0.6 });
  const tail = new THREE.Mesh(tailGeo, tailMat);
  tail.rotation.x = Math.PI / 2;
  tail.position.set(-0.15, 0, 0);
  group.add(tail);

  group.position.set(5, 0.2, -5);
  return group;
}
const koiFish = createKoi();
scene.add(koiFish);

// Torii Gate
function createTorii() {
  const group = new THREE.Group();
  const postGeo = new THREE.CylinderGeometry(0.2, 0.2, 4, 12);
  const postMat = new THREE.MeshStandardMaterial({ color: 0xff0000, roughness: 0.7 });
  const post1 = new THREE.Mesh(postGeo, postMat);
  const post2 = new THREE.Mesh(postGeo, postMat);
  post1.position.set(-1.5, 2, -12);
  post2.position.set(1.5, 2, -12);
  post1.castShadow = true;
  post2.castShadow = true;
  group.add(post1, post2);

  const beamGeo = new THREE.CylinderGeometry(0.1, 0.1, 3, 12);
  const beamMat = new THREE.MeshStandardMaterial({ color: 0xff0000, roughness: 0.7 });
  const beam = new THREE.Mesh(beamGeo, beamMat);
  beam.rotation.z = Math.PI / 2;
  beam.position.set(0, 4, -12);
  beam.castShadow = true;
  group.add(beam);
  return group;
}
const torii = createTorii();
scene.add(torii);

// Stone Lantern
function createLantern() {
  const group = new THREE.Group();
  const lanternGeo = new THREE.CylinderGeometry(0.3, 0.3, 1.5, 12);
  const lanternMat = new THREE.MeshStandardMaterial({ color: 0x808080, roughness: 0.8 });
  const lantern = new THREE.Mesh(lanternGeo, lanternMat);
  lantern.position.set(-5, 0.75, -8);
  lantern.castShadow = true;
  group.add(lantern);

  const lightGeo = new THREE.SphereGeometry(0.4, 12, 12);
  const lightMat = new THREE.MeshStandardMaterial({ color: 0xffffff, emissive: 0xffffff, emissiveIntensity: 0.5 });
  const light = new THREE.Mesh(lightGeo, lightMat);
  light.position.set(-5, 1.7, -8);
  group.add(light);
  return group;
}
const lantern = createLantern();
scene.add(lantern);

// Wooden Bridge
function createBridge() {
  const group = new THREE.Group();
  const bridgeGeo = new THREE.PlaneGeometry(6, 0.3, 10, 1);
  const bridgeMat = new THREE.MeshStandardMaterial({ color: 0x8b4513, roughness: 0.6 });
  const bridge = new THREE.Mesh(bridgeGeo, bridgeMat);
  bridge.rotation.x = -Math.PI / 2;
  bridge.position.set(0, 0.15, -5);
  bridge.castShadow = true;
  group.add(bridge);
  return group;
}
const bridge = createBridge();
scene.add(bridge);

// Camera rotation
let camAngle = 0;

// Resize handling
window.addEventListener('resize', onWindowResize);
function onWindowResize() {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
}

// Animation loop
function animate(time) {
  requestAnimationFrame(animate);

  // Update petals
  const posAttr = petalGeo.attributes.position;
  const posArray = posAttr.array;
  for (let i = 0; i < petalCount; i++) {
    const idx = i * 3;
    posArray[idx + 1] += petalVelocities[idx + 1];
    if (posArray[idx + 1] < -5) {
      posArray[idx] = (Math.random() - 0.5) * 30;
      posArray[idx + 1] = Math.random() * 15 + 5;
      posArray[idx + 2] = (Math.random() - 0.5) * 30;
    }
  }
  posAttr.needsUpdate = true;

  // Update koi fish
  const t = time * 0.0005;
  koiFish.position.set(5 + Math.sin(t) * 2, 0.2, -5 + Math.cos(t) * 2);
  koiFish.rotation.y = Math.atan2(Math.sin(t), Math.cos(t));

  // Update water shader
  pondShader.uniforms.uTime.value = time * 0.0005;

  // Rotate camera
  camAngle += 0.0005;
  const radius = 30;
  camera.position.x = Math.cos(camAngle) * radius;
  camera.position.z = Math.sin(camAngle) * radius;
  camera.lookAt(new THREE.Vector3(0, 5, 0));

  renderer.render(scene, camera);
}
animate(0);
</script>
</body>
</html>
```