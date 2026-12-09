```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sakura Garden — Procedural Three.js</title>
<style>
  :root{
    --ink:#3a2b25; --vermilion:#c2492f; --washi-a:#fbf2e7; --washi-b:#f1dfcd;
  }
  *{ margin:0; padding:0; box-sizing:border-box; }
  html,body{ width:100%; height:100%; overflow:hidden; background:#eed6c4; }
  body{ font-family:"Avenir Next","Segoe UI",system-ui,-apple-system,sans-serif; }

  canvas{ display:block; position:fixed; inset:0; opacity:0; transition:opacity 1.5s ease .1s; }
  body.ready canvas{ opacity:1; }

  #vignette{ position:fixed; inset:0; pointer-events:none; z-index:2;
    background:radial-gradient(ellipse at 50% 46%, transparent 58%, rgba(74,38,44,.22) 100%); }

  /* hanging scroll title */
  .scroll{ position:fixed; right:clamp(14px,3.5vw,40px); top:6vh; z-index:5; pointer-events:none;
    writing-mode:vertical-rl; text-orientation:mixed;
    font-family:"Hiragino Mincho ProN","Yu Mincho","BIZ UDMincho","Noto Serif JP",Georgia,serif;
    color:var(--ink); background:linear-gradient(180deg,var(--washi-a),var(--washi-b));
    padding:26px 13px 18px; border:1px solid rgba(96,58,40,.28);
    box-shadow:0 14px 34px rgba(70,30,25,.22), inset 0 0 0 3px rgba(255,255,255,.45);
    display:flex; align-items:center; gap:16px;
    animation:dropIn 1.1s cubic-bezier(.2,.8,.25,1) .25s both; }
  .scroll h1{ font-size:clamp(26px,3.4vw,40px); font-weight:700; letter-spacing:.3em; line-height:1.15; }
  .seal{ width:38px; height:38px; background:var(--vermilion); color:#fff7ef; border-radius:5px;
    display:flex; align-items:center; justify-content:center; font-size:21px; flex:none;
    box-shadow:inset 0 0 6px rgba(90,10,0,.35); animation:sealIn .7s ease 1.4s both; }

  /* caption */
  .caption{ position:fixed; left:clamp(16px,3vw,36px); bottom:24px; z-index:5; pointer-events:none;
    color:#2e241d; text-shadow:0 1px 2px rgba(255,255,255,.45);
    animation:riseIn .9s ease .7s both; }
  .caption .rule{ width:38px; height:3px; background:var(--vermilion); margin-bottom:9px; border-radius:2px; }
  .caption h2{ font-size:15px; letter-spacing:.24em; text-transform:uppercase; font-weight:700; color:#3a2b25; }
  .caption p{ margin-top:4px; font-size:12.5px; letter-spacing:.06em; opacity:.82; }

  @keyframes dropIn{ from{opacity:0; transform:translateY(-18px);} to{opacity:1; transform:none;} }
  @keyframes riseIn{ from{opacity:0; transform:translateY(14px);} to{opacity:1; transform:none;} }
  @keyframes sealIn{ from{opacity:0; transform:scale(.5) rotate(-8deg);} to{opacity:1; transform:none;} }

  @media (max-width:640px){ .scroll h1{ font-size:22px; letter-spacing:.22em; } .caption p{ display:none; } }
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>

<div id="vignette"></div>

<aside class="scroll" aria-hidden="true">
  <h1>桜吹雪の庭</h1>
  <span class="seal">庭</span>
</aside>

<footer class="caption">
  <div class="rule"></div>
  <h2>Sakura Garden</h2>
  <p>procedural three.js · drifting petals, koi &amp; Mt. Fuji · the camera orbits on its own — no input required</p>
</footer>

<script type="module">
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferUtils.js';

/* ============================== helpers ============================== */
function mulberry32(a){ return function(){ a|=0; a=a+0x6D2B79F5|0; let t=Math.imul(a^a>>>15,1|a); t=t+Math.imul(t^t>>>7,61|t)^t; return ((t^t>>>14)>>>0)/4294967296; }; }
const rng = mulberry32(20240405);

function canvasTex(w,h,draw){
  const c=document.createElement('canvas'); c.width=w; c.height=h;
  draw(c.getContext('2d'),w,h);
  const t=new THREE.CanvasTexture(c);
  t.colorSpace=THREE.SRGBColorSpace; t.anisotropy=4;
  return t;
}

/* ============================ renderer / scene ======================= */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.06;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.FogExp2(0xf4d8ca, 0.0045);

const camera = new THREE.PerspectiveCamera(45, innerWidth/innerHeight, 0.1, 600);

addEventListener('resize', ()=>{
  camera.aspect = innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth, innerHeight);
});

/* ================================ sky =============================== */
const sunDir = new THREE.Vector3(72,48,-95).normalize();
scene.add(new THREE.HemisphereLight(0xffe3ea, 0x51604a, 0.85));
const sun = new THREE.DirectionalLight(0xffd9ae, 2.6);
sun.position.copy(sunDir.clone().multiplyScalar(70));
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{ left:-36, right:36, top:36, bottom:-36, near:5, far:180 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02;
scene.add(sun);

const skyGeo = new THREE.SphereGeometry(400, 32, 16);
skyGeo.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 400); // static dome: skip per-frame recompute
const skyMat = new THREE.ShaderMaterial({
  side:THREE.BackSide, depthWrite:false, fog:false,
  uniforms:{ sunDir:{ value:sunDir } },
  vertexShader:`varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader:`
    uniform vec3 sunDir; varying vec3 vP;
    void main(){
      vec3 d = normalize(vP); float h = clamp(d.y,-1.,1.);
      vec3 zen=vec3(.62,.72,.84), mid=vec3(.90,.80,.85), hor=vec3(1.0,.93,.86);
      vec3 col = mix(hor, mid, smoothstep(-0.03,0.16,h));
      col = mix(col, zen, smoothstep(0.14,0.62,h));
      float s = max(dot(d,sunDir),0.);
      col += vec3(1.,.85,.6)*pow(s,900.)*1.2 + vec3(1.,.75,.5)*(pow(s,7.)*0.22+pow(s,40.)*0.28);
      gl_FragColor = vec4(col,1.);
    }`
});
scene.add(new THREE.Mesh(skyGeo, skyMat));

