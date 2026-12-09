```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Alder Basin — Procedural Low-Poly Day Cycle</title>
<style>
  :root{ color-scheme: dark; }
  *{ box-sizing:border-box; }
  html,body{ margin:0; height:100%; overflow:hidden; background:#0d1524; }
  canvas#scene{ position:fixed; inset:0; width:100%; height:100%; display:block;
    animation: fadeIn 1.6s ease both; }
  @keyframes fadeIn{ from{opacity:0} to{opacity:1} }

  .hud{ position:fixed; z-index:2; pointer-events:none; color:#fff; }
  .tl{ top:24px; left:28px; animation: rise .9s .25s ease both; }
  .tr{ top:26px; right:30px; text-align:right; animation: rise .9s .45s ease both; }
  .bl{ bottom:20px; left:28px; font-size:10.5px; letter-spacing:.22em; opacity:.78;
       text-transform:uppercase; animation: rise .9s .65s ease both; }

  #phase{ font-family:"Trebuchet MS","Segoe UI",system-ui,sans-serif;
    font-size:clamp(19px,3vw,27px); font-weight:800; letter-spacing:.4em; line-height:1;
    text-transform:uppercase; text-shadow:0 2px 16px rgba(5,12,28,.75); }
  #phase::before{ content:""; display:block; width:34px; height:3px; margin-bottom:9px;
    background:#ffd9a0; box-shadow:0 0 12px rgba(255,180,90,.9); }
  #sub{ margin-top:7px; font-size:11.5px; letter-spacing:.3em; text-transform:uppercase;
    opacity:.85; text-shadow:0 1px 10px rgba(5,12,28,.8); }

  #clock{ font-family:ui-monospace,"SF Mono","Cascadia Code",Menlo,Consolas,monospace;
    font-size:clamp(26px,4.2vw,38px); font-weight:700; letter-spacing:.05em; line-height:1;
    text-shadow:0 2px 18px rgba(5,12,28,.8); }
  #day{ margin-top:6px; font-size:11px; letter-spacing:.34em; opacity:.85;
    text-transform:uppercase; }

  .bl span{ color:#ffd9a0; margin-right:10px; }
  @keyframes rise{ from{opacity:0; transform:translateY(12px)} to{opacity:1; transform:none} }

  #vignette{ position:fixed; inset:0; z-index:1; pointer-events:none;
    background:radial-gradient(ellipse at 50% 42%, transparent 58%, rgba(6,10,22,.38) 100%); }

  @media (prefers-reduced-motion: reduce){ .hud, canvas#scene{ animation:none; } }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>

<canvas id="scene"></canvas>
<div id="vignette"></div>
<header class="hud tl">
  <h1 id="phase">Sunrise</h1>
  <p id="sub">Alder Basin · procedural low-poly valley</p>
</header>
<div class="hud tr">
  <div id="clock">05:36</div>
  <div id="day">Day 1 · 20-second cycle</div>
</div>
<footer class="hud bl"><span>◆</span>auto-orbit camera · fully procedural — no assets loaded</footer>

<script type="module">
import * as THREE from 'three';

/* ---------------- deterministic randomness & noise (all procedural) ------------- */
let seed = 1379;
function rand(){ seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
  t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }
function randRange(a,b){ return a + (b-a)*rand(); }

function hash2(x,y){ const n = Math.sin(x*127.1 + y*311.7) * 43758.5453; return n - Math.floor(n); }
function vnoise(x,y){
  const xi=Math.floor(x), yi=Math.floor(y), xf=x-xi, yf=y-yi;
  const u=xf*xf*(3-2*xf), v=yf*yf*(3-2*yf);
  const a=hash2(xi,yi), b=hash2(xi+1,yi), c=hash2(xi,yi+1), d=hash2(xi+1,yi+1);
  return a + (b-a)*u + (c-a)*v + (a-b-c+d)*u*v;
}
function fbm(x,y){ let v=0, amp=.5, f=1; for(let i=0;i<4;i++){ v+=amp*vnoise(x*f,y*f); f*=2.03; amp*=.5; } return v; }

/* ---------------- terrain height field (single source of truth) --------------- */
function terrainHeight(x,z){
  const d = Math.hypot(x,z);
  let h = (fbm(x*0.05+37.2, z*0.05-11.4)-0.5)*12;                 // rolling hills ±6
  const mask = THREE.MathUtils.smoothstep(d,18,46);               // mountains toward the rim
  let r = fbm(x*0.075-9.3, z*0.075+22.8);
  h += mask * Math.pow(1-Math.abs(r*2-1),1.6) * 15;               // ridged peaks up to ~20
  const basin = 1 - THREE.MathUtils.smoothstep(d,3,17);           // central lake bowl
  return h - basin*4.8;
}

/* ---------------- renderer / scene / camera ------------------------------------ */
const canvas = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({canvas, antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xcfe8f7, 60, 240);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 900);
camera.position.set(0, 18, 56);

/* ---------------- sky dome with animated gradient + sun glow ------------------- */
const skyMat = new THREE.ShaderMaterial({
  side:THREE.BackSide, depthWrite:false, fog:false,
  uniforms:{
    topColor:{value:new THREE.Color()}, bottomColor:{value:new THREE.Color()},
    sunDir:{value:new THREE.Vector3(0,1,0)}, sunGlowColor:{value:new THREE.Color()}
  },
  vertexShader:`varying vec3 vWorld;
    void main(){ vWorld=(modelMatrix*vec4(position,1.)).xyz;
      gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
  fragmentShader:`uniform vec3 topColor,bottomColor,sunGlowColor,sunDir; varying vec3 vWorld;
    void main(){
      vec3 d=normalize(vWorld); float h=clamp(d.y,0.,1.);
      vec3 col=mix(bottomColor,topColor,pow(h,0.55));
      float s=max(dot(d,normalize(sunDir)),0.);
      col+=sunGlowColor*(pow(s,420.)*1.6+pow(s,48.)*0.38);
      gl_FragColor=vec4(col,1.); }`
});
const sky = new THREE.Mesh(new THREE.SphereGeometry(430,32,18), skyMat);
scene.add(sky);

