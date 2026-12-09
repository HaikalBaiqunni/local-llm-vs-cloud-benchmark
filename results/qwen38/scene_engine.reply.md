```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Inline-Four · Slider-Crank Cutaway</title>
<style>
  :root{
    --bg:#0a1215;
    --ink:#e6edf3;
    --mut:#7d8b96;
    --amb:#ffb454;
    --line:rgba(190,215,230,.16);
    --mono:ui-monospace,"SF Mono","Cascadia Code",Consolas,Menlo,monospace;
    --sans:"Avenir Next","Segoe UI",system-ui,-apple-system,sans-serif;
  }
  *{margin:0;padding:0;box-sizing:border-box}
  html,body{width:100%;height:100%;overflow:hidden;background:var(--bg)}
  canvas{position:fixed;inset:0;display:block}

  #hud{
    position:fixed;inset:0;pointer-events:none;z-index:5;
    padding:clamp(16px,3vw,34px);
    display:flex;flex-direction:column;justify-content:space-between;
    color:var(--ink);font-family:var(--sans);
  }
  .brand{max-width:520px}
  .overline{
    font-family:var(--mono);font-size:10px;letter-spacing:.34em;color:var(--mut);
    animation:hudIn .7s ease both .1s;
  }
  h1{
    font-weight:800;font-size:clamp(26px,4.2vw,46px);
    letter-spacing:.14em;line-height:1.05;margin-top:6px;color:#f2f7fa;
    text-shadow:0 2px 24px rgba(0,0,0,.6);
    animation:hudIn .7s ease both .22s;
  }
  h1 b{color:var(--amb);font-weight:800}
  .sub{
    font-family:var(--mono);font-size:11px;letter-spacing:.14em;color:var(--mut);
    margin-top:8px;border-left:2px solid var(--amb);padding-left:10px;line-height:1.6;
    animation:hudIn .7s ease both .34s;
  }

  .telemetry{
    position:absolute;top:clamp(16px,3vw,34px);right:clamp(16px,3vw,34px);
    pointer-events:auto;min-width:230px;
    background:rgba(8,13,16,.72);
    border:1px solid var(--line);
    padding:16px 20px 15px;
    transition:border-color .3s ease, transform .3s ease;
    animation:hudIn .7s ease both .45s;
  }
  .telemetry:hover{border-color:rgba(255,180,84,.55);transform:translateY(-2px)}
  .telemetry::before,.telemetry::after{
    content:"";position:absolute;width:11px;height:11px;pointer-events:none;
  }
  .telemetry::before{top:-1px;left:-1px;border-top:2px solid var(--amb);border-left:2px solid var(--amb)}
  .telemetry::after{bottom:-1px;right:-1px;border-bottom:2px solid var(--amb);border-right:2px solid var(--amb)}

  .tlab{font-family:var(--mono);font-size:9px;letter-spacing:.3em;color:var(--mut)}
  .rpm-row{display:flex;align-items:baseline;gap:8px;margin-top:4px}
  #rpm{
    font-family:var(--mono);font-weight:700;font-variant-numeric:tabular-nums;
    font-size:clamp(36px,5vw,54px);line-height:1;color:var(--amb);
    text-shadow:0 0 22px rgba(255,180,84,.35);
  }
  .unit{font-family:var(--mono);font-size:12px;letter-spacing:.2em;color:var(--mut)}
  .trow{
    display:flex;justify-content:space-between;align-items:center;gap:16px;
    margin-top:10px;padding-top:9px;border-top:1px solid var(--line);
  }
  .k,.k2{font-family:var(--mono);font-size:9px;letter-spacing:.24em;color:var(--mut)}
  #deg{
    font-family:var(--mono);font-variant-numeric:tabular-nums;font-size:15px;
    color:#cfe0ea;min-width:64px;text-align:right;
  }
  .dots-wrap{margin-top:12px}
  .dots{display:flex;gap:7px;margin-top:7px}
  .dots i{
    font-style:normal;font-family:var(--mono);font-size:12px;
    width:30px;height:26px;display:grid;place-items:center;
    border:1px solid var(--line);color:var(--mut);background:rgba(255,255,255,.02);
    transition:all .18s ease;transform:translateY(0);
  }
  .dots i.on{
    background:var(--amb);border-color:var(--amb);color:#141a1e;font-weight:700;
    transform:translateY(-2px);box-shadow:0 4px 14px rgba(255,180,84,.35);
  }

  .foot{
    align-self:flex-start;
    font-family:var(--mono);font-size:9.5px;letter-spacing:.26em;color:#57646e;
    animation:hudIn .7s ease both .6s;
  }
  .vignette{
    position:fixed;inset:0;z-index:4;pointer-events:none;
    background:radial-gradient(ellipse at 50% 42%, transparent 52%, rgba(3,7,9,.6) 100%);
  }
  @keyframes hudIn{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}
  @media (max-width:640px){ .telemetry{min-width:190px;padding:12px 14px} .foot{display:none} }
</style>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>

<div id="hud">
  <header class="brand">
    <div class="overline">PROCEDURAL CUTAWAY · THREE.JS R160</div>
    <h1>INLINE<b>·FOUR</b></h1>
    <p class="sub">SLIDER-CRANK KINEMATICS — TRUE ROD GEOMETRY<br>THROWS 1·4 / 2·3 AT 180° · FIRING 1-3-4-2</p>
  </header>

  <section class="telemetry" aria-label="Engine telemetry">
    <div class="tlab">ENGINE SPEED</div>
    <div class="rpm-row"><span id="rpm">—</span><span class="unit">RPM</span></div>
    <div class="trow"><span class="k">CRANK ANGLE</span><span id="deg">000°</span></div>
    <div class="dots-wrap">
      <span class="k2">CYL 1–4 · DOWN-STROKE ACTIVE</span>
      <div class="dots"><i id="d0">1</i><i id="d1">2</i><i id="d2">3</i><i id="d3">4</i></div>
    </div>
  </section>

  <footer class="foot">AUTO-ORBIT CAM · CURSOR ADDS PARALLAX · ALL GEOMETRY GENERATED AT RUNTIME</footer>
</div>
<div class="vignette"></div>

<script type="module">
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

/* ---------------- constants & kinematics parameters ---------------- */
const RPM   = 120;                          // simulated engine speed (slow-mo cutaway)
const OMEGA = RPM * Math.PI / 30;           // rad/s
const R     = 0.5;                          // crank throw radius
const L     = 1.4;                          // connecting-rod length (center to center)
const PHASE = [0, Math.PI, Math.PI, 0];     // throws: 1&4 together, 2&3 at 180°
const XS    = [-1.575, -0.525, 0.525, 1.575];
const XF    = -2.75;                        // flywheel x

/* ---------------- renderer / scene / camera ---------------- */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.12;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0a1215);
scene.fog = new THREE.Fog(0x0a1215, 13, 34);

const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
pmrem.dispose();

const camera = new THREE.PerspectiveCamera(46, innerWidth/innerHeight, 0.1, 100);
const TGT    = new THREE.Vector3(0, 0.95, 0);

/* ---------------- lighting ---------------- */
scene.add(new THREE.HemisphereLight(0x9db7c8, 0x0a0d10, 0.45));

const key = new THREE.DirectionalLight(0xffe3c2, 2.6);
key.position.set(6, 9, 5);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.camera.left = -6; key.shadow.camera.right = 6;
key.shadow.camera.top  =  6; key.shadow.camera.bottom = -6;
key.shadow.camera.near = 1;  key.shadow.camera.far = 30;
key.shadow.bias = -0.0005;
scene.add(key);

const rim = new THREE.DirectionalLight(0x6fb2ff, 1.0);
rim.position.set(-7, 4, -6);
scene.add(rim);

/* ---------------- materials (all procedural) ---------------- */
const matSteel   = new THREE.MeshStandardMaterial({ color:0xc9d2da, metalness:.95, roughness:.30 });
const matCrank   = new THREE.MeshStandardMaterial({ color:0x9aa4ad, metalness:.90, roughness:.42 });
const matRod     = new THREE.MeshStandardMaterial({ color:0x7f8ea6, metalness:.90, roughness:.38 });
const matPiston  = new THREE.MeshStandardMaterial({ color:0xdfe4e9, metalness:.85, roughness:.28 });
const matDark    = new THREE.MeshStandardMaterial({ color:0x2a2f36, metalness:.60, roughness:.50 });
const matFrame   = new THREE.MeshStandardMaterial({ color:0x39424c, metalness:.80, roughness:.50 });
const matAmber   = new THREE.MeshStandardMaterial({ color:0xffb454, emissive:0xff9a2e, emissiveIntensity:.7, metalness:.2, roughness:.4 });
const matGlass   = new THREE.MeshPhysicalMaterial({
  color:0xcfe8ff, metalness:0, roughness:.12, transparent:true, opacity:.14,
  side:THREE.DoubleSide, depthWrite:false
});

/* ---------------- helpers ---------------- */
function cylX(rTop, rBot, len, mat, seg=28){          // cylinder with axis along X
  const m = new THREE.Mesh(new THREE.CylinderGeometry(rTop, rBot, len, seg), mat);
  m.rotation.z = Math.PI/2;
  return m;
}
function shadowify(g, on=true){ g.traverse(o => { if (o.isMesh && !o.material.transparent) o.castShadow = on; }); }

/* ---------------- ground (procedural texture) ---------------- */
{
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const x = c.getContext('2d');
  const g = x.createRadialGradient(256,256,40, 256,256,256);
  g.addColorStop(0,'#15222b'); g.addColorStop(.6,'#0c151a'); g.addColorStop(1,'#090f13');
  x.fillStyle = g; x.fillRect(0,0,512,512);
  x.strokeStyle = 'rgba(140,175,195,.06)'; x.lineWidth = 2;
  for (const rr of [120, 185, 245]){ x.beginPath(); x.arc(256,256,rr,0,Math.PI*2); x.stroke(); }
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  const ground = new THREE.Mesh(new THREE.CircleGeometry(9.5, 72),
    new THREE.MeshStandardMaterial({ map:tex, roughness:.95, metalness:0 }));
  ground.rotation.x = -Math.PI/2;
  ground.position.y = -1.502;
  ground.receiveShadow = true;
  scene.add(ground);
}

/* ---------------- engine root ---------------- */
const engine = new THREE.Group();
scene.add(engine);

/* base slab + crankcase glass sump + end rings */
{
  const slab = new THREE.Mesh(new THREE.BoxGeometry(6.8, .34, 2.3), matFrame);
  slab.position.y = -1.33; slab.castShadow = true; slab.receiveShadow = true;
  engine.add(slab);

  const sump = new THREE.Mesh(new THREE.CylinderGeometry(1.02, 1.02, 4.2, 48, 1, true), matGlass);
  sump.rotation.z = Math.PI/2; sump.renderOrder = 1;
  engine.add(sump);

  for (const sx of [-2.1, 2.1]){
    const ring = cylX(1.09, 1.09, .14, matFrame, 48);
    ring.position.x = sx; ring.castShadow = true;
    engine.add(ring);
  }
}

/* translucent cylinder sleeves + collars + plug stubs */
for (let i=0;i<4;i++){
  const x = XS[i];
  const sleeve = new THREE.Mesh(new THREE.CylinderGeometry(.62, .62, 1.95, 40, 1, true), matGlass);
  sleeve.position.set(x, 1.475, 0); sleeve.renderOrder = 2;
  engine.add(sleeve);

  const collar = new THREE.Mesh(new THREE.CylinderGeometry(.70, .70, .12, 36), matFrame);
  collar.position.set(x, 2.5, 0); collar.castShadow = true;
  engine.add(collar);

  const plug = new THREE.Mesh(new THREE.CylinderGeometry(.055, .055, .24, 16), matDark);
  plug.position.set(x, 2.68, 0);
  engine.add(plug);
}

/* ---------------- crankshaft (single rigid body — phases baked in) ---------------- */
const crank = new THREE.Group();
engine.add(crank);

{ // main shaft + nose stubs
  const shaft = cylX(.17, .17, 4.7, matCrank, 32);
  crank.add(shaft);
  const rearStub = cylX(.13, .13, .35, matSteel, 20); rearStub.position.x = -2.5; crank.add(rearStub);
  const nose     = cylX(.09, .09, .4,  matSteel, 20); nose.position.x   = XF-.28; crank.add(nose);

  const pulley = cylX(.3, .3, .12, matCrank, 28); pulley.position.x = 2.45;
  const pulleyHub = cylX(.1, .1, .2, matSteel, 20); pulleyHub.position.x = 2.45;
  crank.add(pulley, pulleyHub);
}

for (let i=0;i<4;i++){
  const g = new THREE.Group();
  g.rotation.x = PHASE[i];            // throw phase: pins 1&4 up, 2&3 down
  crank.add(g);

  const pin = cylX(.16, .16, .4, matSteel, 20);
  pin.position.set(XS[i], R, 0);
  g.add(pin);

  for (const dx of [-.15, .15]){      // webs
    const web = cylX(.72, .72, .09, matCrank, 36);
    web.position.set(XS[i]+dx, 0, 0);
    g.add(web);
  }
  const lobe = new THREE.Mesh(new THREE.BoxGeometry(.11, .48, .3), matCrank); // counterweight
  lobe.position.set(XS[i], -.57, 0);
  g.add(lobe);
}

/* flywheel — child of crank so it spins in perfect sync */
{
  const fw = new THREE.Group();
  fw.position.x = XF;
  crank.add(fw);

  const disc = cylX(1.05, 1.05, .16, matSteel, 48);
  const rimg = new THREE.Mesh(new THREE.TorusGeometry(1.05, .06, 12, 64), matCrank);
  rimg.rotation.y = Math.PI/2;
  const hub  = cylX(.32, .32, .3, matCrank, 28);
  fw.add(disc, rimg, hub);

  for (let b=0;b<8;b++){              // bolt circle → visible rotation
    const a = b/8 * Math.PI*2;
    const bolt = cylX(.05, .05, .1, matDark, 12);
    bolt.position.set(-.1, Math.cos(a)*.6, Math.sin(a)*.6);
    fw.add(bolt);
  }
  const notch = new THREE.Mesh(new THREE.BoxGeometry(.05,.18,.09), matAmber); // timing mark
  notch.position.set(0, 1.06, 0);
  fw.add(notch);

  shadowify(fw);
}

/* static TDC index marker (does not rotate) */
{
  const idx = new THREE.Mesh(new THREE.BoxGeometry(.05,.18,.05), matAmber);
  idx.position.set(XF, 1.34, 0);
  engine.add(idx);
}

/* ---------------- pistons & connecting rods (kinematics-driven) ---------------- */
const pistons = [], rods = [];
for (let i=0;i<4;i++){
  const p = new THREE.Group();
  const body = new THREE.Mesh(new THREE.CylinderGeometry(.55,.55,.5,32), matPiston);
  body.position.y = .05; body.castShadow = true;
  p.add(body);
  for (const ry of [.14, .06]){       // ring grooves
    const r = new THREE.Mesh(new THREE.CylinderGeometry(.565,.565,.045,32), matDark);
    r.position.y = ry; p.add(r);
  }
  const pin = cylX(.13, .13, .8, matSteel, 16);
  p.add(pin);
  engine.add(p);
  pistons.push(p);

  const rod = new THREE.Group();
  const big = new THREE.Mesh(new THREE.TorusGeometry(.20,.075,14,28), matRod);
  big.rotation.y = Math.PI/2;         // bearing axis along X (crank pin)
  const small = new THREE.Mesh(new THREE.TorusGeometry(.125,.05,12,24), matRod);
  small.rotation.y = Math.PI/2; small.position.y = L;
  const beam = new THREE.Mesh(new THREE.CylinderGeometry(.09,.13,L,18), matRod);
  beam.position.y = L/2; beam.castShadow = true;
  rod.add(big, small, beam);
  engine.add(rod);
  rods.push(rod);
}

/* ---------------- HUD refs ---------------- */
const elRpm  = document.getElementById('rpm');
const elDeg  = document.getElementById('deg');
const dots   = [0,1,2,3].map(i => document.getElementById('d'+i));
elRpm.textContent = RPM;

/* ---------------- camera orbit + pointer parallax ---------------- */
let camA = Math.PI * .5;
const RAD = 8.6, TILT = .30;
let mx = 0, my = 0, ox = 0, oy = 0;
addEventListener('pointermove', e => {
  mx = (e.clientX/innerWidth - .5) * 2;
  my = (e.clientY/innerHeight - .5) * 2;
});

/* ---------------- main loop ---------------- */
const clock = new THREE.Clock();
let th = 0;

function frame(){
  requestAnimationFrame(frame);
  const dt = Math.min(clock.getDelta(), .05);
  th += OMEGA * dt;

  crank.rotation.x = th;              // one rigid body: all throw phases preserved

  for (let i=0;i<4;i++){
    const a  = th + PHASE[i];
    const yc = R * Math.cos(a);       // crank pin height
    const zc = R * Math.sin(a);       // crank pin lateral offset
    const yp = yc + Math.sqrt(L*L - zc*zc);   // exact slider-crank piston position

    pistons[i].position.set(XS[i], yp, 0);
    rods[i].position.set(XS[i], yc, zc);      // big end rides the crank pin…
    rods[i].rotation.x = Math.atan2(-zc, yp - yc); // …small end lands on piston pin

    dots[i].classList.toggle('on', Math.sin(a) > 0);   // down-stroke indicator
  }

  elDeg.textContent = String(Math.round(((th*180/Math.PI) % 360 + 360) % 360)).padStart(3,'0') + '°';

  /* slow auto-orbit with gentle cursor parallax */
  camA += dt * .1;
  ox += (mx*.55 - ox) * Math.min(1, dt*3);
  oy += (-my*.4  - oy) * Math.min(1, dt*3);
  const horiz = RAD * Math.cos(TILT);
  camera.position.set(
    TGT.x + Math.sin(camA)*horiz + ox,
    TGT.y + RAD*Math.sin(TILT)   + oy,
    TGT.z + Math.cos(camA)*horiz
  );
  camera.lookAt(TGT);

  renderer.render(scene, camera);
}
frame();

/* ---------------- resize ---------------- */
addEventListener('resize', () => {
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});
</script>
</body>
</html>
```