```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Sakura Garden · 桜の庭</title>
<style>
  html,body{margin:0;height:100%;overflow:hidden;background:#e9d3c6;}
  canvas{display:block;opacity:0;animation:fadein 2.4s ease .15s forwards}
  @keyframes fadein{to{opacity:1}}
  #vignette{position:fixed;inset:0;z-index:2;pointer-events:none;
    background:radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(46,28,54,.30) 100%);}
  #ui{position:fixed;left:26px;bottom:20px;z-index:3;pointer-events:none;color:#fff;mix-blend-mode:screen}
  #ui h1{margin:0;font-family:"Hiragino Mincho ProN","Yu Mincho",Georgia,serif;font-weight:500;font-size:clamp(19px,2.6vw,27px);letter-spacing:.34em;text-shadow:0 1px 12px rgba(80,30,60,.35)}
  #ui p{margin:5px 0 0 2px;font-family:Georgia,serif;font-size:10.5px;letter-spacing:.42em;text-transform:uppercase;opacity:.78}
</style>
<script type="importmap">{"imports":{"three":"https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js","three/addons/":"https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/"}}</script>
</head>
<body>
<div id="vignette"></div>
<div id="ui"><h1>桜の庭</h1><p>a quiet spring morning · 春の朝</p></div>

<script type="module">
import * as THREE from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

/* ---------- deterministic rng ---------- */
function mulberry32(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const rng = mulberry32(20240406);

/* ---------- renderer / scene / camera ---------- */
const renderer = new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(window.devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.toneMapping = THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure = 1.05;
document.body.appendChild(renderer.domElement);

const scene = new THREE.Scene();
scene.fog = new THREE.Fog(0xe9d3c6, 70, 280);

const camera = new THREE.PerspectiveCamera(55, innerWidth/innerHeight, 0.1, 900);

/* ---------- procedural canvas textures ---------- */
function makeCanvas(w,h){const c=document.createElement('canvas');c.width=w;c.height=h;return [c,c.getContext('2d')];}
function ctex(c,{repeat=null,srgb=true}={}){
  const t=new THREE.CanvasTexture(c);
  if(srgb) t.colorSpace=THREE.SRGBColorSpace;
  if(repeat){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(repeat[0],repeat[1]);}
  return t;
}

/* grass */
const [gc,gx]=makeCanvas(256,256);
gx.fillStyle='#8ea86a';gx.fillRect(0,0,256,256);
for(let i=0;i<1600;i++){gx.fillStyle=rng()<.5?'rgba(94,130,70,.16)':'rgba(190,214,150,.14)';gx.fillRect(rng()*256,rng()*256,1+rng()*2,1+rng()*2);}
for(let i=0;i<18;i++){gx.fillStyle='rgba(70,105,60,.10)';gx.beginPath();gx.ellipse(rng()*256,rng()*256,14+rng()*30,10+rng()*22,rng()*3,0,7);gx.fill();}
const grassTex=ctex(gc,{repeat:[13,13]});

/* raked gravel — straight + concentric */
function gravelCanvas(mode){
  const [c,x]=makeCanvas(512,512);
  x.fillStyle='#e9e2d3';x.fillRect(0,0,512,512);
  for(let i=0;i<700;i++){x.fillStyle='rgba(148,136,110,.20)';x.beginPath();x.arc(rng()*512,rng()*512,.8+rng()*1.6,0,7);x.fill();}
  x.strokeStyle='#cfc6b2';x.lineWidth=3;
  if(mode==='lines'){for(let y=14;y<512;y+=24){x.beginPath();x.moveTo(0,y+Math.sin(y*.3)*2);x.lineTo(512,y-Math.sin(y*.3)*2);x.stroke();}}
  else{for(let r=18;r<370;r+=26){x.lineWidth=r%78===18?4:3;x.beginPath();x.arc(256,256,r,0,7);x.stroke();}}
  return ctex(c);
}
const gravelLinesTex = gravelCanvas('lines');
const gravelRingTex  = gravelCanvas('rings');

/* petal sprite (instanced planes) */
const [pc,pxc]=makeCanvas(128,128);
{ pxc.translate(64,70);pxc.scale(1,.78);
  const g=pxc.createRadialGradient(0,-8,4,0,0,58);
  g.addColorStop(0,'#fff3f7');g.addColorStop(.55,'rgba(255,209,226,.95)');g.addColorStop(1,'rgba(250,170,200,0)');
  pxc.fillStyle=g;pxc.beginPath();pxc.arc(0,0,58,0,7);pxc.fill(); }
const petalTex = ctex(pc);

/* blossom dot (points) */
const [bc,bx]=makeCanvas(64,64);
{ const g=bx.createRadialGradient(32,32,1,32,32,30);
  g.addColorStop(0,'#fff');g.addColorStop(.5,'rgba(255,224,238,.9)');g.addColorStop(1,'rgba(255,200,226,0)');
  bx.fillStyle=g;bx.fillRect(0,0,64,64); }
const blossomTex = ctex(bc);

/* koi patterns */
function koiCanvas(base,blobs,n){
  const [c,x]=makeCanvas(128,128);
  x.fillStyle=base;x.fillRect(0,0,128,128);
  for(let i=0;i<n;i++){x.save();x.translate(rng()*128,rng()*128);x.rotate(rng()*6.3);
    const g=x.createRadialGradient(0,0,2,0,0,20+rng()*22);g.addColorStop(0,blobs[i%blobs.length]);g.addColorStop(1,'rgba(0,0,0,0)');
    x.fillStyle=g;x.beginPath();x.ellipse(0,0,16+rng()*24,10+rng()*18,0,0,7);x.fill();x.restore();}
  return ctex(c);
}
const koiTexA=koiCanvas('#f5efe3',['#d95a1b','#c33e14'],6);
const koiTexB=koiCanvas('#ef8a2a',['#fff3e0','#7e2410'],4);
const koiTexC=kioSafe();
function kioSafe(){return ctex((()=>{const [c,x]=makeCanvas(128,128);x.fillStyle='#f6c04b';x.fillRect(0,0,128,128);
  for(let i=0;i<5;i++){x.save();x.translate(rng()*128,rng()*128);const g=x.createRadialGradient(0,0,2,0,0,26);g.addColorStop(0,'rgba(122,74,10,.8)');g.addColorStop(1,'rgba(122,74,10,0)');x.fillStyle=g;x.beginPath();x.ellipse(0,0,20+rng()*20,14+rng()*16,rng()*3,0,7);x.fill();x.restore();}return c;})());}
const finTex = ctex((()=>{const [c,x]=makeCanvas(64,64);const g=x.createRadialGradient(8,52,2,8,52,58);g.addColorStop(0,'rgba(255,235,215,.95)');g.addColorStop(.7,'rgba(255,196,170,.45)');g.addColorStop(1,'rgba(255,180,160,0)');x.fillStyle=g;x.beginPath();x.moveTo(8,52);x.arc(8,52,56,-Math.PI/2,Math.PI*0.95);x.closePath();x.fill();return c;})());

/* ---------- sky dome ---------- */
const sunDir = new THREE.Vector3(-0.42,0.55,-0.72).normalize();
scene.add(new THREE.Mesh(
  new THREE.SphereGeometry(480,32,16),
  new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,
    uniforms:{uSun:{value:sunDir}},
    vertexShader:`varying vec3 vP;void main(){vP=position;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
    fragmentShader:`uniform vec3 uSun;varying vec3 vP;
      void main(){vec3 d=normalize(vP);float h=d.y;
        vec3 zen=vec3(.36,.55,.78),mid=vec3(.80,.87,.92),hor=vec3(1.,.87,.74),sunk=vec3(.72,.62,.58);
        vec3 col=mix(hor,mid,smoothstep(0.,.22,h));col=mix(col,zen,smoothstep(.18,.7,h));
        col=mix(sunk,col,smoothstep(-.12,.02,h));
        float s=max(dot(d,uSun),0.);
        col+=vec3(1.,.92,.78)*(pow(s,600.)*1.6+pow(s,14.)*.22);
        gl_FragColor=vec4(col,1.);}`})));

