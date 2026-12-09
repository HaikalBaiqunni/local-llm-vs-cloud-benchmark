```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Sakura Garden · 桜の庭</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#243050}
  canvas{display:block}
  #veil{position:fixed;inset:0;z-index:2;pointer-events:none;
    background:radial-gradient(ellipse at 50% 42%, transparent 58%, rgba(16,10,30,.38) 100%)}
  #label{position:fixed;left:22px;bottom:18px;z-index:3;pointer-events:none;user-select:none}
  #label h1{margin:0;font:700 clamp(15px,2.2vw,21px)/1.25 "Hiragino Kaku Gothic ProN","Yu Gothic UI",system-ui,sans-serif;
    letter-spacing:.34em;color:#fff6ec;text-shadow:0 1px 14px rgba(70,25,45,.6)}
  #label p{margin:3px 0 0;font:500 clamp(9px,1.1vw,11px)/1 "Hiragino Kaku Gothic ProN",system-ui,sans-serif;
    letter-spacing:.28em;color:#ffd9c4;opacity:.72;text-transform:uppercase}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>
<div id="veil"></div>
<div id="label"><h1>桜の庭 · SAKURA GARDEN</h1><p>koi pond &amp; mount fuji — dusk drift</p></div>
<script type="module">
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* ============================== setup ============================== */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.08;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xe9c3a2, 46, 250);

const camera = new THREE.PerspectiveCamera(55, window.innerWidth/window.innerHeight, 0.1, 900);
camera.position.set(0, 4.5, 13);

/* ============================== sky & environment ============================== */
const SUN_DIR = new THREE.Vector3(0.52, 0.30, -0.79).normalize();
const skyUniforms = {
  topColor:{ value:new THREE.Color(0x4670c4) },
  midColor:{ value:new THREE.Color(0xaecdf0) },
  botColor:{ value:new THREE.Color(0xffd3a1) },
  sunColor:{ value:new THREE.Color(0xfff2cf) },
  sunDir:  { value:SUN_DIR.clone() }
};
const skyMat = new THREE.ShaderMaterial({
  side:THREE.BackSide, depthWrite:false, fog:false, uniforms:skyUniforms,
  vertexShader:`varying vec3 vDir; void main(){ vDir = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
  fragmentShader:`uniform vec3 topColor,midColor,botColor,sunColor,sunDir; varying vec3 vDir;
    void main(){ float h = clamp(vDir.y,-0.25,1.0);
      vec3 col = mix(botColor, midColor, smoothstep(0.0,0.16,h));
      col = mix(col, topColor, smoothstep(0.14,0.62,h));
      float s = max(dot(normalize(vDir), normalize(sunDir)), 0.0);
      col += sunColor * (pow(s,900.0)*1.3 + pow(s,18.0)*0.35);
      gl_FragColor = vec4(col,1.0); }`
});
scene.add(new THREE.Mesh(new THREE.SphereGeometry(420, 32, 20), skyMat));

{ // soft image-based lighting from a copy of the sky (procedural only)
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envScene = new THREE.Scene();
  envScene.add(new THREE.Mesh(new THREE.SphereGeometry(60, 24, 14), skyMat));
  const gnd = new THREE.Mesh(new THREE.CircleGeometry(58, 32), new THREE.MeshBasicMaterial({ color:0x6f7d5a }));
  gnd.rotation.x = -Math.PI/2; gnd.position.y = -1.5; envScene.add(gnd);
  scene.environment = pmrem.fromScene(envScene, 0.04).texture;
  pmrem.dispose();
}

/* ============================== lights ============================== */
scene.add(new THREE.HemisphereLight(0xbdd6ff, 0x8a7358, 0.8));
const sun = new THREE.DirectionalLight(0xffd9ae, 2.8);
sun.position.copy(SUN_DIR).multiplyScalar(60);
sun.castShadow = true;
sun.shadow.mapSize.set(2048, 2048);
Object.assign(sun.shadow.camera, { left:-26, right:26, top:26, bottom:-26, near:15, far:170 });
sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04;
scene.add(sun, sun.target);

/* ============================== helpers & materials ============================== */
const rand = (a,b)=> a + Math.random()*(b-a);
const V3 = THREE.Vector3;
function shade(hex, f){ const c=new THREE.Color(hex); c.multiplyScalar(f); return new THREE.MeshStandardMaterial({ color:c, roughness:0.95 }); }

