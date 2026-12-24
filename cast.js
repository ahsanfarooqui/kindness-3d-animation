import {THREE,mergeGeometries,RoundedBoxGeometry,V,PI,sin,cos,abs,sqrt,hypot,max,min,exp,floor,atan2,cl,ss,lerp,vn,fbm,rgb,B,M,mesh,G,sph,box,cyl,tube,el,cap,sm,sx,ray,star,Limb,ik,loft,tex,heartGeo} from './kit.js';
const mixc=(a,b,u)=>a.map((v,i)=>lerp(v,b[i],u));
// ---- head
const cran=p=>el(p,[-.08,.14,0],[.9,.9,.8]);
const mkHead=nose=>p=>{const q={x:p.x,y:p.y,z:abs(p.z)};let d=sm(cran(q),el(q,[.17,-.36,0],[.66,.6,.55]),.3);d=sm(d,el(q,[.52,-.8,0],[.2,.16,.2]),.22);d=sm(d,el(q,[.5,-.3,.34],[.28,.26,.26]),.25);
  d=sx(d,-(hypot(q.x-1.0,q.y-.1,q.z-.33)-.25),.16);d=sm(d,cap(q,[.8,.1,0],[.97,-.17,0],.07,.12*nose),.14);d=sm(d,el(q,[.9,-.2,.08],[.09,.07,.07]),.08);
  d=sm(d,el(q,[-.08,-.08,.84],[.17,.26,.08]),.08);d=sx(d,-(hypot(q.x+.0,q.y+.06,q.z-.95)-.08),.08);return d};
const eyeTex=c=>{const k=document.createElement('canvas');k.width=512;k.height=256;const x=k.getContext('2d');x.fillStyle='#fbf7f3';x.fillRect(0,0,512,256);const g=x.createRadialGradient(256,128,8,256,128,42);g.addColorStop(0,'#1a0f0a');g.addColorStop(.42,'#1a0f0a');g.addColorStop(.5,c);g.addColorStop(.85,c);g.addColorStop(1,'#20120c');x.fillStyle=g;x.beginPath();x.arc(256,128,42,0,7);x.fill();x.fillStyle='rgba(255,255,255,.95)';x.beginPath();x.arc(272,112,8,0,7);x.fill();const t=new THREE.CanvasTexture(k);t.colorSpace=THREE.SRGBColorSpace;return t};
const MS={smile:[.27,.012,.1],open:[.27,.23,.09],sad:[.19,.012,-.09],flat:[.18,.012,.0],o:[.1,.17,.0]};
const line=(az,k)=>{for(let i=0;i<k.length-1;i++)if(az<=k[i+1][0])return lerp(k[i][1],k[i+1][1],ss(az,k[i][0],k[i+1][0]));return k[k.length-1][1]};
function hand(m){const gs=[];const add=(g,x,y,z,rz=0,ry=0)=>{g=g.toNonIndexed();g.rotateZ(rz);g.rotateY(ry);g.translate(x,y,z);gs.push(g)};
  const p=new THREE.SphereGeometry(.12,14,10);p.scale(1.1,.55,.95);add(p,.1,0,0);
  for(let i=0;i<4;i++){const z=-.075+i*.05,l=.1+(i==1||i==2?.02:0);const a=new THREE.CapsuleGeometry(.03,l,3,8);add(a,.23,-.03,z,PI/2-.45);const b=new THREE.CapsuleGeometry(.027,l*.7,3,8);add(b,.27,-.1,z,PI/2-1.7)}
  const t=new THREE.CapsuleGeometry(.032,.1,3,8);add(t,.14,-.05,.1,PI/2-.5,-.5);const g=mergeGeometries(gs);return mesh(g,m)}