/* ---------------- lights -------------------------------------------------------- */
const hemi = new THREE.HemisphereLight(0xbcd6ff, 0x59705a, 1.0); scene.add(hemi);
const sunLight = new THREE.DirectionalLight(0xfff2df, 3.0);
sunLight.castShadow = true;
sunLight.shadow.mapSize.set(2048,2048);
Object.assign(sunLight.shadow.camera,{left:-75,right:75,top:75,bottom:-75,near:1,far:260});
sunLight.shadow.bias = -0.0004; sunLight.shadow.normalBias = 0.6;
scene.add(sunLight, sunLight.target);

/* ---------------- low-poly terrain, colour-banded by height -------------------- */
const SIZE=92, SEG=130;
let tGeo = new THREE.PlaneGeometry(SIZE,SIZE,SEG,SEG).rotateX(-Math.PI/2);
tGeo = tGeo.toNonIndexed();                       // one vertex per face → crisp facets
{
  const p = tGeo.attributes.position;
  for(let i=0;i<p.count;i++) p.setY(i, terrainHeight(p.getX(i), p.getZ(i)));
  tGeo.computeVertexNormals();
}
const C = { sand:new THREE.Color(0xc7b285), bed:new THREE.Color(0x9a8a63),
            g1:new THREE.Color(0x4f9e4a), g2:new THREE.Color(0x3c7d38), g3:new THREE.Color(0x6fae4e),
            rock:new THREE.Color(0x7b8087), snow:new THREE.Color(0xf1f5f9) };
{
  const p=tGeo.attributes.position, n=tGeo.attributes.normal;
  const colors=new Float32Array(p.count*3);
  const tmp=new THREE.Color();
  for(let f=0;i=f*3;i+=3){
    const h=(p.getY(i)+p.getY(i+1)+p.getY(i+2))/3;
    const ny=(n.getY(i)+n.getY(i+1)+n.getY(i+2))/3;
    const j=hash2(f*1.618, f*0.754), j2=hash2(f*3.7, 91.3);
    let col;
    if(h < -0.35)      col=C.bed.clone().multiplyScalar(0.9+j*0.25);          // lake floor
    else if(h < 0.8)   col=C.sand.clone().lerp(C.g1, THREE.MathUtils.smoothstep(h,-0.35,0.8)*0.6).multiplyScalar(0.92+j*0.14);
    else{
      const g=[C.g1,C.g2,C.g3][Math.floor(j2*3)%3];
      col=g.clone().multiplyScalar(0.85+hash2(f*7.7,3.1)*0.3);               // grass facets
    }
    if(ny < 0.78 && h > 0.6) col.lerp(C.rock,(0.78-ny)/0.78*0.9);            // steep → rock
    if(h > 5.2 + j*2.4){ const k=Math.min(1,THREE.MathUtils.smoothstep(h,5.2+j*2.4,6.8+j*2.4)); col.lerp(C.rock,k*(0.75+hash2(f,5.5)*0.35)); }
    if(h > 9.8 + j2*3.2){ const k=Math.min(1,THREE.MathUtils.smoothstep(h,9.8+j2*3.2,11.4+j2*3.2)); col.lerp(C.snow,k); }
    colors[i*3]=col.r;colors[i*3+1]=col.g;colors[i*3+2]=col.b;
    colors[(i+1)*3]=col.r;colors[(i+1)*3+1]=col.g;colors[(i+1)*3+2]=col.b;
    colors[(i+2)*3]=col.r;colors[(i+2)*3+1]=col.g;colors[(i+2)*3+2]=col.b;
  }
  tGeo.setAttribute('color', new THREE.BufferAttribute(colors,3));
}
const terrain = new THREE.Mesh(tGeo, new THREE.MeshStandardMaterial({vertexColors:true, roughness:0.95, metalness:0}));
terrain.receiveShadow = true; terrain.castShadow = true;
scene.add(terrain);