const MAT = {
  bark:    new THREE.MeshStandardMaterial({ color:0x61473c, roughness:1, flatShading:true }),
  canopy:  new THREE.MeshStandardMaterial({ vertexColors:true, roughness:0.85, flatShading:true, emissive:0x5e2a3f, emissiveIntensity:0.32 }),
  grass:   new THREE.MeshStandardMaterial({ color:0x7d9a63, roughness:1 }),
  stone:   new THREE.MeshStandardMaterial({ color:0x8b949c, roughness:0.95 }),
  stoneDk: new THREE.MeshStandardMaterial({ color:0x5f6a63, roughness:1 }),
  wood:    new THREE.MeshStandardMaterial({ color:0x8a5a34, roughness:0.8 }),
  woodDk:  new THREE.MeshStandardMaterial({ color:0x4e3220, roughness:0.9 }),
  vermilion:new THREE.MeshStandardMaterial({ color:0xd63c1f, roughness:0.55 }),
  black:   new THREE.MeshStandardMaterial({ color:0x222428, roughness:0.7 }),
  window:  new THREE.MeshBasicMaterial({ color:0xffd9a8 })
};

/* ============================== ground & raked gravel ============================== */
const pondC = new THREE.Vector3(3.2, 0, -1.2), POND_R = 3.1;

const ground = new THREE.Mesh(new THREE.CircleGeometry(300, 64), MAT.grass);
ground.rotation.x = -Math.PI/2; ground.receiveShadow = true; scene.add(ground);

function gravelTexture(){
  const c = document.createElement('canvas'); c.width = c.height = 512;
  const g = c.getContext('2d');
  g.fillStyle = '#cfc4a8'; g.fillRect(0,0,512,512);
  for(let i=0;i<9000;i++){ // sand speckle
    g.fillStyle = Math.random()<.5 ? 'rgba(90,78,58,0.07)' : 'rgba(255,250,235,0.06)';
    g.fillRect(Math.random()*512, Math.random()*512, 1.4, 1.4);
  }
  for(let r=14; r<380; r+=9){ // raked concentric grooves around the lantern
    g.strokeStyle = `rgba(96,84,64,${0.24 + Math.random()*0.1})`;
    g.lineWidth = 2.2;
    g.beginPath(); g.arc(256,256,r,0,Math.PI*2); g.stroke();
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = renderer.capabilities.getMaxAnisotropy();
  return t;
}
{ // gravel bed — rounded square, UV-mapped so the grooves centre on the lantern
  const w=7.5, d=6.5, r=1.1, hw=w/2, hd=d/2, pts=[];
  const arc=(cx,cy,a0,a1)=>{ for(let i=0;i<=8;i++){ const a=a0+(a1-a0)*i/8; pts.push(new THREE.Vector2(cx+Math.cos(a)*r, cy+Math.sin(a)*r)); } };
  arc(-hw+r,-hd+r, Math.PI, 1.5*Math.PI); arc(hw-r,-hd+r, 1.5*Math.PI, 2*Math.PI);
  arc(hw-r, hd-r, 0, .5*Math.PI);        arc(-hw+r, hd-r, .5*Math.PI, Math.PI);
  const shape = new THREE.Shape(pts);
  const geo = new THREE.ShapeGeometry(shape, 4);
  const pos = geo.attributes.position;
  for(let i=0;i<pos.count;i++) pos.setXY(i, (pos.getX(i)+hw)/w, (pos.getY(i)+hd)/d); // uv
  geo.rotateX(-Math.PI/2); geo.computeVertexNormals();
  const tex = gravelTexture();
  const bed = new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ map:tex, bumpMap:tex, bumpScale:0.35, roughness:1 }));
  bed.position.set(-5.2, 0.02, -2.4); bed.receiveShadow = true; scene.add(bed);
}

/* ============================== koi pond (animated water) ============================== */
const RINGS=18, SECS=64;
const wCount=(RINGS+1)*(SECS+1);
const wPos=new Float32Array(wCount*3), wBaseX=new Float32Array(wCount), wBaseZ=new Float32Array(wCount);
{ let i=0; for(let r=0;r<=RINGS;r++) for(let s=0;s<=SECS;s++){ const rr=POND_R*r/RINGS, th=s/SECS*Math.PI*2;
    wPos[i*3]=Math.cos(th)*rr; wBaseX[i]=Math.cos(th)*rr; wBaseZ[i]=Math.sin(th)*rr; i++; } }