export class Person{
 constructor(c){this.c=c;const g=this.g=new THREE.Group(),s=c.s,sk=rgb(c.skin);g.scale.setScalar(s);
  const skin=M(0xffffff,{vertexColors:true,roughness:.52,b:'skin',bs:.12,emissive:c.skin,emissiveIntensity:.05}),skinP=M(c.skin,{roughness:.55,emissive:c.skin,emissiveIntensity:.05});
  const top=M(c.top,{b:c.topB||'weave',bs:c.topB?1.2:1.6,roughness:.92}),pant=M(c.pants,{b:'weave',bs:1.6,roughness:.95});this.top=top;
  // torso
  const T=this.T=new THREE.Group();g.add(T);const k=c.bulk||1;
  T.add(loft([[-.3,.375,.3],[-.1,.385,.3],[.3,.345,.265],[.7,.4*k,.29*k],[.93,.42,.265],[1.06,.3,.21],[1.14,.17,.16],[1.2,.15,.15]].map(a=>[a[0],a[1]*k,a[2]*k]),top,{wr:.014,seed:c.s*9}));
  T.add(cyl(.115,.14,.36,skinP,.02,1.22,0));const col=mesh(new THREE.TorusGeometry(.165,.062,10,28),M(c.top2,{b:'knit',bs:1}),.02,1.1,0);col.rotation.x=PI/2;col.rotation.y=-.12;T.add(col);
  if(c.kind=='hero'){for(const z of[0]){T.add(tube([[.18,1.13,z],[.262,.9,z],[.292,.7,z],[.268,.35,z],[.309,.05,z],[.312,-.12,z]],.012,M(0xd8dde0,{metalness:.9,roughness:.3})))}for(const z of[-1,1]){const p=box(.03,.05,.2,M(c.top2),.262,.2,z*.2,.01);p.rotation.y=-z*.45;T.add(p)}
    const h=mesh(new THREE.TorusGeometry(.2,.085,10,24,PI*1.3),top,-.09,1.12,0);h.rotation.set(PI/2,.25,PI*.85);T.add(h)}
  if(c.kind=='man')for(let i=0;i<4;i++)T.add(sph(.03,M(0x2e2620,{roughness:.4}),.29*k-(i==3?.02:0),.05+i*.24,.05,.5));
  if(c.kind=='gran')for(let i=0;i<3;i++)T.add(sph(.022,M(0xf7e8d0,{roughness:.3}),.275,.35+i*.22,0,.5));
  if(!c.skirt)T.add(sph(1,pant,0,-.1,0,.26,.2,.33));
  // head
  const H=this.H=new THREE.Group();T.add(H);H.position.set(.05,1.3+c.hs*.95,0);const HI=this.HI=new THREE.Group();H.add(HI);HI.scale.setScalar(c.hs);
  const f=this.f=mkHead(c.nose||1),lip=mixc(sk,[.62,.2,.2],.35),bl=mixc(sk,[.92,.35,.28],.42);
  const hm=M(c.hair,{b:'hair',bs:2.6,roughness:.5});
  HI.add(star(f,[0,0,0],skin,{w:128,h:96,R:1.6,col:p=>{let q=sk;const z=abs(p.z);q=mixc(q,bl,.75*exp(-((p.y+.27)**2+(z-.46)**2)/.035)*(p.x>.2));q=mixc(q,bl,.5*exp(-((p.y+.17)**2+z*z)/.012)*(p.x>.8));q=mixc(q,bl,.4*(z>.76&&p.x<.2&&p.x>-.3));return q}}));
  this.eyes=[];const et=eyeTex(c.eye||'#5a3018');for(const z of[-1,1]){const e=new THREE.Group();e.position.set(.655,.09,z*.315);HI.add(e);
    const ball=mesh(new THREE.SphereGeometry(.215,28,20),new THREE.MeshStandardMaterial({map:et,roughness:.08}),0,0,0,false);e.add(ball);
    const lm=M(new THREE.Color(c.skin).multiplyScalar(.93),{roughness:.55});const up=new THREE.Group();up.add(mesh(new THREE.SphereGeometry(.232,24,10,0,2*PI,0,PI/2),lm,0,0,0,false));const la=mesh(new THREE.TorusGeometry(.232,.014,6,24,PI),M(0x1c1210),0,0,0,false);la.rotation.set(PI/2,0,-PI/2);up.add(la);
    const lo=mesh(new THREE.SphereGeometry(.221,24,10,0,2*PI,PI/2,PI/2),lm,0,0,0,false);lo.rotation.z=-.62;e.add(up,lo);
    const br=tube([[-.0,-.02,-.2],[.04,.035,-.06],[.03,.03,.08],[-.05,-.03,.2]],c.kind=='gran'?.026:.036,M(c.brow??c.hair,{b:'hair'}),12,7);br.position.set(this.fx(.45,.33)+.0,.46,z*.33);br.scale.z=z;const bg=G(br);HI.add(bg);this.eyes.push({ball,up,lo,br,z})}
  const mg=this.mg=new THREE.PlaneGeometry(1,1,28,14);mg.setAttribute('color',new THREE.BufferAttribute(new Float32Array(mg.attributes.position.count*3),3));this.mouth=mesh(mg,new THREE.MeshStandardMaterial({vertexColors:true,roughness:.4,side:2}),0,0,0,false);HI.add(this.mouth);
  this.lipM=M(new THREE.Color().setRGB(...lip,THREE.SRGBColorSpace),{roughness:.45});this.lipL=[0,1].map(()=>{const l=new Limb([.02,.036,.04,.036,.02],this.lipM,14,8);l.o.castShadow=false;HI.add(l.o);return l});
  const hl={hero:[[0,.56],[.5,.6],[.95,.42],[1.3,.0],[1.52,.12],[1.8,-.3],[2.3,-.62],[3.2,-.66]],gran:[[0,.62],[.6,.55],[1.1,.2],[1.5,.1],[1.8,-.35],[2.3,-.55],[3.2,-.55]],girl:[[0,.52],[.6,.42],[1.1,.05],[1.4,-.1],[1.8,-.45],[2.3,-.7],[3.2,-.75]]}[c.kind];
  const shell=(m,thick,mask,mat,w=150,h=110)=>HI.add(star(f,[0,0,0],mat,{w,h,R:1.6,disp:(p,d)=>{const az=atan2(abs(p.z),p.x),sg=atan2(p.z,p.x),k=mask(p,az);return k<=0?.9:lerp(.94,1+thick(p,az,sg),k)}}));
  if(hl){const t={hero:(p,az,sg)=>.13+.2*exp(-((p.x-.45)**2)/.12)*ss(p.y,.45,.85)*(1+.35*p.z)+.07*(fbm(sg*5+p.y*2.5,p.y*2,0,3)-.45)*ss(p.y,-.5,.4),
      gran:(p,az,sg)=>.1+.05*sin(p.y*13+sg*2+2*vn(sg*2+9,1))*.6+.03*vn(sg*9+30,p.y*2),girl:(p,az,sg)=>.12-.08*exp(-p.z*p.z/.004)*(p.y>.3)+.05*(vn(sg*8+30,p.y*2)-.5)}[c.kind];
    shell(0,t,(p,az)=>ss(p.y-line(az,hl),-.02,.13),hm)}
  if(c.kind=='gran'){HI.add(star(p=>el(p,[0,0,0],[.36,.33,.36]),[0,0,0],hm,{w:48,h:32,disp:p=>1+.05*sin(atan2(p.z,p.x)*3+p.y*16)}));HI.children.at(-1).position.set(-.72,.86,0);
    const gm=M(0x7a4a3a,{metalness:.6,roughness:.3});for(const z of[-1,1]){const r=mesh(new THREE.TorusGeometry(.26,.018,8,32),gm,.93,.06,z*.33);r.rotation.y=PI/2-z*.22;HI.add(r);HI.add(tube([[.9,.1,z*.58],[.5,.12,z*.84],[-.1,.12,z*.9]],.016,gm))}HI.add(tube([[.97,.1,-.09],[1.02,.13,0],[.97,.1,.09]],.016,gm));HI.add(sph(.05,M(0xfff4e6,{roughness:.2}),-.05,-.38,.9),sph(.05,M(0xfff4e6,{roughness:.2}),-.05,-.38,-.9))}
  if(c.kind=='girl'){this.pig=[-1,1].map(z=>{const q=star(p=>sm(el(p,[0,-.4,0],[.24,.42,.24]),el(p,[0,-.06,0],[.13,.13,.13]),.15),[0,-.35,0],hm,{w:48,h:36,disp:p=>1+.09*(vn(atan2(p.z,p.x)*5+20,p.y*2+5)-.5)});q.position.set(-.25,.12,z*.93);HI.add(q);HI.add(sph(.11,M(0xffc23d,{roughness:.4}),-.25,.12,z*.92));return q})}
  if(c.kind=='man'){const wool=M(0xb8452f,{b:'knit',bs:4,rep:[10,5],roughness:1});shell(0,(p,az,sg)=>.13+.1*(ss(p.y,.24,.3)*(1-ss(p.y,.5,.56)))+.012*sin(sg*44)+.07*ss(p.y,.7,1),p=>ss(p.y,.22,.3),wool);
    HI.add(sph(.2,M(0xe9ddc9,{b:'fur',bs:8,roughness:1}),-.08,1.24,0));
    shell(0,(p,az,sg)=>.11+.12*ss(-p.y,.4,.95)+.07*(vn(sg*11+40,p.y*3+9)-.5),(p,az)=>max(ss(-p.y-line(az,[[0,.3],[.35,.3],[.75,.42],[1.05,.12],[1.35,-.05],[1.6,.1],[1.9,.6],[3.2,.8]]),-.02,.09)*(1-ss(1-hypot((p.y+.53)/.17,p.z/.27),0,.25)*(p.x>.3))),M(0xa19c99,{b:'hair',bs:6,roughness:.8}))}
  // limbs
  const am=c.kind=='x'?skinP:top;this.arm=[0,1].map(()=>{const l=new Limb(c.kind=='man'?[.19,.175,.15,.13]:[.165,.15,.125,.105],am);g.add(l.o);const sb=sph(c.kind=='man'?.183:.159,am,0,0,0);g.add(sb);const cu=mesh(new THREE.TorusGeometry(c.kind=='man'?.115:.095,.032,8,18),M(c.top2,{b:'knit'}));g.add(cu);const h=hand(skinP);g.add(h);return{l,h,cu,sb}});
  const lm=c.skirt?(c.kind=='girl'?skinP:M(0x3e3560)):pant;this.leg=[0,1].map(()=>{const l=new Limb(c.skirt?[.13,.12,.1,.085]:[.205,.185,.15,.135,.15],lm);g.add(l.o);
    const sc=rgb(c.shoe),so=c.kind=='hero'?[.97,.96,.93]:[.16,.12,.1];const h=star(p=>max(sm(sm(el(p,[.13,-.02,0],[.27,.11,.125]),el(p,[-.03,.04,0],[.14,.14,.115]),.1),cap(p,[-.02,.02,0],[-.02,.13,0],.105),.06),-.12-p.y),[.05,0,0],M(0xffffff,{vertexColors:true,roughness:.6}),{w:40,h:28,R:.8,col:p=>p.y<-.065?so:(p.x>.12&&p.y>.03&&abs(p.z)<.05&&sin(p.x*70)>0&&c.kind=='hero')?[.3,.35,.42]:sc});g.add(h);return{l,h}});
  if(c.skirt){const sg=new THREE.CylinderGeometry(1,1,1,72,14,true);this.sk=mesh(sg,M(c.skirt,{b:'weave',bs:1.5,side:2,roughness:.9}));g.add(this.sk)}
  // extras
  const sm_=M(0xd8432a,{b:'knit',bs:4,rep:[12,3],roughness:1});this.scarf=G();const s1=mesh(new THREE.TorusGeometry(.2,.1,12,28),sm_);s1.rotation.x=PI/2;const s2=mesh(new THREE.TorusGeometry(.19,.085,12,28),sm_,.02,.1,0);s2.rotation.set(PI/2+.12,.1,0);const s3=box(.08,.72,.2,sm_,.3,-.36,.1,.035);s3.rotation.z=.06;this.scarf.add(s1,s2,s3);for(let i=0;i<5;i++)this.scarf.add(cyl(.012,.012,.12,M(0xffcf5a),.32,-.76,.02+i*.04));this.scarf.position.set(.03,1.16,0);T.add(this.scarf);
  this.medal=mkMedal();const rb=M(0xc2255c,{roughness:.5});this.med=G(tube([[.12,1.12,-.17],[.3,.85,-.09],[.36,.6,0]],.022,rb),tube([[.12,1.12,.17],[.3,.85,.09],[.36,.6,0]],.022,rb));this.medal.position.set(.37,.47,0);this.medal.rotation.y=PI/2;this.med.add(this.medal);T.add(this.med);
  this.backU=new THREE.Group();this.backU.position.set(-.36,.62,0);this.backU.rotation.set(-.62,0,0);T.add(this.backU);
  this.tears=[0,1,2,3].map(()=>{const d=sph(.04,new THREE.MeshStandardMaterial({color:0xbfe8ff,roughness:.05,transparent:true,opacity:.85}),0,0,0,.6,1.3,1,8);HI.add(d);return d});
 }
 fx(y,z){let x=1.7;const p=V();for(let i=0;i<50;i++){p.set(x,y,z);const s=this.f(p);if(s<.002||x<.1)break;x-=s*.8}return x}
 setMouth(m){let a;if(Array.isArray(m)){const[p,q,u]=m;a=MS[p].map((v,i)=>lerp(v,MS[q][i],u))}else a=MS[m];const[w,o,cu]=a,y0=-.49,P=this.mg.attributes.position,C=this.mg.attributes.color,N=this.mg.attributes.normal;let i=0;const rd=o>.03&&cu<.03;
  const up=u=>y0+cu*(u*u-.35)+(rd?o*.45*sqrt(1-u*u*.98):0),dn=u=>up(u)-(rd?o*.9*sqrt(1-u*u*.98):o*(1-u*u)**.7);
  for(let j=0;j<=14;j++)for(let k=0;k<=28;k++,i++){const u=k/14-1,v=j/14,y=lerp(up(u),dn(u),v),z=u*w;P.setXYZ(i,this.fx(y,z)+.012,y,z);N.setXYZ(i,1,0,0);
    const c=o>.12&&!rd&&v<.26&&abs(u)<.85?[.9,.88,.82]:o>.1&&v>.62&&abs(u)<.62?[.62,.16,.16]:[.1,.018,.022];C.setXYZ(i,...c)}
  P.needsUpdate=C.needsUpdate=N.needsUpdate=true;
  const L=(l,fn,e)=>{const pt=u=>{const y=fn(u)+e;return V(this.fx(y,u*w)-.004,y,u*w)};// 3-pt smooth
    const Q=l.g.attributes.position,Nn=l.g.attributes.normal;let i=0;for(let j=0;j<=l.s;j++){const u=j/l.s*2-1,p=pt(u*.999),t=pt(min(.999,u+.05)).sub(pt(max(-.999,u-.05))).normalize(),n=V().crossVectors(t,V(1,0,0)).normalize(),b=V().crossVectors(t,n),r=.012+.026*(1-u*u);for(let q=0;q<=l.q;q++,i++){const an=-q/l.q*2*PI;const c=cos(an),s=sin(an);Nn.setXYZ(i,n.x*c+b.x*s,n.y*c+b.y*s,n.z*c+b.z*s);Q.setXYZ(i,p.x+Nn.getX(i)*r,p.y+Nn.getY(i)*r,p.z+Nn.getZ(i)*r)}}Q.needsUpdate=Nn.needsUpdate=true};
  L(this.lipL[0],up,.016);L(this.lipL[1],dn,-.02)}
 pose(o){const{x=0,y=0,z=0,yaw=-.35,amp=0,t=0,stride=1.15,lean=0,hip=1.55,head=0,hy=-.35,hr=0,look=[0,0],mouth='smile',brow=0,closed=0,scarf=0,medal=0,tear=0,near,far,path}=o,g=this.g,s=this.c.s;
  g.visible=true;g.position.set(x,y,z);g.rotation.set(0,yaw,0);const ph=(path??x)/(stride/.6*s);
  const gt=p=>{p=((p%1)+1)%1;if(p<.6)return[stride*(.5-p/.6),0,p/.6];let q=(p-.6)/.4,r=sin(PI*q);q=q*q*(3-2*q);return[stride*(q-.5),r*.24,-r]};
  let h=hip,ft=o.feet;if(!ft){const a=gt(ph),b=gt(ph+.5);ft=[[lerp(.05,a[0],amp),a[1]*amp,.6*amp*(a[1]>0?-sin(PI*cl(a[1]*3))*.6:0)],[lerp(-.05,b[0],amp),b[1]*amp,.6*amp*(b[1]>0?-sin(PI*cl(b[1]*3))*.6:0)]];h-=amp*(.04+.05*abs(cos(2*PI*ph)))}
  const L=lean+.05*amp,T=this.T;T.position.set(0,h,0);T.rotation.set(amp*.03*sin(2*PI*ph),amp*.1*sin(2*PI*ph),-L);const br=1+.008*sin(t*2.2+s*5);T.scale.set(br,1,br);
  this.H.rotation.set(hr,hy,L*.6-head,'YZX');
  const sh=k=>V(sin(L)*1.0,h+cos(L)*1.0,k*.37*(this.c.bulk||1)),sw=sin(2*PI*ph)*.6*amp;g.updateMatrixWorld(true);
  const bw=this.c.skirt?.13:.17;
  this.leg.forEach((l,i)=>{const k=i?-1:1,f=ft[i],A=V(0,h-.03,k*bw),Bv=V(f[0],.24+f[1],k*(bw+(f[3]||0)));const[E,e]=ik(A,Bv,.71,V(1,0,k*(f[3]?1.2:.12)));l.l.set(A,E,e);l.h.position.set(e.x+.02,e.y-.12,e.z);l.h.rotation.set(0,-k*.1,f[2]||0)});
  this.arm.forEach((a,i)=>{const k=i?-1:1,d=i?far:near,A=sh(k),an=(i?1:-1)*sw+.06;let q=V(sin(an)*1.1+.05,-cos(an)*1.08,k*.13);
    if(d){const w=d.w??1,e=d.W?g.worldToLocal(d.W.clone()).sub(A):V(d.p[0],d.p[1],(d.p[2]??0)*k);q.lerp(e,w)}
    const[E,e]=ik(A,A.clone().add(q),.62,V(-1,-.55,k*.75));a.l.set(A,E,e);a.sb.position.copy(A);const dir=e.clone().sub(E).normalize();a.cu.position.copy(e);a.cu.quaternion.setFromUnitVectors(V(0,0,1),dir);
    const mx=new THREE.Matrix4(),zz=V(0,0,1).addScaledVector(dir,-dir.z).normalize(),yy=V().crossVectors(zz,dir);if(d&&d.palm){}mx.makeBasis(dir,yy,zz);a.h.quaternion.setFromRotationMatrix(mx);a.h.position.copy(e);a.h.scale.set(1,1,k)});
  if(this.sk){const P=this.sk.geometry.attributes.position,N=15,top=h+.12,ln=this.c.sl;let i=0;const m=(ft[0][0]+ft[1][0])/2,sp=abs(ft[0][0]-ft[1][0]);for(let j=0;j<N;j++){const v=j/(N-1);for(let q=0;q<=72;q++,i++){const a=q/72*2*PI,c=cos(a),n=sin(a),fo=1+.075*v*sin(a*11+.6*sin(t*2+a))+.02*v*sin(a*23),r=lerp(.3,this.c.sw,v**.8)*fo;P.setXYZ(i,c*(r*.88+v*sp*.28)+v*m*.5+(1-v)*0,top-v*ln,n*(r+.06))}}P.needsUpdate=true;this.sk.geometry.computeVertexNormals()}
  const bl=cl(1-abs(((t+s*3)%3.4)-.08)/.08),C=max(bl,closed);this.eyes.forEach(e=>{e.ball.rotation.set(0,-look[0]*.45-hy*.15,look[1]*.35);e.up.rotation.z=lerp(.52-.12*max(0,brow),-.55,C);e.lo.rotation.z=lerp(-.62,-.38,closed);e.br.rotation.x=e.z*brow*.3;e.br.position.y=.47+(mouth=='o'||mouth[1]=='o'?.07:0)-.02*brow});
  this.setMouth(mouth);if(this.pig)this.pig.forEach((p,i)=>p.rotation.set((i?-1:1)*(.25+.12*sin(t*6)*amp),0,.1*sin(t*5)*(.4+amp)));
  this.scarf.visible=scarf>.02;this.scarf.scale.setScalar(max(.02,scarf));this.med.visible=medal>.02;this.med.scale.setScalar(max(.02,medal));this.backU.visible=!!o.backU;
  this.tears.forEach((d,i)=>{const q=(t*.8+i*.27)%1,z=i%2?1:-1,yy=-.1-q*.45;d.visible=tear>.05;d.position.set(this.fx(yy,z*.38)+.01,yy,z*.38);d.scale.setScalar(tear*(1-q*.4))});
  g.updateMatrixWorld(true);return this}
 hw(i){return this.arm[i].h.localToWorld(V(.17,-.05,0))}
 at(x,y,z){return this.g.localToWorld(V(x,y,z))}
}
export function mkMedal(){const go=M(0xffc637,{metalness:.95,roughness:.25,emissive:0x8a5200,emissiveIntensity:.35}),g=G(),c=cyl(.2,.2,.05,go,0,0,0,40);c.rotation.x=PI/2;const r=mesh(new THREE.TorusGeometry(.2,.028,10,40),go);const h=mesh(heartGeo(.1,.25),M(0xe02846,{roughness:.2,metalness:.2}),0,0,.035);g.add(c,r,h);return g}
export class Umbrella{constructor(){const g=this.g=new THREE.Group(),w=M(0x5b3520,{roughness:.35}),mt=M(0xb9bec4,{metalness:.9,roughness:.3});g.add(cyl(.022,.022,2.1,mt,0,1.0,0,10),cyl(.034,.034,.3,w,0,-.02,0,12));const hk=mesh(new THREE.TorusGeometry(.11,.034,10,20,PI),w,.11,-.17,0);hk.rotation.z=PI;g.add(hk,cyl(.012,.022,.14,mt,0,2.1,0,8));
   this.cg=new THREE.SphereGeometry(1,64,14,0,2*PI,0,PI/2);this.cv=mesh(this.cg,M(0xffb81f,{side:2,roughness:.55,b:'weave',bs:.6,emissive:0xff9d00,emissiveIntensity:.06}));g.add(this.cv);this.rib=Array.from({length:8},()=>{const r=cyl(.009,.009,1,mt,0,0,0,6);g.add(r);return r});this.op=-1}
 set(p,q,op,s=1){const g=this.g;g.visible=true;g.position.copy(p);g.rotation.set(q[0],q[1],q[2]);g.scale.setScalar(s);if(op!=this.op){this.op=op;const P=this.cg.attributes.position;let i=0;const R=lerp(.1,1.5,op),H=lerp(1.45,.9,op);
   for(let j=0;j<=14;j++){const v=j/14;for(let k=0;k<=64;k++,i++){const a=k/64*2*PI,sc=(k%8)/8,b=sin(sc*PI);const r=R*sin(v*PI/2)**(op>.5?.95:.8)*(1-.07*b*v*op+(1-op)*.18*cos(a*8)*v);P.setXYZ(i,cos(a)*r,2.03-H*(1-cos(v*PI/2))+.13*b*v**3*op,sin(a)*r)}}P.needsUpdate=true;this.cg.computeVertexNormals();
   this.rib.forEach((r,k)=>{const a=k*PI/4,A=V(0,lerp(.75,1.25,op),0),Bv=V(cos(a)*R*.62,2.03-H*.24-.03,sin(a)*R*.62);r.visible=op>.3;r.position.copy(A).lerp(Bv,.5);r.scale.y=A.distanceTo(Bv);r.quaternion.setFromUnitVectors(V(0,1,0),Bv.clone().sub(A).normalize())})}g.updateMatrixWorld(true)}
 tip(){return this.g.localToWorld(V(0,2.05,0))}}