/* ---------- lights ---------- */
scene.add(new THREE.HemisphereLight(0xbcd3e6, 0x8a9c72, 0.85));
const sun = new THREE.DirectionalLight(0xffdcb0, 2.6);
sun.position.copy(sunDir).multiplyScalar(90);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-38,right:38,top:38,bottom:-38,near:15,far:260});
sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.02;
scene.add(sun, sun.target);

/* ---------- ground + raked gravel beds ---------- */
const ground=new THREE.Mesh(new THREE.CircleGeometry(130,72),new THREE.MeshStandardMaterial({map:grassTex,roughness:1}));
ground.rotation.x=-Math.PI/2; ground.receiveShadow=true; scene.add(ground);

function slab(w,h,tex,y=0.045){const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),new THREE.MeshStandardMaterial({map:tex,roughness:.95}));m.rotation.x=-Math.PI/2;m.position.y=y;m.receiveShadow=true;return m;}
const ringBed=slab(7.6,7.6,gravelRingTex);ringBed.position.set(-1.0,0.045,3.2);scene.add(ringBed);
const lineBed=slab(6.8,3.2,gravelLinesTex);lineBed.position.set(-9.6,0.04,7.0);lineBed.rotation.z=Math.PI/4;scene.add(lineBed);

/* ---------- materials shared ---------- */
const matTrunk=new THREE.MeshStandardMaterial({color:0x5c4438,roughness:.92});
const matStone=new THREE.MeshStandardMaterial({color:0xa9a49b,roughness:.95});
const matWood =new THREE.MeshStandardMaterial({color:0x9a6a45,roughness:.8});
const matWoodD=new THREE.MeshStandardMaterial({color:0x7c5233,roughness:.85});
const matTorii=new THREE.MeshStandardMaterial({color:0xc8432f,roughness:.6,metalness:.05});
const matBlack=new THREE.MeshStandardMaterial({color:0x2b2a2e,roughness:.7});