const wIdx=[]; for(let r=0;r<RINGS;r++) for(let s=0;s<SECS;s++){ const a=r*(SECS+1)+s, b=a+SECS+1; wIdx.push(a,b,a+1, b,b+1,a+1); }
const waterGeo = new THREE.BufferGeometry();
waterGeo.setAttribute('position', new THREE.BufferAttribute(wPos,3));
waterGeo.setIndex(wIdx); waterGeo.computeVertexNormals();

function waveH(x,z,t){
  return 0.028*Math.sin(x*1.9 - t*1.4) + 0.024*Math.sin(z*2.3 + t*1.1)
       + 0.05 *Math.sin(Math.sqrt(x*x+z*z)*2.6 - t*2.3);
}
function updateWater(t){
  const p = waterGeo.attributes.position;
  for(let i=0;i<wCount;i++) p.array[i*3+1] = waveH(wBaseX[i], wBaseZ[i], t);
  p.needsUpdate = true;
  waterGeo.computeVertexNormals();
  const n = waterGeo.attributes.normal, cols=SECS+1;
  for(let r=0;r<=RINGS;r++){ // match seam normals so shading is continuous
    const a=r*cols*3, b=a+(cols-1)*3;
    n.array[a]=n.array[b]; n.array[a+1]=n.array[b+1]; n.array[a+2]=n.array[b+2];
  }
  n.needsUpdate = true;
}

const waterMat = new THREE.MeshStandardMaterial({ color:0x2e7d84, roughness:0.15, metalness:0.35, transparent:true, opacity:0.82, envMapIntensity:1.6 });
const water = new THREE.Mesh(waterGeo, waterMat);
water.position.set(pondC.x, 0.02, pondC.z); scene.add(water);

const floor = new THREE.Mesh(new THREE.CircleGeometry(POND_R+0.35, 48),
  new THREE.MeshStandardMaterial({ color:0x17323a, roughness:1 }));
floor.rotation.x=-Math.PI/2; floor.position.set(pondC.x,-0.5,pondC.z); scene.add(floor);

{ // stone rim
  const N=26, stones=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(0.34,0), MAT.stone, N);
  const m=new THREE.Matrix4(), q=new THREE.Quaternion(), s=new THREE.Vector3();
  for(let i=0;i<N;i++){ const a=i/N*Math.PI*2 + rand(-0.08,0.08), rr=POND_R+rand(0.15,0.3);
    m.compose(new THREE.V3(pondC.x+Math.cos(a)*rr, -0.02, pondC.z+Math.sin(a)*rr), q.setFromEuler(new THREE.Euler(rand(0,3),rand(0,3),rand(0,3))), s.set(rand(.7,1.5), rand(.4,.8), rand(.7,1.5)));
    stones.setMatrixAt(i,m); }
  stones.castShadow=stones.receiveShadow=true; scene.add(stones);
}

/* ============================== koi fish ============================== */
function koiTexture(base, patches){
  const c=document.createElement('canvas'); c.width=256; c.height=128;
  const g=c.getContext('2d');
  g.fillStyle=base; g.fillRect(0,0,256,128);
  for(const p of patches){ const n=p.n||4;
    for(let i=0;i<n;i++){ const x=rand(0,256), y=rand(10,118), r=rand(16,34);
      g.fillStyle=p.col; g.beginPath();
      g.ellipse(x,y,r*rand(.7,1.3),r*rand(.5,.9),rand(0,Math.PI),0,Math.PI*2); g.fill(); } }
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace; return t;
}
const KOI_PAL = [
  { tex:koiTexture('#f4efe6',[{col:'#ff7b1c',n:5},{col:'#e8420f',n:2}]), fin:'rgba(255,190,130,0.9)' },
  { tex:koiTexture('#f4efe6',[{col:'#2a2a2e',n:3},{col:'#ff7b1c',n:3}]), fin:'rgba(255,200,160,0.9)' },
  { tex:koiTexture('#ff8a2a',[{col:'#f4efe6',n:3}]),                fin:'rgba(255,170,110,0.9)' }
];
const koiBodyGeo = new THREE.SphereGeometry(0.4, 20, 14); koiBodyGeo.scale(0.5, 0.7, 1.6);
const koiTailGeo = new THREE.ConeGeometry(0.26, 0.5, 10); koiTailGeo.rotateX(Math.PI/2);
const koiFinGeo  = new THREE.ConeGeometry(0.13, 0.24, 8);