// ---- pets
class Pet{constructor(o){this.g=new THREE.Group();this.s=G();this.l=G();this.g.add(this.s,this.l);this.k=o}}
export function mkCat(){const c=new Pet(),O=[.86,.45,.17],D=[.62,.27,.08],W=[.97,.9,.82],m=M(0xffffff,{vertexColors:true,b:'fur',bs:5,roughness:1}),or=M(0xd9742b,{b:'fur',bs:5,roughness:1});
  const head=()=>{const h=G(star(p=>{const q={x:p.x,y:p.y,z:abs(p.z)};let d=el(q,[0,0,0],[.24,.215,.255]);d=sm(d,cap(q,[-.02,.12,.15],[-.03,.31,.2],.085,.022),.05);d=sm(d,el(q,[.19,-.07,.05],[.085,.065,.075]),.06);return d},[0,0,0],m,{w:72,h:54,R:.7,col:p=>{if(p.x>.17&&p.y<.0)return W;if(p.y>.2&&p.x>-.02&&abs(p.z)>.13&&abs(p.z)<.21&&p.x>.0)return[.95,.66,.6];if(p.y>.07&&abs(p.z)<.12&&abs(abs(p.z)-.05)<.018)return D;if(abs(p.z)>.19&&sin(p.y*60)>.4)return D;return O}}));
    for(const z of[-1,1]){const e=sph(.062,new THREE.MeshStandardMaterial({color:0x7fb03a,roughness:.05}),.175,.035,z*.105);h.add(e,sph(.034,new THREE.MeshStandardMaterial({color:0x0a0806,roughness:.05}),.222,.037,z*.112,.55,1.25,.75),sph(.011,new THREE.MeshBasicMaterial({color:0xffffff}),.243,.057,z*.105));for(let i=0;i<3;i++)h.add(tube([[.25,-.07,z*.05],[.24,-.06+i*.02-.02,z*.2],[.2,-.08+i*.03-.03,z*.33]],.0035,M(0xffffff),8,4))}
    h.add(sph(.026,M(0xd9646a,{roughness:.3}),.275,-.035,0,.7,.7,1.1));return h};
  c.s.add(star(p=>{const q={x:p.x,y:p.y,z:abs(p.z)};let d=cap(q,[-.08,.2,0],[.05,.5,0],.21,.13);d=sm(d,el(q,[-.08,.13,.13],[.2,.14,.1]),.08);d=sm(d,cap(q,[.12,.35,.07],[.17,.05,.07],.06,.05),.05);return sm(d,el(q,[.21,.035,.075],[.075,.04,.05]),.03)},[0,.2,0],m,{w:64,h:54,R:.8,col:p=>p.y<.07&&p.x>.12?W:p.x>.1&&p.y>.2&&abs(p.z)<.08?W:sin(p.y*42+p.z*6)>.55&&p.x<.06?D:O}));
  c.hs=head();c.hs.position.set(.08,.72,0);c.s.add(c.hs);c.ts=new Limb([.05,.055,.05,.035],or,12,8);c.s.add(c.ts.o);
  c.l.add(star(p=>{let d=cap(p,[-.28,.26,0],[.22,.28,0],.155,.145);return d},[0,.27,0],m,{w:48,h:36,R:.8,col:p=>p.y<.17?W:sin(p.x*36)>.5?D:O}));const hl=head();hl.position.set(.46,.42,0);c.l.add(hl);c.tl=new Limb([.045,.05,.03],or,12,8);c.l.add(c.tl.o);c.legs=[0,1,2,3].map(()=>{const l=new Limb([.075,.055,.045,.05],or,8,8);c.l.add(l.o);return l});
  c.set=(p,yaw,s,mode,t,rot=0,hy=0)=>{c.g.visible=true;c.g.position.copy(p);c.g.rotation.set(0,yaw,rot,'YZX');c.g.scale.setScalar(s);c.s.visible=mode=='sit';c.l.visible=!c.s.visible;c.hs.rotation.set(0,hy,.06*sin(t*2));const w=.14*sin(t*2.6);c.ts.set(V(-.2,.08,0),V(-.5,.12,.05),V(-.52,.5+w*.3,.12+w));c.tl.set(V(-.4,.3,0),V(-.62,.45,0),V(-.92,.5,.05));const k=.08*sin(t*22);[[.2,.55,1],[.18,.5,-1],[-.26,-.58,1],[-.28,-.52,-1]].forEach((a,i)=>c.legs[i].set(V(a[0],.22,a[2]*.09),V((a[0]+a[1])/2,.06,a[2]*.1),V(a[1]+k,a[1]>0?.12:.02,a[2]*.1)))};return c}