/* ============================ procedural maps ======================== */
const grassTex = canvasTex(256,256,(g,w,h)=>{
  g.fillStyle='#7d9b68'; g.fillRect(0,0,w,h);
  for(let i=0;i<3800;i++){ const v=rng();
    g.fillStyle=`rgba(${v>.5?'120,140,88':'74,98,62'},${.15+rng()*.2})`;
    g.fillRect(rng()*w, rng()*h, 1+rng()*2, 1+rng()*3); }
});
grassTex.wrapS=grassTex.wrapT=THREE.RepeatWrapping; grassTex.repeat.set(14,14);

const gravelTex = canvasTex(512,512,(g,w,h)=>{
  g.fillStyle='#d8cdb6'; g.fillRect(0,0,w,h);
  const rings=(cx,cy,rmax)=>{ for(let r=10;r<rmax;r+=9){
    g.strokeStyle = (r/9|0)%2 ? 'rgba(94,80,58,.30)' : 'rgba(255,252,240,.35)';
    g.lineWidth=2.6; g.beginPath(); g.arc(cx,cy,r,0,Math.PI*2); g.stroke(); } };
  rings(176,318,240); rings(372,150,120);
  for(let i=0;i<2600;i++){ g.fillStyle=`rgba(${rng()>.5?'90,80,60':'255,250,235'},${.04+rng()*.07})`;
    g.fillRect(rng()*w,rng()*h,1.4,1.4); }
});

const petalTex = canvasTex(64,64,(g)=>{
  const gr=g.createRadialGradient(32,58,4,32,40,52);
  gr.addColorStop(0,'#fff4f7'); gr.addColorStop(.55,'#ffc9d9'); gr.addColorStop(1,'#ff9fc0');
  g.fillStyle=gr; g.beginPath();
  g.moveTo(32,62);
  g.quadraticCurveTo(12,44,20,18);
  g.lineTo(29,27); g.lineTo(32,15); g.lineTo(35,27); g.lineTo(44,18);
  g.quadraticCurveTo(52,44,32,62);
  g.closePath(); g.fill();
});

const noiseTex = (()=>{ // soft value-noise bump for water
  const s=document.createElement('canvas'); s.width=s.height=32;
  const sg=s.getContext('2d'), d=sg.createImageData(32,32);
  for(let i=0;i<d.data.length;i+=4){ const v=118+rng()*56|0; d.data[i]=d.data[i+1]=d.data[i+2]=v; d.data[i+3]=255; }
  sg.putImageData(d,0,0);
  const c=document.createElement('canvas'); c.width=c.height=256;
  const cg=c.getContext('2d'); cg.imageSmoothingEnabled=true; cg.drawImage(s,0,0,256,256);
  const t=new THREE.CanvasTexture(c);
  t.wrapS=t.wrapT=THREE.RepeatWrapping; t.repeat.set(3,1.4);
  return t;
})();

const mistTex = canvasTex(128,128,(g)=>{
  const gr=g.createRadialGradient(64,64,4,64,64,62);
  gr.addColorStop(0,'rgba(255,255,255,.9)'); gr.addColorStop(.55,'rgba(255,255,255,.38)'); gr.addColorStop(1,'rgba(255,255,255,0)');
  g.fillStyle=gr; g.fillRect(0,0,128,128);
});

