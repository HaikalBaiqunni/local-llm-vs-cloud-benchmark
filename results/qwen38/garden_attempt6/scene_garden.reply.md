```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Sakura Teien — Procedural Japanese Garden</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#f6dcc4;}
  canvas{display:block}
  #vignette{position:fixed;inset:0;z-index:2;pointer-events:none;
    background:radial-gradient(ellipse at 50% 42%, transparent 52%, rgba(38,18,30,.42) 100%);}
  #cap{position:fixed;left:26px;bottom:22px;z-index:3;color:#fff7ef;pointer-events:none;
    font-family:"Hiragino Mincho ProN","Yu Mincho","Noto Serif JP",Georgia,serif;}
  #cap .jp{font-size:15px;letter-spacing:.45em;margin-bottom:6px;opacity:.92}
  #cap h1{margin:0;font-size:31px;font-weight:600;letter-spacing:.08em;line-height:1.05}
  #cap .en{font-size:10.5px;letter-spacing:.42em;text-transform:uppercase;opacity:.72;margin-top:9px}
  #fade{position:fixed;inset:0;background:#f6dcc4;z-index:9;pointer-events:none;animation:fadeout 1.8s .15s forwards;}
  @keyframes fadeout{to{opacity:0}}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>
<div id="vignette"></div>
<div id="cap">
  <div class="jp">桜の庭園</div>
  <h1>Sakura Teien</h1>
  <div class="en">procedural japanese garden &middot; golden hour</div>
</div>
<div id="fade"></div>

<script type="module">
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* ---------------- deterministic rng ---------------- */
let seed = 20240405;
const rand = () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const rr = (a,b) => a + rand()*(b-a);

/* ---------------- renderer / scene / camera ---------------- */
const renderer = new THREE.WebGLRenderer({ antialias:true });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
renderer.setSize(innerWidth, innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xf6dcc4, 60, 380);

const camera = new THREE.PerspectiveCamera(52, innerWidth/innerHeight, .1, 900);

/* ---------------- lights & sky ---------------- */
const sunDir = new THREE.Vector3(-.55,.42,-.42).normalize();
scene.add(new THREE.HemisphereLight(0xffd9c2, 0x3a4a3f, .5));

const sun = new THREE.DirectionalLight(0xffcf9e, 2.6);
sun.position.copy(sunDir).multiplyScalar(40);
sun.castShadow = true;
sun.shadow.mapSize.set(2048,2048);
sun.shadow.camera.left=-18; sun.shadow.camera.right=18;
sun.shadow.camera.top=18;  sun.shadow.camera.bottom=-18;
sun.shadow.camera.near=2;   sun.shadow.camera.far=90;
sun.shadow.bias = -0.0004;
scene.add(sun, sun.target);

const fill = new THREE.DirectionalLight(0xa8c0ff, .35);
fill.position.set(18, 12, 16);
scene.add(fill);

const skyMat = new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite:false,
  uniforms:{ uSunDir:{value:sunDir} },
  vertexShader:`varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0); }`,
  fragmentShader:`
    uniform vec3 uSunDir; varying vec3 vP;
    void main(){
      vec3 d = normalize(vP); float h = d.y;
      vec3 top=vec3(.36,.52,.80), mid=vec3(1.0,.79,.62), hor=vec3(1.0,.93,.84);
      vec3 col = mix(hor, mid, smoothstep(-.02,.22,h));
      col = mix(col, top, smoothstep(.16,.65,h));
      if(h<0.) col = mix(hor, vec3(.72,.60,.54), min(1.,-h*4.));
      float s = max(dot(d,uSunDir),0.);
      col += vec3(1.,.86,.66)*(pow(s,900.)*1.6 + pow(s,90.)*.55 + pow(s,7.)*.20);
      gl_FragColor = vec4(col,1.);
    }`
});
scene.add(new THREE.Mesh(new THREE.SphereGeometry(430, 28, 16), skyMat));

/* ---------------- ground: raked gravel + moss (canvas texture) ---------------- */
const POND_C = new THREE.Vector2(-5.5, 1.5);
const LANTERN_W = [ {x:2.6,z:6.2}, {x:-1.8,z:-4.5} ];

function makeGroundTexture(){
  const S=96, C=1024;
  const cv=document.createElement('canvas'); cv.width=cv.height=C;
  const g=cv.getContext('2d');
  const px=x=>(x+S/2)/S*C, pz=z=>(z+S/2)/S*C, wu=u=>u/S*C;

  // outer moss field
  g.fillStyle='#5c7048'; g.fillRect(0,0,C,C);
  for(let i=0;i<90;i++){ const x=rand()*C,y=rand()*C,r=30+rand()*120;
    const gr=g.createRadialGradient(x,y,0,x,y,r);
    const c=rand()<.5?'#4e623c':'#6a7d52';
    gr.addColorStop(0,c+''); gr.addColorStop(1,'rgba(0,0,0,0)');
    g.globalAlpha=.25; g.fillStyle=gr; g.beginPath(); g.arc(x,y,r,0,7); g.fill(); }
  g.globalAlpha=1;

  // sand bed (clipped disc)
  const R=16.8;
  g.save(); g.beginPath(); g.arc(px(0),pz(0),wu(R),0,7); g.clip();
  let base=g.createRadialGradient(px(0),pz(0),0,px(0),pz(0),wu(R));
  base.addColorStop(0,'#e6dcc9'); base.addColorStop(.8,'#ddd2bd'); base.addColorStop(1,'#c4b7a0');
  g.fillStyle=base; g.fillRect(0,0,C,C);

  // straight raked lines + speckle
  for(let y=-8;y<C+30;y+=24){
    g.strokeStyle='rgba(122,106,88,.28)'; g.lineWidth=2.5;
    g.beginPath(); g.moveTo(-20,y); g.lineTo(C+20,y); g.stroke();
    g.strokeStyle='rgba(255,250,238,.22)'; g.lineWidth=1.4;
    g.beginPath(); g.moveTo(-20,y+3); g.lineTo(C+20,y+3); g.stroke(); }
  for(let i=0;i<2600;i++){ const x=rand()*C,y=rand()*C;
    g.fillStyle = rand()<.5?'rgba(120,104,84,.35)':'rgba(255,252,244,.4)';
    g.fillRect(x,y,1.6,1.6); }

  // moss islands under trees / path edges
  const moss=[[5,-6],[ -8,-7],[3,8],[-2.5,9.5],[-10,5.5]];
  for(const [mx,mz] of moss){ const x=px(mx),y=pz(mz),r=wu(2.4+rand()*.8);
    const gr=g.createRadialGradient(x,y,r*.1,x,y,r);
    gr.addColorStop(0,'rgba(74,106,58,.9)'); gr.addColorStop(.7,'rgba(74,106,58,.45)'); gr.addColorStop(1,'rgba(74,106,58,0)');
    g.fillStyle=gr; g.beginPath(); g.arc(x,y,r,0,7); g.fill(); }

  // raked rings around lanterns
  for(const L of LANTERN_W){ const x=px(L.x),y=pz(L.z);
    for(let r=.4;r<3.1;r+=.42){
      g.strokeStyle='rgba(108,96,78,.5)'; g.lineWidth=2;
      g.beginPath(); g.arc(x,y,wu(r),0,7); g.stroke();
      g.strokeStyle='rgba(255,249,236,.35)'; g.lineWidth=1.2;
      g.beginPath(); g.arc(x,y,wu(r+.11),0,7); g.stroke(); } }

  // pond basin hole
  const pcx=px(POND_C.x), pcy=pz(POND_C.y);
  let ph=g.createRadialGradient(pcx,pcy,wu(2.5),pcx,pcy,wu(4.8));
  ph.addColorStop(0,'#1c2b29'); ph.addColorStop(.75,'#26362f'); ph.addColorStop(1,'rgba(38,54,47,0)');
  g.fillStyle=ph; g.beginPath(); g.ellipse(pcx,pcy,wu(4.8),wu(3.62),0,0,7); g.fill();

  // soft edge of sand bed
  let edge=g.createRadialGradient(px(0),pz(0),wu(R)*.86,px(0),pz(0),wu(R));
  edge.addColorStop(0,'rgba(96,84,64,0)'); edge.addColorStop(1,'rgba(72,80,52,.55)');
  g.fillStyle=edge; g.fillRect(0,0,C,C);
  g.restore();

  // distant fade toward fog color
  let vg=g.createRadialGradient(C/2,C/2,C*.34,C/2,C/2,C*.52);
  vg.addColorStop(0,'rgba(214,196,178,0)'); vg.addColorStop(1,'rgba(210,192,172,.55)');
  g.fillStyle=vg; g.fillRect(0,0,C,C);

  const tex=new THREE.CanvasTexture(cv);
  tex.colorSpace=THREE.SRGBColorSpace;
  return tex;
}
const groundTex = makeGroundTexture();
groundTex.anisotropy = renderer.capabilities.getMaxAnisotropy();
const ground = new THREE.Mesh(
  new THREE.PlaneGeometry(96,96),
  new THREE.MeshStandardMaterial({ map:groundTex, bumpMap:groundTex, bumpScale:.05, roughness:.97, metalness:0 })
);
ground.rotation.x=-Math.PI/2; ground.receiveShadow=true;
scene.add(ground);

/* ---------------- Mount Fuji (procedural snow shader) ---------------- */
const fujiPts=[ [64,0],[61,3.5],[55,8.5],[47,14.5],[38,20.5],[30,25.5],[24,29],[18.5,31.5],[14,32.8],[10.5,33.3],[8.6,32.6],[7.4,31.4] ];
const fujiGeo=new THREE.LatheGeometry(fujiPts.map(p=>new THREE.Vector2(p[0],p[1])), 96);
const fujiMat=new THREE.ShaderMaterial({
  uniforms:{ uSunDir:{value:sunDir}, uFogColor:{value:new THREE.Color(0xf6dcc4)}, uFogNear:{value:60}, uFogFar:{value:380} },
  vertexShader:`
    varying vec3 vW; varying vec3 vN;
    void main(){ vec4 wp=modelMatrix*vec4(position,1.0); vW=wp.xyz;
      vN=normalize(mat3(modelMatrix)*normal);
      gl_Position=projectionMatrix*viewMatrix*wp; }`,
  fragmentShader:`
    uniform vec3 uSunDir,uFogColor; uniform float uFogNear,uFogFar;
    varying vec3 vW; varying vec3 vN;
    float h1(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}
    float n2(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
      return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
    float fbm(vec2 p){float v=0.,a=.5;for(int i=0;i<4;i++){v+=a*n2(p);p*=2.03;a*=.5;}return v;}
    void main(){
      vec3 N=normalize(vN), V=normalize(cameraPosition-vW);
      float ndl=max(dot(N,uSunDir),0.);
      vec3 rock=mix(vec3(.16,.19,.24),vec3(.36,.37,.42),ndl);
      rock*=.8+.2*max(N.y,0.);
      float m=fbm(vW.xz*.05+vec2(3.,1.));
      float snow=smoothstep(29.5+m*3.5-2.6, 29.5+m*3.5+2.6, vW.y);
      vec3 sCol=mix(vec3(.78,.84,.9),vec3(1.,.99,.97),ndl*.8+max(N.y,0.)*.2);
      vec3 col=mix(rock,sCol,clamp(snow,0.,1.));
      float f=smoothstep(uFogNear,uFogFar,length(cameraPosition-vW));
      gl_FragColor=vec4(mix(col,uFogColor,f),1.);
    }`
});
const fuji=new THREE.Mesh(fujiGeo,fujiMat);
fuji.position.set(-8,0,-152); fuji.scale.setScalar(1.55);
scene.add(fuji);

/* distant hills */
const hillMat=new THREE.MeshStandardMaterial({color:0x7d93a4, roughness:1, fog:true});
[[ -55,-96, 34,11],[ 48,-104, 28,9],[ 95,-88, 22,7]].forEach(([hx,hz,r,h])=>{
  const m=new THREE.Mesh(new THREE.ConeGeometry(r,h,24),hillMat);
  m.position.set(hx,h*.35,hz); scene.add(m);
});

/* ---------------- clouds & birds ---------------- */
const cloudMat=new THREE.MeshStandardMaterial({color:0xfff1e8, emissive:0xffd9c0, emissiveIntensity:.3, roughness:1, flatShading:true});
const clouds=[];
for(let i=0;i<6;i++){
  const c=new THREE.Group();
  const n=4+Math.floor(rand()*3);
  for(let j=0;j<n;j++){
    const s=rr(2.5,5);
    const m=new THREE.Mesh(new THREE.IcosahedronGeometry(s,1),cloudMat);
    m.position.set(rr(-6,6), rr(-.8,.8)*s*.3, rr(-4,4));
    m.scale.y=.45; c.add(m); }
  c.position.set(rr(-120,120), rr(42,68), rr(-128,-45));
  c.userData.spd=rr(.3,.7); scene.add(c); clouds.push(c);
}
const birdMat=new THREE.MeshBasicMaterial({color:0x2e3440, side:THREE.DoubleSide});
const birds=[];
for(let i=0;i<6;i++){
  const b=new THREE.Group();
  const wl=new THREE.PlaneGeometry(1.1,.38); wl.translate(-.55,0,0);
  const wr=lw=>{lw.translate(.55,0,0); return lw;};
  const L=new THREE.Mesh(wl,birdMat), R=new THREE.Mesh(new THREE.PlaneGeometry(1.1,.38).translate(.55,0,0),birdMat);
  b.add(L,R); b.scale.setScalar(rr(.9,1.4));
  b.userData={ph:rand()*7, r:rr(48,62), y:rr(34,44), sp:.05+rand()*.03};
  scene.add(b); birds.push(b);
}

/* ---------------- koi pond: water, rim stones, lily pads, lotus ---------------- */
const WATER_Y=-.14;
const waterMat=new THREE.ShaderMaterial({
  transparent:true, depthWrite:false, side:THREE.DoubleSide,
  uniforms:{ uTime:{value:0}, uSunDir:{value:sunDir},
    uDeep:{value:new THREE.Color(0x0f2e34)}, uShallow:{value:new THREE.Color(0x2c5a58)},
    uSky:{value:new THREE.Color(0xf6d7bd)} },
  vertexShader:`varying vec3 vW; varying vec2 vUv;
    void main(){ vUv=uv; vec4 wp=modelMatrix*vec4(position,1.0); vW=wp.xyz;
      gl_Position=projectionMatrix*viewMatrix*wp; }`,
  fragmentShader:`
    uniform float uTime; uniform vec3 uSunDir,uDeep,uShallow,uSky;
    varying vec3 vW; varying vec2 vUv;
    void main(){
      float t=uTime; vec2 p=vW.xz;
      float h1n=sin(p.x*2.1+t*1.4)*.09+sin((p.x*.7+p.z*1.3)-t*.9)*.11
               +sin((p.x+p.z)*1.9+t*1.15)*.06;
      float dx= cos(p.x*2.1+t*1.4)*.09*2.1+cos((p.x*.7+p.z*1.3)-t*.9)*.11*.7
               +cos((p.x+p.z)*1.9+t*1.15)*.06*1.9;
      float dz= cos((p.x*.7+p.z*1.3)-t*.9)*.11*1.3+cos((p.x+p.z)*1.9+t*1.15)*.06*1.9;
      vec3 N=normalize(vec3(-dx,1.,-dz));
      vec3 V=normalize(cameraPosition-vW);
      float fres=pow(1.-max(dot(N,V),0.),3.);
      float r=length(vUv-.5)*2.;
      vec3 col=mix(uShallow,uDeep,smoothstep(.05,.95,r));
      col=mix(col,uSky,fres*.75);
      vec3 R=reflect(-V,N);
      col+=vec3(1.,.85,.6)*pow(max(dot(R,uSunDir),0.),140.)*1.6;
      gl_FragColor=vec4(col, clamp(.36+fres*.45,.36,.9));
    }`
});
const water=new THREE.Mesh(new THREE.CircleGeometry(1,72).rotateX(-Math.PI/2),waterMat);
water.scale.set(4.6,1,3.4); water.position.set(POND_C.x,WATER_Y,POND_C.y);
scene.add(water);

/* rim stones */
const rockMats=[0x7c807d,0x6a6e6b,0x595f63].map(c=>new THREE.MeshStandardMaterial({color:c,roughness:.95,flatShading:true}));
for(let i=0;i<26;i++){
  const a=i/26*Math.PI*2+rr(-.08,.08), e=1+rr(-.04,.04);
  const rx=Math.cos(a)*4.6*e, rz=Math.sin(a)*3.4*e;
  const s=new THREE.Mesh(new THREE.IcosahedronGeometry(1,0),rockMats[i%3]);
  s.scale.set(rr(.5,.95),rr(.28,.45),rr(.5,.85));
  s.position.set(POND_C.x+rx,WATER_Y+.1,POND_C.y+rz);
  s.rotation.set(rand()*3,rand()*3,rand()*3);
  s.castShadow=s.receiveShadow=true; scene.add(s);
}

/* lily pads + one lotus */
const padMat=new THREE.MeshStandardMaterial({color:0x3f7a44, roughness:.9, side:THREE.DoubleSide});
const pads=[];
[[2.1,-1.5],[2.7,-.8],[-2.2,1.6]].forEach(([ox,oz],i)=>{
  const p=new THREE.Mesh(new THREE.CircleGeometry(.24,14).rotateX(-Math.PI/2),padMat);
  p.position.set(POND_C.x+ox,WATER_Y+.015,POND_C.y+oz);
  p.rotation.z=rand()*7; scene.add(p); pads.push(p);
});
/* lotus flower */
const petalShape=new THREE.Shape();
petalShape.moveTo(0,-.5);
petalShape.bezierCurveTo(.32,-.42,.30,.18,.06,.5);
petalShape.lineTo(0,.44); petalShape.lineTo(-..06+.0,.5);
petalShape.bezierCurveTo(-.30,.18,-.32,-.42,0,-.5);
const lotusGeo=new THREE.ShapeGeometry(petalShape,4).scale(.17,.17,.17);
const lotusMat=new THREE.MeshStandardMaterial({color:0xffc9dd, roughness:.6, side:THREE.DoubleSide, emissive:0x8a2f52, emissiveIntensity:.3});
const lotus=new THREE.Group();
for(let i=0;i<7;i++){
  const m=new THREE.Mesh(lotusGeo,lotusMat);
  m.position.y=.04; m.rotation.x=-.95; 
  m.translateX(.09); m.rotateY(i/7*Math.PI*2+rand()*.3);
  lotus.add(m);
}
const lc=new THREE.Mesh(new THREE.SphereGeometry(.03,8,6),new THREE.MeshStandardMaterial({color:0xffd34d,emissive:0x9a6b1f,emissiveIntensity:.5}));
lc.position.y=.07; lotus.add(lc);
lotus.position.set(POND_C.x-2.2,WATER_Y+.02,POND_C.y+1.6);
scene.add(lotus);

/* ---------------- koi fish ---------------- */
function makeKoi(body, spot){
  const g=new THREE.Group(), inner=new THREE.Group(); g.add(inner);
  const bm=new THREE.MeshStandardMaterial({color:body,roughness:.5,emissive:body,emissiveIntensity:.2});
  const sm=new THREE.MeshStandardMaterial({color:spot,roughness:.5,emissive:spot,emissiveIntensity:.12});
  const bodyM=new THREE.Mesh(new THREE.SphereGeometry(.3,14,12),bm);
  bodyM.scale.set(1.6,.6,.42); inner.add(bodyM);
  const snout=new THREE.Mesh(new THREE.SphereGeometry(.13,10,8),bm);
  snout.position.x=.4; snout.scale.set(1.15,.7,.7); inner.add(snout);
  for(const s of [1,-1]){
    const f=new THREE.Mesh(new THREE.SphereGeometry(.11,8,6),bm);
    f.position.set(.22,-.04,.3*s); f.scale.set(1.4,.25,.7); inner.add(f); }
  for(let i=0;i<3;i++){
    const sp=new THREE.Mesh(new THREE.SphereGeometry(rr(.09,.13),8,6),sm);
    sp.position.set(rr(-.2,.3),rr(.1,.14),rr(-.12,.12)); sp.scale.y=.25; inner.add(sp); }
  const tail=new THREE.Group(); tail.position.x=-.42;
  const cone=new THREE.ConeGeometry(.26,.5,8).rotateZ(Math.PI/2);
  const tm=cone.toNonIndexed();
  const tp=tm.attributes.position;
  for(let i=0;i<tp.count;i++){ if(tp.getX(i)<-.1) tp.setY(i,tp.getY(i)*.16); }
  tm.computeVertexNormals();
  tail.add(new THREE.Mesh(tm,bm)); inner.add(tail);
  g.userData={inner,tail};
  return g;
}
const koiDefs=[ [0xff7a2f,0xfff4ee],[0xfff4ee,0xe8543a],[0xffb84d,0x7c2d1e],[0xff9a4d,0xffffff] ];
const kois=[];
koiDefs.forEach(([b,s],i)=>{
  const k=makeKoi(b,s); scene.add(k);
  kois.push({g:k, cx:POND_C.x+rr(-.6,.6), cz:POND_C.y+rr(-.5,.5),
    a:rr(1.3,2.7), b:0, ph:rand()*7, w:(.18+rand()*.14)*(i%2?1:-1)});
  kois[i].b=kois[i].a*(3.4/4.6)*rr(.85,1);
});

/* ---------------- torii gate ---------------- */
const vermillion=new THREE.MeshStandardMaterial({color:0xc8372c,roughness:.7,metalness:.05});
function makeTorii(){
  const g=new THREE.Group();
  for(const s of [1,-1]){
    const p=new THREE.Mesh(new THREE.CylinderGeometry(.14,.19,3.3,10),vermillion);
    p.position.set(1.5*s,1.65,0); p.rotation.z=-.028*s; p.castShadow=true; g.add(p); }
  const nuki=new THREE.Mesh(new THREE.BoxGeometry(4.0,.17,.13),vermillion);
  nuki.position.y=2.55; nuki.castShadow=true; g.add(nuki);
  const kasagi=new THREE.Mesh(new THREE.BoxGeometry(4.9,.22,.26),vermillion);
  kasagi.position.y=3.08; kasagi.castShadow=true; g.add(kasagi);
  const cap=new THREE.Mesh(new THREE.BoxGeometry(5.15,.12,.34),new THREE.MeshStandardMaterial({color:0x2e2622,roughness:.9}));
  cap.position.y=3.24; g.add(cap);
  for(const s of [1,-1]){ const e=new THREE.Mesh(new THREE.BoxGeometry(.28,.15,.3),new THREE.MeshStandardMaterial({color:0x2e2622,roughness:.9}));
    e.position.set(2.42*s,3.32,0); g.add(e); }
  const shimaki=new THREE.Mesh(new THREE.BoxGeometry(.15,.45,.1),vermillion);
  shimaki.position.y=2.8; g.add(shimaki);
  return g;
}
const torii=makeTorii();
torii.position.set(7,0,3.6); torii.rotation.y=-2.19; scene.add(torii);

/* ---------------- stone lanterns ---------------- */
const stoneMat=new THREE.MeshStandardMaterial({color:0x8d8d85,roughness:.95,flatShading:true});
function makeLantern(s){
  const g=new THREE.Group();
  const base=new THREE.Mesh(new THREE.CylinderGeometry(.42,.5,.2,6),stoneMat); base.position.y=.1;
  const shaft=new THREE.Mesh(new THREE.CylinderGeometry(.13,.17,.8,6),stoneMat); shaft.position.y=.6;
  const box=new THREE.Mesh(new THREE.BoxGeometry(.5,.42,.5),stoneMat); box.position.y=1.32;
  const roof=new THREE.Mesh(new THREE.CylinderGeometry(.09,.72,.36,4),stoneMat); roof.position.y=1.72; roof.rotation.y=Math.PI/4;
  const orb=new THREE.Mesh(new THREE.SphereGeometry(.1,8,6),stoneMat); orb.position.y=1.95;
  g.add(base,shaft,box,roof,orb);
  const winMat=new THREE.MeshStandardMaterial({color:0x3a2c1e,emissive:0xffb46b,emissiveIntensity:2});
  for(let i=0;i<4;i++){
    const w=new THREE.Mesh(new THREE.PlaneGeometry(.17,.2),winMat);
    w.position.set(0,1.32,.253).applyAxisAngle? w.position.set(0,1.32,.253):w;
    w.rotation.y=i*Math.PI/2; g.add(w); }
  const light=new THREE.PointLight(0xffb46b,3,7,2); light.position.y=1.35; g.add(light);
  g.scale.setScalar(s);
  g.userData={winMat,light};
  return g;
}
const lanterns=[];
[[LANTERN_W[0].x,LANTERN_W[0].z,1],[LANTERN_W[1].x,LANTERN_W[1].z,.9]].forEach(([x,z,s])=>{
  const l=makeLantern(s); l.position.set(x,0,z); scene.add(l); lanterns.push(l); });

/* ---------------- stepping stones ---------------- */
const stonePathMat=new THREE.MeshStandardMaterial({color:0x8f9490,roughness:.95});
[ [7.2,3.1],[6.2,3.7],[5.2,4.2],[4.2,4.7],[3.2,5.0],[2.2,5.1],[1.2,4.9],[.2,4.5],[-.9,4.0],[-1.9,3.3]].forEach(([x,z],i)=>{
  const st=new THREE.Mesh(new THREE.CylinderGeometry(rr(.42,.58),rr(.5,.66),.17,9),stonePathMat);
  st.position.set(x+rr(-.08,.08),.05,z+rr(-.08,.08));
  st.rotation.y=rand()*3; st.castShadow=st.receiveShadow=true; scene.add(st);
});

/* ---------------- cherry trees (procedural trunks + blossom canopies) ---------------- */
const barkMat=new THREE.MeshStandardMaterial({color:0x5b4032,roughness:.95});
const trunkGeos=[], tipsAll=[];
function grow(start, dir, len, rBase, depth){
  const end=start.clone().addScaledVector(dir,len);
  const geo=new THREE.CylinderGeometry(rBase*.68,rBase,len,7,1);
  const q=new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0,1,0),dir.clone().normalize());
  const m=new THREE.Matrix4().compose(start.clone().add(end).multiplyScalar(.5),q,new THREE.Vector3(1,1,1));
  geo.applyMatrix4(m); trunkGeos.push(geo);
  if(depth===0){ tipsAll.push({p:end.clone().addScaledVector(dir,len*.25)}); return; }
  const n=depth>=2? 2+Math.floor(rand()*3) : 2+Math.floor(rand()*2);
  for(let i=0;i<n;i++){
    const v=new THREE.Vector3(rand()-.5,rand()-.5,rand()-.5).normalize();
    const perp=new THREE.Vector3().crossVectors(dir,v).normalize();
    if(perp.lengthSq()<.01) perp.set(1,0,0);
    const cd=dir.clone().applyAxisAngle(perp,(rand()-.5)*THREE.MathUtils.degToRad(depth===3?96:72));
    cd.y+=depth===3?.14:.2; cd.normalize();
    grow(end,cd,len*(.68+rand()*.1),rBase*.6,depth-1); }
}
const treePos=[[5,-6],[-8,-7],[3,8]];
const spawnRegions=[], clusterList=[];
for(const [tx,tz] of treePos){
  const x0=tx+rr(-.2,.2), z0=tz+rr(-.2,.2);
  grow(new THREE.Vector3(x0,0,z0), new THREE.Vector3(rr(-.25,.25),1,rr(-.25,.25)).normalize(), rr(1.8,2.2), .34, 3);
  const trunk=new THREE.Mesh(mergeGeometries(trunkGeos,false),barkMat);
  trunk.castShadow=trunk.receiveShadow=true; scene.add(trunk);
  trunkGeos.length=0; tipsAll.length=0;

  // canopy clusters
  for(const tip of tipsAll){
    const c1=new THREE.Vector3(tip.p.x+rr(-.5,.5),tip.p.y+rr(.2,1.4),tip.p.z+rr(-.5,.5));
    clusterList.push({p:c1,s:rr(.8,1.5)});
    if(rand()<.7) clusterList.push({p:new THREE.Vector3(tip.p.x+rr(-.9,.9),tip.p.y+rr(0,1),tip.p.z+rr(-.9,.9)),s:rr(.6,1.0)}); }
  const center=clusterList.reduce((a,c)=>a.add(c.p),new THREE.Vector3()).divideScalar(clusterList.length);
  spawnRegions.push({x:center.x,z:center.z,y:center.y});
}
const canopy=new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1,1),
  new THREE.MeshStandardMaterial({roughness:.85,flatShading:true}),clusterList.length);
{ const d=new THREE.Object3D(), col=new THREE.Color();
  clusterList.forEach((c,i)=>{
    d.position.copy(c.p); d.rotation.set(rand()*3,rand()*3,rand()*3);
    d.scale.setScalar(c.s*rr(.85,1.1)); d.updateMatrix();
    canopy.setMatrixAt(i,d.matrix);
    col.setHSL(rr(.9,.96), rr(.42,.58), rr(.7,.82)); canopy.setColorAt(i,col); });
  canopy.instanceColor.needsUpdate=true; canopy.castShadow=true; scene.add(canopy);
}
/* blossom sparkle points */
{ const pts=[];
  for(const c of clusterList) for(let i=0,n=3+Math.floor(rand()*3);i<n;i++){
    const v=new THREE.Vector3(rand()-.5,rand()-.5,rand()-.5).normalize().multiplyScalar(c.s*.8*rand());
    pts.push(c.p.x+v.x,c.p.y+v.y+.2,c.p.z+v.z); }
  const pg=new THREE.BufferGeometry();
  pg.setAttribute('position',new THREE.Float32BufferAttribute(pts,3));
  scene.add(new THREE.Points(pg,new THREE.PointsMaterial({color:0xffe4ef,size:.16,transparent:true,opacity:.85,depthWrite:false,blending:THREE.AdditiveBlending})));
}

/* ---------------- falling sakura petals (instanced, recycled) ---------------- */
const PETALS=320;
const petalGeo=new THREE.ShapeGeometry(petalShape,4).scale(.17,.17,.17);
const petalMat=new THREE.MeshStandardMaterial({color:0xffffff,roughness:.9,side:THREE.DoubleSide,emissive:0xff5f8a,emissiveIntensity:.06});
const petals=new THREE.InstancedMesh(petalGeo,petalMat,PETALS);
scene.add(petals);
{ const col=new THREE.Color();
  for(let i=0;i<PETALS;i++){ col.setHSL(rr(.9,.97),rr(.45,.62),rr(.8,.9)); petals.setColorAt(i,col); }
  petals.instanceColor.needsUpdate=true;
}
const P=[];
function respawnPetal(p){
  const r=spawnRegions[Math.floor(rand()*spawnRegions.length)];
  p.x=r.x+ (rand()-.5)*4.6; p.z=r.z+(rand()-.5)*4.6; p.y=r.y+rr(-1,2);
  p.fall=rr(.35,.7); p.ph=rand()*7; p.fr=rr(.8,1.6);
  p.rx=rr(0,6.3); p.ry=rr(0,6.3); p.rz=rr(0,6.3);
  p.sx=rr(1,4); p.sy=rr(1,4); p.sz=rr(1,4);
  p.state=0; p.life=0;
}
for(let i=0;i<PETALS;i++){ const o={}; respawnPetal(o); o.y=rr(.3,o.y); P.push(o); }

function windAt(t){ return { x:1.1+.8*Math.sin(t*.35)+.4*Math.sin(t*.9+2), z:.35*Math.sin(t*.23+1) }; }
const dummy=new THREE.Object3D();
function updatePetals(dt,t){
  const w=windAt(t);
  for(let i=0;i<PETALS;i++){
    const p=P[i];
    if(p.state===1){ // floating on pond
      p.life+=dt; p.x+=w.x*.12*dt; p.z+=(w.z*.1)+Math.sin(t+p.ph)*.05*dt; p.y=WATER_Y+.03;
      p.rx+=p.sx*.4*dt; 
      if(p.life>rr(6,9)||((p.x-POND_C.x)/4.6)**2+((p.z-POND_C.y)/3.4)>1) respawnPetal(p);
    } else {
      p.x+=(w.x+p.flut)*dt; p.z+=w.z*dt + Math.cos(t*p.fr+p.ph)*.5*dt; p.y-=p.fall*dt;
      p.rx+=p.sx*dt; p.ry+=p.sy*dt; p.rz+=p.sz*dt;
      if(p.y<.12){
        const inPond=((p.x-POND_C.x)/4.6)**2+((p.z-POND_C.y)/3.4)<1 && Math.abs(p.y-WATER_Y)<.5;
        if(inPond && rand()<.7){ p.state=1; p.life=0; }
        else respawnPetal(p);
      }
      if(Math.abs(p.x)>28||Math.abs(p.z)>28) respawnPetal(p);
    }
    p.flut=Math.sin(t*p.fr+p.ph)*.6;
    dummy.position.set(p.x,p.y,p.z);
    dummy.rotation.set(p.rx,p.ry,p.rz);
    dummy.updateMatrix(); petals.setMatrixAt(i,dummy.matrix);
  }
  petals.instanceMatrix.needsUpdate=true;
}

/* ---------------- wooden arched bridge over the pond ---------------- */
(function buildBridge(){
  const A=new THREE.Vector3(-10.2,0,POND_C.y), B=new THREE.Vector3(-.8,0,POND_C.y);
  const arc=t=>{ const p=A.clone().lerp(B,t); p.y=1.45*Math.sin(Math.PI*t); return p; };
  const woodMat=new THREE.MeshStandardMaterial({color:0xa97c50,roughness:.85});
  const darkWood=new THREE.MeshStandardMaterial({color:0x6e4a2f,roughness:.9});
  const N=16, planks=[], posts=[];
  for(let i=0;i<=N;i++){
    const t=i/N, p=arc(t);
    const T=A.clone().lerp(B,t); T.y=1.45*Math.PI*Math.cos(Math.PI*t)/(B.x-A.x)*(B.x-A.x)/ (B.x-A.x) || 0; // placeholder
    const ty=1.45*Math.PI*Math.cos(Math.PI*t), tx=B.x-A.x;
    const ang=Math.atan2(ty,tx);
    const plank=new THREE.Mesh(new THREE.BoxGeometry(.62,.07,1.5),woodMat);
    plank.position.copy(p).addScaledVector? plank.position.copy(p):plank; 
    plank.position.y+=.035; plank.rotation.z=ang; plank.castShadow=true; scene.add(plank); planks.push(plank);
    if(i%2===1){ for(const s of [1,-1]){
      const post=new THREE.Mesh(new THREE.BoxGeometry(.09,.62,.09),darkWood);
      post.position.set(p.x, p.y+.34, POND_C.y+s*.68); post.rotation.z=ang; post.castShadow=true; scene.add(post); } }
  }
  const railPts=[]; 
  for(let i=0;i<=24;i++){ const t=i/24,p=arc(t);
    const ty=1.45*Math.PI*Math.cos(Math.PI*t), tx=B.x-A.x, ang=Math.atan2(ty,tx);
    railPts.push(new THREE.Vector3(p.x - Math.sin(ang)*.0 , p.y+.62, POND_C.y+(i%2? 0:0)));
    railPts[railPts.length-1].x=p.x; railPts[railPts.length-1].y=p.y+.62; }
  for(const s of [1,-1]){
    const pts=railPts.map(p=>new THREE.Vector3(p.x,p.y,POND_C.y+s*.68));
    const curve=new THREE.CatmullRomCurve3(pts);
    const rail=new THREE.Mesh(new THREE.TubeGeometry(curve,40,.05,8),darkWood);
    rail.castShadow=true; scene.add(rail);
  }
})();

/* ---------------- decorative rocks ---------------- */
[[1.6,7.4,1],[-2.9,-3.6,.9],[6.8,-2.2,1.1]].forEach(([x,z,s])=>{
  const r=new THREE.Mesh(new THREE.IcosahedronGeometry(1,0),rockMats[Math.floor(rand()*3)]);
  r.scale.set(rr(.7,1)*s,rr(.4,.6)*s,rr(.7,1)*s);
  r.position.set(x,.2*s,z); r.rotation.set(rand(),rand(),rand());
  r.castShadow=r.receiveShadow=true; scene.add(r);
});

/* ---------------- animation loop ---------------- */
const clock=new THREE.Clock();
function animate(){
  requestAnimationFrame(animate);
  const dt=Math.min(clock.getDelta(),.06), t=clock.elapsedTime;

  updatePetals(dt,t);

  for(const k of kois){
    const ph=k.ph+t*k.w;
    k.g.position.set(k.cx+Math.cos(ph)*k.a, -.42+.05*Math.sin(t*1.3+k.ph), k.cz+Math.sin(ph)*k.b);
    const vx=-Math.sin(ph)*k.a*k.w, vz=Math.cos(ph)*k.b*k.w;
    k.g.rotation.y=Math.atan2(-vz,vx);
    k.g.userData.inner.rotation.z=Math.sin(t*2+k.ph)*.09;
    k.g.userData.tail.rotation.y=Math.sin(t*7+k.ph)*.55;
  }

  waterMat.uniforms.uTime.value=t;
  lotus.rotation.y+=dt*.15;
  pads.forEach((p,i)=>{ p.position.y=WATER_Y+.015+Math.sin(t*.8+i)*.004; });

  lanterns.forEach((l,i)=>{
    const f=2+ .6*Math.sin(t*7+i*3)+.3*Math.sin(t*13.7+i);
    l.userData.winMat.emissiveIntensity=f;
    l.userData.light.intensity=f*1.4; });

  clouds.forEach(c=>{ c.position.x+=c.userData.spd*dt; if(c.position.x>150) c.position.x=-150; });
  birds.forEach(b=>{
    const u=b.userData, a=t*u.sp+u.ph;
    b.position.set(Math.cos(a)*u.r, u.y+Math.sin(t*.7+u.ph)*.8, -20+Math.sin(a)*u.r);
    const ha=a+ (u.sp>0? Math.PI/2 : -Math.PI/2);
    b.rotation.y=ha; 
    const f=Math.sin(t*9+u.ph)*.5+.4;
    b.children[0].rotation.z=f; b.children[1].rotation.z=-f; });

  // slow automatic camera orbit
  const a=t*.07+.8, rad=20+1.6*Math.sin(t*.05);
  camera.position.set(Math.sin(a)*rad, 6.4+1.3*Math.sin(t*.09+1), Math.cos(a)*rad);
  camera.lookAt(-.6,1.4,-.4);

  renderer.render(scene,camera);
}
animate();

/* ---------------- resize ---------------- */
addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});
</script>
</body>
</html>
```