export function mkDog(){const c=new Pet(),O=[.56,.36,.2],W=[.95,.87,.76],m=M(0xffffff,{vertexColors:true,b:'fur',bs:6,roughness:1}),dk=M(0x5d3a20,{b:'fur',bs:6,roughness:1}),bl=new THREE.MeshStandardMaterial({color:0x0d0907,roughness:.08});
  c.g.add(star(p=>{const q={x:p.x,y:p.y,z:abs(p.z)};let d=cap(q,[-.12,.24,0],[.07,.55,0],.24,.17);d=sm(d,el(q,[-.1,.15,.17],[.22,.16,.11]),.08);d=sm(d,cap(q,[.15,.4,.1],[.2,.06,.1],.075,.06),.05);return sm(d,el(q,[.26,.045,.1],[.095,.05,.065]),.03)},[0,.25,0],m,{w:64,h:54,R:.9,col:p=>(p.x>.12&&p.y>.18&&abs(p.z)<.12)||(p.y<.09&&p.x>.1)?W:O}));
  const h=c.h=G();h.position.set(.12,.82,0);c.g.add(h);h.add(star(p=>{const q={x:p.x,y:p.y,z:abs(p.z)};let d=el(q,[0,0,0],[.25,.24,.245]);d=sm(d,cap(q,[.14,-.06,0],[.31,-.08,0],.125,.1),.08);return d},[0,0,0],m,{w:64,h:48,R:.8,col:p=>p.x>.24||(abs(p.z)<.045&&p.x>0)||p.y<-.17?W:O}));
  c.ears=[-1,1].map(z=>{const e=G(sph(1,dk,0,-.17,0,.1,.2,.045));e.position.set(-.03,.14,z*.215);h.add(e);return e});for(const z of[-1,1])h.add(sph(.045,bl,.2,.05,z*.105),sph(.012,new THREE.MeshBasicMaterial({color:0xffffff}),.24,.068,z*.1));h.add(sph(.05,bl,.4,-.04,0,.8,.75,1.1));c.tg=sph(.05,M(0xe0686c,{roughness:.4}),.34,-.2,0,.55,1.3,.9);h.add(c.tg);
  c.tail=new Limb([.055,.05,.03],dk,10,8);c.g.add(c.tail.o);c.g.add(mesh(new THREE.TorusGeometry(.19,.024,8,24),M(0xc2352b,{roughness:.4}),.06,.62,0));c.g.children.at(-1).rotation.set(PI/2,.3,0);
  c.set=(p,yaw,s,t,hap)=>{c.g.visible=true;c.g.position.copy(p);c.g.rotation.set(0,yaw,0);c.g.scale.setScalar(s);const w=hap*.22*sin(t*16);c.tail.set(V(-.3,.12,0),V(-.48,.2,w*.5),V(-.58,.46,w));h.rotation.set(.08*hap*sin(t*7),-.3,hap?.05:-.28);c.ears.forEach((e,i)=>e.rotation.x=(i?-1:1)*(.18+.1*hap*sin(t*8)));c.tg.visible=hap>.5};return c}