/* ---------- sakura trees (procedural branching) ---------- */
const UP=new THREE.Vector3(0,1,0);
function buildTree(seed,size){
  const r=mulberry32(seed), geos=[], tips=[];
  function branch(p,dir,len,rad,d){
    const e=p.clone().addScaledVector(dir,len);
    const g=new THREE.CylinderGeometry(Math.max(.05,rad*.62),rad,len,6);
    g.translate(0,len/2,0);
    g.applyQuaternion(new THREE.Quaternion().setFromUnitVectors(UP,dir));
    g.translate(p.x,p.y,p.z);
    geos.push(g);
    if(d<=1){tips.push({p:e.clone(),r:rad});return;}
    const n=2+(r()<.6?1:0);
    for(let i=0;i<n;i++){
      let nd=new THREE.Vector3(r()-.5,r()-.5,r()-.5).normalize();
      if(nd.y<.1)nd.y=.1; nd.lerp(dir,.42+(r()*.18)).normalize();
      branch(e,nd,len*(.6+r()*.14),rad*.6,d-1);
    }
  }
  const lean=new THREE.Vector3(r()-.5,.0, r()-.5).multiplyScalar(.35);
  branch(new THREE.Vector3(0,.12,0), new THREE.Vector3(lean.x,1,lean.y).normalize(), 2.4*size, .34*size, 5);

  const trunk=new THREE.Mesh(mergeGeometries(geos,false),matTrunk);
  trunk.castShadow=true;trunk.receiveShadow=true;

  /* canopy blobs */
  const cg=[];
  for(const t of tips){const n=1+(r()<.5?1:0);for(let i=0;i<n;i++){
    const b=new THREE.IcosahedronGeometry(1,0), s=(1.3+r()*1.2)*size*(t.r/.34);
    b.scale(s,s*.82,s);
    b.translate(t.p.x+(r()-.5)*1.6*size,t.p.y+(r()-.5)*1.2*size,t.p.z+(r()-.5)*1.6*size);
    cg.push(b);}}
  const canopy=new THREE.Mesh(mergeGeometries(cg,false),new THREE.MeshStandardMaterial({color:new THREE.Color().setHSL(.93+r()*.04,.55,.78),roughness:.9,flatShading:true}));
  canopy.castShadow=true;canopy.receiveShadow=true;

  /* blossom sparkle points */
  const N=620,pos=new Float32Array(N*3);
  for(let i=0;i<N;i++){const t=tips[(r()*tips.length)|0];
    pos[i*3]=t.p.x+(r()+r()-1)*2.4*size;pos[i*3+1]=t.p.y+(r()+r()-1)*1.8*size;pos[i*3+2]=t.p.z+(r()+r()-1)*2.4*size;}
  const bg=new THREE.BufferGeometry();bg.setAttribute('position',new THREE.BufferAttribute(pos,3));
  const blossoms=new THREE.Points(bg,new THREE.PointsMaterial({size:.34,map:blossomTex,transparent:true,opacity:.95,depthWrite:false}));

  const group=new THREE.Group(), crown=new THREE.Group();
  crown.add(canopy,blossoms);group.add(trunk,crown);
  return {group,crown,tips,size};
}
const trees=[];
function plantTree(x,z,seed,s){const t=buildTree(seed,s);t.group.position.set(x,0,z);scene.add(t.group);trees.push(t);}
plantTree(-4.5,-7.5,11,1.25);
plantTree( 13.5, 4.5,23,1.10);
plantTree( -9.5,-3.5,37,1.00);
plantTree(  5.5, 7.5,53,0.72);