function makeKoi(pal){
  const g = new THREE.Group();
  const inner = new THREE.Group(); g.add(inner);
  const body = new THREE.Mesh(koiBodyGeo, new THREE.MeshStandardMaterial({ map:pal.tex, roughness:0.5 }));
  inner.add(body);
  const tailPivot = new THREE.Group(); tailPivot.position.z=-0.62; inner.add(tailPivot);
  const tail=new THREE.Mesh(koiTailGeo, new THREE.MeshBasicMaterial({ color:new THREE.Color(pal.fin).getHex(), side:THREE.DoubleSide }));
  tail.rotation.x=Math.PI/2; tail.position.z=-0.25; tail.scale.set(1,1.35,1); tailPivot.add(tail);
  const finMat=new THREE.MeshBasicMaterial({ color:new THREE.Color(pal.fin).getHex(), side:THREE.DoubleSide });
  for(const sx of [-1,1]){ const f=new THREE.Mesh(koiFinGeo,finMat);
    f.position.set(sx*0.2,-0.05,0.34); f.rotation.z=sx*0.9; f.rotation.x=0.4; inner.add(f); }
  scene.add(g);
  return { group:g, inner, tailPivot };
}
const koi=[];
for(let i=0;i<4;i++){
  const fish = makeKoi(KOI_PAL[i%KOI_PAL.length]);
  koi.push({ ...fish, a:rand(0,Math.PI*2), sp:rand(0.3,0.5)*(i%2?1:-1),
             rx:rand(1.4,2.1), rz:rand(1.3,2.0), ph:rand(0,9) });
}
function updateKoi(t,dt){
  for(const f of koi){
    f.a += f.sp*dt;
    const y=-0.36+Math.sin(t*1.8+f.ph)*0.05;
    f.group.position.set(pondC.x+Math.cos(f.a)*f.rx, y, pondC.z+Math.sin(f.a)*f.rz);
    f.group.lookAt(pondC.x+Math.cos(f.a+0.2*Math.sign(f.sp))*f.rx, y, pondC.z+Math.sin(f.a+0.2*Math.sign(f.sp))*f.rz);
    f.inner.rotation.y = Math.sin(t*7+f.ph)*0.1;
    f.tailPivot.rotation.y = Math.sin(t*9+f.ph)*0.55;
  }
}

/* ============================== arched wooden bridge ============================== */
function buildBridge(){
  const L=6.4, H=1.32, W=1.5, N=9, parts=[];
  const arcH = x => H*(1-Math.pow(2*x/L,2));
  const slope= x => -4*H*x/(L*L);
  const d=new THREE.Object3D();
  const add=(geo,x,y,z,ry,rz)=>{ d.position.set(x,y,z); d.rotation.set(0,ry||0,rz||0); d.updateMatrix(); parts.push(geo.clone().applyMatrix4(d.matrix)); };
  for(let i=0;i<N;i++){ // deck planks
    const x=(i+0.5)/N*L - L/2;
    add(new THREE.BoxGeometry(L/N*1.18, 0.1, W), x, arcH(x)-0.06, 0, rand(-0.03,0.03), Math.atan(slope(x)));
  }
  for(let i=0;i<=N;i+=2){ // posts + rails
    const x=i/N*L - L/2;
    add(new THREE.BoxGeometry(0.1,0.5,0.1), x, arcH(x)+0.18,  W/2-0.07);
    add(new THREE.BoxGeometry(0.1,0.5,0.1), x, arcH(x)+0.18, -W/2+0.07);
  }
  for(let i=0;i<N;i++){ // top rail
    const x=(i+0.5)/N*L - L/2;
    add(new THREE.BoxGeometry(L/N*1.15, 0.08, 0.1), x, arcH(x)+0.44,  W/2-0.07, 0, Math.atan(slope(x)));
    add(new THREE.BoxGeometry(L/N*1.15, 0.08, 0.1), x, arcH(x)+0.44, -W/2+0.07, 0, Math.atan(slope(x)));
  }
  for(const s of [-1,1]) add(new THREE.BoxGeometry(1.5,0.5,1.8), s*L/2, 0.05, 0); // stone abutments
  const mesh=new THREE.Mesh(mergeGeometries(parts,false), MAT.wood);
  mesh.castShadow=mesh.receiveShadow=true; return mesh;
}
{
  const u=new THREE.V3(-0.55,0,0.83).normalize();
  const bridge=buildBridge();
  bridge.position.copy(pondC); bridge.rotation.y=Math.atan2(-u.z,u.x); scene.add(bridge);
}