function koiTex(variant){ return canvasTex(160,96,(g,w,h)=>{
  const gr=g.createLinearGradient(0,0,0,h);
  if(variant==='white'){ gr.addColorStop(0,'#fffaf1'); gr.addColorStop(1,'#efe2d4'); }
  else { gr.addColorStop(0,'#ffb36b'); gr.addColorStop(1,'#f07f2e'); }
  g.fillStyle=gr; g.fillRect(0,0,w,h);
  const blob=(x,y,r,col)=>{ g.save(); g.translate(x,y); g.scale(1.5,1);
    g.beginPath(); g.arc(0,0,r,0,Math.PI*2); g.fillStyle=col; g.fill(); g.restore(); };
  if(variant==='white'){ blob(38,42,26,'rgba(240,127,46,.95)'); blob(96,30,18,'rgba(240,127,46,.8)'); blob(120,66,14,'rgba(43,38,34,.85)'); }
  else { blob(34,44,22,'#fff6ec'); blob(92,40,20,'rgba(255,246,236,.9)');
    if(variant==='kuro'){ blob(70,60,16,'#2f2a26'); blob(118,44,12,'#2f2a26'); } }
});}

/* ============================== ground / pond ======================== */
const POND = new THREE.Vector3(4,0,-1); const PR = 6.5; const WATER_Y=-0.32;

{ // lawn with a hole for the pond (shape Y maps to -Z after rotateX(-90°))
  const shape=new THREE.Shape();
  shape.moveTo(-52,-52); shape.lineTo(52,-52); shape.lineTo(52,52); shape.lineTo(-52,52); shape.closePath();
  const hole=new THREE.Path();
  hole.absarc(POND.x, -POND.z, PR-0.08, 0, Math.PI*2, true);
  shape.holes.push(hole);
  const geo=new THREE.ShapeGeometry(shape,48); geo.rotateX(-Math.PI/2);
  geo.computeBoundingBox();
  geo.attributes.uv.setXY(geo.attributes.position.count-1, geo.boundingBox.max.x, -geo.boundingBox.min.y);
  geo.attributes.uv.setXY(0, geo.boundingBox.min.x, -geo.boundingBox.max.y);
  const ground=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({map:grassTex,roughness:1}));
  ground.receiveShadow=true; scene.add(ground);

  const floor=new THREE.Mesh(new THREE.CircleGeometry(PR+0.25,48).rotateX(-Math.PI/2),
    new THREE.MeshStandardMaterial({color:0x17393f,roughness:.95}));
  floor.position.set(POND.x,-0.95,POND.z); scene.add(floor);

  const water=new THREE.Mesh(new THREE.CircleGeometry(PR+0.12,64).rotateX(-Math.PI/2),
    new THREE.MeshPhongMaterial({color:0x3a7f8c,transparent:true,opacity:.82,shininess:90,
      specular:new THREE.Color(0xbfe8ef),bumpMap:noiseTex,bumpScale:.14}));
  water.position.set(POND.x,WATER_Y,POND.z); scene.add(water);

  // stone rim hides the seam
  const rim=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,0),
    new THREE.MeshStandardMaterial({color:0x8f959a,roughness:.95,flatShading:true}),22);
  const dm=new THREE.Object3D();
  for(let i=0;i<22;i++){ const a=i/22*Math.PI*2+rng()*.16;
    dm.position.set(POND.x+Math.cos(a)*(PR+.25), -0.42, POND.z+Math.sin(a)*(PR+.25));
    dm.rotation.set(rng()*3,rng()*3,rng()*3);
    const s=.38+rng()*.4; dm.scale.set(s*1.25,s*.6,s*1.25); dm.updateMatrix(); rim.setMatrixAt(i,dm.matrix); }
  rim.castShadow=rim.receiveShadow=true; scene.add(rim);
}

// ripple pool + lily pads
const ripples=[]; for(let i=0;i<5;i++){
  const m=new THREE.Mesh(new THREE.RingGeometry(.92,1,48).rotateX(-Math.PI/2),
    new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:0,depthWrite:false}));
  m.position.y=WATER_Y+0.03; scene.add(m); ripples.push({m,t:-i*1.4}); }

const pads=[]; const padMat=new THREE.MeshStandardMaterial({color:0x5d8a52,roughness:.9,side:THREE.DoubleSide});
for(let i=0;i<6;i++){ const a=rng()*Math.PI*2, d=PR-1.4-rng()*.9;
  const p=new THREE.Mesh(new THREE.CircleGeometry(.3+rng()*.16,10).rotateX(-Math.PI/2),padMat);
  p.position.set(POND.x+Math.cos(a)*d, WATER_Y+0.015, POND.z+Math.sin(a)*d);
  p.rotation.y=rng()*6; scene.add(p); pads.push({m:p,ph:rng()*6}); }
{ // one lotus blossom
  const g=new THREE.Group();
  const stem=new THREE.Mesh(new THREE.CylinderGeometry(.02,.03,.45),new THREE.MeshStandardMaterial({color:0x4c7a48}));
  stem.position.y=.1;
  const bloom=new THREE.Mesh(new THREE.IcosahedronGeometry(.14,0),
    new THREE.MeshStandardMaterial({color:0xffb3cf,roughness:.6,emissive:0x59122e,emissiveIntensity:.4}));
  bloom.position.y=.4; g.add(stem,bloom);
  g.position.set(POND.x-3.8,WATER_Y,POND.z+2.6); scene.add(g); }