/* ---------- Mount Fuji + distant ridges ---------- */
{
  const g=new THREE.ConeGeometry(58,46,96,1), p=g.attributes.position;
  const col=[], rockHi=new THREE.Color(0x9db0c6), rockLo=new THREE.Color(0x7488a2), snow=new THREE.Color(0xf3f9ff);
  for(let i=0;i<p.count;i++){const y=p.getY(i)+23;let c;
    if(y>15.5+Math.sin(p.getX(i)*.6+p.getZ(z=>p.getZ(i))*.55)*.8) c=snow.clone().lerp(rockHi,.15);
    else c=rockLo.clone().lerp(rockHi,y/23);
    col.push(c.r,c.g,c.b);}
  g.setAttribute('color',new THREE.Float32BufferAttribute(col,3));
  const fuji=new THREE.Mesh(g,new THREE.MeshLambertMaterial({vertexColors:true}));
  fuji.position.set(-18,-4.5,-175);scene.add(fuji);
  const ridge=(x,z,s)=>{const m=new THREE.Mesh(new THREE.DodecahedronGeometry(30,0),new THREE.MeshLambertMaterial({color:0xa9b6c8}));m.scale.set(s,.42*s,1.1);m.position.set(x,-2,z);scene.add(m);};
  ridge(-95,-200,2.6);ridge(70,-215,3.1);ridge(150,-160,2.2);
}

