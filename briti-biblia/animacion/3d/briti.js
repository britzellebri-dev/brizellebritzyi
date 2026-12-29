// Briti en 3D hecha con código (three.js). Todo depende solo del tiempo t: dibujar(t).
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
const C={mor:0x7a35c4,mor2:0x5a1fa0,mag:0xe8189a,cre:0xffd9b8,ama:0xffd60a,tur:0x18b9b4,ros:0xff4fae,lil:0x9a5cf0};
const mat=(c,o={})=>new T.MeshPhysicalMaterial({color:c,roughness:.62,sheen:.28,sheenRoughness:.5,sheenColor:new T.Color(c).lerp(new T.Color(0xffffff),.45),envMapIntensity:.55,...o});
const gl=(c,o={})=>mat(c,{roughness:.28,sheen:0,clearcoat:.6,clearcoatRoughness:.25,...o});
const V=(x,y,z)=>new T.Vector3(x,y,z);
const M=(g,m,p,x=0,y=0,z=0)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p&&p.add(o);return o};
const bola=(p,m,x,y,z,a,b=a,c=a)=>{const o=M(new T.SphereGeometry(1,64,44),m,p,x,y,z);o.scale.set(a,b,c);return o};
const G=(p,x=0,y=0,z=0)=>{const g=new T.Group();g.position.set(x,y,z);p&&p.add(g);return g};
// tubo que cambia de grosor (mechones, cola, brazos)
function tubo(pts,rad,m,p,col){const c=new T.CatmullRomCurve3(pts),n=36,k=18,g=new T.TubeGeometry(c,n,1,k,false),a=g.attributes.position,cs=[];
 for(let i=0;i<=n;i++){const u=i/n,q=c.getPointAt(u),f=u*(rad.length-1),j=Math.min(Math.floor(f),rad.length-2),s=f-j,w=s*s*(3-2*s),r=rad[j]*(1-w)+rad[j+1]*w;
  for(let h=0;h<=k;h++){const d=i*(k+1)+h,v=V(a.getX(d),a.getY(d),a.getZ(d)).sub(q).multiplyScalar(r).add(q);a.setXYZ(d,v.x,v.y,v.z);if(col){const z=col(u);cs.push(z.r,z.g,z.b)}}}
 if(col)g.setAttribute('color',new T.Float32BufferAttribute(cs,3));g.computeVertexNormals();return M(g,m,p)}
function estrellaG(r,e=.12,red=.58){const s=new T.Shape(),P=[];for(let i=0;i<10;i++){const a=Math.PI/2+i*Math.PI/5,q=i%2?r*red:r;P.push(new T.Vector2(Math.cos(a)*q,Math.sin(a)*q))}
 const mid=(a,b)=>a.clone().lerp(b,.5);s.moveTo(...mid(P[9],P[0]).toArray());for(let i=0;i<10;i++){const m=mid(P[i],P[(i+1)%10]);s.quadraticCurveTo(P[i].x,P[i].y,m.x,m.y)}
 const g=new T.ExtrudeGeometry(s,{depth:e,bevelEnabled:true,bevelSize:r*.14,bevelThickness:r*.14,bevelSegments:5,curveSegments:6});g.translate(0,0,-e/2);return g}
const play=(p,x,y,z,r)=>{const d=M(new T.CylinderGeometry(r,r,.04,32),gl(C.ros),p,x,y,z);d.rotation.x=Math.PI/2;const s=new T.Shape();s.moveTo(-r*.3,r*.45);s.lineTo(r*.5,0);s.lineTo(-r*.3,-r*.45);M(new T.ExtrudeGeometry(s,{depth:.02,bevelEnabled:false}),gl(0xffffff),p,x,y,z+.02)};