/* ============================ Mount Fuji ============================= */
{
  const pts=[[1,0],[.97,.1],[.9,.24],[.78,.42],[.58,.62],[.38,.78],[.26,.88],[.18,.95],[.09,.99],[0,1]]
    .map(p=>new THREE.Vector2(p[0]*48,p[1]*30));
  const geo=new THREE.LatheGeometry(pts,96);
  const pos=geo.attributes.position, col=[];
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i), y=pos.getY(i), z=pos.getZ(i);
    const n1=Math.sin(x*.23+1.7)+Math.cos(z*.29-2.1)+Math.sin((x+z)*.14+.5);
    const line=.86+n1*.02;
    const k=THREE.MathUtils.smoothstep(y-line,0,.05);
    const r=THREE.MathUtils.lerp(.36,.97,k), gg=THREE.MathUtils.lerp(.33,.97,k), b=THREE.MathUtils.lerp(.42,.98,k);
    col.push(r,gg,b);
  }
  geo.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
  const fuji=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.95}));
  fuji.position.set(-14,0,-118); scene.add(fuji);

  const ridge=(x,z,s,c)=>{ const m=new THREE.Mesh(new THREE.ConeGeometry(62*s,13*s,7),
    new THREE.MeshStandardMaterial({color:c,roughness:1}));
    m.position.set(x,-1.5,z); scene.add(m); };
  ridge(-70,-178,1.15,0x9fb0bf); ridge(42,-168,.95,0xaab8c4);

  const mists=[]; for(let i=0;i<3;i++){
    const sp=new THREE.Sprite(new THREE.SpriteMaterial({map:mistTex,transparent:true,opacity:.14+i*.04,depthWrite:false}));
    sp.position.set(-60+rng()*92, 8+rng()*7, -95-rng()*22); sp.scale.set(66+rng()*30,9+rng()*4,1);
    scene.add(sp); mists.push({sp,v:.6+rng()*.8}); }

  const cloud=(x,y,z,s,o)=>{ const c=new THREE.Mesh(new THREE.CircleGeometry(70,24),
      new THREE.MeshBasicMaterial({color:0xffffff,transparent:true,opacity:o,depthWrite:false}));
    c.position.set(x,y,z); c.scale.set(s,1/s,1); scene.add(c); };
  cloud(-95,86,-320,.7,.4); cloud(120,110,-340,.5,.3); cloud(30,60,-300,.4,.25);

  window.__mists=mists; // updated in loop
}

/* ============================== sakura trees ========================= */
const UP=new THREE.Vector3(0,1,0), _q=new THREE.Quaternion();
const trunkMat =new THREE.MeshStandardMaterial({color:0x6d4c42,roughness:.95});
const canopyMats=[ new THREE.MeshStandardMaterial({color:0xf8b7cb,roughness:.85,flatShading:true}),
                   new THREE.MeshStandardMaterial({color:0xffd3e1,roughness:.85,flatShading:true}) ];

function buildTree(x,z,scale,seed){
  const r=mulberry32(seed);
  const trunkGeos=[], canA=[], canB=[];
  const _v=new THREE.Vector3(), _m=new THREE.Matrix4(), _o=new THREE.Object3D();
  function puff(cx,cy,cz,rad,big){
    const g=new THREE.IcosahedronGeometry(1,1);
    _o.position.set(cx,cy,cz); _o.scale.setScalar(rad); _o.updateMatrix();
    g.applyMatrix4(_o.matrix); (big?canA:canB).push(g);
  }
  function branch(o,d,len,rad,depth){
    const g=new THREE.CylinderGeometry(Math.max(.02,rad*.6),Math.max(.03,rad),len,7);
    _q.setFromUnitVectors(UP,_v.copy(d));
    _m.compose(_o.position.copy(o).addScaledVector(d,len/2),_q,new THREE.Vector3(1,1,1));
    g.applyMatrix4(_m); trunkGeos.push(g);
    const tip=_o.position.clone().copy(o).addScaledVector(d,len);
    if(depth===0){
      for(let k=0;k<5;k++){ const u=new THREE.Vector3(r()-.5,r()*.62+.18,r()-.5).normalize();
        puff(tip.x+u.x*rad*4.5, tip.y+Math.abs(u.y)*rad*3.2, tip.z+u.z*rad*4.5, (.7+r()*.55), r()<.4); }
      return;
    }
    const n = depth===1?2:(r()<.6?3:2);
    for(let i=0;i<n;i++){
      let nd=_v.copy(d).normalize();
      const ax=new THREE.Vector3(r()-.5,r()-.5,r()-.5).normalize();
      _q.setFromAxisAngle(ax, (Math.PI/6+r()*Math.PI/4)*(r()<.5?-1:1));
      nd.applyQuaternion(_q);
      if(depth>1) nd.addScaledVector(UP,.38).addScaledVector(new THREE.Vector3(nd.x,0,nd.z).normalize(),.25);
      else       nd.addScaledVector(UP,.16);
      branch(tip, nd.normalize(), len*(.6+r()*.14), rad*.62, depth-1);
    }
  }
  branch(new THREE.Vector3(x,0,z), new THREE.Vector3((r()-.5)*.3,1,(r()-.5)*.3).normalize(), 2.7*scale, .28*scale, 4);

  const group=new THREE.Group();
  const trunk=new THREE.Mesh(mergeGeometries(trunkGeos,false),trunkMat);
  trunk.castShadow=trunk.receiveShadow=true;
  const can1=new THREE.Mesh(mergeGeometries(canA,false),canopyMats[0]);
  const can2=new THREE.Mesh(mergeGeometries(canB,false),canopyMats[1]);
  can1.castShadow=can2.castShadow=true;
  group.add(trunk,can1,can2); scene.add(group);

  // canopy center for petal spawning
  let cy=0,cx=x,cz=z,n=0; const box=new THREE.Box3();
  [can1,can2].forEach(m=>{ m.geometry.computeBoundingBox(); });
  can1.geometry.boundingBox.getCenter(_o.position); cx=_o.position.x; cy=_o.position.y; cz=_o.position.z; n++;
  return { group, phase:r()*6.28, center:new THREE.Vector3(cx,cy+.4,cz), r:3.5*scale };
}