/* ---------- koi pond + water ---------- */
const POND=new THREE.Vector2(9,-5), WATER_Y=0.34;
{
  const bed=new THREE.Mesh(new THREE.CircleGeometry(5.25,48),new THREE.MeshStandardMaterial({color:0x1e3a2f,roughness:1}));
  bed.rotation.x=-Math.PI/2;bed.position.set(POND.x,0.01,POND.y);scene.add(bed);

  const water=new THREE.Mesh(new THREE.CircleGeometry(5.2,48),new THREE.ShaderMaterial({
    transparent:true,depthWrite:false,fog:false,
    uniforms:{uTime:{value:0},uSun:{value:sunDir.clone()},uCx:{value:POND.x},uCz:{value:POND.y}},
    vertexShader:`varying vec3 vW;void main(){vec4 wp=modelMatrix*vec4(position,1.);vW=wp.xyz;gl_Position=projectionMatrix*viewMatrix*wp;}`,
    fragmentShader:`uniform float uTime;uniform vec3 uSun;uniform float uCx,uCz;varying vec3 vW;
      void main(){float t=uTime,x=vW.x,z=vW.z;
        float dxh=1.4*cos(x*1.4+t*1.2)*.5+.9*cos((x+z)*.9+t*.6);
        float dzh=1.7*cos(z*1.7-t*.9)*.35+.9*cos((x+z)*.9+t*.6);
        vec3 n=normalize(vec3(-dxh*.2,1.,-dzh*.2));
        vec3 V=normalize(cameraPosition-vW);
        float fr=pow(1.-max(dot(n,V),0.),2.2);
        vec3 deep=vec3(.05,.19,.18),shal=vec3(.22,.46,.40),sky=vec3(.78,.86,.9);
        vec3 col=mix(deep,shal,fr*.9+.15);col=mix(col,sky,fr*.55);
        float d=length(vW.xz-vec2(uCx,uCz));col=mix(col,deep,smoothstep(1.,5.2,d)*.4);
        col+=vec3(1.,.95,.85)*pow(max(dot(reflect(-uSun,n),V),0.),90.)*1.4;
        gl_FragColor=vec4(col,.72+fr*.16);}`}));
  water.rotation.x=-Math.PI/2;water.position.set(POND.x,WATER_Y,POND.y);scene.add(water);

  /* stone rim */
  for(let i=0;i<15;i++){const a=i/15*Math.PI*2+rng()*.3, rad=5.45+rng()*.7;
    const b=new THREE.Mesh(new THREE.IcosahedronGeometry(.5+rng()*.55,0),new THREE.MeshStandardMaterial({color:rng()<.5?0x8d8578:0x7b7369,roughness:.95,flatShading:true}));
    b.position.set(POND.x+Math.cos(a)*rad,(.4+rng()*.2),POND.y+Math.sin(a)*rad);
    b.scale.y=.55;b.rotation.set(rng(),rng()*3,rng());b.castShadow=b.receiveShadow=true;scene.add(b);}
}

/* ---------- koi fish ---------- */
function makeKoi(tex,scale){
  const grp=new THREE.Group();
  const body=new THREE.Mesh(new THREE.SphereGeometry(1,14,10),new THREE.MeshStandardMaterial({map:tex,roughness:.5}));
  body.scale.set(.6,.2,.2);body.castShadow=true;grp.add(body);
  const tailPivot=new THREE.Group();tailPivot.position.x=-.58;
  const finMat=new THREE.MeshBasicMaterial({map:finTex,transparent:true,alphaTest:.3,side:THREE.DoubleSide});
  const tail=new THREE.Mesh(new THREE.PlaneGeometry(.46,.4),finMat);tail.rotation.y=Math.PI/2;tailPivot.add(tail);grp.add(tailPivot);
  for(const s of [1,-1]){const f=new THREE.Mesh(new THREE.PlaneGeometry(.18,.13),finMat.clone());f.material.opacity=.85;
    f.position.set(.26,0,s*.17);f.rotation.y=s*Math.PI/2.6;grp.add(f);}
  for(const s of [1,-1]){const e=new THREE.Mesh(new THREE.SphereGeometry(.034,8,6),new THREE.MeshBasicMaterial({color:0x1a1a1e}));e.position.set(.5,.07,s*.12);grp.add(e);}
  grp.scale.multiplyScalar(scale);
  return {grp,tailPivot};
}
const koiDefs=[{tex:koiTexA,rx:3.1,rz:2.6,sp:.42,ph:0,dir:1,s:1},
               {tex:koiTexB,rx:2.5,rz:3.0,sp:-.33,ph:2.1,dir:-1,s:.9},
               {tex:koiTexC,rx:3.4,rz:2.2,sp:.5, ph:4.2,dir:1,s:.8},
               {tex:kioSafe(),rx:2.0,rz:2.9,sp:-.38,ph:1.2,dir:-1,s:.75},
               {tex:koiTexA,rx:2.8,rz:2.3,sp:.46, ph:5.1,dir:1,s:.85}];