// ---- props
export function mkBag(sd){const g=G(),p=M(0xc4935c,{b:'paper',bs:3,roughness:.95,side:2});const b=new THREE.BoxGeometry(.66,.95,.42,6,8,4),P=b.attributes.position;for(let i=0;i<P.count;i++){const y=P.getY(i)/.95+.5;const n=(vn(P.getX(i)*9+20,P.getY(i)*9+sd*7+20)-.5)*.05;P.setXYZ(i,P.getX(i)*(1+.1*y)+n,P.getY(i),P.getZ(i)*(1+.12*y)+n)}b.computeVertexNormals();g.add(mesh(b,p,0,-.78,0));
  const or=[M(0xf07a1a,{roughness:.45,b:'skin',bs:1}),M(0xc9201f,{roughness:.2}),M(0x7fae2e,{roughness:.3})];[[-.18,.0,.08,.13,0],[.05,.03,-.06,.14,1],[.2,-.01,.1,.12,sd?2:0],[-.03,.0,.12,.11,2]].forEach(a=>g.add(sph(a[3],or[a[4]],a[0],-.33+a[1],a[2])));
  const bg=mesh(new THREE.CapsuleGeometry(.075,.62,6,14),M(0xc98a45,{b:'paper',bs:6}),-.2,-.12,-.1);bg.rotation.z=.28;g.add(bg);const lf=M(0x3f8a36,{side:2});for(let i=0;i<6;i++){const l=sph(1,lf,.2+.05*sin(i*2),-.18,-.1+.04*cos(i*2.4),.03,.24,.08,8);l.rotation.set(.3*cos(i*1.7),i,.3*sin(i*2.1));g.add(l)}
  for(const z of[-1,1])g.add(tube([[-.17,-.4,z*.23],[-.13,-.06,z*.09],[0,.0,0],[.13,-.06,z*.09],[.17,-.4,z*.23]],.016,M(0x8a5a30)));return g}