const trees=[
  buildTree(-7.5,-3.5,1.25,11),
  buildTree( 11 , 8.4,1.0 ,22),
  buildTree(-2.5,11  ,0.9 ,33),
  buildTree( 7.5,-9  ,0.65,44)
];

/* ============================ torii gate ============================= */
{
  const g=new THREE.Group();
  const red =new THREE.MeshStandardMaterial({color:0xd84a2b,roughness:.55});
  const dark=new THREE.MeshStandardMaterial({color:0x241d1a,roughness:.6});
  const stoneM=new THREE.MeshStandardMaterial({color:0x9aa0a3,roughness:.95});

  const pillar=(sx)=>{ const p=new THREE.Mesh(new THREE.CylinderGeometry(.17,.21,4.1,12),red);
    p.position.set(sx*1.85,2.05,0); p.rotation.z=-sx*.03; g.add(p);
    const b=new THREE.Mesh(new THREE.CylinderGeometry(.36,.44,.5,12),stoneM);
    b.position.set(sx*1.92,.25,0); g.add(b); };
  pillar(1); pillar(-1);

  const nuki=new THREE.Mesh(new THREE.BoxGeometry(4.7,.28,.3),red); nuki.position.y=3.05; g.add(nuki);
  const shimaki=new THREE.Mesh(new THREE.BoxGeometry(6.5,.22,.3),red); shimaki.position.y=3.72; g.add(shimaki);
  const gakuzuka=new THREE.Mesh(new THREE.BoxGeometry(.34,.5,.26),dark); gakuzuka.position.y=3.42; g.add(gakuzuka);

  const rectShape=(a,b)=>{ const s=new THREE.Shape();
    s.moveTo(-a/2,-b/2); s.lineTo(a/2,-b/2); s.lineTo(a/2,b/2); s.lineTo(-a/2,b/2); s.closePath(); return s; };
  const arcPts=(lift,amp)=>[-3.15,-1.6,0,1.6,3.15].map(x=>{
    const k=1-Math.pow(2*x/6.3,2)*amp; return new THREE.Vector3(x,lift+k,0); });
  const kasagi=new THREE.Mesh(new THREE.ExtrudeGeometry(rectShape(.4,.26),
      {steps:20,bevelEnabled:false,extrudePath:new THREE.CatmullRomCurve3(arcPts(3.95,.16))}),red);
  g.add(kasagi);
  const cap=new THREE.Mesh(new THREE.ExtrudeGeometry(rectShape(.42,.09),
      {steps:20,bevelEnabled:false,extrudePath:new THREE.CatmullRomCurve3(arcPts(4.16,.16))}),dark);
  g.add(cap);

  g.traverse(o=>{ if(o.isMesh){ o.castShadow=true; o.receiveShadow=true; } });
  g.position.set(-8.6,0,7.2);
  g.rotation.y=Math.atan2(1-(-8.6), -0.5-7.2);
  scene.add(g);
}