/* ---------------- animated lake water ------------------------------------------- */
const WSEG=84;
const wGeo = new THREE.PlaneGeometry(SIZE,SIZE,WSEG,WSEG).rotateX(-Math.PI/2);
{ const p=wGeo.attributes.position; for(let i=0;i<p.count;i++) p.setY(i, 0.15); }
wGeo.computeVertexNormals();
const water = new THREE.Mesh(wGeo, new THREE.MeshPhongMaterial({
  color:0x3f8fb2, transparent:true, opacity:0.78, roughness:undefined,
  shininess:90, specular:new THREE.Color(0xcfeaff) }));
water.receiveShadow = true;
scene.add(water);
const wBase=[]; { const p=wGeo.attributes.position; for(let i=0;i<p.count;i++) wBase.push(p.getX(i),p.getZ(i)); }

function updateWater(t){
  const p=wGeo.attributes.position;
  for(let i=0;i<p.count;i++){
    const x=wBase[i*2], z=wBase[i*2+1];
    p.setY(i, 0.15 + Math.sin(x*0.42+t*1.6)*0.10 + Math.cos(z*0.33+t*1.15)*0.10
                    + Math.sin((x+z)*0.21+t*0.8)*0.07);
  }
  p.needsUpdate=true; wGeo.computeVertexNormals();
}