/* ============================== torii gate ============================== */
function buildTorii(){
  const parts=[], d=new THREE.Object3D();
  const add=(geo,mat,x,y,z,rz)=>{ d.position.set(x,y,z); d.rotation.set(0,0,rz||0); d.updateMatrix();
    geo.clone().applyMatrix4(d.matrix).userData.mat=mat; parts.push({g:geo.clone(), m:mat}); };
  const P=(x,y,z,rz)=>new THREE.Vector3(x,y,z), Q=(rz)=>rz||0;
  for(const sx of [-1,1]){ // pillars (slight inward lean)
    const c=new THREE.CylinderGeometry(0.12,0.16,2.75,10); c.translate(0,1.375,0);
    d.position.set(sx*1.15,0,0); d.rotation.set(0,0,-sx*0.035); d.updateMatrix(); parts.push({g:c.clone().applyMatrix4(d.matrix), m:MAT.vermilion});
  }
  const box=(w,h,dep,x,y,z,rz,m)=>{ const g=new THREE.BoxGeometry(w,h,dep);
    d.position.set(x,y,z); d.rotation.set(0,0,rz||0); d.updateMatrix(); parts.push({g:g.clone().applyMatrix4(d.matrix), m:m}); };
  box(3.95,0.26,0.24, 0,2.82,0, 0, MAT.vermilion);   // kasagi (top beam)
  box(4.15,0.12,0.30, 0,2.99,0, 0, MAT.black);       // black cap
  box(2.62,0.17,0.15, 0,2.08,0, 0, MAT.vermilion);   // nuki (tie beam)
  box(0.15,0.62,0.13, 0,2.44,0, 0, MAT.vermilion);   // gakuzuka strut
  box(0.36,0.42,0.07, 0,2.44,0.10, 0, MAT.black);    // plaque
  const group=new THREE.Group();
  for(const p of parts){ const m=new THREE.Mesh(p.g,p.m); m.castShadow=m.receiveShadow=true; group.add(m); }
  return group;
}
{ const torii=buildTorii(); torii.position.set(-1.7,0,8.2); torii.rotation.y=-0.35; scene.add(torii); }

/* ============================== stone lanterns (glowing) ============================== */
const lanternLights=[];
function buildLantern(scale){
  const g=new THREE.Group();
  const add=(geo,y,m)=>{ const me=new THREE.Mesh(geo,m||MAT.stone); me.position.y=y; me.castShadow=me.receiveShadow=true; g.add(me); return me; };
  add(new THREE.CylinderGeometry(0.42,0.5,0.16,8), 0.08);
  add(new THREE.BoxGeometry(0.5,0.3,0.5), 0.31);
  add(new THREE.CylinderGeometry(0.11,0.13,0.72,8), 0.72);
  const chamber=add(new THREE.BoxGeometry(0.64,0.5,0.64), 1.29);
  for(let i=0;i<4;i++){ // warm windows
    const w=new THREE.Mesh(new THREE.PlaneGeometry(0.3,0.3), MAT.window);
    const a=i*Math.PI/2; w.position.set(Math.sin(a)*0.325,1.29,Math.cos(a)*0.325); w.rotation.y=a; g.add(w);
  }
  add(new THREE.BoxGeometry(0.46,0.08,0.46), 1.57);
  const roof=add(new THREE.ConeGeometry(0.6,0.42,4), 1.83, MAT.stoneDk); roof.rotation.y=Math.PI/4;
  add(new THREE.SphereGeometry(0.09,10,8), 2.1, MAT.stoneDk);
  const light=new THREE.PointLight(0xffc27d, 5, 7, 2); light.position.set(0,1.3,0); g.add(light);
  lanternLights.push({light, base:5, ph:rand(0,9)});
  g.scale.setScalar(scale); return g;
}
{ const A=buildLantern(1);   A.position.set(-5.2,0,-2.4); scene.add(A); } // centred in the raked sand
{ const B=buildLantern(0.78);B.position.set(6.9,0,-3.4); scene.add(B); }