/* ============================ stone lanterns ========================= */
const lanternLight=new THREE.PointLight(0xffb36b, 6, 9, 2);
function buildLantern(x,z,lit){
  const g=new THREE.Group(); const s=1;
  const m=new THREE.MeshStandardMaterial({color:0x8f959a,roughness:.95});
  const add=(geo,y)=>{ const o=new THREE.Mesh(geo,m); o.position.y=y; g.add(o); return o; };
  add(new THREE.CylinderGeometry(.34,.42,.3,10),.15*s);
  add(new THREE.CylinderGeometry(.13,.16,1.05,8), .9*s);
  const box=add(new THREE.CylinderGeometry(.4,.44,.6,6), 1.72*s);
  if(lit){
    for(let i=0;i<6;i++){ const w=new THREE.Mesh(new THREE.PlaneGeometry(.3,.4),
        new THREE.MeshBasicMaterial({color:0xffd9a8}));
      w.position.set(Math.sin(i*Math.PI/3)*.41, 1.72*s, Math.cos(i*Math.PI/3)*.41);
      w.rotation.y=i*Math.PI/3; g.add(w); }
    lanternLight.position.set(0,1.72,0); g.add(lanternLight);
  }
  add(new THREE.CylinderGeometry(.16,.7,.32,6), 2.2*s);
  const knob=add(new THREE.SphereGeometry(.11,8,6), 2.45*s); knob.scale.y=.9;
  g.traverse(o=>{ if(o.isMesh){ o.castShadow=true; o.receiveShadow=true; } });
  g.position.set(x,0,z); scene.add(g); return g;
}
buildLantern(-4.6,-9.8,false); buildLantern(1.6,-10.6,true);

/* ========================== arched wooden bridge ===================== */
{
  const A=new THREE.Vector3(10.9,.02,3.4), B=new THREE.Vector3(-2.6,.02,-4.4);
  const C=new THREE.Vector3((A.x+B.x)/2,2.35,(A.z+B.z)/2);
  const curve=new THREE.QuadraticBezierCurve3(A,C,B);
  const geos=[]; const _o=new THREE.Object3D();
  const N=24;
  for(let i=0;i<N;i++){
    const t=i/(N-1), p=curve.getPoint(t), tan=curve.getTangent(t).normalize();
    const side=new THREE.Vector3(-tan.z,0,tan.x);
    const yv=new THREE.Vector3().crossVectors(side,tan);
    _o.position.copy(p); _o.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(tan,yv,side));
    _o.scale.set(1,1,1); _o.updateMatrix();
    const plank=new THREE.BoxGeometry(.72,.08,.95); plank.applyMatrix4(_o.matrix); geos.push(plank);
  }
  // rails + posts
  for(const sgn of [1,-1]){
    const pts=[]; for(let i=0;i<=26;i++){ const t=i/26, p=curve.getPoint(t), tan=curve.getTangent(t).normalize();
      pts.push(new THREE.Vector3(p.x-tan.z*sgn*.47, p.y+.85, p.z+tan.x*sgn*.47)); }
    const rail=new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),26,.05,6); geos.push(rail);
    for(let i=1;i<N;i+=3){ const t=i/(N-1), p=curve.getPoint(t), tan=curve.getTangent(t).normalize();
      _o.position.set(p.x-tan.z*sgn*.47, p.y+.42, p.z+tan.x*sgn*.47);
      _o.quaternion.identity(); _o.scale.set(1,1,1); _o.updateMatrix();
      const post=new THREE.BoxGeometry(.09,.85,.09); post.applyMatrix4(_o.matrix); geos.push(post); }
  }
  const bridge=new THREE.Mesh(mergeGeometries(geos,false),new THREE.MeshStandardMaterial({color:0x8a5f3d,roughness:.8}));
  bridge.castShadow=bridge.receiveShadow=true; scene.add(bridge);
}

/* ========================= raked gravel + stones ===================== */
{
  const G=new THREE.Vector3(-1.5,-8.5), R=4.0;
  const disc=new THREE.Mesh(new THREE.CircleGeometry(R,48).rotateX(-Math.PI/2),
    new THREE.MeshStandardMaterial({map:gravelTex,roughness:.95}));
  disc.position.set(G.x,.03,G.z); disc.receiveShadow=true; scene.add(disc);

  const stoneM=new THREE.MeshStandardMaterial({color:0x7f8489,roughness:.95});
  const cluster=(x,z)=>{ for(let i=0;i<3;i++){ const r=.22+i*.1+rng()*.06;
      const s=new THREE.Mesh(new THREE.IcosahedronGeometry(r,0),stoneM);
      s.position.set(x+(r? (rng()-.5)*.4:0), r*.8+i*.24, z+(rng()-.5)*.4);
      s.rotation.y=rng()*3; s.castShadow=s.receiveShadow=true; scene.add(s); } };
  cluster(G.x-1.4,G.z+1.0); cluster(G.x+1.7,G.z-1.5);

  // stepping stones: torii → bridge end A
  const S=new THREE.QuadraticBezierCurve3(new THREE.Vector3(-6.8,0,5.6), new THREE.Vector3(2,0,8.4), new THREE.Vector3(9.4,0,3.1));
  for(let i=0;i<7;i++){ const t=.08+i*.14, p=S.getPoint(t);
    const st=new THREE.Mesh(new THREE.CylinderGeometry(.5+rng()*.2,.6+rng()*.2,.17,9),stoneM.clone());
    st.material.color.setHSL(.3,.04,.42+rng()*.08);
    st.position.set(p.x+(rng()-.5)*.3,.06,p.z+(rng()-.5)*.3);
    st.rotation.y=rng()*3; st.scale.set(1,1,.72+rng()*.2);
    st.castShadow=st.receiveShadow=true; scene.add(st); }

  // boulders
  const rockM=new THREE.MeshStandardMaterial({color:0x9aa0a3,roughness:.95,flatShading:true});
  [[-0.8,4.9,1.1],[9.8,-4.2,.8],[-4.6,-5.6,1.3],[13.2,6.4,.7]].forEach(([x,z,s])=>{
    const g=new THREE.IcosahedronGeometry(s,0);
    const p=g.attributes.position; for(let i=0;i<p.count;i++) p.setXYZ(i,p.getX(i)*(1+(rng()-.5)*.3),p.getY(i)*.62*(1+(rng()-.5)*.3),p.getZ(i)*(1+(rng()-.5)*.3));
    g.computeVertexNormals();
    const m=new THREE.Mesh(g,rockM); m.position.set(x,s*.4,z); m.rotation.y=rng()*3;
    m.castShadow=m.receiveShadow=true; scene.add(m); });
}