const koi=koiDefs.map(d=>{const k=makeKoi(d.tex,d.s);scene.add(k.grp);return {...d,...k};});

/* ripple rings */
const rings=[];
for(let i=0;i<5;i++){
  const m=new THREE.Mesh(new THREE.RingGeometry(.9,1.05,32),new THREE.MeshBasicMaterial({color:0xdff3ef,transparent:true,opacity:0,side:THREE.DoubleSide}));
  m.rotation.x=-Math.PI/2;m.position.set(POND.x,WATER_Y+.02,POND.y);scene.add(m);rings.push(m);
}

/* ---------- torii gate ---------- */
{
  const g=new THREE.Group();
  for(const s of [1,-1]){
    const p=new THREE.Mesh(new THREE.CylinderGeometry(.15,.2,3.4,10),matTorii);p.position.set(1.5*s,1.7,0);g.add(p);
    const b=new THREE.Mesh(new THREE.CylinderGeometry(.3,.36,.2,10),matStone);b.position.set(1.5*s,.1,0);g.add(b);}
  const nuki=new THREE.Mesh(new THREE.BoxGeometry(3.7,.16,.14),matTorii);nuki.position.y=2.72;g.add(nuki);
  const gaku=new THREE.Mesh(new THREE.BoxGeometry(.13,.55,.1),matTorii);gaku.position.y=3.08;g.add(gaku);
  const kasagi=new THREE.Mesh(new THREE.BoxGeometry(4.6,.2,.26),matTorii);kasagi.position.y=3.42;g.add(kasagi);
  const shimaki=new THREE.Mesh(new THREE.BoxGeometry(4.75,.1,.3),matBlack);shimaki.position.y=3.3;g.add(shimaki);
  g.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
  const tx=-10.5,tz=7.5, bx=2.4,bz=-5;
  g.position.set(tx,0,tz);g.rotation.y=Math.atan2(bx-tx,bz-tz)+Math.PI/2;scene.add(g);
}

/* ---------- stone lanterns (with warm window glow) ---------- */
function makeLantern(s){
  const g=new THREE.Group();
  const parts=[['box',[.5,.16,.5],.08],['cyl',[],.42]];
  const base=new THREE.Mesh(new THREE.BoxGeometry(.5,.16,.5),matStone);base.position.y=.08;g.add(base);
  const shaft=new THREE.Mesh(new THREE.CylinderGeometry(.09,.13,.7,8),matStone);shaft.position.y=.52;g.add(shaft);
  const box=new THREE.Mesh(new THREE.BoxGeometry(.46,.42,.46),matStone);box.position.y=1.05;g.add(box);
  for(let i=0;i<4;i++){const w=new THREE.Mesh(new THREE.PlaneGeometry(.2,.3),new THREE.MeshBasicMaterial({color:0xffd9a8}));
    const a=i*Math.PI/2;w.position.set(Math.sin(a)*.235,1.05,Math.cos(a)*.235);w.rotation.y=a;g.add(w);}
  const roof=new THREE.Mesh(new THREE.ConeGeometry(.46,.3,4),matStone);roof.position.y=1.4;roof.rotation.y=Math.PI/4;g.add(roof);
  const fin=new THREE.Mesh(new THREE.SphereGeometry(.08,8,6),matStone);fin.position.y=1.58;g.add(fin);
  g.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
  g.scale.setScalar(s);return g;
}
const l1=makeLantern(1.7);l1.position.set(-1,0,3.2);scene.add(l1);
const l2=makeLantern(1.0);l2.position.set(-9.4,0,4.9);scene.add(l2);
const l3=makeLantern(.85);l3.position.set(15.6,0,-7.8);scene.add(l3);

