```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Inline-Four · Cutaway Slider-Crank</title>
<style>
  :root{
    --ink:#eaf0f7; --dim:#93a2b4; --line:rgba(255,255,255,.16);
    --amber:#ffb454; --cyan:#7fd8ff;
    --mono:ui-monospace,"SF Mono","Cascadia Code",Consolas,Menlo,monospace;
    --disp:"Avenir Next Condensed","Arial Narrow","Segoe UI",system-ui,sans-serif;
  }
  *{box-sizing:border-box}
  html,body{margin:0;height:100%;overflow:hidden;background:#0b1016;color:var(--ink);font-family:var(--disp)}
  canvas{display:block}

  /* ---------- overlays ---------- */
  #vignette{position:fixed;inset:0;z-index:5;pointer-events:none;
    background:radial-gradient(ellipse at 50% 42%, transparent 52%, rgba(3,6,10,.6) 100%),
               linear-gradient(rgba(8,12,18,.5), transparent 18%);}

  .panel{position:fixed;z-index:10;pointer-events:none}
  #hud-tl{top:22px;left:24px}
  #hud-tr{top:22px;right:24px;text-align:right}
  #hud-br{bottom:22px;right:26px;display:flex;align-items:center;gap:14px;
    background:rgba(9,13,18,.5);border:1px solid var(--line);padding:12px 16px 10px}

  .eyebrow{font-family:var(--mono);font-size:10px;letter-spacing:.34em;color:var(--amber)}
  h1{margin:6px 0 8px;font-size:clamp(26px,4.2vw,42px);line-height:.95;font-weight:700;
     letter-spacing:.16em;text-transform:uppercase}
  h1 em{font-style:normal;color:var(--cyan)}
  .rule{height:2px;width:150px;background:linear-gradient(90deg,var(--amber),transparent);margin-bottom:8px}
  .sub{font-family:var(--mono);font-size:11px;letter-spacing:.14em;color:var(--dim)}

  #legend{display:flex;flex-direction:column;gap:7px;font-family:var(--mono);
          font-size:10.5px;letter-spacing:.22em;color:var(--dim)}
  .lg{display:flex;align-items:center;justify-content:flex-end;gap:9px}
  .sw{width:13px;height:13px;border:1px solid rgba(255,255,255,.4);flex:none}

  #rpm{font-family:var(--mono);font-weight:700;font-size:clamp(30px,3.6vw,46px);
       letter-spacing:.06em;color:#fff;text-shadow:0 0 18px rgba(255,180,84,.35)}
  #rpmwrap{display:flex;flex-direction:column}
  .rlabel{font-family:var(--mono);font-size:9.5px;letter-spacing:.3em;color:var(--amber)}
  .rcap{font-family:var(--mono);font-size:9px;letter-spacing:.18em;color:var(--dim);margin-top:4px}

  #dial{width:76px;height:76px;display:block}
  #dial text{font-family:var(--mono);fill:#cfd9e4;font-size:8px;letter-spacing:2px;text-anchor:middle}

  .rise{opacity:0;transform:translateY(14px);animation:rise .9s cubic-bezier(.2,.7,.2,1) forwards}
  #hud-tr.rise{animation-delay:.15s}#hud-br.rise{animation-delay:.3s}
  @keyframes rise{to{opacity:1;transform:none}}

  #err{position:fixed;left:0;right:0;top:0;z-index:99;padding:12px;background:#7a2430;color:#fff;
       font-family:var(--mono);font-size:12px;display:none}
</style>

<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>

<div id="vignette"></div>

<header class="panel rise" id="hud-tl">
  <div class="eyebrow">CUTAWAY · SLIDER-CRANK SIM</div>
  <h1>Inline<em>-Four</em></h1>
  <div class="rule"></div>
  <div class="sub">THROWS&nbsp;1·4&nbsp;/&nbsp;2·3&nbsp;&nbsp;·&nbsp;&nbsp;EXACT KINEMATICS · x = r·cosθ + √(L²−r²sin²θ)</div>
</header>

<aside class="panel rise" id="hud-tr">
  <div class="lg"><span>PISTON / PIN</span><i class="sw" style="background:#d7dde3"></i></div>
  <div class="lg"><span>CONNECTING RODS</span><i class="sw" style="background:#9aa4b1"></i></div>
  <div class="lg"><span>CRANKSHAFT · 4 THROWS</span><i class="sw" style="background:#e2e7ec"></i></div>
  <div class="lg"><span>FLYWHEEL</span><i class="sw" style="background:#59616d"></i></div>
  <div class="lg"><span>BORES · GLASS</span><i class="sw" style="background:rgba(140,200,255,.35)"></i></div>
</aside>

<footer class="panel rise" id="hud-br">
  <svg id="dial" viewBox="0 0 100 100" aria-hidden="true">
    <circle cx="50" cy="50" r="46" fill="none" stroke="rgba(255,255,255,.28)"
            stroke-width="2" pathLength="360" stroke-dasharray="1 5"/>
    <circle cx="50" cy="50" r="42.5" fill="none" stroke="#ffb454" stroke-width="2.5"
            pathLength="360" id="dialArc" stroke-dasharray="90 270" transform="rotate(-90 50 50)"/>
    <line x1="50" y1="8"   x2="50" y2="24" stroke="#ffb454" stroke-width="3"/>
    <text x="50" y="67">TDC</text>
  </svg>
  <div id="rpmwrap">
    <span id="rpm">90</span>
    <span class="rlabel">RPM · CRANK</span>
    <span class="rcap">DEMO SPEED — SLOWED FOR VIEWING</span>
  </div>
</footer>

<div id="err"></div>
<noscript><p style="position:fixed;top:50%;width:100%;text-align:center;font-family:monospace">JavaScript required.</p></noscript>

<script type="module">
import * as THREE from 'three';

try {
  /* ================= constants (exact slider-crank) ================= */
  const R   = 0.5;            // crank throw radius  -> stroke 1.0
  const L   = 1.7;            // connecting-rod length
  const CX  = [-2.1, -0.7, 0.7, 2.1];          // cylinder centreline x
  const PHASE = [0, Math.PI, Math.PI, 0];       // throws: 1&4 together, 2&3 at 180°

  /* ================= renderer / scene / camera ================= */
  const renderer = new THREE.WebGLRenderer({ antialias:true });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.setSize(innerWidth, innerHeight);
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x0b1016);
  scene.fog = new THREE.Fog(0x0b1016, 13, 27);

  const camera = new THREE.PerspectiveCamera(45, innerWidth/innerHeight, 0.1, 100);
  const CAM_R = 9.2;

  /* ---- procedural studio environment for metal reflections (no files) ---- */
  {
    const env = new THREE.Scene();
    env.add(new THREE.Mesh(new THREE.SphereGeometry(30, 24, 16),
             new THREE.MeshBasicMaterial({ color:0x181f29, side:THREE.BackSide })));
    const panel = (w,h,c,i)=>{ const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),
      new THREE.MeshBasicMaterial()); m.material.color.setRGB(c[0]*i,c[1]*i,c[2]*i); env.add(m); return m; };
    let p = panel(14,6,[1.0,1.0,1.0],3.2);  p.position.set(0,9,-8);   p.lookAt(0,0,0);
    p = panel(5,10,[0.5,0.75,1.1],2.6);     p.position.set(-11,4,2);  p.lookAt(0,0,0);
    p = panel(5,9 ,[1.25,0.8,0.45],2.3);    p.position.set(11,3,-3);  p.lookAt(0,0,0);
    p = panel(8,3 ,[0.7,0.85,1.0],1.6);     p.position.set(0,2,12);   p.lookAt(0,0,0);
    const pmrem = new THREE.PMREMGenerator(renderer);
    scene.environment = pmrem.fromScene(env, 0.04).texture;
    pmrem.dispose();
  }

  /* ================= lights ================= */
  scene.add(new THREE.HemisphereLight(0x35424f, 0x14181d, 0.6));
  const key = new THREE.DirectionalLight(0xfff1de, 2.4);
  key.position.set(6, 9, 7);
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.camera.left = -8; key.shadow.camera.right = 8;
  key.shadow.camera.top = 8;   key.shadow.camera.bottom = -5;
  key.shadow.camera.near = 2;  key.shadow.camera.far = 30;
  key.shadow.bias = -0.0004;
  scene.add(key);
  const rim = new THREE.DirectionalLight(0x86c7ff, 1.5); rim.position.set(-8, 5, -6); scene.add(rim);
  const warm = new THREE.PointLight(0xffb36b, 24, 30, 2); warm.position.set(0, 4.5, 7); scene.add(warm);

  /* ================= materials ================= */
  const M = {
    piston:   new THREE.MeshStandardMaterial({ color:0xd7dde3, metalness:1,   roughness:0.26 }),
    rod:      new THREE.MeshStandardMaterial({ color:0x9aa4b1, metalness:0.95,roughness:0.38 }),
    crank:    new THREE.MeshStandardMaterial({ color:0xe2e7ec, metalness:1,   roughness:0.16 }),
    web:      new THREE.MeshStandardMaterial({ color:0xc4ccd4, metalness:1,   roughness:0.3  }),
    flywheel: new THREE.MeshStandardMaterial({ color:0x59616d, metalness:1,   roughness:0.42 }),
    dark:     new THREE.MeshStandardMaterial({ color:0x2b3138, metalness:0.7, roughness:0.5  }),
    alu:      new THREE.MeshStandardMaterial({ color:0xaeb6c0, metalness:0.9, roughness:0.42 }),
    glass:    new THREE.MeshPhysicalMaterial({ color:0x9fd8ff, metalness:0, roughness:0.06,
                 transparent:true, opacity:0.15, side:THREE.DoubleSide, depthWrite:false }),
  };

  /* ================= helpers ================= */
  const gX = (geo,r,l)=>{ geo.rotateZ(Math.PI/2); return new THREE.Mesh(geo,new THREE.CylinderGeometry(r[0]??r,r[0]??r,l)); }; // unused guard
  function cylX(mat, r1, r2, len){          // cylinder with axis along X
    const m = new THREE.Mesh(new THREE.CylinderGeometry(r1, r2, len, 32), mat);
    m.rotation.z = Math.PI/2; return m;
  }
  function shadowify(o){ o.traverse(n=>{ if(n.isMesh) n.castShadow = true; }); return o; }

  /* ================= engine: static frame ================= */
  const engine = new THREE.Group(); scene.add(engine);

  // crankcase (glass tube around the rotating assembly)
  const caseGlass = cylX(M.glass, 1.05, 1.05, 4.6);
  caseGlass.position.x = 0; caseGlass.renderOrder = 2; engine.add(caseGlass);

  // crankcase end caps (flywheel side + nose)
  for (const [x, r] of [[-3.18, 1.7], [3.45, 0.9]]){
    const cap = cylX(M.alu, r*0.62, r, 0.2); cap.position.x = x; engine.add(cap);
    const ring = new THREE.Mesh(new THREE.TorusGeometry(r, 0.05, 14, 48).rotateY(Math.PI/2), M.dark);
    ring.position.x = x + (x < 0 ? 0.1 : -0.1); engine.add(ring);
  }

  // cylinder bores: glass tube + head flange + base collar
  for (const x of CX){
    const tube = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 2.3, 40, 1, true), M.glass);
    tube.position.set(x, 1.98, 0); tube.renderOrder = 2; engine.add(tube);

    const flange = new THREE.Mesh(new THREE.CylinderGeometry(0.6, 0.6, 0.14, 32), M.alu);
    flange.position.set(x, 3.19, 0); engine.add(flange);
    const studGeo = new THREE.CylinderGeometry(0.045, 0.045, 0.2, 10);
    for (let k=0;k<4;k++){
      const a = Math.PI/4 + k*Math.PI/2;
      const s = new THREE.Mesh(studGeo, M.dark);
      s.position.set(x + Math.cos(a)*0.53, 3.26, Math.sin(a)*0.53); engine.add(s);
    }
    const collar = cylX(M.alu, 0.58, 0.58, 0.16); collar.position.set(x, 0.79, 0); engine.add(collar);
  }

  /* ================= crankshaft (one rigid rotating group) ================= */
  const crank = new THREE.Group(); engine.add(shadowify(crank));

  // main journals along the axis (rings at x=-2.8,-1.4,0,1.4,2.8)
  for (const [x, len] of [[-3.05,.7],[ -1.4,.6],[0,.6],[1.4,.6],[3.05,.7]]){
    crank.add(cylX(M.crank, 0.24, 0.24, len).translateX(x));
  }

  // throws: two webs + pin per cylinder, each throw pre-rotated by its phase φᵢ
  for (let i=0;i<4;i++){
    const g = new THREE.Group(); g.rotation.x = PHASE[i]; crank.add(g);   // total angle = α + φᵢ

    const pin = cylX(M.crank, 0.15, 0.15, 0.72); pin.position.set(CX[i], R, 0); g.add(pin);
    for (const dx of [-0.46, 0.46]){
      const web = new THREE.Group(); web.position.x = CX[i] + dx; g.add(web);
      const plate = new THREE.Mesh(new THREE.BoxGeometry(0.15, R+0.72, 0.8), M.web);
      plate.position.y = R/2; web.add(plate);
      const weight = cylX(M.web, 0.56, 0.56, 0.13); weight.position.set(0, -0.24, 0); web.add(weight);
    }
  }

  // flywheel on the rear end — rides with the crank group so it turns
  const fw = new THREE.Group(); fw.position.x = -3.6; crank.add(fw);
  fw.add(cylX(M.flywheel, 1.72, 1.72, 0.24));
  fw.add(cylX(M.dark, 0.55, 0.55, 0.3).translateX(-0.08));
  const rimRing = new THREE.Mesh(new THREE.TorusGeometry(1.72, 0.06, 14, 72).rotateY(Math.PI/2), M.alu); fw.add(rimRing);
  for (let k=0;k<8;k++){
    const a = k*Math.PI/4;
    const bolt = cylX(M.dark, 0.07, 0.07, 0.1);
    bolt.position.set(-3.6-0.2, Math.cos(a)*0.95, Math.sin(a)*0.95); crank.add(bolt);
  }
  const mark = new THREE.Mesh(new THREE.BoxGeometry(0.05, 0.22, 0.1),
              new THREE.MeshBasicMaterial({ color:0xffb454 }));
  mark.position.set(-3.6, 1.68, 0); crank.add(mark);

  // front nose pulley (also in the group → spins)
  const pulley = cylX(M.dark, 0.72, 0.72, 0.16); pulley.position.x = 3.4; crank.add(pulley);
  const beltRing = new THREE.Mesh(new THREE.TorusGeometry(0.72, 0.05, 12, 48).rotateY(Math.PI/2), M.alu);
  beltRing.position.x = 3.4; crank.add(beltRing);

  /* ================= pistons + connecting rods (kinematic) ================= */
  const pinGeo   = new THREE.CylinderGeometry(0.09, 0.09, 0.56, 18).rotateZ(Math.PI/2);
  const bodyGeo  = new THREE.CylinderGeometry(0.4, 0.4, 0.62, 32);
  const ringGeo  = new THREE.TorusGeometry(0.4, 0.02, 8, 40).rotateX(Math.PI/2);
  const shaftGeo = new THREE.BoxGeometry(0.15, L-0.74, 0.3);
  const bigTGeo  = new THREE.TorusGeometry(0.3, 0.11, 12, 26).rotateY(Math.PI/2);
  const smallTGeo= new THREE.TorusGeometry(0.17, 0.085, 12, 22).rotateY(Math.PI/2);

  const pistons = [], rods = [];
  for (let i=0;i<4;i++){
    // piston group — local origin IS the wrist-pin centreline
    const p = new THREE.Group();
    const body = new THREE.Mesh(bodyGeo, M.piston); body.position.y = 0.1; p.add(body);
    for (const y of [0.24, 0.32, 0.4]){
      const r = new THREE.Mesh(ringGeo, M.dark); r.position.y = y; p.add(r);
    }
    p.add(new THREE.Mesh(pinGeo, M.crank));
    shadowify(p); engine.add(p); pistons.push(p);

    // rod group — local origin at the big-end (crank-pin) centre, +Y toward piston pin
    const r = new THREE.Group();
    const shaft = new THREE.Mesh(shaftGeo, M.rod); shaft.position.y = L/2; r.add(shaft);
    r.add(new THREE.Mesh(bigTGeo, M.rod));
    const se = new THREE.Mesh(smallTGeo, M.rod); se.position.y = L; r.add(se);
    shadowify(r); engine.add(r); rods.push(r);
  }

  /* ================= floor + contact shadow (procedural canvas) ================= */
  const FLOOR_Y = -1.95;
  const floor = new THREE.Mesh(new THREE.CircleGeometry(20, 64).rotateX(-Math.PI/2),
    new THREE.MeshStandardMaterial({ color:0x131a22, metalness:0.7, roughness:0.4 }));
  floor.position.y = FLOOR_Y; floor.receiveShadow = true; scene.add(floor);

  const blobCv = document.createElement('canvas'); blobCv.width = blobCv.height = 256;
  {
    const c = blobCv.getContext('2d');
    const g = c.createRadialGradient(128,128,10,128,128,128);
    g.addColorStop(0,'rgba(0,0,0,.6)'); g.addColorStop(.55,'rgba(0,0,0,.28)'); g.addColorStop(1,'rgba(0,0,0,0)');
    c.fillStyle = g; c.fillRect(0,0,256,256);
  }
  const blobTex = new THREE.CanvasTexture(blobCv);
  const blob = new THREE.Mesh(new THREE.PlaneGeometry(9.4, 3.8).rotateX(-Math.PI/2),
    new THREE.MeshBasicMaterial({ map:blobTex, transparent:true, depthWrite:false }));
  blob.position.y = FLOOR_Y + 0.01; scene.add(blob);

  const grid = new THREE.GridHelper(46, 46, 0x2a3542, 0x1b232d);
  grid.material.transparent = true; grid.material.opacity = 0.35;
  grid.position.y = FLOOR_Y + 0.02; scene.add(grid);

  /* ================= HUD refs ================= */
  const rpmEl = document.getElementById('rpm');
  const arc   = document.getElementById('dialArc');
  const dialsvg = document.getElementById('dial');
  const UP    = new THREE.Vector3(0,1,0), DIR = new THREE.Vector3();

  /* ================= animation loop ================= */
  const clock = new THREE.Clock();
  let alpha = 0, lastRpmShown = -1;
  const RPM_TARGET = 90, W = RPM_TARGET * Math.PI / 30;   // rad/s (exact: 90 rpm)

  function animate(){
    requestAnimationFrame(animate);
    const dt = Math.min(clock.getDelta(), 0.05);
    alpha += W * dt;                                       // crank angle α

    /* --- exact slider-crank, per cylinder --- */
    for (let i=0;i<4;i++){
      const b     = alpha + PHASE[i];                       // this throw's absolute angle
      const sB    = Math.sin(b), cB = Math.cos(b);
      const root  = Math.sqrt(L*L - R*R*sB*sB);            // √(L² − r²sin²θ)
      const pinY  = R*cB, pinZ = R*sB;                      // crank-pin (crank spins about +X)
      const yP    = root + pinY;                            // wrist-pin height — full kinematics

      pistons[i].position.set(CX[i], yP, 0);

      DIR.set(0, root, -pinZ).normalize();                  // big-end → small-end
      rods[i].quaternion.setFromUnitVectors(UP, DIR);       // rod stays pinned at both ends
      rods[i].position.set(CX[i], pinY, pinZ);
    }

    crank.rotation.x = alpha;                               // throws 1&4 up together, 2&3 opposite

    /* --- slow automatic camera orbit (no user input needed) --- */
    const t = clock.elapsedTime;
    const a = t * 0.16 + 0.7;
    camera.position.set(Math.cos(a)*CAM_R, 2.55 + Math.sin(t*0.23)*0.85, Math.sin(a)*CAM_R);
    camera.lookAt(0, 1.15, 0);

    /* --- HUD: rpm + live crank-angle dial (mod keeps it smooth) --- */
    const deg = ((alpha % (Math.PI*2)) / (Math.PI*2)) * 360;
    arc.setAttribute('transform', `rotate(-90 ${50+Math.cos(deg*Math.PI/180)*42.5} ${50-Math.sin(deg*Math.PI/180)*42.5})`);
    dialsvg.style.transform = `rotate(${deg.toFixed(1)}deg)`;
    const shown = Math.round(RPM_TARGET * (0.97 + 0.03*Math.sin(t*2.1)));   // tiny live jitter
    if (shown !== lastRpmShown){ rpmEl.textContent = shown; lastRpmShown = shown; }

    renderer.render(scene, camera);
  }
  animate();

  /* ================= resize ================= */
  addEventListener('resize', () => {
    camera.aspect = innerWidth/innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(innerWidth, innerHeight);
  });

} catch (e){
  const el = document.getElementById('err');
  el.style.display = 'block';
  el.textContent = 'Engine failed to start: ' + e.message;
  console.error(e);
}
</script>
</body>
</html>
```