/* ============================== koi fish ============================= */
function makeKoi(tex){
  const g=new THREE.Group();
  const mat=new THREE.MeshStandardMaterial({map:tex,roughness:.45});
  const bodyGeo=new THREE.SphereGeometry(1,16,12); bodyGeo.scale(.3,.24,.78);
  const body=new THREE.Mesh(bodyGeo,mat); g.add(body);

  const tailPivot=new THREE.Group(); tailPivot.position.z=-.5;
  const tailGeo=new THREE.ConeGeometry(.24,.5,10); tailGeo.rotateX(Math.PI/2);
  const tail=new THREE.Mesh(tailGeo,mat); tail.position.z=-.26; tail.scale.set(1.5,.38,1);
  tailPivot.add(tail); g.add(tailPivot);

  for(const s of [1,-1]){
    const fin=new THREE.Mesh(new THREE.SphereGeometry(.16,8,6),mat);
    fin.position.set(s*.24,-.05,.12); fin.scale.set(1.3,.3,1.9); fin.rotation.z=s*.7; g.add(fin); }
  for(const s of [1,-1]){ const e=new THREE.Mesh(new THREE.SphereGeometry(.045,8,6),
      new THREE.MeshBasicMaterial({color:0x1a1a1a}));
    e.position.set(s*.1,.07,.52); g.add(e); }
  return { group:g, tailPivot };
}
const koiVariants=[koiTex('orange'),koiTex('white'),koiTex('kuro')];
const kois=[]; for(let i=0;i<5;i++){
  const k=makeKoi(koiVariants[i%3]);
  k.group.scale.setScalar(.8+rng()*.4); scene.add(k.group);
  kois.push({ ...k, ph:rng()*6.28, sp:(.14+rng()*.1)*(rng()<.5?-1:1), r:2.2+rng()*2.0, sq:.7+rng()*.3 });
}

/* ============================ sakura petals ========================== */
const PETALS=320;
const petalGeo=new THREE.PlaneGeometry(1,1); petalGeo.boundingSphere=new THREE.Sphere(new THREE.Vector3(),.6);
const petalMat=new THREE.MeshLambertMaterial({map:petalTex,alphaTest:.5,side:THREE.DoubleSide});
const petals=new THREE.InstancedMesh(petalGeo,petalMat,PETALS);
petals.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
scene.add(petals);

const P={ x:new Float32Array(PETALS),y:new Float32Array(PETALS),z:new Float32Array(PETALS),
          rx:new Float32Array(PETALS),ry:new Float32Array(PETALS),rz:new Float32Array(PETALS),
          srx:new Float32Array(PETALS),sry:new Float32Array(PETALS),srz:new Float32Array(PETALS),
          fall:new Float32Array(PETALS),ph:new Float32Array(PETALS),sc:new Float32Array(PETALS) };
const _pd=new THREE.Object3D(), _pc=new THREE.Color();
function respawnPetal(i){
  const tr=trees[(rng()*trees.length)|0], c=tr.center;
  P.x[i]=c.x+(rng()-.5)*2*tr.r*.9; P.y[i]=c.y+rng()*tr.r*.8-tr.r*.3; P.z[i]=c.z+(rng()-.5)*2*tr.r*.9;
  P.rx[i]=P.ry[i]=P.rz[i]=rng()*6.28;
}
for(let i=0;i<PETALS;i++){
  respawnPetal(i); P.y[i]+= (i%7===0? rng()*4 : 0); // initial vertical spread
  P.srx[i]=(rng()-.5)*5; P.sry[i]=(rng()-.5)*6; P.srz[i]=(rng()-.5)*5;
  P.fall[i]=.45+rng()*.5; P.ph[i]=rng()*6.28; P.sc[i]=.9+rng()*.7;
  petals.setColorAt(i,_pc.setHSL(.93+((i%3)-1)*.02,.55+rng()*.2,.86+rng()*.08));
}
petals.instanceColor.needsUpdate=true;

