```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Japanese Garden</title>
<style>
  html,body{margin:0;padding:0;overflow:hidden;background:#bfe3f0;}
  canvas{display:block;}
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
scene.background = new THREE.Color(0xbfe3f0);
scene.fog = new THREE.Fog(0xcfe8f2, 70, 320);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth / window.innerHeight, 0.1, 600);

// ---------- Lighting ----------
const hemi = new THREE.HemisphereLight(0xfff0f5, 0x8a9a6a, 0.7);
scene.add(hemi);

const sun = new THREE.DirectionalLight(0xfff2dd, 1.4);
sun.position.set(25, 35, 15);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
sun.shadow.camera.left = -40;
sun.shadow.camera.right = 40;
sun.shadow.camera.top = 40;
sun.shadow.camera.bottom = -40;
sun.shadow.camera.near = 1;
sun.shadow.camera.far = 120;
sun.shadow.bias = -0.0005;
scene.add(sun);

const fill = new THREE.DirectionalLight(0xaaccff, 0.3);
fill.position.set(-20, 15, -10);
scene.add(fill);

// ---------- Ground ----------
const ground = new THREE.Mesh(
  new THREE.CircleGeometry(220, 64),
  new THREE.MeshStandardMaterial({ color: 0x7aa95c, roughness: 1 })
);
ground.rotation.x = -Math.PI / 2;
ground.receiveShadow = true;
scene.add(ground);

// ---------- Mount Fuji ----------
(function buildFuji(){
  const H = 42, R = 50;
  const fuji = new THREE.Mesh(
    new THREE.ConeGeometry(R, H, 64, 1),
    new THREE.MeshStandardMaterial({ color: 0x5c7a8a, roughness: 1 })
  );
  fuji.position.set(-25, H / 2 - 0.5, -110);
  scene.add(fuji);

  const sh = H * 0.34; // snow height fraction of full cone
  const sr = R * (sh / H) + 0.6;
  const snow = new THREE.Mesh(
    new THREE.ConeGeometry(sr, sh, 64, 1),
    new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.9 })
  );
  snow.position.set(-25, H - sh / 2 - 0.5 + 0.01, -110);
  scene.add(snow);
})();

// ---------- Pond ----------
const pondCenter = new THREE.Vector3(7, 0, 3);
const pondR = 5.5;

const pondBottom = new THREE.Mesh(
  new THREE.CircleGeometry(pondR + 0.4, 48),
  new THREE.MeshStandardMaterial({ color: 0x1d3b4a, roughness: 1 })
);
pondBottom.rotation.x = -Math.PI / 2;
pondBottom.position.copy(pondCenter).setY(0.02);
scene.add(pondBottom);

const waterGeo = new THREE.CircleGeometry(pondR, 56);
const waterMat = new THREE.MeshPhongMaterial({
  color: 0x3d8fb0, transparent: true, opacity: 0.68,
  shininess: 120, specular: 0xbbeeff, side: THREE.DoubleSide
});
const water = new THREE.Mesh(waterGeo, waterMat);
water.rotation.x = -Math.PI / 2;
water.position.copy(pondCenter).setY(0.35);
scene.add(water);

// stones around the pond rim
(function pondRim(){
  const stoneMat = new THREE.MeshStandardMaterial({ color: 0x8d8d84, roughness: 1 });
  for (let i = 0; i < 26; i++) {
    const a = (i / 26) * Math.PI * 2 + Math.random() * 0.2;
    const r = pondR + 0.35 + Math.random() * 0.3;
    const s = new THREE.Mesh(new THREE.DodecahedronGeometry(0.35 + Math.random() * 0.25, 0), stoneMat);
    s.position.set(pondCenter.x + Math.cos(a) * r, 0.18, pondCenter.z + Math.sin(a) * r);
    s.scale.y = 0.6;
    s.rotation.y = Math.random() * Math.PI;
    s.castShadow = true;
    s.receiveShadow = true;
    scene.add(s);
  }
})();

// ---------- Koi fish ----------
const koiList = [];
(function buildKoi(){
  const bodyMatO = new THREE.MeshStandardMaterial({ color: 0xff6a1f, roughness: 0.6 });
  const bodyMatW = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.6 });
  for (let i = 0; i < 5; i++) {
    const g = new THREE.Group();
    const mat = (i % 2 === 0) ? bodyMatO : bodyMatW;
    const body = new THREE.Mesh(new THREE.SphereGeometry(0.3, 16, 12), mat);
    body.scale.set(2.2, 0.7, 0.8);
    g.add(body);
    const tail = new THREE.Group();
    const fin = new THREE.Mesh(new THREE.ConeGeometry(0.18, 0.45, 8), mat);
    fin.rotation.z = Math.PI / 2;
    fin.position.x = -0.25;
    tail.add(fin);
    tail.position.x = -0.62;
    g.add(tail);
    if (i % 2 === 1) { // orange head patch on white koi
      const patch = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), bodyMatO);
      patch.position.set(0.45, 0.08, 0);
      patch.scale.set(1.3, 0.7, 0.9);
      g.add(patch);
    }
    const radius = 1.2 + Math.random() * (pondR - 2.2);
    koiList.push({
      group: g, tail,
      radius, angle: Math.random() * Math.PI * 2,
      speed: (0.25 + Math.random() * 0.3) * (Math.random() < 0.5 ? 1 : -1),
      phase: Math.random() * Math.PI * 2
    });
    scene.add(g);
  }
})();

// ---------- Sakura trees ----------
const trunkMat = new THREE.MeshStandardMaterial({ color: 0x5a4032, roughness: 1 });
const blossomMats = [
  new THREE.MeshStandardMaterial({ color: 0xf7b8d0, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0xfad0e0, roughness: 0.9 }),
  new THREE.MeshStandardMaterial({ color: 0xf2a3c4, roughness: 0.9 })
];

function makeBranch(parent, len, rad, depth) {
  const geo = new THREE.CylinderGeometry(rad * 0.65, rad, len, 7);
  geo.translate(0, len / 2, 0);
  const mesh = new THREE.Mesh(geo, trunkMat);
  mesh.castShadow = true;
  parent.add(mesh);

  if (depth <= 0 || rad < 0.05) {
    // blossom canopy cluster
    const n = 3 + Math.floor(Math.random() * 3);
    for (let i = 0; i < n; i++) {
      const r = 0.55 + Math.random() * 0.6;
      const bloom = new THREE.Mesh(
        new THREE.IcosahedronGeometry(r, 1),
        blossomMats[Math.floor(Math.random() * blossomMats.length)]
      );
      bloom.position.set(
        (Math.random() - 0.5) * 1.2,
        len + (Math.random() - 0.3) * 0.9,
        (Math.random() - 0.5) * 1.2
      );
      bloom.castShadow = true;
      parent.add(bloom);
    }
    return;
  }

  const branches = depth > 2 ? 3 : 2 + Math.floor(Math.random() * 2);
  for (let i = 0; i < branches; i++) {
    const pivot = new THREE.Group();
    pivot.position.y = len;
    pivot.rotation.y = Math.random() * Math.PI * 2;
    pivot.rotation.z = 0.35 + Math.random() * 0.45;
    parent.add(pivot);
    makeBranch(pivot, len * (0.68 + Math.random() * 0.12), rad * 0.62, depth - 1);
  }
}

function createSakuraTree(x, z, scale = 1) {
  const root = new THREE.Group();
  root.position.set(x, 0, z);
  root.scale.setScalar(scale);
  makeBranch(root, 2.4 + Math.random() * 0.6, 0.38, 4);
  scene.add(root);
}

createSakuraTree(-8, -4, 1.15);
createSakuraTree(-3, 7, 0.95);
createSakuraTree(10, -8, 1.25);
createSakuraTree(-12, 4, 0.85);

// ---------- Falling petals (instanced) ----------
const PETAL_COUNT = 260;
const petalGeo = new THREE.PlaneGeometry(0.14, 0.1);
const petalMat = new THREE.MeshStandardMaterial({
  color: 0xf8b9d4, roughness: 0.8, side: THREE.DoubleSide
});
const petals = new THREE.InstancedMesh(petalGeo, petalMat, PETAL_COUNT);
petals.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(petals);

const petalData = [];
function resetPetal(d, initial) {
  const tree = petalData.trees[Math.floor(Math.random() * petalData.trees.length)];
  d.x = tree.x + (Math.random() - 0.5) * 6;
  d.z = tree.z + (Math.random() - 0.5) * 6;
  d.y = initial ? Math.random() * 7 : 5 + Math.random() * 3;
  d.fall = 0.4 + Math.random() * 0.5;
  d.phase = Math.random() * Math.PI * 2;
  d.spin = (Math.random() - 0.5) * 4;
}
petalData.trees = [new THREE.Vector3(-8, 0, -4), new THREE.Vector3(-3, 0, 7),
                   new THREE.Vector3(10, 0, -8), new THREE.Vector3(-12, 0, 4)];
for (let i = 0; i < PETAL_COUNT; i++) {
  const d = {};
  resetPetal(d, true);
  petalData.push(d);
}
const dummy = new THREE.Object3D();

// ---------- Torii gate ----------
(function buildTorii(){
  const red = new THREE.MeshStandardMaterial({ color: 0xc22b1e, roughness: 0.7 });
  const g = new THREE.Group();
  for (const s of [-1, 1]) {
    const pillar = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.42, 6, 16), red);
    pillar.position.set(s * 2.6, 3, 0);
    pillar.rotation.z = -s * 0.06;
    pillar.castShadow = true;
    g.add(pillar);
  }
  const top = new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.55, 0.7), red);
  top.position.y = 6.1;
  top.rotation.z = 0;
  top.castShadow = true;
  g.add(top);
  const kasagiTop = new THREE.Mesh(new THREE.BoxGeometry(9, 0.35, 0.85), red);
  kasagiTop.position.y = 6.55;
  kasagiTop.castShadow = true;
  g.add(kasagiTop);
  const nuki = new THREE.Mesh(new THREE.BoxGeometry(7, 0.4, 0.5), red);
  nuki.position.y = 4.8;
  nuki.castShadow = true;
  g.add(nuki);
  const gakuzuka = new THREE.Mesh(new THREE.BoxGeometry(0.5, 1.2, 0.4), red);
  gakuzuka.position.y = 5.45;
  g.add(gakuzuka);
  g.position.set(-1, 0, -13);
  scene.add(g);
})();

// ---------- Stone lanterns ----------
function createLantern(x, z) {
  const stoneMat = new THREE.MeshStandardMaterial({ color: 0x9a9a90, roughness: 1 });
  const g = new THREE.Group();
  const base = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.7, 0.4, 8), stoneMat);
  base.position.y = 0.2; g.add(base);
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.22, 0.26, 1.3, 8), stoneMat);
  post.position.y = 1.05; g.add(post);
  const platform = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.45, 0.25, 8), stoneMat);
  platform.position.y = 1.8; g.add(platform);
  const box = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.6, 0.7), stoneMat);
  box.position.y = 2.2; g.add(box);
  const glow = new THREE.Mesh(
    new THREE.BoxGeometry(0.74, 0.35, 0.74),
    new THREE.MeshStandardMaterial({ color: 0xffcc66, emissive: 0xffaa33, emissiveIntensity: 1.2 })
  );
  glow.position.y = 2.2; g.add(glow);
  const roof = new THREE.Mesh(new THREE.ConeGeometry(0.75, 0.55, 8), stoneMat);
  roof.position.y = 2.75; g.add(roof);
  const jewel = new THREE.Mesh(new THREE.SphereGeometry(0.14, 8, 8), stoneMat);
  jewel.position.y = 3.1; g.add(jewel);
  g.traverse(o => { if (o.isMesh) o.castShadow = true; });
  const light = new THREE.PointLight(0xffaa44, 6, 9, 2);
  light.position.y = 2.2;
  g.add(light);
  g.position.set(x, 0, z);
  scene.add(g);
}
createLantern(-5.5, 1.5);
createLantern(4.5, -6.5);

// ---------- Wooden arched bridge ----------
(function buildBridge(){
  const wood = new THREE.MeshStandardMaterial({ color: 0x8a5a33, roughness: 0.9 });
  const g = new THREE.Group();
  const span = 7, planks = 13;
  for (let i = 0; i < planks; i++) {
    const t = i / (planks - 1);           // 0..1
    const x = (t - 0.5) * span;
    const y = Math.sin(t * Math.PI) * 1.1 + 0.25;
    const plank = new THREE.Mesh(new THREE.BoxGeometry(0.62, 0.1, 2), wood);
    plank.position.set(x, y, 0);
    plank.rotation.z = Math.cos(t * Math.PI) * -0.42;
    plank.castShadow = true;
    plank.receiveShadow = true;
    g.add(plank);
  }
  for (const side of [-1, 1]) {
    let prevTop = null, prevBot = null;
    const n = 7;
    for (let i = 0; i < n; i++) {
      const t = i / (n - 1);
      const x = (t - 0.5) * span;
      const y = Math.sin(t * Math.PI) * 1.1 + 0.25;
      const postTop = new THREE.Mesh(new THREE.BoxGeometry(0.14, 1, 0.14), wood);
      postTop.position.set(x, y + 0.55, side * 0.95);
      postTop.castShadow = true;
      g.add(postTop);
      const railSeg = new THREE.Mesh(new THREE.BoxGeometry(span / (n - 1) + 0.25, 0.12, 0.1), wood);
      if (i < n - 1) {
        const t2 = (i + 0.5) / (n - 1);
        railSeg.position.set((t - 0.5) * span + span / (2 * (n - 1)), Math.sin(t2 * Math.PI) * 1.1 + 1.0, side * 0.95);
        railSeg.rotation.z = Math.cos(t2 * Math.PI) * -0.4;
        railSeg.castShadow = true;
        g.add(railSeg);
      }
    }
  }
  g.position.set(pondCenter.x + 1, 0, pondCenter.z + 5.6);
  g.rotation.y = Math.PI / 2 - 0.3;
  scene.add(g);
})();

// ---------- Raked gravel garden ----------
(function buildGravel(){
  const gravelMat = new THREE.MeshStandardMaterial({ color: 0xd9d4c3, roughness: 1 });
  const patch = new THREE.Mesh(new THREE.CircleGeometry(5.5, 48), gravelMat);
  patch.rotation.x = -Math.PI / 2;
  patch.position.set(-3, 0.03, -7);
  patch.receiveShadow = true;
  scene.add(patch);

  const ringMat = new THREE.MeshStandardMaterial({ color: 0xc4bfae, roughness: 1 });
  // rocks in the gravel
  const rockPositions = [new THREE.Vector2(-4.2, -8), new THREE.Vector2(-1.5, -6), new THREE.Vector2(-3, -9.5)];
  for (const rp of rockPositions) {
    const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(0.6 + Math.random() * 0.3, 0),
      new THREE.MeshStandardMaterial({ color: 0x7d7d74, roughness: 1 }));
    rock.position.set(rp.x, 0.35, rp.y);
    rock.scale.y = 0.65;
    rock.castShadow = true;
    scene.add(rock);
    for (let r = 1; r <= 3; r++) {
      const ring = new THREE.Mesh(new THREE.TorusGeometry(r * 0.75 + 0.4, 0.035, 6, 48), ringMat);
      ring.rotation.x = -Math.PI / 2;
      ring.position.set(rp.x, 0.05, rp.y);
      scene.add(ring);
    }
  }
})();

// ---------- Stepping stones path ----------
(function steppingStones(){
  const mat = new THREE.MeshStandardMaterial({ color: 0x9c9c92, roughness: 1 });
  const pts = [];
  for (let i = 0; i < 8; i++) {
    const t = i / 7;
    pts.push(new THREE.Vector3(
      -1 + Math.sin(t * 2.5) * 2.5 + t * 4,
      0,
      -12 + t * 12
    ));
  }
  for (const p of pts) {
    const s = new THREE.Mesh(new THREE.CylinderGeometry(0.65, 0.75, 0.18, 9), mat);
    s.position.set(p.x + (Math.random() - 0.5) * 0.3, 0.09, p.z + (Math.random() - 0.5) * 0.3);
    s.rotation.y = Math.random() * Math.PI;
    s.receiveShadow = true;
    s.castShadow = true;
    scene.add(s);
  }
})();

// ---------- Animation loop ----------
const clock = new THREE.Clock();
let orbit = 0;

function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(clock.getDelta(), 0.05);
  const t = clock.elapsedTime;

  // camera slow automatic orbit
  orbit += dt * 0.12;
  const camR = 19;
  camera.position.set(
    Math.cos(orbit) * camR,
    7 + Math.sin(t * 0.3) * 1.2,
    Math.sin(orbit) * camR
  );
  camera.lookAt(0, 2.5, -1);

  // water surface ripples
  const pos = waterGeo.attributes.position;
  for (let i = 0; i < pos.count; i++) {
    const x = pos.getX(i), y = pos.getY(i);
    pos.setZ(i, Math.sin(x * 2.1 + t * 1.8) * 0.05 + Math.cos(y * 2.6 - t * 1.3) * 0.04);
  }
  pos.needsUpdate = true;
  waterGeo.computeVertexNormals();

  // koi swimming
  for (const k of koiList) {
    k.angle += k.speed * dt;
    const wob = Math.sin(t * 2 + k.phase) * 0.35;
    const x = pondCenter.x + Math.cos(k.angle) * (k.radius + wob);
    const z = pondCenter.z + Math.sin(k.angle) * (k.radius + wob);
    k.group.position.set(x, 0.16 + Math.sin(t + k.phase) * 0.03, z);
    const tangent = k.angle + (k.speed > 0 ? Math.PI / 2 : -Math.PI / 2);
    k.group.rotation.y = -tangent;
    k.tail.rotation.y = Math.sin(t * 8 + k.phase) * 0.5;
  }

  // petals falling & drifting
  const windX = Math.sin(t * 0.6) * 0.8 + 0.4;
  for (let i = 0; i < PETAL_COUNT; i++) {
    const d = petalData[i];
    d.y -= d.fall * dt;
    d.x += (windX + Math.sin(t * 2 + d.phase) * 0.6) * dt;
    d.z += Math.cos(t * 1.4 + d.phase) * 0.5 * dt;
    if (d.y < 0.05) resetPetal(d, false);
    dummy.position.set(d.x, d.y, d.z);
    dummy.rotation.set(t * d.spin + d.phase, t * d.spin * 0.7, d.phase);
    dummy.updateMatrix();
    petals.setMatrixAt(i, dummy.matrix);
  }
  petals.instanceMatrix.needsUpdate = true;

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