/* ---------------- trees (trunk + foliage) — land only, never in the water ------ */
const trunkMat=new THREE.MeshStandardMaterial({color:0x6f4a2b,roughness:.9});
function pine(){
  const g=new THREE.Group(), s=randRange(1.5,3);
  const th=0.5*s;
  const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.12*s,.2*s,th,6),trunkMat);
  trunk.position.y=th/2; g.add(trunk);
  let y=th*.92,r=1.05*s,hh=.95*s;
  for(let i=0;i<3;i++){
    const cone=new THREE.Mesh(new THREE.ConeGeometry(r,hh,6),
      new THREE.MeshStandardMaterial({color:new THREE.Color().setHSL(.34+rand()*.05,.52,.27+rand()*.1),flatShading:true,roughness:.9}));
    cone.position.y=y; g.add(cone); y+=hh*.62; r*=.72; hh*=.85;
  }
  return g;
}
function broadleaf(){
  const g=new THREE.Group(), s=randRange(1.3,2.4);
  const th=.7*s;
  const trunk=new THREE.Mesh(new THREE.CylinderGeometry(.14*s,.24*s,th,6),trunkMat);
  trunk.position.y=th/2; g.add(trunk);
  const fol=new THREE.Mesh(new THREE.IcosahedronGeometry(1.05*s,0),
    new THREE.MeshStandardMaterial({color:new THREE.Color().setHSL(.3+rand()*.06,.55,.34+rand()*.08),flatShading:true,roughness:.9}));
  fol.position.y=th+.72*s; g.add(fol);
  return g;
}
const trees=[];
{
  let placed=0, tries=0;
  while(placed<18 && tries<600){
    tries++;
    const x=randRange(-40,40), z=randRange(-40,40);
    const h=terrainHeight(x,z);
    if(h < 1.2 || h > 6.5) continue;                              // dry grassy ground only
    let steep=false;
    for(const [dx,dz] of [[1.5,0],[-1.5,0],[0,1.5],[0,-1.5]]){
      const dh=Math.abs(terrainHeight(x+dx,z+dz)-h); if(dh>2) {steep=true;break;}
    }
    if(steep) continue;
    let close=false; for(const t of trees){ const dx=t.position.x-x,dz=t.position.z-z; if(dx*dx+dz*dz<9){close=true;break;} }
    if(close) continue;
    const tree=rand()<0.62?pine():broadleaf();
    const s=randRange(.85,1.3); tree.scale.setScalar(s);
    tree.position.set(x,h-0.08,z);
    tree.rotation.y=rand()*Math.PI*2;
    for(const m of tree.children) m.castShadow=true;
    scene.add(tree); trees.push(tree); placed++;
  }
}

/* ---------------- scattered rocks ---------------------------------------------- */
const rockMats=[new THREE.MeshStandardMaterial({color:0x83878e,flatShading:true}),
                new THREE.MeshStandardMaterial({color:0x6f747b,flatShading:true})];
for(let i=0;i<12;i++){
  for(let a=0;a<24;a++){
    const x=randRange(-42,42), z=randRange(-42,42), h=terrainHeight(x,z);
    if(h<0.9||h>8) continue;
    const rock=new THREE.Mesh(new THREE.DodecahedronGeometry(randRange(.4,1.5),0), rockMats[i%2]);
    rock.position.set(x,h+.1,z);
    rock.rotation.set(rand()*3,rand()*3,rand()*3);
    rock.scale.y=randRange(.6,.95);
    rock.castShadow=true; rock.receiveShadow=true;
    scene.add(rock); break;
  }
}

/* ---------------- drifting low-poly clouds (they cast shadows) ------------------ */
const cloudMat=new THREE.MeshStandardMaterial({color:0xffffff,flatShading:true,roughness:1});
function makeCloud(){
  const g=new THREE.Group(), n=3+Math.floor(rand()*2);
  for(let i=0;i<n;i++){
    const m=new THREE.Mesh(new THREE.IcosahedronGeometry(randRange(1.6,3),0),cloudMat);
    m.position.set(i*randRange(2,3)-n, randRange(-.4,.5), randRange(-1.2,1.2));
    m.scale.y=.55; m.castShadow=true; g.add(m);
  }
  return g;
}
const clouds=[];
for(let i=0;i<5;i++){
  const c=makeCloud();
  c.position.set(randRange(-95,95), randRange(24,32), randRange(-70,70));
  c.scale.setScalar(randRange(.8,1.6));
  scene.add(c); clouds.push({g:c, speed:randRange(.7,1.4)*(rand()<.5?-1:1)});
}