/* ============================== main loop ============================ */
const clock=new THREE.Clock();
let orbit=0, firstFrame=true;
const lookTarget=new THREE.Vector3(0,1.4,-0.5);
const parallax={x:0,y:0,cx:0,cy:0};
addEventListener('pointermove',e=>{ parallax.x=e.clientX/innerWidth*2-1; parallax.y=e.clientY/innerHeight*2-1; },{passive:true});

function animate(){
  requestAnimationFrame(animate);
  const dt=Math.min(clock.getDelta(),.05), t=clock.elapsedTime;

  /* petals */
  const windX=Math.sin(t*.3)*.6+.9, windZ=Math.cos(t*.23)*.4;
  for(let i=0;i<PETALS;i++){
    P.x[i]+=(windX+Math.sin(t*1.7+P.ph[i])*.8)*dt*.9;
    P.z[i]+=(windZ+Math.cos(t*1.3+P.ph[i]*1.7)*.6)*dt*.9;
    P.y[i]-=P.fall[i]*dt;
    P.rx[i]+=P.srx[i]*dt; P.ry[i]+=P.sry[i]*dt; P.rz[i]+=P.srz[i]*dt;
    const dx=P.x[i]-POND.x, dz=P.z[i]-POND.z;
    const gy=(dx*dx+dz*dz<PR*PR)?WATER_Y:0;
    if(P.y[i]<gy+.04 || P.x[i]*P.x[i]+P.z[i]*P.z[i]>1800) respawnPetal(i);
    _pd.position.set(P.x[i],P.y[i],P.z[i]);
    _pd.rotation.set(P.rx[i],P.ry[i],P.rz[i]);
    _pd.scale.setScalar(.13*P.sc[i]);
    _pd.updateMatrix(); petals.setMatrixAt(i,_pd.matrix);
  }
  petals.instanceMatrix.needsUpdate=true;

  /* koi */
  for(const k of kois){
    const a=k.ph+k.sp*t, rr=Math.max(1.2,k.r+Math.sin(t*.6+k.ph)*.5);
    const px=POND.x+Math.cos(a)*rr, pz=POND.z+Math.sin(a)*rr*k.sq;
    const na=a+.08, nr=k.r+Math.sin((t+.08)*.6+k.ph)*.5;
    k.group.position.set(px,WATER_Y-.26+Math.sin(t*1.1+k.ph)*.05,pz);
    k.group.lookAt(POND.x+Math.cos(na)*nr, k.group.position.y, POND.z+Math.sin(na)*nr*k.sq);
    k.group.rotateZ(Math.sin(t*.9+k.ph)*.08);
    k.tailPivot.rotation.y=Math.sin(t*9+k.ph)*.55;
  }

  /* ripples */
  let nextRip=1e9; for(const r of ripples){ if(r.t<0) continue;
    r.t+=dt; const kk=r.t/2.4, s=.3+kk*2.6;
    r.m.scale.set(s,s,1); r.m.material.opacity=.4*(1-kk); }
  for(let i=ripples.length-1;i>=0;i--){ const r=ripples[i];
    if(r.t<0 && t>nextRip){ nextRip=t+1.2+rng()*1.4;
      const k=kois[(rng()*kois.length)|0].group.position;
      r.m.position.set(k.x,WATER_Y+.03,k.z); r.t=0; }
    if(r.t>2.4){ r.t=-99; r.m.material.opacity=0; } }

  /* ambient life */
  noiseTex.offset.set(t*.018, t*.011);
  for(const p of pads) p.m.position.y=WATER_Y+.015+Math.sin(t*1.2+p.ph)*.012;
  lanternLight.intensity=6+Math.sin(t*7)*.4+Math.sin(t*13.7)*.3;
  trees.forEach((tr,i)=>{ tr.group.rotation.x=Math.sin(t*.55+tr.phase)*.014;
                           tr.group.rotation.z=Math.cos(t*.47+tr.phase)*.012; });
  for(const m of window.__mists){ m.sp.position.x+=m.v*dt; if(m.sp.position.x>68) m.sp.position.x=-68; }

  /* camera */
  orbit+=dt*.055;
  parallax.cx+=(parallax.x-parallax.cx)*.03; parallax.cy+=(parallax.y-parallax.cy)*.03;
  const R=26+Math.sin(t*.11)*1.8, H=7.4+Math.sin(t*.16)*.9;
  camera.position.set(Math.sin(orbit)*R, H, Math.cos(orbit)*R);
  lookTarget.x=parallax.cx*2.4; lookTarget.y=1.4-parallax.cy*1.5;
  camera.lookAt(lookTarget);

  renderer.render(scene,camera);
  if(firstFrame){ firstFrame=false; document.body.classList.add('ready'); }
}
animate();
</script>
</body>
</html>
```