/* ============================== stepping stones & rocks ============================== */
{ // path from torii to bridge shore
  const A=new THREE.V2(-1.55,9.9), C=new THREE.V2(-1.7,5.6), B=new THREE.V2(1.35,1.5);
  const curve=t=>A.clone().lerp(C,t).lerp(new THREE.Vector2(0,0),0).add? A : A; // (unused guard)
  const bez=t=>{ const u=1-t; return new THREE.V2(u*u*A.x+2*u*t*C.x+t*t*B.x, u*u*A.y+2*u*t*C.y+t*t*B.y); };
  const N=8, m=new THREE.Matrix4(), q=new THREE.Quaternion(), s=new THREE.Vector3();
  const stones=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,0), MAT.stoneDk, N);
  for(let i=0;i<N;i++){ const p=bez((i+0.5)/N);
    m.compose(new THREE.V3(p.x,0.04,p.y), q.setFromEuler(new THREE.Euler(rand(-.1,.1),rand(0,3),rand(-.12,.12))), s.set(rand(.46,.6),0.1,rand(.38,.5)));
    stones.setMatrixAt(i,m); }
  stones.castShadow=stones.receiveShadow=true; scene.add(stones);
}
{ // mossy rocks on the gravel (tsukiyama) + a couple by the pond
  const spots=[[-7.9,-4.3,1.2],[-7.2,-0.9,0.8],[-6.2,-4.6,0.55],[5.9,1.6,0.7]];
  for(const [x,z,s] of spots){ const r=new THREE.Mesh(new THREE.DodecahedronGeometry(s,0), MAT.stoneDk);
    r.position.set(x,s*0.35,z); r.rotation.set(rand(0,3),rand(0,3),rand(0,3));
    r.scale.y=0.7; r.castShadow=r.receiveShadow=true; scene.add(r); }
}

/* ============================== cherry blossom trees (procedural) ============================== */
const UP=new THREE.V3(0,1,0);
function makeTree(scale){
  const barkGeos=[], tips=[];
  function branch(start,dir,len,rad,depth){
    const end=start.clone().addScaledVector(dir,len);
    const g=new THREE.CylinderGeometry(Math.max(rad*0.62,0.03), rad, len, 7, 1);
    g.translate(0,len/2,0);
    g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UP,dir));
    g.translate(start.x,start.y,start.z);
    barkGeos.push(g); tips.push(end.clone());
    if(depth>=3){ return; }
    const n=2+(Math.random()<0.5?1:0);
    for(let i=0;i<n;i++){
      const nd=dir.clone().applyAxisAngle(new THREE.V3(rand(-1,1),rand(-1,1),rand(-1,1)).normalize(), rand(0.45,0.8));
      nd.y+=0.32; nd.normalize();
      branch(end, nd, len*rand(0.62,0.74), rad*0.62, depth+1);
    }
  }
  const d=new THREE.V3(rand(-.3,.3),1,rand(-.3,.3)).normalize();
  branch(new THREE.V3(0,0.15,0), d, 1.7*scale, 0.3*scale, 0);

  // blossom canopy — jittered puffs with per-puff pink vertex colours
  const puffs=[], PALETTE=[0xffc9dd,0xffdcec,0xf9b3cf,0xffe4ef];
  for(const tip of tips){ if(tip.y<1.1*scale) continue;
    const r=rand(0.55,0.95)*scale;
    const p=new THREE.IcosahedronGeometry(r,1);
    const pp=p.attributes.position;
    for(let i=0;i<pp.count;i++) pp.setXYZ(i, pp.getX(i)*(1+rand(-.2,.2)), pp.getY(i)*(0.78+rand(-.14,.14)), pp.getZ(i)*(1+rand(-.2,.2)));
    p.computeVertexNormals();
    const col=new THREE.Color(PALETTE[(Math.random()*PALETTE.length)|0]).multiplyScalar(rand(0.92,1.06));
    const arr=new Float32Array(pp.count*3);
    for(let i=0;i<pp.count;i++){ arr[i*3]=col.r; arr[i*3+1]=col.g; arr[i*3+2]=col.b; }
    p.setAttribute('color', new THREE.BufferAttribute(arr,3));
    const c=new THREE.V3(tip.x+rand(-.4,.4)*scale, tip.y+rand(0,0.5), tip.z+rand(-.4,.4)*scale);
    puffs.push(p.translate(c.x,c.y,c.z));
  }
  const group=new THREE.Group();
  const trunk=new THREE.Mesh(mergeGeometries(barkGeos,false), MAT.bark);
  const canopy=new THREE.Mesh(mergeGeometries(puffs,false), MAT.canopy);
  trunk.castShadow=trunk.receiveShadow=true; canopy.castShadow=true;
  group.add(trunk,canopy); scene.add(group);

  // petal spawn region = bounding sphere of the tips
  const center=tips.reduce((a,b)=>a.add(b), new THREE.V3()).divideScalar(tips.length);
  let rad=0.4; for(const t of tips) rad=Math.max(rad, t.distanceTo(center));
  return { group, spawn:{ c:center.clone(), r:rad*1.05 } };
}
const TREES=[ [-7.6,3.0,1.2], [6.4,-6.8,1.3], [8.2,5.2,0.95], [-8.8,-4.8,0.85] ];
const trees=TREES.map(([x,z,s])=>{ const tr=makeTree(s); tr.group.position.set(x,0,z); return tr; });