export function crearBriti(){
 const B=G(),cab=G(B,0,2.5,0),mor=mat(C.mor),mor2=mat(C.mor2),mag=mat(C.mag),ama=gl(C.ama),tur=gl(C.tur),ros=gl(C.ros);
 const torso=G(B,0,0,0);
 bola(torso,mor,0,1.12,0,.66,.76,.56);bola(torso,mat(C.cre),0,1.05,.17,.48,.61,.46);
 // cabeza
 const R=[1.12,.98,.92];bola(cab,mor,0,0,0,...R);
 const cv=document.createElement('canvas');cv.width=cv.height=1024;const x=cv.getContext('2d'),tx=new T.CanvasTexture(cv);tx.colorSpace=T.SRGBColorSpace;tx.anisotropy=8;
 {const n=48,p=[],uv=[],nr=[],id=[];for(let j=0;j<=n;j++)for(let i=0;i<=n;i++){const u=i/n,v=j/n,a=(u-.5)*2.36,b=(v-.5)*2.0,d=[Math.sin(a)*Math.cos(b),Math.sin(b),Math.cos(a)*Math.cos(b)];p.push(d[0]*R[0]*1.006,d[1]*R[1]*1.006,d[2]*R[2]*1.006);const q=V(d[0]/R[0],d[1]/R[1],d[2]/R[2]).normalize();nr.push(q.x,q.y,q.z);uv.push(u,v);if(i<n&&j<n){const k=j*(n+1)+i;id.push(k,k+1,k+n+2,k,k+n+2,k+n+1)}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('normal',new T.Float32BufferAttribute(nr,3));g.setAttribute('uv',new T.Float32BufferAttribute(uv,2));g.setIndex(id);
  const f=M(g,mat(0xffffff,{map:tx,transparent:true,sheen:.15}),cab);f.castShadow=false}
 bola(cab,gl(0xf0559b),0,-.17,.95,.085,.06,.05);
 // mechón y coletas
 const mm=mat(0xffffff,{vertexColors:true}),deg=(a,b)=>{const A=new T.Color(a),D=new T.Color(b);return u=>A.clone().lerp(D,T.MathUtils.smoothstep(u,.25,.8))};
 const flq=G(cab,0,.8,.45);
 tubo([V(-.12,.12,-.2),V(.14,.34,.12),V(.4,.16,.36),V(.36,-.14,.5),V(.18,-.3,.56)],[.1,.25,.24,.15,.02],mm,flq,deg(C.mag,C.mag));
 tubo([V(.16,.14,-.15),V(-.08,.3,.16),V(-.3,.1,.36),V(-.3,-.14,.46),V(-.12,-.3,.54)],[.1,.23,.21,.13,.02],mm,flq,deg(C.mor2,C.mor));
 tubo([V(.05,.2,.05),V(.02,.26,.3),V(.02,.02,.5),V(.06,-.26,.58),V(.16,-.4,.56)],[.1,.2,.18,.1,.02],mm,flq,deg(C.mag,0xb01fc0));
 const col=[-1,1].map(s=>{const g=G(cab,s*1.02,.42,-.12);M(new T.TorusGeometry(.13,.07,14,28),ama,g).rotation.y=Math.PI/2;
  for(let i=0;i<6;i++){const a=-.9+i*.42,l=.5+.1*Math.sin(i*2.3);tubo([V(0,0,0),V(s*l*.5,Math.sin(a)*.3+.08,Math.cos(i*1.9)*.14),V(s*l,Math.sin(a)*.62,Math.cos(i*1.9)*.2)],[.09,.19,.015],mm,g,i%2?deg(C.mag,C.mag):deg(C.mor,C.mag))}return g});
 // audífonos
 const cols=[C.ros,C.ama,C.mor2,C.ros,C.ama,C.mor2,C.tur,C.ros];cols.forEach((c,i)=>{const t=M(new T.TorusGeometry(1.1,.085,16,14,Math.PI*.8/8+.004),gl(c),cab,0,-.02,.02);t.scale.set(1.06,1,1);t.rotation.z=Math.PI*.1+i*Math.PI*.8/8});
 [-1,1].forEach(s=>{const g=G(cab,s*1.1,-.12,.05);g.rotation.y=s*Math.PI/2;const d=(r,h,z,m)=>{const c=M(new T.CylinderGeometry(r,r,h,40),m,g,0,0,z);c.rotation.x=Math.PI/2;return c};
  M(new T.TorusGeometry(.26,.11,18,40),tur,g,0,0,.02);d(.3,.16,.14,ros);d(.22,.06,.24,gl(0xff7cc6));M(estrellaG(.15,.04),ama,g,0,0,.3)});
 // antenas
 const ant=[-1,1].map(s=>{const g=G(cab,s*.3,.93,-.02);tubo([V(0,-.1,0),V(s*.03,.22,0),V(s*.24,.6,.03)],[.075,.07,.05],mor2,g);const k=G(g,s*.27,.7,.03);
  const e=M(estrellaG(.17,.08),gl(C.ama,{emissive:0xffb800,emissiveIntensity:.35}),k);
  const b=M(new T.SphereGeometry(.3,36,24),new T.MeshPhysicalMaterial({color:0xff9be6,transparent:true,opacity:.24,roughness:.05,clearcoat:1,envMapIntensity:1.5,depthWrite:false}),k);b.castShadow=false;return{g,e}});
 // alas
 const alas=[-1,1].map(s=>{const g=G(B,s*.32,1.5,-.42),m=new T.MeshPhysicalMaterial({color:0xc07bff,transparent:true,opacity:.6,roughness:.15,clearcoat:1,emissive:0xa040ff,emissiveIntensity:.3,side:T.DoubleSide});
  [[.62,.18,.62,.36,.4],[.46,-.34,.42,.25,-.5]].forEach(([a,b,w,h,r])=>{const o=bola(g,m,s*a,b,0,w,h,.035);o.rotation.z=s*r;o.castShadow=false});
  [[.5,.2],[.85,.35],[.45,-.35]].forEach(([a,b])=>M(estrellaG(.05,.02),gl(0xfff0a0,{emissive:0xffd040,emissiveIntensity:1}),g,s*a,b,.05));return g});
 // cola
 const cola=G(B,-.2,.62,-.4);tubo([V(0,0,0),V(-.5,-.12,-.1),V(-.85,.2,-.06),V(-.78,.62,0),V(-.56,.8,.02)],[.13,.24,.33,.26,.03],mm,cola,deg(C.mor,C.mag));{const t=M(new T.TorusGeometry(.22,.055,12,30),tur,cola,-.42,-.11,-.09);t.rotation.y=1.25}
 // brazos: hombro y codo
 const br=[-1,1].map(s=>{const h=G(B,s*.52,1.58,.02);tubo([V(0,.02,0),V(0,-.2,0),V(0,-.42,0)],[.19,.175,.16],mor,h);bola(h,mor,0,.02,0,.19);const c=G(h,0,-.42,0);bola(c,mor,0,0,0,.16);tubo([V(0,0,0),V(0,-.14,0),V(0,-.28,0)],[.16,.155,.14],mor,c);
  M(new T.TorusGeometry(.15,.062,14,30),ama,c,0,-.28,0).rotation.x=Math.PI/2;const m=G(c,0,-.46,0);bola(m,mor2,0,0,0,.17,.17,.14);[-.1,0,.1].forEach((q,i)=>bola(m,mor2,q,-.13-(i==1?.03:0),.01,.062,.09,.062));bola(m,mor2,-s*.15,-.01,.05,.06,.09,.06).rotation.z=-s*.7;return{h,c,m}});
 // piernas y tenis
 const pie=[-1,1].map(s=>{const g=G(B,s*.33,.55,0);tubo([V(0,.1,0),V(0,-.12,0),V(0,-.3,0)],[.02,.24,.2],mor,g);bola(g,mor,0,.02,0,.25,.22,.25);M(new T.CylinderGeometry(.215,.225,.2,30),gl(C.ros),g,0,-.27,0);
  M(new RoundedBoxGeometry(.44,.11,.68,4,.05),gl(0xffffff),g,0,-.495,.1);bola(g,gl(C.lil),0,-.4,.12,.22,.17,.33);bola(g,gl(C.mor2),0,-.41,.3,.19,.12,.17);bola(g,gl(0x3b7cff),0,-.37,-.1,.2,.16,.14);
  const e=M(estrellaG(.1,.05),ama,g,0,-.22,.27);e.rotation.x=-.5;return g});
 // medallón, correa y bolso
 const med=G(B,0,1.42,.56);med.rotation.x=-.18;M(estrellaG(.23,.07),ama,med);play(med,0,0,.075,.115);
 const cu=gl(C.mor2);tubo([V(-.3,1.72,.2),V(-.16,1.6,.44),V(0,1.52,.55)],[.03,.03,.03],cu,B);tubo([V(.3,1.72,.2),V(.16,1.6,.44),V(0,1.52,.55)],[.03,.03,.03],cu,B);
 tubo([V(.44,1.68,.12),V(.27,1.45,.5),V(0,1.15,.64),V(-.34,.88,.55),V(-.58,.76,.3)],[.05,.05,.05,.05,.05],cu,B);
 const bol=G(B,-.6,.74,.36);bol.rotation.y=-.5;M(new RoundedBoxGeometry(.42,.38,.2,5,.08),tur,bol);M(new RoundedBoxGeometry(.4,.24,.05,4,.025),ama,bol,0,.07,.1);play(bol,0,0,.135,.075);

 // cara: s={ojo 0..1, boca 0..1, ancho, mx,my mirada, feliz}
 function cara(s){x.clearRect(0,0,1024,1024);const E=(a,b,c,d,f,r=0)=>{x.fillStyle=f;x.beginPath();x.ellipse(a,b,c,d,r,0,7);x.fill()};
  x.fillStyle='#ffd9b8';x.beginPath();x.moveTo(512,270);x.bezierCurveTo(640,150,900,220,905,520);x.bezierCurveTo(910,790,720,905,512,905);x.bezierCurveTo(304,905,114,790,119,520);x.bezierCurveTo(124,220,384,150,512,270);x.fill();
  E(235,690,72,44,'rgba(255,110,150,.38)');E(789,690,72,44,'rgba(255,110,150,.38)');
  [-1,1].forEach(k=>{const X=512+k*200,Y=500,a=112,b=136*Math.max(s.ojo,.02);x.lineCap='round';
   x.strokeStyle='#5a1fa0';x.lineWidth=26;x.beginPath();x.ellipse(X+k*8,330-s.ceja*26,86,44,k*.12,Math.PI*1.17,Math.PI*1.83);x.stroke();
   if(s.feliz>.5||s.ojo<.12){x.strokeStyle='#1d0b33';x.lineWidth=22;x.beginPath();x.ellipse(X,Y+(s.feliz>.5?40:10),96,s.feliz>.5?80:22,0,s.feliz>.5?Math.PI*1.08:.1,s.feliz>.5?Math.PI*1.92:Math.PI-.1);x.stroke()}
   else{E(X,Y,a,b,'#fff');x.save();x.beginPath();x.ellipse(X,Y,a,b,0,0,7);x.clip();const ix=X-k*14+s.mx*26,iy=Y+4+s.my*24;const g=x.createRadialGradient(ix,iy+20,20,ix,iy,98);g.addColorStop(0,'#c77bff');g.addColorStop(.65,'#7a2fd0');g.addColorStop(1,'#3d0f7a');E(ix,iy,86,100,g);E(ix,iy,48,58,'#12061f');E(ix-30,iy-40,27,30,'#fff');E(ix+34,iy+40,13,13,'rgba(255,255,255,.85)');x.restore();
    x.strokeStyle='#1d0b33';x.lineWidth=17;x.beginPath();x.ellipse(X,Y,a+3,b+3,0,Math.PI*1.03,Math.PI*1.97);x.stroke()}
   [0,1,2].forEach(i=>{const q=(k>0?-.1-i*.3:Math.PI+.1+i*.3),bb=s.feliz>.5?70:b;const px=X+Math.cos(q)*(a+2),py=Y+(s.feliz>.5?30:0)+Math.sin(q)*(bb+2);x.strokeStyle='#1d0b33';x.lineWidth=13;x.beginPath();x.moveTo(px,py);x.quadraticCurveTo(px+k*26,py-6,px+k*40,py-30-i*4);x.stroke()})});
  const h=s.boca,w=92*(s.ancho||1),Y=728;x.strokeStyle='#5b1a2e';x.lineWidth=11;x.lineJoin='round';
  if(h<.08){x.beginPath();x.moveTo(512-w*.8,Y-4);x.quadraticCurveTo(512-w*.4,Y+34,512,Y);x.quadraticCurveTo(512+w*.4,Y+34,512+w*.8,Y-4);x.stroke()}
  else{const H=26+h*104;x.beginPath();x.moveTo(512-w,Y-8);x.quadraticCurveTo(512,Y+18,512+w,Y-8);x.bezierCurveTo(512+w*.9,Y+H,512-w*.9,Y+H,512-w,Y-8);x.closePath();x.fillStyle='#7a1532';x.fill();x.save();x.clip();E(512,Y+H*.86,w*.62,H*.42,'#ff6f91');x.fillStyle='#fff';x.fillRect(512-w*.55,Y-10,w*1.1,17);x.restore();x.beginPath();x.moveTo(512-w,Y-8);x.quadraticCurveTo(512,Y+18,512+w,Y-8);x.bezierCurveTo(512+w*.9,Y+H,512-w*.9,Y+H,512-w,Y-8);x.closePath();x.stroke()}
  tx.needsUpdate=true}
 return{B,cab,torso,ant,alas,cola,br,pie,flq,col,bol,cara}}

export function crearBosque(sc,sep=1){ // sep: separa flores y hongos en los planos anchos
 const pas=(c)=>new T.MeshStandardMaterial({color:c,roughness:.85,envMapIntensity:.5});const cv=document.createElement('canvas');cv.width=8;cv.height=512;const k=cv.getContext('2d'),g=k.createLinearGradient(0,0,0,512);[[0,'#6fb8ff'],[.45,'#c9d6ff'],[.62,'#ffd9ef'],[1,'#ffe9d6']].forEach(a=>g.addColorStop(...a));k.fillStyle=g;k.fillRect(0,0,8,512);const t=new T.CanvasTexture(cv);t.colorSpace=T.SRGBColorSpace;sc.background=t;sc.fog=new T.Fog(0xe9d6f7,18,60);
 const s=M(new T.CircleGeometry(40,48),pas(0x7fd05a),sc);s.rotation.x=-Math.PI/2;const p=M(new T.CircleGeometry(3.1,48),pas(0xffd09a),sc,0,.01,.4);p.rotation.x=-Math.PI/2;
 for(let i=0;i<22;i++){const a=i/22*6.283,c=[0xffb37a,0x9ad9c0,0xffd27a,0xd9a7e8][i%4];bola(sc,pas(c),Math.sin(a)*3.25,.03,.4+Math.cos(a)*3.25,.42,.1,.3).rotation.y=a}
 [[-9,-14,6,0x74cf62],[0,-19,8,0x8fdc86],[10,-15,6.5,0x66c66a]].forEach(([x,z,r,c])=>bola(sc,pas(c),x,-1.4,z,r,r*.55,r*.6));
 const nubes=[[-4.4,8.6,-14,1],[4.8,10,-16,1.3],[.8,12.4,-17,.9]].map(([x,y,z,e])=>{const n=G(sc,x,y,z);[[0,0,1],[.9,-.1,.75],[-.9,-.12,.7],[.3,.42,.75]].forEach(([a,b,r])=>{const o=bola(n,new T.MeshStandardMaterial({color:0xffffff,emissive:0xffffff,emissiveIntensity:.35,fog:false}),a*e,b*e,0,r*e,r*e*.75,r*e*.6);o.castShadow=false});return n});
 const copas=[];[[-3.9,-2.6,1.25],[4,-3,1.3],[-6.4,-7,1.3],[6.6,-7.5,1.4],[-2.3,-9.5,.9],[2.6,-10.5,.95]].forEach(([x,z,e],n)=>{const a=G(sc,x,0,z);a.scale.setScalar(e);tubo([V(0,-.1,0),V(.1,1,0),V(-.05,2.4,0)],[.55,.3,.24],pas(0xb98ac0),a);const c=G(a,0,3,0);[[0,.3,0,1],[-.85,0,.2,.75],[.85,.05,.1,.78],[-.4,.95,0,.72],[.5,.9,.1,.7],[0,-.05,.65,.62]].forEach(([p,q,r,s],i)=>bola(c,pas([0xff5fa8,0x9a6cf0,0xff86c4][(i+n)%3]),p,q,r,s));copas.push(c)});
 const flores=[];[[-2.35,.9,0xff5fae],[2.45,.7,0xffc83a],[-2.7,-1,0x55b9ff],[2.75,-1.2,0xff7a6b],[-1.75,2.35,0xb07cff],[1.85,2.4,0xff5fae]].forEach(([x,z,c],i)=>{const f=G(sc,x*sep,0,z),h=i>3?.35:.95;tubo([V(0,0,0),V(.05,h*.5,0),V(0,h,0)],[.05,.045,.04],pas(0x4fb05a),f);const q=G(f,0,h,.04);for(let j=0;j<6;j++){const a=j*1.047;const o=bola(q,pas(c),Math.cos(a)*.24,Math.sin(a)*.24,0,.19,.14,.07);o.rotation.z=a}bola(q,gl(C.ama),0,0,.06,.14,.14,.08);q.scale.setScalar(i>3?.75:1.1);flores.push(f)});
 [[-3.1,1.9,.6],[3.15,1.7,.65],[-3.5,.2,.45],[1.95,-2.6,.6]].forEach(([x,z,e])=>{const h=G(sc,x*sep,0,z);h.scale.setScalar(e);tubo([V(0,0,0),V(0,.4,0),V(0,.8,0)],[.28,.2,.22],pas(0xfff0dc),h);bola(h,gl(0xff6fa6,{emissive:0xff4f90,emissiveIntensity:.25}),0,.85,0,.65,.42,.65);[[0,.32],[.34,.18],[-.34,.2]].forEach(([a,b])=>bola(h,pas(0xfff3e6),a,.85+b*.95,.5-Math.abs(a)*.4,.09,.09,.06))});
 const des=[];for(let i=0;i<16;i++){const e=M(estrellaG(.055,.02),new T.MeshBasicMaterial({color:0xfff2a0}),sc);e.castShadow=false;des.push(e)}
 return t=>{copas.forEach((c,i)=>c.rotation.z=.03*Math.sin(t*1.3+i));flores.forEach((f,i)=>f.rotation.z=.1*Math.sin(t*2.4+i*1.3));nubes.forEach((n,i)=>n.position.x+=0);des.forEach((e,i)=>{const a=i*2.4;e.position.set(Math.sin(a)*(1.9+i%4*.5),.6+((i*.37+t*.22)%1)*4,Math.cos(a)*1.4-.8);e.rotation.z=t+i;e.scale.setScalar(.6+.5*Math.sin(t*3+i))})}}

export function escena(w,h){
 const r=new T.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});r.setSize(w,h);r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;r.toneMapping=T.NeutralToneMapping;r.toneMappingExposure=.92;document.body.append(r.domElement);
 const sc=new T.Scene();sc.environment=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),.04).texture;sc.environmentIntensity=.55;
 const cam=new T.PerspectiveCamera(30,w/h,.1,80);sc.add(new T.HemisphereLight(0xe8e4ff,0xffc9a0,.9));
 const sol=new T.DirectionalLight(0xfff0d8,2.5);sol.position.set(-4,8,7);sol.castShadow=true;sol.shadow.mapSize.set(1536,1536);Object.assign(sol.shadow.camera,{left:-6,right:6,top:7,bottom:-3});sol.shadow.radius=5;sol.shadow.bias=-.0006;sol.shadow.normalBias=.03;sc.add(sol);
 const con=new T.DirectionalLight(0xff8fe0,1.6);con.position.set(4,5,-6);sc.add(con);return{r,sc,cam}}
export {T,C,mat,gl,V,M,bola,G,tubo,estrellaG,RoundedBoxGeometry};