/* ---------- wooden arched bridge ---------- */
{
  const g=new THREE.Group(),x0=2.4,x1=15.6,S=x1-x0,H=1.4,zc=-5,N=15;
  for(let i=0;i<=N;i++){const t=i/N, x=x0+S*t, y=.3+4*H*t*(1-t), slope=Math.atan(4*H*(1-2t)/(S/N));
    const plank=new THREE.Mesh(new THREE.BoxGeometry(S/N+.06,.07,2.0), i%2?matWood:matWoodD);
    plank.position.set(x,y,zc);plank.rotation.z=slope;g.add(plank);
    if(i%3===0){for(const s of [1,-1]){const post=new THREE.Mesh(new THREE.BoxGeometry(.09,.6,.09),matWoodD);post.position.set(x,y+.32,zc+s*.95);post.rotation.z=slope;g.add(post);}
      for(const s of [1,-1]){const rail=new THREE.Mesh(new THREE.BoxGeometry(S/N*3.05,.09,.1),matTorii.clone? matWoodD:matWoodD);rail.position.set(x,y+.62,zc+s*.95);rail.rotation.z=slope;g.add(rail);}
    }}
  for(const x of [x0,x1]){const sup=new THREE.Mesh(new THREE.CylinderGeometry(.42,.5,.3,8),matStone);sup.position.set(x,.15,zc);g.add(sup);}
  g.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
  scene.add(g);
}

/* ---------- stepping stones (bezier path) ---------- */
{
  const P0=new THREE.Vector2(-8.6,5.4),P1=new THREE.Vector2(-7.5,-.5),P2=new THREE.Vector2(1.9,-4.3);
  for(let i=0;i<7;i++){const t=.06+i*.15,it=1-t;
    const x=it*it*P0.x+2*t*it*P1.x+t*t*P2.x, z=it*it*P0.z+2*t*it*P1.z+t*t*P2.z;
    const s=new THREE.Mesh(new THREE.CylinderGeometry(.48+rng()*.16,.55+rng()*.16,.16,7),new THREE.MeshStandardMaterial({color:new THREE.Color().setHSL(.23,.12,.42+rng()*.08),roughness:.95}));
    s.scale.set(1.25,.9,1);s.position.set(x+(rng()-.5)*.3,.09,z+(rng()-.5)*.3);s.rotation.y=rng()*3;s.receiveShadow=true;scene.add(s);}
  for(let i=0;i<4;i++){const t=.1+i*.26,it=1-t,off=new THREE.Vector2(-1.1,-.7);
    const x=it*it*P0.x+2*t*it*P1.x+t*t*P2.x+off.x, z=it*it*P0.z+2*t*it*P1.z+t*t*P2.z+off.y;
    const s=new THREE.Mesh(new THREE.CylinderGeometry(.4,.48,.15,7),new THREE.MeshStandardMaterial({color:0x8f9683,roughness:.95}));
    s.scale.set(1.2,.9,1);s.position.set(x,.09,z);s.rotation.y=rng()*3;s.receiveShadow=true;scene.add(s);}
}

/* ---------- falling sakura petals (instanced, recycled) ---------- */
const PETALS=260;
const petalMesh=new THREE.InstancedMesh(new THREE.PlaneGeometry(.17,.14),
  new THREE.MeshLambertMaterial({map:petalTex,transparent:true,alphaTest:.4,side:THREE.DoubleSide}),PETALS);
petalMesh.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
const petalData=[];
{
  const c=new THREE.Color();
  for(let i=0;i<PETALS;i++){
    petalData.push({p:new THREE.Vector3(),v:new THREE.Vector3(),ph:rng()*9,sp:.8+rng()*.9,s:.75+rng()*.6,fall:.8+rng()*.7});
    c.setHSL(.94,.62,.72+rng()*.1);petalMesh.setColorAt(i,c);}
  petalMesh.instanceColor.needsUpdate=true;
}
scene.add(petalMesh);
const spawnCenters=trees.map(t=>{const m=new THREE.Vector3();t.crown.getWorldPosition(m);return {c:m,r:2.6*t.size};});
function respawnPetal(d){
  const s=spawnCenters[(rng()*spawnCenters.length)|0];
  d.p.set(s.c.x+(rng()+rng()-1)*s.r, s.c.y+rng()*s.r*.8, s.c.z+(rng()+rng()-1)*s.r);
  d.v.set(0,-.3,rng()-.5);}