/* ============================== falling petals (recycled) ============================== */
const PETAL_N=260;
const petalGeo=new THREE.PlaneGeometry(0.17,0.115);
const petalMat=new THREE.MeshStandardMaterial({ color:0xffffff, side:THREE.DoubleSide, roughness:0.7, emissive:0x8a4a5e, emissiveIntensity:0.22 });
const petals=new THREE.InstancedMesh(petalGeo, petalMat, PETAL_N);
petals.instanceMatrix.setUsage(THREE.DynamicDrawUsage); scene.add(petals);

const pPos=[], pDrift=[], pSwayA=[], pFreq=[], pPhase=[], pFall=[], pScale=[];
function respawnPetal(i, initial){
  const tr=trees[(Math.random()*trees.length)|0], s=tr.spawn;
  pPos[i].set(s.c.x+rand(-s.r,s.r), s.c.y+ (initial? rand(-2.5,3) : rand(0,1.6)), s.c.z+rand(-s.r,s.r));
}
{ const col=new THREE.Color();
  for(let i=0;i<PETAL_N;i++){
    pPos.push(new THREE.V3(rand(-9,9), rand(0.5,8), rand(-9,9)));
    pDrift.push(rand(0.6,1.2)); pSwayA.push(rand(0.4,1.1)); pFreq.push(rand(0.7,1.6));
    pPhase.push(rand(0,Math.PI*2)); pFall.push(rand(0.5,0.95)); pScale.push(rand(0.7,1.3));
    petals.setColorAt(i, col.setHSL(0.94+rand(-0.02,0.02), rand(.5,.68), rand(.78,.9)));
  }
  petals.instanceColor.needsUpdate=true;
}
const dummy=new THREE.Object3D();
function updatePetals(t,dt){
  const wind=0.7+Math.sin(t*0.35)*0.4+Math.sin(t*1.7+2.1)*0.25;
  for(let i=0;i<PETAL_N;i++){
    const p=pPos[i];
    p.y-=pFall[i]*dt*(0.8+0.3*Math.sin(t*pFreq[i]+pPhase[i]));
    p.x+=(wind*pDrift[i] + Math.cos(t*pFreq[i]+pPhase[i])*pSwayA[i])*dt;
    p.z+=Math.sin(t*pFreq[i]*0.9+pPhase[i])*pSwayA[i]*0.7*dt;
    if(p.y<0.06 || p.x<-13||p.x>13||p.z<-13||p.z>13) respawnPetal(i,false);
    dummy.position.copy(p);
    dummy.rotation.set(t*2.4*pFreq[i]+pPhase[i], t*1.7+pPhase[i]*0.5, Math.sin(t*3.1+pPhase[i])*0.8);
    dummy.scale.setScalar(pScale[i]);
    dummy.updateMatrix(); petals.setMatrixAt(i,dummy.matrix);
  }
  petals.instanceMatrix.needsUpdate=true;
}

/* ============================== settled petals on the ground ============================== */
{ const N=380, g=new THREE.PlaneGeometry(0.14,0.1), m=new THREE.Matrix4(), q=new THREE.Quaternion(), s=new THREE.V3();
  const mesh=new THREE.InstancedMesh(g, new THREE.MeshStandardMaterial({ side:THREE.DoubleSide, roughness:.9 }), N);
  const col=new THREE.Color(), base=new THREE.Color(0xffb1c9), fade=new THREE.Color(0xcfae9a);
  for(let i=0;i<N;i++){ let x,z; do{ x=rand(-12,12); z=rand(-12,12); } while(Math.hypot(x-pondC.x,z-pondC.z)<POND_R+0.4);
    m.compose(new THREE.V3(x,0.025,z), q.setFromEuler(new THREE.Euler(-Math.PI/2+rand(-.3,.3), rand(0,6.28), 0)), s.setScalar(rand(.6,1.1)));
    mesh.setMatrixAt(i,m); mesh.setColorAt(i, col.copy(base).lerp(fade, Math.random()*0.5)); }
  mesh.instanceColor.needsUpdate=true; scene.add(mesh);
}

