# Build a single-file realistic 3D viewer (Three.js r170) of the Ethiopian villa.
# Option 1 house + Option 2 basement, real dimensions extracted from the PDF (1 m units).
import base64, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
V = ROOT / "vendor"
OUT = ROOT.parent / "ethiopian_villa_3d.html"

def b64(p):
    return base64.b64encode(p.read_bytes()).decode()

js_three = b64(V / "three.module.min.js")
js_orbit = b64(V / "OrbitControls.js")
js_sky   = b64(V / "Sky.js")

JS = r"""
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { Sky } from 'three/addons/objects/Sky.js';

window.__errs=[];window.addEventListener('error',e=>window.__errs.push(String(e.message)+' @line '+e.lineno+' :: '+(e.error&&e.error.stack||'').slice(0,600)));window.addEventListener('unhandledrejection',e=>window.__errs.push('rej: '+String(e.reason)));

/* ============================== CORE ============================== */
const $=id=>document.getElementById(id);
const app=$('app');
const renderer=new THREE.WebGLRenderer({antialias:true});
renderer.setPixelRatio(Math.min(devicePixelRatio,2));
renderer.setSize(innerWidth,innerHeight);
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=THREE.PCFSoftShadowMap;
renderer.toneMapping=THREE.ACESFilmicToneMapping;
renderer.toneMappingExposure=0.8;
renderer.outputColorSpace=THREE.SRGBColorSpace;
renderer.localClippingEnabled=true;
app.appendChild(renderer.domElement);

const scene=new THREE.Scene();
scene.fog=new THREE.Fog(0xcfe4f2,90,260);
const camera=new THREE.PerspectiveCamera(46,innerWidth/innerHeight,0.1,600);
camera.position.set(27,15,31);
const controls=new OrbitControls(camera,renderer.domElement);
controls.target.set(6.2,3.5,8.5);
controls.enableDamping=true; controls.dampingFactor=.06;
controls.maxPolarAngle=Math.PI*0.495; controls.minDistance=4; controls.maxDistance=120;

/* sky + sun */
const sky=new Sky(); sky.scale.setScalar(450); scene.add(sky);
const su=sky.material.uniforms;
su.turbidity.value=3; su.rayleigh.value=2.4; su.mieCoefficient.value=.003; su.mieDirectionalG.value=.8;
const sunDir=new THREE.Vector3();
function setSun(azDeg,elDeg){
  const az=azDeg*Math.PI/180, el=elDeg*Math.PI/180;
  sunDir.setFromSphericalCoords(1,Math.PI/2-el,az);
  su.sunPosition.value.copy(sunDir);
  sun.position.copy(sunDir).multiplyScalar(60);
}
const hemi=new THREE.HemisphereLight(0xbfd8e8,0x8a7d6a,0.5); scene.add(hemi);
const sun=new THREE.DirectionalLight(0xfff2df,3.2);
sun.castShadow=true;
sun.shadow.mapSize.set(2048,2048);
Object.assign(sun.shadow.camera,{left:-28,right:34,top:34,bottom:-28,near:5,far:130});
sun.shadow.bias=-0.0004; sun.shadow.normalBias=0.02;
scene.add(sun); scene.add(sun.target); sun.target.position.set(6,0,8);
setSun(145,42);

/* environment reflections from sky */
{const pm=new THREE.PMREMGenerator(renderer);
 const tmp=new THREE.Scene(); const s2=new Sky(); s2.scale.setScalar(450);
 s2.material.uniforms.sunPosition.value.copy(sunDir);
 tmp.add(s2); scene.environment=pm.fromScene(tmp).texture; pm.dispose();}

/* ============================== TEXTURES ============================== */
function ctex(w,h,fn,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');fn(g,w,h);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.anisotropy=8;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t;}
function noise(g,w,h,n,a,dark=0){for(let i=0;i<n;i++){const v=Math.random();g.fillStyle=`rgba(${dark?0:255},${dark?0:255},${dark?0:255},${a*v})`;g.fillRect(Math.random()*w,Math.random()*h,1+Math.random()*2,1+Math.random()*2);}}
const T={};
T.plaster=ctex(256,256,(g,w,h)=>{g.fillStyle='#d9d2c4';g.fillRect(0,0,w,h);noise(g,w,h,2600,.05);noise(g,w,h,1600,.05,1);});
T.concrete=ctex(256,256,(g,w,h)=>{g.fillStyle='#a9a7a2';g.fillRect(0,0,w,h);for(let i=0;i<40;i++){g.fillStyle=`rgba(0,0,0,${.03+Math.random()*.05})`;g.beginPath();g.arc(Math.random()*w,Math.random()*h,4+Math.random()*22,0,7);g.fill();}noise(g,w,h,2400,.06,1);});
T.wood=ctex(256,256,(g,w,h)=>{g.fillStyle='#a5805a';g.fillRect(0,0,w,h);const pw=32;for(let x=0;x<w;x+=pw){g.fillStyle=`rgb(${150+Math.random()*30|0},${110+Math.random()*25|0},${74+Math.random()*20|0})`;g.fillRect(x,0,pw,h);g.fillStyle='rgba(60,35,15,.5)';g.fillRect(x,0,1.5,h);for(let i=0;i<6;i++){g.strokeStyle='rgba(80,50,25,.18)';g.beginPath();const y=Math.random()*h;g.moveTo(x+2,y);g.bezierCurveTo(x+pw*.3,y+8,x+pw*.6,y-8,x+pw-2,y+4);g.stroke();}}});
T.woodDark=ctex(256,256,(g,w,h)=>{g.fillStyle='#6d4c33';g.fillRect(0,0,w,h);const pw=42;for(let x=0;x<w;x+=pw){g.fillStyle=`rgb(${95+Math.random()*25|0},${64+Math.random()*18|0},${40+Math.random()*14|0})`;g.fillRect(x,0,pw,h);g.fillStyle='rgba(30,18,8,.6)';g.fillRect(x,0,1.5,h);}});
T.tile=ctex(256,256,(g,w,h)=>{g.fillStyle='#cfc9bd';g.fillRect(0,0,w,h);const n=4,s=w/n;for(let i=0;i<n;i++)for(let j=0;j<n;j++){g.fillStyle=`rgb(${205+Math.random()*18|0},${199+Math.random()*18|0},${186+Math.random()*16|0})`;g.fillRect(i*s+1.5,j*s+1.5,s-3,s-3);}g.strokeStyle='rgba(120,115,105,.7)';g.lineWidth=2;for(let i=0;i<=n;i++){g.beginPath();g.moveTo(i*s,0);g.lineTo(i*s,h);g.stroke();g.beginPath();g.moveTo(0,i*s);g.lineTo(w,i*s);g.stroke();}});
T.marble=ctex(512,512,(g,w,h)=>{g.fillStyle='#e8e2d6';g.fillRect(0,0,w,h);for(let i=0;i<26;i++){g.strokeStyle=`rgba(${120+Math.random()*60|0},${115+Math.random()*55|0},${105+Math.random()*50|0},${.12+Math.random()*.15})`;g.lineWidth=.6+Math.random()*1.8;g.beginPath();let x=Math.random()*w,y=0;g.moveTo(x,y);while(y<h){y+=10+Math.random()*30;x+=(Math.random()-.5)*46;g.lineTo(x,y);}g.stroke();}noise(g,w,h,1800,.04);});
T.terraz=ctex(256,256,(g,w,h)=>{g.fillStyle='#cbc2b2';g.fillRect(0,0,w,h);for(let i=0;i<900;i++){const c=['#8f8474','#a8967f','#6f6a5f','#d8cdb8'][Math.random()*4|0];g.fillStyle=c;g.beginPath();g.arc(Math.random()*w,Math.random()*h,1+Math.random()*2.6,0,7);g.fill();}});
T.grass=ctex(256,256,(g,w,h)=>{g.fillStyle='#6e8f4e';g.fillRect(0,0,w,h);for(let i=0;i<3200;i++){g.fillStyle=`rgba(${40+Math.random()*60|0},${90+Math.random()*60|0},${30+Math.random()*40|0},.5)`;g.fillRect(Math.random()*w,Math.random()*h,1.6,2.6);}});
T.fabricA=ctex(128,128,(g,w,h)=>{g.fillStyle='#7c6f60';g.fillRect(0,0,w,h);noise(g,w,h,2000,.08);noise(g,w,h,1200,.08,1);});
T.fabricB=ctex(128,128,(g,w,h)=>{g.fillStyle='#51606e';g.fillRect(0,0,w,h);noise(g,w,h,2000,.08);noise(g,w,h,1200,.08,1);});
T.rugA=ctex(256,256,(g,w,h)=>{g.fillStyle='#8c4a3c';g.fillRect(0,0,w,h);g.strokeStyle='#d9c9a8';g.lineWidth=5;g.strokeRect(14,14,w-28,h-28);g.strokeRect(30,30,w-60,h-60);g.fillStyle='#d9c9a8';for(let i=0;i<10;i++){g.save();g.translate(40+ (i%5)*36, 60+((i/5)|0)*80);g.rotate(.785);g.fillRect(-9,-9,18,18);g.restore();}noise(g,w,h,2200,.07,1);});
T.rugB=ctex(256,256,(g,w,h)=>{g.fillStyle='#41576b';g.fillRect(0,0,w,h);g.strokeStyle='#c9d4dc';g.lineWidth=4;g.strokeRect(16,16,w-32,h-32);for(let i=40;i<w-30;i+=44){g.beginPath();g.moveTo(i,20);g.lineTo(i,h-20);g.stroke();}noise(g,w,h,2200,.08,1);});
T.pave=ctex(256,256,(g,w,h)=>{g.fillStyle='#8f8d88';g.fillRect(0,0,w,h);const s=128;for(let i=0;i<2;i++)for(let j=0;j<2;j++){g.fillStyle=`rgb(${140+Math.random()*14|0},${138+Math.random()*14|0},${133+Math.random()*14|0})`;g.fillRect(i*s+2,j*s+2,s-4,s-4);}noise(g,w,h,2600,.08,1);});
T.leaf=ctex(128,128,(g,w,h)=>{g.fillStyle='#4d7a34';g.fillRect(0,0,w,h);noise(g,w,h,2600,.2);noise(g,w,h,1800,.15,1);});
T.car1=ctex(128,128,(g,w,h)=>{g.fillStyle='#3c4757';g.fillRect(0,0,w,h);noise(g,w,h,900,.05);});
T.car2=ctex(128,128,(g,w,h)=>{g.fillStyle='#7d8288';g.fillRect(0,0,w,h);noise(g,w,h,900,.05);});
T.car3=ctex(128,128,(g,w,h)=>{g.fillStyle='#5e4632';g.fillRect(0,0,w,h);noise(g,w,h,900,.05);});

/* ============================== MATERIALS ============================== */
const S=(o)=>new THREE.MeshStandardMaterial(o);
function texMat(t,rx,ry,color=0xffffff,rough=.9){const m=t.clone();m.needsUpdate=true;m.repeat.set(rx,ry);return S({map:m,color,roughness:rough,metalness:.02});}
const M={
 ext:S({map:T.plaster,color:0xd8ccb4,roughness:.94}),
 ext2:S({map:T.plaster,color:0xcfc3a9,roughness:.94}),
 int:S({map:T.plaster,color:0xefe9dc,roughness:.95}),
 conc:S({map:T.concrete,color:0xbdbab2,roughness:.96}),
 rail:S({color:0x2e3236,roughness:.5,metalness:.7}),
 glass:S({color:0x9fc6d8,roughness:.06,metalness:.1,transparent:true,opacity:.24,side:THREE.DoubleSide}),
 glassD:S({color:0x86a8bb,roughness:.05,metalness:.15,transparent:true,opacity:.3,side:THREE.DoubleSide}),
 doorWood:S({map:T.woodDark,color:0xa98d6f,roughness:.6}),
 doorWhite:S({color:0xf0ece2,roughness:.65}),
 metal:S({color:0x9aa0a6,roughness:.35,metalness:.85}),
 black:S({color:0x22262a,roughness:.5,metalness:.4}),
 white:S({color:0xf4f1ea,roughness:.5}),
 ceramic:S({color:0xf8f8f4,roughness:.18}),
 chrome:S({color:0xd6dadd,roughness:.2,metalness:.9}),
 leaf:S({map:T.leaf,color:0xffffff,roughness:.9}),
 trunk:S({color:0x6e523a,roughness:.95}),
 rugA:S({map:T.rugA,roughness:.95}),
 rugB:S({map:T.rugB,roughness:.95}),
 fabricA:S({map:T.fabricA,roughness:.95}),
 fabricB:S({map:T.fabricB,roughness:.95}),
 fabC:S({color:0x9c5f43,roughness:.95}),
 fabD:S({color:0x5e6d52,roughness:.95}),
 cushion:S({color:0xd9cfc0,roughness:.9}),
 woodF:S({map:T.wood,roughness:.55}),
 woodD:S({map:T.woodDark,roughness:.6}),
 counterT:S({color:0x35383c,roughness:.35,metalness:.2}),
 counterW:S({map:T.tile,color:0xf2efe8,roughness:.5}),
 kwTop:S({color:0xe9e5dc,roughness:.4}),
 carA:S({map:T.car1,roughness:.35,metalness:.6}),
 carB:S({map:T.car2,roughness:.4,metalness:.5}),
 carC:S({map:T.car3,roughness:.4,metalness:.5}),
 tire:S({color:0x1b1d1f,roughness:.95}),
 light2:S({color:0xfff6d8,emissive:0xfff2c0,emissiveIntensity:.9}),
};
const FL={
 wood:(w,d)=>texMat(T.wood,w/1.4,d/1.4,0xffffff,.6),
 tile:(w,d)=>texMat(T.tile,w/1.2,d/1.2),
 marble:(w,d)=>texMat(T.marble,w/2.4,d/2.4,.9),
 terr:(w,d)=>texMat(T.terraz,w/1.6,d/1.6),
 conc:(w,d)=>texMat(T.concrete,w/2,d/2,.95),
};

/* ============================== PRIM HELPERS ============================== */
const roomMeshes=[];
function mk(geo,mat,x,y,z,ry=0){const m=new THREE.Mesh(geo,mat);m.position.set(x,y,z);m.rotation.y=ry;m.castShadow=true;m.receiveShadow=true;return m;}
function bx(w,h,d,mat,x,yb,z,ry=0){const m=mk(new THREE.BoxGeometry(w,h,d),mat,x,yb+h/2,z,ry);return m;}
function cyl(r,h,mat,x,yb,z,rt=0,rTop=null){const g=new THREE.CylinderGeometry(rTop===null?r:rTop,r,h,20);const m=mk(g,mat,x,yb+h/2,z,rt);return m;}

/* wall with openings: rect [x0,y0,x1,y1] on plan, base..base+h vertical.
   openings: {a,b,sill,head} along the long axis (world coords). */
function wall(x0,y0,x1,y1,base,h,openings=[],mat=M.int,t=.2){
  const g=new THREE.Group();
  const horiz=(x1-x0)>=(y1-y0);
  const put=(a,pa,b,pb,z0,z1)=>{ if(b-a<=0.005||z1-z0<=0.005)return;
    let w,d,cx,cz; if(horiz){w=b-a;d=pb-pa;cx=(a+b)/2;cz=(pa+pb)/2;}else{w=pb-pa;d=b-a;cx=(pa+pb)/2;cz=(a+b)/2;}
    g.add(bx(w,z1-z0,d,mat,cx,z0,cz)); };
  const ops=[...openings].sort((p,q)=>p.a-q.a);
  let cur=horiz?x0:y0; const end=horiz?x1:y1; const o0=horiz?y0:x0, o1=horiz?y1:x1;
  for(const o of ops){ if(o.a>cur)put(cur,o0,o.a,o1,base,base+h);
    const headY=base+(o.head===undefined?2.3:o.head), sillY=base+(o.sill||0);
    if(headY<base+h-0.01)put(o.a,o0,o.b,o1,headY,base+h);
    if(sillY>base+0.01)put(o.a,o0,o.b,o1,base,sillY);
    cur=Math.max(cur,o.b); }
  if(cur<end)put(cur,o0,end,o1,base,base+h);
  return g;
}
/* slab with rectangular holes; top at Y */
function slab(x0,y0,x1,y1,top,th,holes=[],mat=M.conc){
  const s=new THREE.Shape(); s.moveTo(x0,y0); s.lineTo(x1,y0); s.lineTo(x1,y1); s.lineTo(x0,y1); s.closePath();
  for(const h of holes){const p=new THREE.Path();p.moveTo(h[0],h[1]);p.lineTo(h[0],h[3]);p.lineTo(h[2],h[3]);p.lineTo(h[2],h[1]);p.closePath();s.holes.push(p);}
  const g=new THREE.ExtrudeGeometry(s,{depth:th,bevelEnabled:false}); g.rotateX(Math.PI/2);
  const m=new THREE.Mesh(g,mat); m.position.y=top; m.castShadow=true; m.receiveShadow=true; return m;
}
/* room floor finish (thin box) + hover data */
function rfloor(x0,y0,x1,y1,base,matKey,name,area,lvName,g){
  const fn={wood:FL.wood,tile:FL.tile,marble:FL.marble,terr:FL.terr,conc:FL.conc}[matKey]||FL.conc;
  const f=bx(x1-x0,.03,y1-y0,fn(x1-x0,y1-y0),(x0+x1)/2,base+0.004,(y0+y1)/2);
  f.castShadow=false; f.userData={nm:name,ar:area,lv:lvName,room:true}; if(!area)f.userData.room=false;
  g.add(f); roomMeshes.push(f); return f;
}
/* glass pane + frame strip in an opening (vertical wall face) */
function glaze(x0,y0,x1,y1,base,sill,head,th=.06){
  const g=new THREE.Group(); const horiz=(x1-x0)>=(y1-y0);
  const L=horiz?x1-x0:y1-y0, hh=head-sill;
  const pane=horiz?bx(L,hh,th,M.glass,(x0+x1)/2,base+sill,(y0+y1)/2):bx(th,hh,L,M.glass,(x0+x1)/2,base+sill,(y0+y1)/2);
  pane.castShadow=false; g.add(pane);
  const fm=M.rail, ft=.07;
  if(horiz){g.add(bx(L,.1,ft,fm,(x0+x1)/2,base+sill+hh-.05,(y0+y1)/2));g.add(bx(L,.1,ft,fm,(x0+x1)/2,base+sill+.05,(y0+y1)/2));
    const n=Math.max(1,Math.round(L/1.1)); for(let i=1;i<n;i++)g.add(bx(ft,hh,ft*.7,fm,x0+L*i/n,base+sill,(y0+y1)/2));}
  else{g.add(bx(ft,.1,L,fm,(x0+x1)/2,base+sill+hh-.05,(y0+y1)/2));g.add(bx(ft,.1,L,fm,(x0+x1)/2,base+sill+.05,(y0+y1)/2));
    const n=Math.max(1,Math.round(L/1.1)); for(let i=1;i<n;i++)g.add(bx(ft*.7,hh,ft,fm,(x0+x1)/2,base+sill,y0+L*i/n));}
  return g;
}
/* door panel, optionally open at angle */
function door(x0,y0,x1,y1,base,h=2.3,openA=0,mat=M.doorWood,dbl=false){
  const g=new THREE.Group(); const horiz=(x1-x0)>=(y1-y0); const L=horiz?x1-x0:y1-y0;
  const mkP=(w,px,pz)=>{const p=bx(w,h,.05,mat,0,0,0);p.position.set(px,base+h/2,pz);if(!horiz)p.rotation.y=Math.PI/2;g.add(p);};
  if(dbl){const hw=L/2-.02; const hinge1=[x0,(y0+y1)/2], hinge2=[x1,(y0+y1)/2];
    const p1=bx(hw,h,.05,mat,hinge1[0]+hw/2,base+h/2,hinge1[1]); const p2=bx(hw,h,.05,mat,hinge2[0]-hw/2,base+h/2,hinge2[1]);
    if(!horiz){p1.rotation.y=Math.PI/2;p2.rotation.y=Math.PI/2;}
    if(openA){const ang=openA*Math.PI/180;
      const piv1=new THREE.Group();piv1.position.set(hinge1[0],0,hinge1[1]);piv1.rotation.y=horiz?ang:-ang;p1.position.set(hw/2,base+h/2,0);piv1.add(p1);g.add(piv1);
      const piv2=new THREE.Group();piv2.position.set(hinge2[0],0,hinge2[1]);piv2.rotation.y=horiz?-ang:ang;p2.position.set(-hw/2,base+h/2,0);piv2.add(p2);g.add(piv2);}
    else{g.add(p1);g.add(p2);}
  } else {
    const hx=horiz?x0:(x0+x1)/2, hz=horiz?(y0+y1)/2:y0;
    const p=bx(L,h,.05,mat,horiz?x0+L/2:hx,base+h/2,horiz?hz:y0+L/2);
    if(!horiz)p.rotation.y=Math.PI/2;
    if(openA){const piv=new THREE.Group();piv.position.set(hx,0,hz);piv.rotation.y=(horiz?1:-1)*openA*Math.PI/180;
      p.position.set(horiz?L/2:0,base+h/2,horiz?0:L/2);piv.add(p);g.add(piv);}
    else g.add(p);
  }
  const k=bx(horiz?L:.06,.08,horiz?.06:L,M.black,(x0+x1)/2,base+h-.04,(y0+y1)/2); g.add(k); // top rail frame
  return g;
}
/* railing between two points at height zb (posts+handrail+mid) */
function rail(x0,z0,x1,z1,yb,h=1.0,glassy=false){
  const g=new THREE.Group(); const dx=x1-x0,dz=z1-z0,L=Math.hypot(dx,dz);
  const n=Math.max(2,Math.round(L/1.15));
  for(let i=0;i<=n;i++){const t=i/n;g.add(cyl(.025,h,M.rail,x0+dx*t,yb,z0+dz*t));}
  const hr=bx(L,.06,.06,M.rail,(x0+x1)/2,yb+h-.03,(z0+z1)/2);
  hr.rotation.y=-Math.atan2(dz,dx); g.add(hr);
  const mr=hr.clone(); mr.position.y=yb+h*.45; g.add(mr);
  if(glassy){const p=bx(L,h-.15,.02,M.glassD,(x0+x1)/2,yb+.1,(z0+z1)/2);p.rotation.y=-Math.atan2(dz,dx);p.castShadow=false;g.add(p);}
  return g;
}
/* straight flight: from (x0,z0) to (x1,z1) rising dz over n steps */
function flight(x0,z0,x1,z1,yb,dz,n,mat=M.conc){
  const g=new THREE.Group();
  const dx=x1-x0, dzp=z1-z0;
  const horiz=Math.abs(dx)>=Math.abs(dzp);
  const wid=horiz?Math.abs(dzp):Math.abs(dx);
  const run=horiz?Math.abs(dx):Math.abs(dzp);
  const sx=Math.sign(dx)||1, sz=Math.sign(dzp)||1;
  for(let i=0;i<n;i++){
    const r0=run*i/n, r1=run*(i+1)/n;
    const yTop=yb+dz*(i+1)/n, yBot=yb+dz*i/n;
    const cA=(r0+r1)/2;
    let cx,cz,w,d;
    if(horiz){cx=x0+sx*cA; cz=(z0+z1)/2; w=r1-r0; d=wid;}
    else{cz=z0+sz*cA; cx=(x0+x1)/2; w=wid; d=r1-r0;}
    g.add(bx(w+0.02,yTop-yBot+.02,d+0.02,mat,cx,yBot-.01,cz));
  }
  return g;
}

/* ============================== FURNITURE ============================== */
const F={};
F.bed=(x,z,ry=0,w=1.8,l=2.1,col=M.fabricA)=>{
  const g=new THREE.Group(); g.position.set(x,0,z); g.rotation.y=ry;
  g.add(bx(w,.32,l,M.woodD,0,0,0));
  g.add(bx(w-.1,.22,l-.35,col,0,.3,.08));
  g.add(bx(w-.1,.14,.5,M.white,0,.52,-l/2+.5)); g.add(bx(w-.1,.14,.5,M.white,0,.52,-l/2+.55));
  g.children[g.children.length-1].position.z=-l/2+.62;
  g.add(bx(w,.9,.09,M.woodD,0,0,-l/2-.02));
  const p1=bx(.28,.5,.28,M.woodD,-w/2-.16,0,-.4); g.add(p1);
  const p2=p1.clone(); p2.position.x=w/2+.16; g.add(p2);
  return g;
};
F.sofa=(x,z,ry=0,L=2.3,col=M.fabricA)=>{
  const g=new THREE.Group(); g.position.set(x,0,z); g.rotation.y=ry;
  g.add(bx(L,.42,.95,col,0,.12,0));
  g.add(bx(L,.5,.25,col,0,.42,-.38));
  g.add(bx(.24,.62,.95,col,-L/2+.12,.2,0)); g.add(bx(.24,.62,.95,col,L/2-.12,.2,0));
  const n=Math.max(2,Math.round(L/.8));
  for(let i=0;i<n;i++)g.add(bx(L/n-.12,.16,.72,M.cushion,-L/2+L/n*(i+.5),.54,-.05));
  return g;
};
F.chair=(x,z,ry=0,col=M.woodD)=>{
  const g=new THREE.Group(); g.position.set(x,0,z); g.rotation.y=ry;
  g.add(bx(.42,.05,.42,col,0,.44,0)); g.add(bx(.42,.5,.05,col,0,.49,-.19));
  for(const[sx,sz]of[[-.17,-.17],[.17,-.17],[-.17,.17],[.17,.17]])g.add(cyl(.02,.44,col,sx,0,sz));
  return g;
};
F.dining=(x,z,ry=0,w=2.0,d=1.05,n=6,col=M.woodF)=>{
  const g=new THREE.Group(); g.position.set(x,0,z); g.rotation.y=ry;
  g.add(bx(w,.06,d,col,0,.72,0));
  g.add(bx(.12,.72,.12,M.woodD,-w/2+.1,0,-d/2+.1));g.add(bx(.12,.72,.12,M.woodD,w/2-.1,0,-d/2+.1));
  g.add(bx(.12,.72,.12,M.woodD,-w/2+.1,0,d/2-.1));g.add(bx(.12,.72,.12,M.woodD,w/2-.1,0,d/2-.1));
  const per=Math.ceil(n/2);
  for(let i=0;i<per;i++){const off=(i-(per-1)/2)*(w-.7)/Math.max(1,per-1||1);
    g.add(F.chair(0,0,Math.PI,col).clone?F.chair(off,-d/2-.32,0):null);}
  for(let i=0;i<n-per;i++){const off=(i-((n-per-1)/2))*(w-.7)/Math.max(1,(n-per-1)||1);
    const c=F.chair(off,d/2+.32,Math.PI);g.add(c);}
  return g;
};
F.coffee=(x,z,ry=0,w=1.1,d=.6)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(w,.05,d,M.woodF,0,.4,0));g.add(bx(w-.2,.36,d-.15,M.black,0,.02,0));return g;};
F.tv=(x,z,ry=0,w=1.5)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(w,.85,.06,M.black,0,.55,0));g.add(bx(.5,.06,.06,M.black,0,.42,-.02));return g;};
F.rug=(x,z,w,d,mat=M.rugA,ry=0)=>{const r=bx(w,.025,d,mat,x,.031,z,ry);r.castShadow=false;return r;};
F.plant=(x,z,s=1)=>{const g=new THREE.Group();g.position.set(x,0,z);
  g.add(cyl(.16*s,.3*s,M.counterT,0,0,0));
  g.add(cyl(.02,.5*s,M.trunk,0,.28*s,0));
  for(let i=0;i<5;i++){const b=cyl(.28*s,.5*s,M.leaf,(Math.random()-.5)*.4*s,(.5+i*.12)*s,(Math.random()-.5)*.4*s);b.scale.set(1,.6,1);g.add(b);}
  return g;};
F.toilet=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(.38,.4,.5,M.ceramic,0,0,.05)); const b=cyl(.19,.42,M.ceramic,0,.12,.12); b.scale.set(1,1,.8); g.add(b);
  g.add(bx(.4,.45,.12,M.ceramic,0,0,-.22)); return g;};
F.vanity=(x,z,ry=0,w=1.2)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(w,.78,.52,M.woodD,0,0,0)); g.add(bx(w+.04,.06,.56,M.kwTop,0,.78,0));
  const s=cyl(.18,.1,M.ceramic,0,.84,0);g.add(s); g.add(bx(.06,.3,.03,M.chrome,0,1.0,-.2));
  g.add(bx(w,.9,.05,M.glass,0,1.1,-.28)); return g;};
F.tub=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  const o=cyl(.85,.55,M.white,0,0,0);g.add(o); const i=cyl(.72,.4,M.glassD,0,.18,0);i.castShadow=false;g.add(i);
  g.add(cyl(.03,.3,M.chrome,-.55,.55,0)); return g;};
F.shower=(x,z,w=1.0)=>{const g=new THREE.Group();g.position.set(x,0,z);
  g.add(bx(w,.06,w,M.kwTop,0,0,0)); g.add(bx(w,2.0,.02,M.glassD,-w/2,0,w/2)); g.add(bx(.02,2.0,w,M.glassD,-w/2,0,0));
  g.add(cyl(.03,.35,M.chrome,w/2-.15,2.0-.5,0)); return g;};
F.wardrobe=(x,z,ry=0,w=2.0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(w,2.2,.6,M.woodD,0,0,0)); const n=Math.max(2,Math.round(w/.6));
  for(let i=1;i<n;i++)g.add(bx(.02,2.1,.62,M.black,-w/2+w*i/n,.05,0));
  for(let i=0;i<n;i++)g.add(cyl(.015,.25,M.chrome,-w/2+w*(i+.5)/n,1.05,.31)); return g;};
F.counter=(x0,z0,x1,z1,h=.9,mat=M.counterW,top=M.kwTop,depth=null)=>{
  const g=new THREE.Group(); const w=Math.abs(x1-x0)||.6, d=Math.abs(z1-z0)||.6;
  const cx=(x0+x1)/2, cz=(z0+z1)/2;
  const horizontal=Math.abs(x1-x0)>=Math.abs(z1-z0);
  const dd=depth||(horizontal?d:d);
  g.add(bx(w,h,horizontal?dd:dd,mat,cx,0,cz));
  g.add(bx(w+.04,.05,(horizontal?dd:dd)+.04,top,cx,h,cz));
  return g;};
F.sinkIn=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  const s=cyl(.2,.08,M.ceramic,0,.92,0);g.add(s);g.add(cyl(.02,.25,M.chrome,0,1.0,-.18));return g;};
F.cook=(x,z)=>{const g=new THREE.Group();g.position.set(x,0,z);
  g.add(bx(.6,.02,.5,M.black,0,.905,0));for(let i=0;i<4;i++){g.add(cyl(.07,.015,M.black,-.15+(i%2)*.3,.93,-.12+((i/2)|0)*.24));}return g;};
F.fridge=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(.7,1.8,.68,M.chrome,0,0,0));g.add(bx(.02,1.7,.02,M.black,.3,0,.35));return g;};
F.washer=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(.62,.85,.62,M.white,0,0,0));const d=cyl(.24,.03,M.chrome,0,.45,.31);d.rotation.x=Math.PI/2;g.add(d);return g;};
F.desk=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(1.6,.05,.7,M.woodF,0,.74,0));g.add(bx(.5,.7,.65,M.woodD,-.55,0,0));g.add(bx(.5,.7,.65,M.woodD,.55,0,0));
  g.add(bx(.5,.35,.03,M.black,0,.95,-.3));const c=F.chair(.0,.55,Math.PI,M.fabricB);g.add(c);return g;};
F.shelf=(x,z,ry=0,w=1.6)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(w,1.9,.35,M.woodD,0,0,0));for(let i=1;i<4;i++)g.add(bx(w-.06,.03,.3,M.woodF,0,i*.46,.02));return g;};
F.prayer=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(.75,1.3,.012,M.rugA,0,.045,0));g.add(bx(.12,1.5,.35,M.woodD,.6,0,0));return g;};
F.lounger=(x,z,ry=0)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(.65,.12,1.9,M.fabD,0,.25,0));const b=bx(.65,.1,.7,M.fabD,0,.55,-.72);b.rotation.x=-.7;g.add(b);
  for(const[sx,sz]of[[-.26,-.8],[.26,-.8],[-.26,.8],[.26,.8]])g.add(bx(.05,.25,.05,M.woodD,sx,0,sz));return g;};
F.jacuzzi=(x,z,r=.95)=>{const g=new THREE.Group();g.position.set(x,0,z);
  const o=cyl(r,.6,M.white,0,0,0);g.add(o);const i=cyl(r-.14,.45,M.glassD,0,.2,0);i.castShadow=false;g.add(i);return g;};
F.barC=(x,z,ry=0,L=2.4)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(L,1.05,.55,M.woodD,0,0,0));g.add(bx(L+.1,.06,.7,M.counterT,0,1.05,0));
  g.add(bx(L-.3,.35,.4,M.glassD,0,1.35,-.05));return g;};
F.stool=(x,z)=>{const g=new THREE.Group();g.position.set(x,0,z);
  g.add(cyl(.17,.06,M.fabC,0,.72,0));g.add(cyl(.03,.72,M.chrome,0,0,0));g.add(cyl(.16,.02,M.chrome,0,0,0));return g;};
F.car=(x,z,ry=0,pitch=0,mat=M.carA)=>{
  const g=new THREE.Group(); g.position.set(x,0,z); g.rotation.y=ry; g.rotation.x=pitch;
  g.add(bx(1.75,.52,4.1,mat,0,.32,0));
  g.add(bx(1.6,.5,2.2,mat,0,.8,-.15));
  const cab=bx(1.5,.42,2.0,M.glassD,0,.86,-.15);cab.castShadow=false;g.add(cab);
  for(const[sx,sz]of[[-.82,1.35],[.82,1.35],[-.82,-1.35],[.82,-1.35]]){
    const w=cyl(.33,.22,M.tire,sx,.33,sz);w.rotation.z=Math.PI/2;g.add(w);}
  g.add(bx(1.5,.12,.1,M.light2,0,.45,2.05)); g.add(bx(.9,.1,.06,M.light2,0,.5,-2.06));
  return g;};
F.tree=(x,z,s=1)=>{const g=new THREE.Group();g.position.set(x,0,z);
  g.add(cyl(.14*s,2.2*s,M.trunk,0,0,0));
  for(let i=0;i<4;i++){const b=cyl((1.4-i*.22)*s,(1.1-i*.12)*s,M.leaf,0,(1.6+i*.55)*s,0);b.castShadow=false;g.add(b);}
  return g;};
F.lampF=(x,z)=>{const g=new THREE.Group();g.position.set(x,0,z);
  g.add(cyl(.16,.03,M.black,0,0,0));g.add(cyl(.02,1.3,M.chrome,0,0,0));g.add(cyl(.14,.22,M.light2,0,1.28,0));return g;};
F.bench=(x,z,ry=0,L=1.3)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(L,.14,.42,M.woodF,0,.36,0));for(const[sx]of[[-L/2+.1],[L/2-.1]])g.add(bx(.08,.36,.4,M.woodD,sx,0,0));return g;};
F.console=(x,z,ry=0,L=1.4)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(L,.05,.4,M.woodF,0,.8,0));g.add(bx(.08,.8,.36,M.woodD,-L/2+.06,0,0));g.add(bx(.08,.8,.36,M.woodD,L/2-.06,0,0));return g;};
F.island=(x,z,ry=0,w=1.7,d=.9)=>{const g=new THREE.Group();g.position.set(x,0,z);g.rotation.y=ry;
  g.add(bx(w,.9,d,M.counterW,0,0,0));g.add(bx(w+.12,.06,d+.12,M.kwTop,0,.9,0));return g;};

const WELL={x0:5.85,x1:8.65,y0:2.2,y1:6.25};  /* central stair well */
/* straight flight with explicit width w (plan axis-aligned) */
function flightW(x0,z0,x1,z1,yb,dz,n,w,mat=M.conc){
  const g=new THREE.Group(); const dx=x1-x0,dzp=z1-z0,horiz=Math.abs(dx)>=Math.abs(dzp);
  const run=horiz?Math.abs(dx):Math.abs(dzp),s=horiz?Math.sign(dx):Math.sign(dzp);
  for(let i=0;i<n;i++){const r0=run*i/n,r1=run*(i+1)/n,c=r0+(r1-r0)/2,t=yb+dz*(i+1)/n,b=yb+dz*i/n;
    if(horiz)g.add(bx(r1-r0+.01,t-b+.01,w,mat,(dx<0?x1:x0)+s*c,b-.01,(z0+z1)/2));
    else g.add(bx(w,t-b+.01,r1-r0+.01,mat,(x0+x1)/2,b-.01,(dzp<0?z1:z0)+s*c));}
  return g;
}
function slopeRail(x,zA,zB,yA,yB,h=0.95){
  const L=Math.hypot(zB-zA,yB-yA),th=Math.atan2(yB-yA,zB-zA);
  const p=bx(.02,h,L,M.glassD,x,(yA+yB)/2+h/2,(zA+zB)/2); p.rotation.x=-th; p.castShadow=false;
  const hr=bx(.05,.05,L,M.rail,x,(yA+yB)/2+h,(zA+zB)/2); hr.rotation.x=-th;
  const g=new THREE.Group(); g.add(p);g.add(hr); return g;
}
/* central dog-leg: west flight up (south->north), north landing, east flight up back to south */
function dogleg(g,base,H){
  const {x0,x1,y0,y1}=WELL, fw=(x1-x0)/2, land=1.4, run=(y1-y0-land), half=H/2, n=Math.max(4,Math.round(H/0.36));
  g.add(bx(x1-x0,.18,land,M.conc,(x0+x1)/2,base+half-.18,y0+land/2));
  for(let i=0;i<n;i++){
    g.add(bx(fw,half*(i+1)/n,run/n+.01,M.marbleStep||M.conc,x0+fw/2,base,y1-run*(i+.5)/n));
    g.add(bx(fw,half*(i+1)/n,run/n+.01,M.conc,x1-fw/2,base+half,y0+land+run*(i+.5)/n));
  }
  g.add(slopeRail(x0+fw,y1,y0+land,base,base+half));
  g.add(slopeRail(x1-fw,y0+land,y1,base+half,base+H));
  g.add(slopeRail(x0,y0,y0+land,base+half,base+half,1.0));
  return g;
}

const LEVELS=[];
function LV(id,name,base,lift){const g=new THREE.Group();LEVELS.push({id,name,base,lift,g});return g;}
const HB=3.3,HG=3.3,H1=2.5,H2=2.9;           // wall heights per level
const ZB=-3.6,Z1=3.6,Z2=6.3,ZR=9.3;          // floor levels (from stair notes)

/* ---------------- BASEMENT (Option 1 layout, no parking) : 12.5 x 20.0 ---------------- */
{
const g=LV('B','Basement',ZB,0),B=ZB;
g.add(slab(0,0,12.5,20.0,B,0.25,[],M.conc));
g.add(wall(0,0,12.5,0.2,B,HB,[],M.conc));
g.add(wall(0,0.2,0.2,19.8,B,HB,[],M.conc));
g.add(wall(12.3,0.2,12.5,19.8,B,HB,[],M.conc));
g.add(wall(0,19.8,12.5,20.0,B,HB,[],M.conc));
g.add(wall(0.2,4.9,4.57,5.1,B,HB,[],M.int));                     // kitchen / store
g.add(wall(4.25,5.1,4.45,9.73,B,HB,[{a:7.17,b:8.07,sill:0}]));   // store door
g.add(wall(0,9.73,4.67,9.93,B,HB,[],M.int));                     // store / kids
g.add(wall(8.85,9.73,12.5,9.93,B,HB,[],M.int));                  // laundry-corridor / toilet+store2
g.add(wall(5.65,2.0,5.85,6.25,B,HB,[])); g.add(wall(5.65,9.6,5.85,14.0,B,HB,[{a:11.6,b:12.5,sill:0}]));
g.add(wall(5.85,2.0,8.85,2.2,B,HB,[{a:10.04,b:12.09,sill:0}],M.int));
g.add(wall(5.65,0.2,5.85,1.14,B,HB,[{a:0.4,b:1.1,sill:0}],M.int));
g.add(wall(8.65,2.2,8.85,13.41,B,HB,[{a:7.17,b:8.07,sill:0},{a:9.93,b:10.82,sill:0}],M.int));
g.add(wall(8.85,6.07,12.5,6.27,B,HB,[{a:8.95,b:9.7,sill:0}],M.int));   // laundry door
g.add(wall(8.85,8.5,8.65+0.2,8.7,B,HB,[],M.int));
g.add(wall(5.85,8.5,8.65,8.7,B,HB,[{a:6.4,b:7.3,sill:0}],M.int));      // maid door
g.add(wall(0.6,13.21,5.65,13.41,B,HB,[{a:1.2,b:2.1,sill:0}],M.int));   // kids door
g.add(wall(5.85,13.21,8.65,13.41,B,HB,[{a:6.8,b:7.7,sill:0}],M.int));  // maid door 2
g.add(wall(10.89,9.93,11.09,13.41,B,HB,[{a:12.2,b:13.1,sill:0}],M.int)); // toilet wall/door
g.add(wall(8.85,13.21,12.5,13.41,B,HB,[{a:11.4,b:12.3,sill:0}],M.int));
g.add(door(5.65,0.4,5.85,1.1,B,2.2,70)); g.add(door(4.25,7.17,4.45,8.07,B,2.2,80));
g.add(door(8.95,6.07,9.7,6.27,B,2.2,75)); g.add(door(6.4,8.5,7.3,8.7,B,2.2,75));
g.add(door(1.2,13.21,2.1,13.41,B,2.2,75)); g.add(door(6.8,13.21,7.7,13.41,B,2.2,75));
g.add(door(10.89,12.2,11.09,13.1,B,2.2,80));
rfloor(0.2,0.2,5.65,4.9,B,'tile','Traditional Kitchen','25.7',L_nm(),g);
rfloor(0.2,5.1,4.25,9.73,B,'conc','Store','18.7',L_nm(),g);
rfloor(4.45,5.1,5.65,9.73,B,'conc','Corridor','',L_nm(),g);
rfloor(0.2,9.93,5.65,13.21,B,'terr','Kids Room','17.9',L_nm(),g);
rfloor(5.85,8.7,8.65,13.21,B,'wood','Maid Room','12.6',L_nm(),g);
rfloor(8.85,2.2,12.3,6.07,B,'tile','Laundry','13.6',L_nm(),g);
rfloor(8.85,6.27,12.3,9.73,B,'conc','Corridor / Store','',L_nm(),g);
rfloor(8.85,9.93,10.89,13.21,B,'tile','Toilet','6.7',L_nm(),g);
rfloor(11.09,9.93,12.3,13.21,B,'conc','Corridor','',L_nm(),g);
rfloor(5.85,0.2,8.65,2.0,B,'conc','Stair Hall','',L_nm(),g);
rfloor(0.2,13.41,12.3,19.8,B,'conc','Basement Hall (open)','77',L_nm(),g);
g.add(F.counter(0.3,0.3,3.3,0.9)); g.add(F.counter(0.3,0.3,0.9,4.3)); g.add(F.cook(2.0,0.6)); g.add(F.sinkIn(1.0,0.6));
g.add(F.fridge(5.2,1.0,-Math.PI/2)); g.add(F.dining(3.3,3.3,0,1.6,0.9,4));
g.add(F.shelf(0.6,6.2,0,2.6)); g.add(F.shelf(0.6,8.6,0,2.6)); g.add(F.shelf(3.9,7.4,-Math.PI/2,3.0));
g.add(F.bed(1.4,12.0,0,1.0,1.9,M.fabricB)); g.add(F.bed(3.6,12.0,0,1.0,1.9,M.fabricB)); g.add(F.wardrobe(2.4,10.3,0,2.8));
g.add(F.bed(7.2,11.4,0,1.1,1.9,M.fabricA)); g.add(F.wardrobe(6.6,13.0,Math.PI,1.8));
g.add(F.washer(9.4,2.8)); g.add(F.washer(9.4,3.6)); g.add(F.counter(10.2,2.3,12.1,2.6)); g.add(F.shelf(11.6,5.6,Math.PI,1.6));
g.add(F.shelf(9.3,9.4,Math.PI,2.4)); g.add(F.shelf(11.9,8.2,-Math.PI/2,2.0));
g.add(F.toilet(10.4,10.6,-Math.PI/2)); g.add(F.vanity(9.4,10.4,0,1.0)); g.add(F.shower(10.3,12.6,.9));
g.add(F.sofa(3.2,17.2,0,2.4,M.fabricB)); g.add(F.sofa(6.0,15.9,0,2.0,M.fabricA)); g.add(F.coffee(4.6,16.8));
g.add(F.rug(4.6,16.8,4.0,3.0,M.rugA)); g.add(F.rug(10,17,3,3,M.rugB)); g.add(F.plant(0.8,14.2,1.1)); g.add(F.plant(11.8,19.2,1.1));
g.add(flightW(0.3,0.65,5.4,0.65,B,3.6,20,0.9));
g.add(slopeRail(1.15,0.7,5.3,B,B+3.5));
}
function L_nm(){return LEVELS[LEVELS.length-1].name;}

/* ---------------- GROUND: 12.5 x 14.0 ---------------- */
{
const g=LV('G','Ground Floor',0,3.2),B=0;
g.add(slab(0,0,12.5,14.1,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1],[0.2,8.7,5.65,13.9],[0.2,7.3,1.3,8.7],[0.2,0.2,5.45,1.1]],M.conc));
g.add(slab(0.6,14.1,12.3,16.0,B+3.35,0.22,[],M.conc));  // portico canopy
g.add(wall(0,0,5.85,0.2,B,HG,[],M.ext));
g.add(wall(12.3,0,12.5,0.2,B,HG,[],M.ext));                             // NE post
g.add(wall(0,0.2,0.2,14.1,B,HG,[{a:1.5,b:5.0,sill:.9,head:2.6}],M.ext));
g.add(wall(12.3,2.0,12.5,14.1,B,HG,[{a:2.6,b:5.6,sill:.9},{a:6.4,b:9.4,sill:.9},{a:10.2,b:11.8,sill:.9}],M.ext));
g.add(wall(0,13.9,5.65,14.1,B,HG,[{a:0.4,b:5.3,sill:0,head:6.6}],M.ext)); // double-height glass
g.add(glaze(0.4,13.9,5.3,14.1,0,0,6.6));
g.add(wall(8.85,12.2,12.5,12.4,B,HG,[{a:9.3,b:11.9,sill:0,head:2.6}],M.ext));
g.add(glaze(9.3,12.2,11.9,12.4,0,0,2.6));
g.add(wall(5.65,2.0,5.85,6.25,B,HG,[])); g.add(wall(5.65,8.9,5.85,13.9,B,HG,[]));
g.add(wall(5.65,0.2,5.85,2.0,B,HG,[{a:0.5,b:1.9,sill:.9}],M.int));
g.add(wall(5.85,2.0,8.65,2.2,B,HG,[{a:0.3,b:2.65,sill:.9}],M.int));
g.add(glaze(6.15,2.0,8.5,2.2,0,.9,2.5));
g.add(wall(8.65,2.2,8.85,6.25,B,HG,[])); g.add(wall(8.65,7.9,8.85,12.2,B,HG,[]));
g.add(wall(8.65,2.0,12.5,2.2,B,HG,[{a:9.0,b:10.8,sill:.9},{a:11.4,b:11.9,sill:1.3}],M.int));
g.add(glaze(9.0,2.0,10.8,2.2,0,.9,2.5)); g.add(glaze(11.4,2.0,11.9,2.2,0,1.3,2.5));
g.add(wall(10.9,2.2,11.1,4.16,B,HG,[{a:3.3,b:4.0,sill:0}],M.int));
g.add(wall(10.9,4.0,12.5,4.2,B,HG,[],M.int));
g.add(wall(7.35,10.7,8.65,10.9,B,HG,[],M.int));
g.add(wall(0.2,1.1,4.45,1.3,B,HG,[],M.int)); g.add(wall(4.45,1.1,4.65,2.0,B,HG,[],M.int));
g.add(door(5.85,10.7,7.35,10.9,0,2.4,65,M.doorWood,true));
g.add(door(10.9,3.3,11.1,4.0,0,2.2,80));
for(const w of [[2.6,5.6],[6.4,9.4],[10.2,11.8]])g.add(glaze(12.3,w[0],12.5,w[1],0,.9,2.7));
g.add(glaze(0,1.5,0.2,5.0,0,.9,2.6)); g.add(glaze(5.65,0.5,5.85,1.9,0,.9,2.5));
g.add(wall(0,14.1,0.6,16.0,B,6.6,[],M.ext2,.6)); g.add(wall(8.55,14.1,8.85,16.0,B,6.6,[],M.ext2,.3));
g.add(wall(5.45,14.1,5.85,15.2,B,6.6,[],M.ext2,.4)); g.add(wall(12.3,14.1,12.5,14.6,B,6.6,[],M.ext2,.2));
rfloor(0.2,1.3,5.65,13.9,B,'marble','Living & Dining','69.2',L_nm(),g);
rfloor(5.85,2.2,8.65,10.7,B,'marble','Entry','16.8',L_nm(),g);
rfloor(8.85,2.2,12.3,12.2,B,'wood','Seating Area','34.6',L_nm(),g);
rfloor(10.9,2.2,12.3,4.0,B,'tile','Guest WC','',L_nm(),g);
rfloor(5.85,10.9,12.3,12.2,B,'marble','Entry / Passage','',L_nm(),g);
rfloor(5.85,12.4,12.3,13.9,B,'terr','Veranda','10.2',L_nm(),g);
rfloor(5.85,0.2,12.3,2.0,B,'terr','Courtyard (open to sky)','11.6',L_nm(),g);
g.add(F.rug(2.9,10.4,3.6,4.2)); g.add(F.sofa(2.0,9.2,0,2.6)); g.add(F.sofa(4.5,10.8,Math.PI/2,2.2));
g.add(F.coffee(2.7,10.6)); g.add(F.tv(0.35,10.6,Math.PI/2,1.6)); g.add(F.dining(2.9,5.6,0,2.2,1.05,8));
g.add(F.plant(5.2,13.2,1.1)); g.add(F.plant(0.7,2.0,1.0)); g.add(F.island(2.6,3.5,0,1.9,0.9));
g.add(F.sofa(10.7,7.2,Math.PI/2,2.4)); g.add(F.sofa(9.7,10.6,0,2.2,M.fabricB)); g.add(F.coffee(10.5,8.9));
g.add(F.tv(12.0,8.9,-Math.PI/2,1.5)); g.add(F.rug(10.5,9.0,2.6,3.0,M.rugB)); g.add(F.plant(9.3,3.0,1.0));
g.add(F.console(7.2,3.4,0,1.4)); g.add(F.rug(7.25,8.0,1.8,2.6,M.rugB)); g.add(F.plant(8.2,10.2,.9));
g.add(F.toilet(12.0,2.8,-Math.PI/2)); g.add(F.vanity(11.5,3.8,Math.PI,0.9));
g.add(F.bench(10.9,13.4,Math.PI,1.8)); g.add(F.plant(6.4,13.3,1.0)); g.add(F.plant(11.9,12.9,1.0)); g.add(F.plant(6.3,1.0,1.1));
g.add(flightW(7.3,15.2,7.3,14.1,-0.6,0.6,4,1.7));   // veranda steps (4R x 0.15)
dogleg(g,0,3.6);
g.add(flightW(0.72,12.8,0.72,7.3,0,3.6,21,1.05));    // west straight stair 21R x 0.171
g.add(slopeRail(1.27,12.6,7.4,0,3.5));
}

/* ---------------- FIRST FLOOR ---------------- */
{
const g=LV('F1','First Floor',Z1,6.4),B=Z1;
g.add(slab(0,0,12.5,14.1,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1],[1.3,8.7,5.65,13.9],[0.2,7.3,1.3,8.7]],M.conc));
g.add(slab(8.9,14.0,11.3,15.5,B,0.22,[],M.conc));
g.add(wall(0,0,5.85,0.2,B,H1,[{a:1.4,b:4.4,sill:.9}],M.ext)); g.add(wall(8.65,0,12.5,0.2,B,H1,[{a:9.6,b:11.6,sill:1.3}],M.ext));
g.add(wall(0,0.2,0.2,14.1,B,H1,[{a:1.6,b:6.6,sill:.9},{a:9.0,b:13.4,sill:0,head:7.2}],M.ext));
g.add(glaze(0,1.6,0.2,6.6,B,.9,2.4)); g.add(glaze(0,9.0,0.2,13.4,B,0,7.2));
g.add(wall(12.3,0.2,12.5,14.1,B,H1,[{a:0.6,b:3.2,sill:1.3},{a:4.8,b:7.6,sill:.9},{a:9.4,b:12.4,sill:.9}],M.ext));
g.add(wall(0,13.9,5.65,14.1,B,7.2,[{a:0.4,b:5.3,sill:0,head:7.0}],M.ext)); g.add(glaze(0.4,13.9,5.3,14.1,B,0,7.0));
g.add(wall(5.65,13.9,8.85,14.1,B,H1,[{a:6.44,b:7.94,sill:.9}],M.ext));
g.add(wall(8.65,13.9,12.5,14.1,B,H1,[{a:8.9,b:11.3,sill:0,head:2.5}],M.ext)); g.add(glaze(8.9,13.9,11.3,14.1,B,0,2.5));
g.add(wall(11.3,14.0,11.9,15.5,B,H1,[],M.ext));
g.add(wall(5.65,0.2,5.85,14.1,B,H1,[{a:0.5,b:1.9,sill:.9},{a:6.6,b:7.9,sill:0}],M.int));
g.add(wall(5.85,2.0,8.65,2.2,B,H1,[{a:0.3,b:2.65,sill:.9}],M.int)); g.add(glaze(6.15,2.0,8.5,2.2,B,.9,2.3));
g.add(wall(8.65,0.2,8.85,8.7,B,H1,[{a:0.5,b:1.9,sill:.9},{a:4.4,b:5.3,sill:0}],M.int));
g.add(wall(8.85,4.0,12.5,4.2,B,H1,[{a:9.3,b:10.2,sill:0}],M.int));
g.add(wall(8.85,8.5,10.05,8.7,B,H1,[],M.int));
g.add(wall(5.85,8.5,8.65,8.7,B,H1,[{a:0.95,b:2.45,sill:0,head:2.5}],M.int));
g.add(door(6.8,8.5,8.3,8.7,B,2.5,70,M.doorWood,true)); g.add(door(8.65,4.4,8.85,5.3,B,2.2,80));
g.add(door(9.3,4.0,10.2,4.2,B,2.2,80)); g.add(door(5.65,6.6,5.85,7.9,B,2.3,0,M.doorWhite,true));
for(const w of [[4.8,7.6],[9.4,12.4]])g.add(glaze(12.3,w[0],12.5,w[1],B,.9,2.3));
g.add(glaze(12.3,0.6,12.5,3.2,B,1.3,2.3)); g.add(glaze(1.4,0,4.4,0.2,B,.9,2.3)); g.add(glaze(9.6,0,11.6,0.2,B,1.3,2.3));
g.add(rail(8.9,15.5,11.3,15.5,B,1.05,true)); g.add(rail(8.9,14.1,8.9,15.5,B,1.05,true));
g.add(rail(1.3,8.7,5.65,8.7,B,1.05,true));
rfloor(0.2,0.2,5.65,8.7,B,'wood','Family Room','46.1',L_nm(),g);
rfloor(5.85,6.25,8.65,8.7,B,'wood','Corridor','6.4',L_nm(),g);
rfloor(8.85,0.2,12.3,4.0,B,'tile','Master Bath','13.7',L_nm(),g);
rfloor(8.85,4.2,12.3,8.5,B,'wood','Closet','14.8',L_nm(),g);
rfloor(8.85,8.7,12.3,13.9,B,'wood','Master Bedroom','29.9',L_nm(),g);
rfloor(8.9,14.0,11.3,15.5,B,'terr','Balcony','3.6',L_nm(),g);
g.add(F.sofa(1.7,3.6,Math.PI/2,2.4)); g.add(F.sofa(3.7,5.6,0,2.4,M.fabricB)); g.add(F.coffee(2.8,4.6));
g.add(F.tv(0.35,4.6,Math.PI/2,1.5)); g.add(F.rug(2.8,4.7,3.2,3.4)); g.add(F.plant(5.2,1.0,1.0)); g.add(F.plant(5.2,8.0,.9));
g.add(F.bed(10.6,11.3,Math.PI,1.9,2.15,M.fabricB)); g.add(F.rug(10.6,11.0,2.8,3.2,M.rugA)); g.add(F.tv(9.1,11.2,Math.PI/2,1.4));
g.add(F.plant(12.0,13.3,.9)); g.add(F.wardrobe(12.0,10.2,Math.PI/2,2.0)); g.add(F.bench(10.6,12.7,0,1.4));
g.add(F.vanity(10.4,0.55,0,1.8)); g.add(F.toilet(9.3,0.75,0)); g.add(F.shower(11.8,3.3,.9));
g.add(F.wardrobe(10.5,4.6,0,2.6)); g.add(F.wardrobe(12.0,6.5,Math.PI/2,2.2)); g.add(F.wardrobe(9.2,6.4,-Math.PI/2,2.4));
dogleg(g,B,2.7);
}

/* ---------------- SECOND FLOOR ---------------- */
{
const g=LV('F2','Second Floor',Z2,9.6),B=Z2;
g.add(slab(0,0,12.5,14.0,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1],[5.85,0.2,8.65,2.0]],M.conc));
g.add(slab(4.35,14.0,9.07,15.5,B,0.25,[],M.conc));       // praying room projection
g.add(slab(0.2,14.0,4.35,15.0,B,0.22,[],M.conc)); g.add(slab(8.85,14.0,11.25,15.3,B,0.22,[],M.conc));
g.add(wall(0,0,5.85,0.2,B,H2,[{a:1.2,b:4.4,sill:.9}],M.ext)); g.add(wall(8.65,0,12.5,0.2,B,H2,[{a:9.2,b:11.8,sill:.9}],M.ext));
g.add(wall(0,0.2,0.2,14.0,B,H2,[{a:1.0,b:4.0,sill:.9},{a:7.6,b:10.6,sill:.9},{a:11.2,b:12.4,sill:.9}],M.ext));
g.add(wall(12.3,0.2,12.5,14.0,B,H2,[{a:3.6,b:6.2,sill:.9},{a:9.0,b:12.0,sill:.9}],M.ext));
g.add(wall(0,13.8,5.85,14.0,B,H2,[{a:0.8,b:2.2,sill:0,head:2.5},{a:3.0,b:5.0,sill:.9}],M.ext));
g.add(wall(5.85,15.3,9.07,15.5,B,H2,[{a:6.2,b:8.7,sill:.9}],M.ext)); g.add(wall(5.65,14.0,5.85,15.5,B,H2,[],M.ext));
g.add(wall(8.85,13.8,12.5,14.0,B,H2,[{a:9.9,b:11.3,sill:0,head:2.5}],M.ext)); g.add(wall(8.65,14.0,8.85,15.5,B,H2,[],M.ext));
g.add(wall(3.95,2.0,4.15,8.5,B,H2,[{a:4.38,b:5.2,sill:0}])); g.add(wall(4.15,2.0,5.85,2.2,B,H2,[{a:4.5,b:5.5,sill:0}]));
g.add(wall(5.65,2.0,5.85,14.0,B,H2,[{a:6.72,b:7.54,sill:0},{a:9.14,b:9.76,sill:0}])); 
g.add(wall(4.15,6.59,5.85,6.79,B,H2,[{a:4.68,b:5.5,sill:0}])); g.add(wall(4.15,8.3,5.85,8.5,B,H2,[{a:4.6,b:5.42,sill:0}]));
g.add(wall(3.95,9.8,12.5,10.0,B,H2,[{a:4.23,b:5.05,sill:0},{a:6.84,b:7.66,sill:0}],M.int));
g.add(wall(8.65,2.0,8.85,8.7,B,H2,[{a:6.92,b:7.81,sill:0},{a:0.5,b:1.9,sill:.9}]));
g.add(wall(5.85,2.0,8.65,2.2,B,H2,[{a:0.3,b:2.65,sill:.9}]));
g.add(wall(8.85,8.5,12.5,8.7,B,H2,[],M.int)); g.add(wall(10.4,0.2,10.6,3.43,B,H2,[{a:2.37,b:3.19,sill:0},{a:0.5,b:1.9,sill:.9}]));
g.add(wall(10.4,3.23,12.5,3.43,B,H2,[])); g.add(wall(10.4,12.1,10.6,14.0,B,H2,[{a:12.27,b:13.09,sill:0}]));
g.add(wall(10.6,11.9,12.5,12.1,B,H2,[])); g.add(wall(8.85,2.0,10.4,2.2,B,H2,[{a:0.3,b:1.4,sill:.9}]));
const dr=(x0,y0,x1,y1,a)=>g.add(door(x0,y0,x1,y1,B,2.2,a));
dr(8.65,6.92,8.85,7.81,80); dr(3.95,4.38,4.15,5.2,80); dr(10.4,2.37,10.6,3.19,80); dr(10.4,12.27,10.6,13.09,80);
dr(6.84,9.8,7.66,10.0,75); dr(4.23,9.8,5.05,10.0,75); dr(5.65,6.72,5.85,7.54,80); dr(5.65,9.14,5.85,9.76,80); dr(4.6,8.3,5.42,8.5,75);
for(const w of [[3.6,6.2],[9.0,12.0]])g.add(glaze(12.3,w[0],12.5,w[1],B,.9,2.4));
g.add(glaze(0,1.0,0.2,4.0,B,.9,2.4)); g.add(glaze(0,7.6,0.2,10.6,B,.9,2.4)); g.add(glaze(0,11.2,0.2,12.4,B,.9,2.4));
g.add(glaze(1.2,0,4.4,0.2,B,.9,2.4)); g.add(glaze(9.2,0,11.8,0.2,B,.9,2.4)); g.add(glaze(6.2,15.3,8.7,15.5,B,.9,2.4));
g.add(glaze(3.0,13.8,5.0,14.0,B,.9,2.4)); g.add(glaze(6.15,2.0,8.5,2.2,B,.9,2.3));
g.add(rail(0.2,15.0,4.35,15.0,B,1.05,true)); g.add(rail(4.35,15.0,4.35,14.0,B,1.05,true)); g.add(rail(0.2,14.0,0.2,15.0,B,1.05,true));
g.add(rail(8.85,15.3,11.25,15.3,B,1.05,true)); g.add(rail(11.25,14.0,11.25,15.3,B,1.05,true));
rfloor(0.2,0.2,5.65,6.59,B,'wood','Bedroom 1','30.5',L_nm(),g);
rfloor(4.15,2.0,5.65,5.2,B,'tile','Shower 1','4.8',L_nm(),g);
rfloor(4.15,6.79,5.65,8.3,B,'wood','Closet niche','',L_nm(),g);
rfloor(0.2,8.5,5.65,12.7,B,'wood','Office','22.5',L_nm(),g);
rfloor(4.15,10.0,5.65,13.8,B,'tile','Shower (Office)','6.0',L_nm(),g);
rfloor(5.85,6.25,8.65,9.8,B,'wood','Corridor','9.9',L_nm(),g);
rfloor(5.85,10.0,8.85,15.3,B,'tile','Praying Room','15.5',L_nm(),g);
rfloor(8.85,2.2,12.3,8.5,B,'wood','Bedroom 2','17.4',L_nm(),g);
rfloor(10.6,0.2,12.3,3.23,B,'tile','Shower 2','5.2',L_nm(),g);
rfloor(8.85,8.7,12.3,13.8,B,'wood','Bedroom 3','16.0',L_nm(),g);
rfloor(10.6,12.1,12.3,13.8,B,'tile','Shower 3','3.1',L_nm(),g);
rfloor(0.2,14.0,4.35,15.0,B,'terr','Balcony (Office)','8.6',L_nm(),g);
rfloor(8.85,14.0,11.25,15.3,B,'terr','Balcony (Bed 3)','3.1',L_nm(),g);
g.add(F.bed(4.1,1.9,0,1.7,2.1,M.fabricA)); g.add(F.wardrobe(1.9,6.3,Math.PI,2.4)); g.add(F.rug(3.8,4.2,2.6,2.6,M.rugB));
g.add(F.bed(10.5,3.9,0,1.6,2.0,M.fabricB)); g.add(F.wardrobe(9.9,8.2,Math.PI,1.8)); g.add(F.rug(10.6,6.2,2.6,2.2,M.rugA));
g.add(F.bed(10.6,11.6,Math.PI,1.5,2.0,M.fabricA)); g.add(F.wardrobe(9.6,13.5,Math.PI,1.6));
g.add(F.desk(1.7,11.4,0)); g.add(F.shelf(5.2,10.6,-Math.PI/2,2.2)); g.add(F.rug(2.8,10.2,2.6,2.2,M.rugB)); g.add(F.plant(5.1,12.3,.9));
g.add(F.shower(0.95,1.0,.9)); g.add(F.toilet(1.7,4.6,Math.PI));
g.add(F.shower(11.8,0.95,.9)); g.add(F.toilet(11.9,2.6,-Math.PI/2));
g.add(F.shower(11.8,12.95,.9)); g.add(F.toilet(11.0,13.5,0));
g.add(F.shower(5.2,13.2,.9)); g.add(F.toilet(4.5,12.9,Math.PI/2));
g.add(F.prayer(7.3,12.6,Math.PI)); g.add(F.rug(7.3,12.4,2.2,2.6,M.rugA));
dogleg(g,B,3.0);
}

/* ---------------- ROOF + TERRACE (mislabeled plan) ---------------- */
{
const g=LV('R','Roof + Terrace',ZR,12.8),B=ZR;
g.add(slab(0,0,12.5,14.0,B,0.25,[[WELL.x0,WELL.y0,WELL.x1,WELL.y1]],M.conc));
g.add(wall(0,0,5.85,0.2,B,H2,[],M.ext)); g.add(wall(8.65,0,12.5,0.2,B,H2,[],M.ext));
g.add(wall(0,0.2,0.2,8.5,B,H2,[],M.ext)); g.add(wall(12.3,0.2,12.5,8.5,B,H2,[{a:3.2,b:6.6,sill:.9}],M.ext));
g.add(wall(5.65,0.2,5.85,2.0,B,H2,[{a:0.5,b:1.9,sill:.9}],M.ext));
g.add(wall(5.85,2.0,8.65,2.2,B,2.9,[{a:0.3,b:2.65,sill:.9}],M.ext)); g.add(wall(5.65,2.0,5.85,6.6,B,2.9,[]));
g.add(wall(8.65,2.0,8.85,6.6,B,2.9,[]));
g.add(wall(8.65,0.2,8.85,2.0,B,H2,[{a:0.5,b:1.9,sill:.9}],M.ext));
g.add(wall(8.85,2.6,12.5,2.8,B,H2,[{a:9.0,b:10.4,sill:0}],M.ext));
g.add(wall(0.2,8.3,5.65,8.5,B,H2,[{a:0.4,b:3.2,sill:.9}],M.ext));
g.add(wall(3.4,2.8,5.65,3.0,B,H2,[{a:4.4,b:5.4,sill:0}],M.int)); g.add(wall(3.3,3.0,3.4,7.0,B,H2,[],M.int));
g.add(wall(3.28,7.0,5.65,7.2,B,H2,[],M.int));
g.add(wall(5.65,6.6,5.85,8.3,B,H2,[{a:6.9,b:7.8,sill:0}],M.int));
g.add(door(5.65,6.9,5.85,7.8,B,2.2,70)); g.add(door(8.85,9.0,10.4,2.8,B,2.2,0));
g.add(glaze(5.95,2.0,8.55,2.2,B,.9,2.7)); g.add(glaze(5.65,0.5,5.85,1.9,B,.9,2.5)); g.add(glaze(8.65,0.5,8.85,1.9,B,.9,2.5));
g.add(glaze(12.3,3.2,12.5,6.6,B,.9,2.5)); g.add(glaze(0.4,8.3,3.2,8.5,B,.9,2.5));
// parapets
g.add(wall(0,13.8,5.45,14.0,B,1.05,[],M.ext2)); g.add(wall(8.86,13.8,12.5,14.0,B,1.05,[],M.ext2));
g.add(wall(5.65,14.0,5.85,15.2,B,1.05,[],M.ext2,.2)); g.add(wall(8.65,14.0,8.85,15.0,B,1.05,[],M.ext2));
g.add(wall(11.25,14.0,11.85,16.0,B,1.05,[],M.ext2,.6)); g.add(wall(4.35,15.3,11.25,15.5,B,1.05,[],M.ext2));
g.add(wall(0.4,14.66,3.95,14.86,B,1.05,[],M.ext2)); g.add(wall(0,14.0,0.4,15.0,B,1.05,[],M.ext2));
g.add(wall(3.95,14.2,4.35,15.5,B,1.05,[],M.ext2,.4));
g.add(wall(0,8.5,0.2,13.8,B,1.05,[],M.ext2)); g.add(wall(12.3,8.5,12.5,13.8,B,1.05,[],M.ext2));
g.add(rail(5.85,6.6,8.65,6.6,B,1.05,true));
rfloor(0.2,0.2,5.65,8.3,B,'terr','Spa & Gym','44.1',L_nm(),g);
rfloor(3.4,3.0,5.65,7.0,B,'tile','WC / Shower','',L_nm(),g);
rfloor(8.85,0.2,12.3,2.6,B,'tile','Kitchen','8.3',L_nm(),g);
rfloor(8.85,2.8,12.3,8.5,B,'wood','Bar','19.3',L_nm(),g);
rfloor(0.2,8.5,12.3,13.8,B,'terr','Terrace','64.2',L_nm(),g);
g.add(F.jacuzzi(4.3,1.6,1.0)); for(let i=0;i<4;i++)g.add(F.lounger(0.85+i*1.15,4.4,Math.PI/2));
g.add(F.shower(4.6,3.7,.9)); g.add(F.toilet(5.2,6.4,Math.PI/2)); g.add(F.shelf(3.6,5.0,-Math.PI/2,2.4));
g.add(bx(.9,.35,1.9,M.black,4.6,0,6.0)); g.add(bx(.7,.12,1.6,M.fabricB,4.6,.35,7.2));
g.add(F.counter(8.95,0.3,12.2,0.85)); g.add(F.sinkIn(10.4,0.55)); g.add(F.cook(11.3,0.55)); g.add(F.island(10.6,1.9,0,1.8,.8));
g.add(F.barC(10.6,4.0,0,2.6)); for(const x of [9.6,10.4,11.2,12.0])g.add(F.stool(x,3.3));
g.add(F.tv(12.15,5.2,-Math.PI/2,1.4)); g.add(F.sofa(9.6,6.8,0,2.0,M.fabC)); g.add(F.shelf(9.1,7.9,Math.PI,1.8));
g.add(F.dining(2.8,10.6,0,2.2,1.0,6)); g.add(F.sofa(2.6,13.0,Math.PI,2.4,M.fabricB)); g.add(F.coffee(2.6,12.2));
g.add(F.rug(2.6,12.4,3.4,2.2,M.rugB)); g.add(F.plant(0.8,13.2,1.1)); g.add(F.plant(5.3,9.2,1.0)); g.add(F.plant(8.3,13.3,1.0));
g.add(F.lounger(7.4,11.2,Math.PI/2)); g.add(F.lounger(7.4,12.6,Math.PI/2));
{const y=B+2.5;for(const [x,z] of [[0.7,9.3],[4.9,9.3],[0.7,12.7],[4.9,12.7]])g.add(bx(.12,2.5,.12,M.woodD,x,B,z));
 for(let i=0;i<6;i++)g.add(bx(4.5,.08,.12,M.woodD,2.8,y,9.3+i*.68));}
dogleg(g,B,0.01);
LEVELS[LEVELS.length-1].g.children.pop();
}
/* ============================== SITE ============================== */
const site=new THREE.Group(); site.position.y=-0.6; scene.add(site);
const rampGroup=new THREE.Group(); site.add(rampGroup);
{
 const gt=T.grass.clone(); gt.needsUpdate=true; gt.repeat.set(12,12);
 const gr=bx(44,.3,42,S({map:gt,roughness:1}),6.2,-.32,9); gr.castShadow=false; site.add(gr);
 const pt=T.pave.clone(); pt.needsUpdate=true; pt.repeat.set(8,2);
 const pave=bx(16,.08,3.6,S({map:pt,roughness:.9}),6.2,-.02,17.2); pave.castShadow=false; site.add(pave);
 const wt=T.terraz.clone(); wt.needsUpdate=true; wt.repeat.set(1,8);
 site.add(bx(2.2,.08,8.5,S({map:wt,roughness:.9}),7.3,-.02,22.5));
 const cw=S({map:(()=>{const t=T.plaster.clone();t.needsUpdate=true;t.repeat.set(10,.6);return t;})(),color:0xbfb29a,roughness:.95});
 site.add(wall(-15,31,27,31.3,0,2.2,[],cw,.3)); site.add(wall(-15.3,-12,-15,31.3,0,2.2,[],cw,.3));
 site.add(wall(27,-12,27.3,31.3,0,2.2,[],cw,.3)); site.add(wall(-15,-12.3,27,-12,0,2.2,[],cw,.3));
 site.add(wall(-15,31,5.6,31.3,0,2.2,[],cw,.3));
 const st=S({map:T.concrete.clone(),roughness:.8}); st.map.needsUpdate=true; st.map.repeat.set(2,2);
 site.add(bx(.5,2.7,.5,st,5.9,0,31.15)); site.add(bx(.5,2.7,.5,st,8.7,0,31.15));
 site.add(bx(2.3,.12,3.0,S({map:pt,roughness:.9}),7.3,-.02,29.6));
 // hedge + flower beds along the front
 for(let x=-13;x<26;x+=1.4){ if(x>5&&x<9.5) continue; const h=cyl(.55,.7,M.leaf,x,0,29.6); h.castShadow=false; site.add(h);}
 for(const[x,z,m] of [[-2,18.2,M.fabC],[10.6,18.2,M.fabD],[-4.5,18.2,M.fabD],[13.5,18.2,M.fabC]]){const f=cyl(.5,.35,M.leaf,x,0,z);f.castShadow=false;site.add(f);site.add(cyl(.3,.22,m,x,.3,z));}
 site.add(F.tree(-6,4,1.25)); site.add(F.tree(20.5,5,1.4)); site.add(F.tree(-5,22,1.1));
 site.add(F.tree(21,21,1.3)); site.add(F.tree(17.5,-6,1.2)); site.add(F.tree(-8,-7,1.3));
 site.add(F.plant(4.9,16.6,1.3)); site.add(F.plant(10.0,16.6,1.3));
}

/* ============================== LABELS ============================== */
function mkLabel(text,area){
  const c=document.createElement('canvas'); const g=c.getContext('2d');
  const f='600 34px system-ui, sans-serif'; g.font=f;
  const label=text+(area?`  ·  ${area} m²`:'');
  const w=Math.ceil(g.measureText(label).width)+44; c.width=w; c.height=64;
  const gg=c.getContext('2d');
  gg.fillStyle='rgba(24,28,34,.82)'; gg.beginPath(); gg.roundRect(0,0,w,64,14); gg.fill();
  gg.fillStyle='#fff'; gg.font=f; gg.textBaseline='middle'; gg.fillText(label,22,34);
  const t=new THREE.CanvasTexture(c); t.colorSpace=THREE.SRGBColorSpace;
  const m=new THREE.SpriteMaterial({map:t,depthTest:true,transparent:true});
  const s=new THREE.Sprite(m); s.scale.set(w/150,64/150,1); return s;
}
const labelObjs=[];
for(const L of LEVELS){
  for(const r of roomMeshes){ if(r.userData.lv!==L.name) continue;
    if(!r.userData.nm) continue;
    const s=mkLabel(r.userData.nm,r.userData.ar);
    s.position.set(r.position.x,L.base+1.7,r.position.z);
    L.g.add(s); labelObjs.push(s);
  }
}

/* interior ceiling lights */
const LAMPS={B:[[3,3],[2.5,7.4],[2.5,12],[7,11],[10.5,4],[10.5,8],[9.8,11.5],[6,16],[3.5,17.5],[9.5,16.5]],
 G:[[3,5],[2.8,10],[10.5,5],[7,7]],F1:[[2.8,4],[10.6,11],[10.5,6]],
 F2:[[3,3],[7,8],[10.5,5],[10.5,11],[2.8,11]],R:[[3,4],[10.5,5],[3,11]]};
for(const L of LEVELS){ for(const [x,z] of LAMPS[L.id]||[]){
  const pl=new THREE.PointLight(0xffe2b8,85,0,2); pl.position.set(x,L.base+1.45,z); L.g.add(pl);
  const d=cyl(.16,.05,M.light2,x,L.base+1.48,z); d.castShadow=false; L.g.add(d); } }

/* ============================== SCENE ASSEMBLY ============================== */
for(const L of LEVELS) scene.add(L.g);
const levelIdx={B:0,G:1,F1:2,F2:3,R:4};

/* ============================== UI STATE ============================== */
const cutPlane=new THREE.Plane(new THREE.Vector3(0,-1,0),11);
const fill=new THREE.PointLight(0xfff2e0,0,0,1.5); scene.add(fill);
const state={slice:'all',explode:0,labels:true,cut:false,cutY:11,sunAz:145,sunEl:42};
function applySlice(){
  const idx={B:0,G:1,F1:2,F2:3,R:4};
  const one=state.slice!=='all';
  LEVELS.forEach((L,i)=>{L.g.visible=!one||i===idx[state.slice];});
  site.visible=!one||state.slice==='G';
  if(one){ const L=LEVELS[idx[state.slice]];
    // dollhouse: cut walls 1.6 m above this floor so rooms are visible
    cutPlane.constant=L.base+L.g.position.y+(state.slice==='R'?1.4:1.6);
    renderer.clippingPlanes=[cutPlane];
    const k=state.explode;
    controls.target.set(6.2,L.base+L.lift*k+0.3,state.slice==='B'?10:7.5);
    camera.position.set(9,L.base+L.lift*k+19,19);
    fill.intensity=(state.slice==='B'?2200:1100); fill.position.set(6.2,L.base+8,(state.slice==='B'?11:7.5));
  } else { renderer.clippingPlanes=state.cut?[cutPlane]:[]; if(state.cut)cutPlane.constant=state.cutY; fill.intensity=state.explode>0?500:0; fill.position.set(6.2,14,8); }
  applyLabels();
}
function applyExplode(){
  LEVELS.forEach(L=>{L.g.position.y=L.lift*state.explode;});
}
function applyLabels(){
  labelObjs.forEach(s=>{s.visible=state.labels&&s.parent.visible;});
}
function applyCut(){ applySlice(); }


/* buttons */
const sliceBtns=[...document.querySelectorAll('[data-slice]')];
sliceBtns.forEach(b=>b.addEventListener('click',()=>{
  state.slice=b.dataset.slice;
  sliceBtns.forEach(x=>x.classList.toggle('on',x===b));
  applySlice(); applyLabels();
}));
$('explodeR').addEventListener('input',e=>{state.explode=parseFloat(e.target.value);applyExplode();});
$('explodeC').addEventListener('change',e=>{state.explode=e.target.checked?1:0;$('explodeR').value=state.explode;applyExplode();if(state.slice==='all'){camera.position.set(30,30,40);controls.target.set(6.2,6.5,8);}else applySlice();});
$('labelsC').addEventListener('change',e=>{state.labels=e.target.checked;applyLabels();});
$('cutC').addEventListener('change',e=>{state.cut=e.target.checked;applyCut();});
$('cutR').addEventListener('input',e=>{state.cutY=parseFloat(e.target.value);applyCut();});
$('sunR').addEventListener('input',e=>{state.sunEl=parseFloat(e.target.value);setSun(state.sunAz,state.sunEl);});
$('azR').addEventListener('input',e=>{state.sunAz=parseFloat(e.target.value);setSun(state.sunAz,state.sunEl);});
$('resetB').addEventListener('click',()=>{camera.position.set(27,15,31);controls.target.set(6.2,3.5,8.5);state.explode=0;$('explodeR').value=0;$('explodeC').checked=false;applyExplode();state.cut=false;$('cutC').checked=false;applyCut();});
applySlice(); applyLabels(); applyCut();
setTimeout(()=>{const l=$('load');l.style.opacity=0;setTimeout(()=>l.remove(),700);},500);

/* hover info */
const ray=new THREE.Raycaster(); const mouse=new THREE.Vector2(); let hoverDiv=$('info');
addEventListener('pointermove',e=>{
  mouse.x=(e.clientX/innerWidth)*2-1; mouse.y=-(e.clientY/innerHeight)*2+1;
  ray.setFromCamera(mouse,camera);
  const hits=ray.intersectObjects(roomMeshes.filter(m=>m.parent&&m.parent.visible&&m.userData.room),false);
  roomMeshes.forEach(m=>m.material.emissive&&m.material.emissive.setHex(0));
  if(hits.length){const m=hits[0].object;
    m.material.emissive=new THREE.Color(0x224466);
    hoverDiv.style.display='block';
    hoverDiv.innerHTML=`<b>${m.userData.nm||'—'}</b>${m.userData.ar?` · ${m.userData.ar} m²`:''}<span>${m.userData.lv}</span>`;
    hoverDiv.style.left=(e.clientX+14)+'px'; hoverDiv.style.top=(e.clientY+14)+'px';
  } else hoverDiv.style.display='none';
});

/* compass */
const comp=$('needle');
function updCompass(){const a=Math.atan2(camera.position.x-controls.target.x,camera.position.z-controls.target.z);comp.style.transform=`rotate(${a*180/Math.PI}deg)`;}
controls.addEventListener('change',updCompass); updCompass();

/* loop */
renderer.setAnimationLoop(()=>{
  controls.update();
  renderer.render(scene,camera);
});
addEventListener('resize',()=>{camera.aspect=innerWidth/innerHeight;camera.updateProjectionMatrix();renderer.setSize(innerWidth,innerHeight);});
"""

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Ethiopian Villa — 3D (Option 1)</title>
<style>
  :root{--panel:rgba(16,20,27,.82);--line:rgba(255,255,255,.1);--acc:#6ea8ff;--tx:#eef2f7;--mut:#9aa8bb}
  *{box-sizing:border-box;margin:0;padding:0}
  html,body{height:100%;overflow:hidden;background:#0e1218;font-family:'Segoe UI Variable Display','Segoe UI',system-ui,-apple-system,sans-serif;color:var(--tx)}
  #app{position:fixed;inset:0}
  canvas{display:block}
  .glass{background:var(--panel);border:1px solid var(--line);backdrop-filter:blur(14px) saturate(1.3);-webkit-backdrop-filter:blur(14px) saturate(1.3);box-shadow:0 10px 40px rgba(0,0,0,.45),inset 0 1px 0 rgba(255,255,255,.06);border-radius:18px}
  .bar{position:fixed;left:50%;transform:translateX(-50%);z-index:10}
  #sliceBar{top:14px;display:flex;gap:6px;align-items:center;padding:8px 10px}
  #sliceBar .t{font-size:11px;letter-spacing:.16em;color:var(--mut);margin:0 8px 0 6px;font-weight:600}
  .btn{border:0;background:transparent;color:#cfd8e4;border-radius:12px;padding:9px 16px;font-size:13px;font-weight:500;cursor:pointer;transition:.18s;white-space:nowrap;font-family:inherit}
  .btn:hover{background:rgba(255,255,255,.09);color:#fff}
  .btn.on{background:linear-gradient(180deg,#8db9ff,#5f97f5);color:#0b1220;font-weight:700;box-shadow:0 4px 14px rgba(90,150,245,.45)}
  #toolBar{top:74px;display:flex;gap:16px;align-items:center;padding:9px 16px;font-size:12.5px;color:#c9d3df}
  .tool{display:flex;gap:8px;align-items:center;cursor:pointer;user-select:none}
  .tool:hover{color:#fff}
  .tool input[type=range]{width:96px;accent-color:var(--acc);cursor:pointer}
  .tool input[type=checkbox]{accent-color:var(--acc);width:16px;height:16px;cursor:pointer}
  #resetB{border:1px solid var(--line);background:rgba(255,255,255,.06);color:#dfe6ee;border-radius:10px;padding:6px 12px;font-size:12px;cursor:pointer;font-family:inherit}
  #resetB:hover{background:rgba(255,255,255,.14)}
  #title{position:fixed;top:14px;left:16px;z-index:10;padding:12px 18px;max-width:300px}
  #title h1{font-size:15px;font-weight:700}
  #title p{font-size:11.5px;color:var(--mut);margin-top:4px;line-height:1.45}
  #info{position:fixed;z-index:20;display:none;pointer-events:none;background:rgba(12,16,22,.94);border:1px solid rgba(255,255,255,.14);border-radius:12px;padding:9px 13px;font-size:12.5px;box-shadow:0 8px 24px rgba(0,0,0,.5)}
  #info b{font-size:13.5px} #info span{display:block;color:var(--mut);font-size:10.5px;margin-top:3px;letter-spacing:.08em;text-transform:uppercase}
  #hint{bottom:14px;padding:8px 18px;font-size:12px;color:#b6c2d1}
  #compass{position:fixed;bottom:16px;right:16px;z-index:10;width:60px;height:60px;border-radius:50%;display:flex;align-items:center;justify-content:center}
  #needle{width:0;height:0;border-left:7px solid transparent;border-right:7px solid transparent;border-bottom:22px solid #e05252;position:relative;transform-origin:50% 70%}
  #needle:after{content:'N';position:absolute;top:-24px;left:-5px;font-size:10px;color:#fff;font-weight:700}
  #legend{top:112px;left:16px;bottom:auto;z-index:10;padding:12px 16px;font-size:11.5px;color:#b4c0ce;line-height:1.7;max-width:260px}
  #legend b{color:#fff;font-size:12.5px}
  #load{position:fixed;inset:0;z-index:50;background:#0e1218;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:16px;transition:opacity .6s;color:#cfd8e4;font-size:14px;letter-spacing:.08em}
  #load .ring{width:46px;height:46px;border-radius:50%;border:3px solid rgba(255,255,255,.12);border-top-color:var(--acc);animation:sp 1s linear infinite}
  @keyframes sp{to{transform:rotate(360deg)}}
  @media(max-width:900px){#legend,#title{display:none}#toolBar{top:118px;flex-wrap:wrap;justify-content:center;width:94vw}}
</style>
<script type="importmap">
{"imports":{
  "three":"data:text/javascript;base64,__THREE__",
  "three/addons/controls/OrbitControls.js":"data:text/javascript;base64,__ORBIT__",
  "three/addons/objects/Sky.js":"data:text/javascript;base64,__SKY__"
}}
</script>
</head>
<body>
<div id="app"></div>
<div id="load"><div class="ring"></div><div>Building your villa…</div></div>
<div id="title" class="glass"><h1>Ethiopian Villa — 3D</h1><p>Option 1 house · Option 1 basement · real plan dimensions (12.5 × 14.0 m footprint)</p></div>
<div id="sliceBar" class="bar glass">
  <span class="t">FLOOR SLICE</span>
  <button class="btn on" data-slice="all">All (B+G+3)</button>
  <button class="btn" data-slice="R">Terrace + Roof</button>
  <button class="btn" data-slice="F2">2nd Floor</button>
  <button class="btn" data-slice="F1">1st Floor</button>
  <button class="btn" data-slice="G">Ground (G)</button>
  <button class="btn" data-slice="B">Basement (B)</button>
</div>
<div id="toolBar" class="bar glass">
  <label class="tool"><input type="checkbox" id="explodeC"> Exploded view</label>
  <label class="tool">Gap <input type="range" id="explodeR" min="0" max="1.6" step="0.01" value="0"></label>
  <label class="tool"><input type="checkbox" id="labelsC" checked> Room labels</label>
  <label class="tool"><input type="checkbox" id="cutC"> Section cut</label>
  <label class="tool"><input type="range" id="cutR" min="-4" max="13" step="0.1" value="11"></label>
  <label class="tool">Sun <input type="range" id="sunR" min="8" max="80" step="1" value="42"></label>
  <label class="tool">Az <input type="range" id="azR" min="0" max="360" step="1" value="145"></label>
  <button id="resetB">Reset view</button>
</div>
<div id="legend" class="glass"><b>Levels</b><br>B&nbsp; Basement −3.60 m · traditional kitchen, store, laundry, maid room, kids room<br>G&nbsp; Ground ±0.00 · living &amp; dining, seating area, entry, veranda<br>1&nbsp; First +3.60 m · family room, master suite<br>2&nbsp; Second +6.30 m · 3 bedrooms, office, prayer room<br>R&nbsp; Roof +9.30 m · spa, kitchen, bar, terrace<br><br>Hover any room for its name and area from the plan</div>
<div id="hint" class="bar glass">Drag to orbit · Scroll to zoom · Right-drag to pan</div>
<div id="compass" class="glass"><div id="needle"></div></div>
<div id="info"></div>
<script type="module">
__JS__
</script>
</body>
</html>
"""

html = (HTML.replace("__THREE__", js_three)
            .replace("__ORBIT__", js_orbit)
            .replace("__SKY__", js_sky)
            .replace("__JS__", JS))
OUT.write_text(html, encoding="utf-8")
print("written:", OUT, f"{OUT.stat().st_size/1e6:.2f} MB")