export function mkGift(){const g=G(),m=M(0x21a7a0,{roughness:.35}),r=M(0xfff0da,{roughness:.25});g.add(box(.92,.62,.92,m,0,0,0,.03),box(.94,.63,.17,r,0,0,0,.01),box(.17,.63,.94,r,0,0,0,.01));const l=g.lid=G(box(1.0,.18,1.0,m,0,0,0,.03),box(1.02,.19,.17,r,0,0,0,.01),box(.17,.19,1.02,r,0,0,0,.01));const rd=M(0xe5402f,{roughness:.3,side:2});for(let i=0;i<4;i++){const t=mesh(new THREE.TorusGeometry(.14,.045,8,20),rd,cos(i*PI/2+.7)*.14,.2,sin(i*PI/2+.7)*.14);t.rotation.set(0,-(i*PI/2+.7),0);t.scale.set(1.1,.8,1.4);l.add(t)}l.add(sph(.08,rd,0,.17,0));g.add(l);return g}
export const CAST={hero:{kind:'hero',s:1.12,hs:.43,skin:0xb97a52,hair:0x1c1412,top:0x167a80,top2:0x0e5a60,pants:0x2b3a5e,shoe:0xe9e5dc,eye:'#4a2a16'},
 gran:{kind:'gran',s:.99,hs:.43,skin:0xd9a684,hair:0xdedbe0,brow:0xb9b3ba,top:0x9a4470,top2:0x7a3056,topB:'knit',pants:0x6b5b95,shoe:0x4a2c36,skirt:0x5d4f86,sl:1.4,sw:.52,eye:'#4c6a7a',nose:1.1},
 girl:{kind:'girl',s:.74,hs:.55,skin:0xae7048,hair:0x2e1a12,top:0xe2553f,top2:0xffe9d6,pants:0xe2553f,shoe:0xf2efe8,skirt:0xe2553f,sl:.8,sw:.5,eye:'#4a2612',nose:.8},
 man:{kind:'man',s:1.09,hs:.43,skin:0xc48a63,hair:0x8c8785,top:0x5d6b43,top2:0x47532f,pants:0x4a3d36,shoe:0x35281f,bulk:1.12,eye:'#5a6a4a',nose:1.35}};