/* ============================== Mount Fuji & distant ridges ============================== */
{ // lathe profile with crater dip + height/noise snow line
  const prof=[[62,0],[58,4],[53.5,9],[47,15.5],[39.5,21.5],[31,26.5],[23,30.5],[15.5,33.5],[9.5,35.8],[6.2,37.2],[4.6,37.8],[3.4,37.4],[2.2,36.6]];
  const geo=new THREE.LatheGeometry(prof.map(p=>new THREE.Vector2(p[0],p[1])), 96);
  geo.computeVertexNormals();
  const pos=geo.attributes.position, nor=geo.attributes.normals;
  const colors=new Float32Array(pos.count*3), rock=new THREE.Color(0x6d7f96), snow=new THREE.Color(0xeef4fb), warm=new THREE.Color(0xffc8a8), tmp=new THREE.Color();
  for(let i=0;i<pos.count;i++){
    const x=pos.getX(i), y=pos.getY(i), z=pos.getZ(i);
    const noise=Math.sin(x*0.35)*Math.cos(z*0.42)+Math.sin((x+z)*0.17);
    const line=33+noise*1.6;
    tmp.copy(rock).lerp(snow, THREE.MathUtils.smoothstep(y,line-1.6,line+1.6));
    if(tmp.r>0.8) tmp.lerp(warm, Math.max(nor.getX(i)*SUN_DIR.x+nor.getY(i)*SUN_DIR.y+nor.getZ(i)*SUN_DIR.z,0)*0.25); // dusk kiss on snow
    colors[i*3]=tmp.r; colors[i*3+1]=tmp.g; colors[i*3+2]=tmp.b;
  }
  geo.setAttribute('color', new THREE.BufferAttribute(colors,3));
  const fuji=new THREE.Mesh(geo, new THREE.MeshStandardMaterial({ vertexColors:true, roughness:0.95, flatShading:false }));
  fuji.position.set(-28,-1,-165); scene.add(fuji);

  for(const [x,z,r,h] of [[-95,-130,55,26],[70,-140,60,22],[-15,-185,70,30]]){
    const ridge=new THREE.Mesh(new THREE.ConeGeometry(r,h,24), new THREE.MeshStandardMaterial({ color:0x8ea3b8, roughness:1, flatShading:true }));
    ridge.position.set(x,-1,z); scene.add(ridge);
  }
}

/* ============================== drifting pollen sparkles ============================== */
let sparkles;
{ const N=70, arr=new Float32Array(N*3), base=[];
  for(let i=0;i<N;i++){ const b=[rand(-10,10), rand(0.5,6), rand(-10,10)]; base.push(b); arr.set(b,i*3); }
  const g=new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(arr,3));
  const c=document.createElement('canvas'); c.width=c.height=64;
  const cg=c.getContext('2d'), gr=cg.createRadialGradient(32,32,0,32,32,32);
  gr.addColorStop(0,'rgba(255,240,210,1)'); gr.addColorStop(1,'rgba(255,240,210,0)');
  cg.fillStyle=gr; cg.fillRect(0,0,64,64);
  const tex=new THREE.CanvasTexture(c);
  sparkles=new THREE.Points(g,new THREE.PointsMaterial({ size:0.09, map:tex, transparent:true, opacity:0.55, depthWrite:false, blending:THREE.AdditiveBlending, color:0xffe9c4 }));
  scene.add(sparkles);
  sparkles.userData.base=base;
}

/* ============================== camera orbit & main loop ============================== */
const TARGET=new THREE.V3(-0.3,1.2,-0.5);
let t=0; const clock=new THREE.Clock();

function tick(){
  requestAnimationFrame(tick);
  const dt=Math.min(clock.getDelta(),0.05); t+=dt;

  // slow automatic orbit with gentle breathing of radius & height
  const ang=t*0.055, R=12.6+Math.sin(t*0.11)*1.4;
  camera.position.set(TARGET.x+Math.cos(ang)*R, 3.9+Math.sin(t*0.07+1.3)*1.2, TARGET.z+Math.sin(ang)*R);
  camera.lookAt(TARGET