petalData.forEach(respawnPetal);
const dummy=new THREE.Object3D();

/* ---------- drifting pollen motes (ambient life) ---------- */
{
  const N=140,pos=new Float32Array(N*3);
  for(let i=0;i<N;i++)pos.set([rng()*36-18, .5+rng()*7, rng()*36-18],i*3);
  const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(pos,3));
  var motes=new THREE.Points(g,new THREE.PointsMaterial({size:.09,map:blossomTex,color:0xfff2c8,transparent:true,opacity:.55,blending:THREE.AdditiveBlending,depthWrite:false}));
  scene.add(motes);
}

/* ---------- animation loop (auto camera orbit) ---------- */
const clock=new THREE.Clock();
let T=0;

function animate(){
  requestAnimationFrame(animate);
  const dt=Math.min(clock.getDelta(),.05);T+=dt;

  /* petals */
  const gxw=1.3+Math.sin(T*.42)*.9, gz=Math.sin(T*.27)*.6;
  for(let i=0;i<PETALS;i++){const d=petalData[i];
    d.p.x+=(gxw*d.sp*.8+Math.sin(T*d.sp*2+d.ph)*1.1)*dt;
    d.p.z+=(gz*d.sp*.8+Math.cos(T*d.sp*1.7+d.ph)*1.1)*dt;
    d.p.y-=d.fall*dt*(0.8+.4*Math.sin(T+d.ph));
    if(d.p.y<.06||Math.abs(d.p.x)>52||Math.abs(d.p.z)>52)respawnPetal(d);
    dummy.position.copy(d.p);
    dummy.rotation.set(Math.sin(T*d.sp*3+d.ph)*1.2, T*.7+d.ph, Math.cos(T*d.sp*2.4+d.ph)*1.2);
    dummy.scale.setScalar(d.s);dummy.updateMatrix();
    petalMesh.setMatrixAt(i,dummy.matrix);}
  petalMesh.instanceMatrix.needsUpdate=true;

  /* canopy sway */
  for(let i=0;i<trees.length;i++){const c=trees[i].crown,p=i*1.7;
    c.rotation.z=Math.sin(T*.7+p)*.02;c.rotation.x=Math.cos(T*.53+p)*.02;}

  motes.rotation.y=T*.02;motes.position.y=Math.sin(T*.4)*.4;

  /* koi */
  for(let i=0;i<koi.length;i++){const k=koi[i],a=k.ph+T*k.sp;
    const x=POND.x+Math.cos(a)*k.rx, z=POND.y+Math.sin(a)*k.rz;
    const vx=-Math.sin(a)*k.sp*Math.sign(k.sp), vz=Math.cos(a)*k.sp*Math.sign(k.sp);
    k.grp.position.set(x,.16+Math.sin(T*2+i)*.03,z);
    k.grp.rotation.y=Math.atan2(-vz,vx);
    k.tailPivot.rotation.x=Math.sin(T*7+k.ph*4)*.5;
    const rr=rings[i],ph=(T*.8+i/5)%1;
    rr.position.set(x,WATER_Y+.02,z);rr.scale.setScalar(.3+ph*2.1);rr.material.opacity=(1-ph)*.3;}

  /* water time */
  scene.traverse(o=>{if(o.material&&o.material.uniforms&&o.material.uniforms.uTime)o.material.uniforms.uTime.value=T;});

  /* slow auto orbit camera */
  const ang=T*.055, rad=24+Math.sin(T*.13)*2;
  camera.position.set(1.5+Math.cos(ang)*rad, 7.6+Math.sin(T*.21)*1.5, -1+Math.sin(ang)*rad*.92);
  camera.lookAt(1.5,1.8+Math.sin(T*.17)*.4,-1.5);

  renderer.render(scene,camera);
}
animate();

/* ---------- resize ---------- */
addEventListener('resize',()=>{
  camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();
  renderer.setSize(innerWidth,innerHeight);
});
</script>
</body>
</html>
```