/* ---------------- palette keyframes (sunset → day) ------------------------------ */
const P={
  top:[new THREE.Color(0x3f2d68), new THREE.Color(0x2e6fd0)],
  hor:[new THREE.Color(0xff9a4e), new THREE.Color(0xcfe8f7)],
  sun:[new THREE.Color(0xffb15e), new THREE.Color(0xfff3da)],
  glow:[new THREE.Color(0xff8c3a), new THREE.Color(0xffd27a)],
  dirI:[1.6, 3.4], hemiI:[.5, 1.05],
  hSky:[new THREE.Color(0xc98f86), new THREE.Color(0xbcd6ff)],
  hGnd:[new THREE.Color(0x7c5a45), new THREE.Color(0x59705a)]
};
const tmpC=new THREE.Color(), tmpV=new THREE.Vector3();

/* ---------------- HUD ----------------------------------------------------------- */
const elPhase=document.getElementById('phase'), elClock=document.getElementById('clock');
let lastPhase='';
function updateHUD(t){
  const mins=336+Math.round(t*900);
  elClock.textContent=String(Math.floor(mins/60)).padStart(2,'0')+':'+String(mins%60).padStart(2,'0');
  const ph = t<.14?'Sunrise' : t>.86?'Sunset' : 'Daylight';
  if(ph!==lastPhase){ lastPhase=ph; elPhase.textContent=ph; }
}

/* ---------------- main loop ----------------------------------------------------- */
const clock=new THREE.Clock();
const CYCLE=20;                                   // full day → sunset in ~20 s
function animate(){
  requestAnimationFrame(animate);
  const t=clock.getElapsedTime(), dt=Math.min(clock.getDelta? .016:.016, .05);

  /* sun arc across the sky */
  const cyc=(t%CYCLE)/CYCLE;                      // 0 sunrise → 1 sunset
  const elev=Math.sin(cyc*Math.PI);               // 0 at horizon, 1 at noon
  const az=THREE.MathUtils.lerp(-1.35,1.35,cyc);
  const beta=elev*1.08;
  tmpV.set(Math.cos(beta)*Math.cos(az), Math.sin(beta), Math.cos(beta)*Math.sin(az));

  /* palette blend: k = how "day" it is */
  const k=THREE.MathUtils.smoothstep(elev,0.06,0.52);
  skyMat.uniforms.topColor.value.lerpColors(P.top[0],P.top[1],k);
  skyMat.uniforms.bottomColor.value.lerpColors(P.hor[0],P.hor[1],k);
  skyMat.uniforms.sunGlowColor.value.lerpColors(P.glow[0],P.glow[1],k);
  skyMat.uniforms.sunDir.value.copy(tmpV);
  scene.fog.color.copy(skyMat.uniforms.bottomColor.value).lerp(new THREE.Color(0xffffff), k*0.12);

  sunLight.position.copy(tmpV).multiplyScalar(95);
  sunLight.intensity=THREE.MathUtils.lerp(P.dirI[0],P.dirI[1],k);
  sunLight.color.lerpColors(P.sun[0],P.sun[1],k);
  hemi.intensity=THREE.MathUtils.lerp(P.hemiI[0],P.hemiI[1],k);
  hemi.color.copy(P.hSky[0]).lerp(P.hSky[1],k);
  hemi.groundColor.copy(P.hGnd[0]).lerp(P.hGnd[1],k);

  /* living details */
  updateWater(t);
  for(const c of clouds){ c.g.position.x+=c.speed*0.9*(dt>0?dt:.016); if(c.g.position.x>125)c.g.position.x=-125; if(c.g.position.x<-125)c.g.position.x=125; }
  trees.forEach((tr,i)=>{ tr.rotation.z=Math.sin(t*1.3+i*1.7)*0.02; tr.rotation.x=Math.cos(t*1.1+i*2.3)*0.018; });

  /* slow automatic orbit */
  const a=t*0.085;
  camera.position.set(Math.sin(a)*56, 17+Math.sin(t*0.4)*2.5, Math.cos(a)*56);
  camera.lookAt(0,3,0);

  updateHUD(cyc);
  renderer.render(scene,camera);
}
animate();

/* ---------------- resize -------------------------------------------------------- */
window.addEventListener('resize',()=>{
  camera.aspect=window.innerWidth/window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
  renderer.setSize(window.innerWidth,window.innerHeight);
});
</script>
</body>
</html>
```