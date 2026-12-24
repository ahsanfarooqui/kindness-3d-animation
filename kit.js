import * as THREE from 'three';
import {mergeGeometries} from 'three/addons/utils/BufferGeometryUtils.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
export {THREE,mergeGeometries,RoundedBoxGeometry};
export const V=(x=0,y=0,z=0)=>new THREE.Vector3(x,y,z), PI=Math.PI,{sin,cos,abs,sqrt,hypot,max,min,exp,floor,atan2}=Math;
export const cl=u=>u<0?0:u>1?1:u, ss=(t,a,b)=>{let u=cl((t-a)/(b-a));return u*u*(3-2*u)}, lerp=(a,b,u)=>a+(b-a)*u;
export const back=(t,a,b)=>{let u=cl((t-a)/(b-a))-1,k=1.7;return 1+(k+1)*u*u*u+k*u*u};
const trap=(u,r)=>{u=cl(u);const v=1/(1-r);return u<r?v*u*u/(2*r):u>1-r?1-v*(1-u)**2/(2*r):v*(u-r/2)};
export const move=(t,k)=>{let x=k[0][1];for(let i=0;i<k.length-1;i++){const[a,p]=k[i],[b,q]=k[i+1];if(t>=a)x=p+(q-p)*trap((t-a)/(b-a),min(.3,.35/(b-a)))}return x};
export const spd=(f,t)=>cl(abs(f(t+.02)-f(t-.02))/.04/1.1);
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// noise
const PR=rng(7),GR=Array.from({length:4096},()=>PR());
const h2=(x,y)=>GR[((x*73+y*179+((x*y)&63)*31)&4095)];
export function vn(x,y,P=0){let xi=floor(x),yi=floor(y),a=x-xi,b=y-yi;a=a*a*(3-2*a);b=b*b*(3-2*b);const m=v=>P?((v%P)+P)%P:v+2048;
  const X=m(xi),X1=m(xi+1),Y=m(yi),Y1=m(yi+1);return lerp(lerp(h2(X,Y),h2(X1,Y),a),lerp(h2(X,Y1),h2(X1,Y1),a),b)}
export function fbm(x,y,P=0,o=5){let s=0,a=.5,f=1;for(let i=0;i<o;i++){s+=a*vn(x*f,y*f,P*f);a*=.5;f*=2}return s}
export function tex(w,h,fn,rx=1,ry=1,srgb=true){const c=document.createElement('canvas');c.width=w;c.height=h;const x=c.getContext('2d'),d=x.createImageData(w,h);
  for(let j=0,k=0;j<h;j++)for(let i=0;i<w;i++,k+=4){let r=fn(i/w,j/h);if(typeof r=='number')r=[r,r,r];d.data[k]=r[0]*255;d.data[k+1]=r[1]*255;d.data[k+2]=r[2]*255;d.data[k+3]=(r[3]??1)*255}
  x.putImageData(d,0,0);const t=new THREE.CanvasTexture(c);t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(rx,ry);t.anisotropy=4;if(srgb)t.colorSpace=THREE.SRGBColorSpace;return t}
export const rgb=h=>[(h>>16)/255,((h>>8)&255)/255,(h&255)/255];
export const B={ // bump maps
  knit:tex(128,128,(u,v)=>.5+.5*sin((u*16+ .35*abs(((v*32)%1)-.5))*2*PI)*abs(sin(v*32*PI)),6,6,false),
  weave:tex(256,256,(u,v)=>.5+.05*sin((u+v)*128*PI)+.9*(fbm(u*6,v*6,6,5)-.5),1.5,2,false),
  hair:tex(256,64,(u,v)=>.2+.8*fbm(u*64,v*3+.6*sin(u*20),64,3),3,1,false),
  fur:tex(256,256,(u,v)=>fbm(u*48,v*14,0,3),2,2,false),
  skin:tex(128,128,(u,v)=>fbm(u*40,v*40,40,2),3,3,false),
  rough:tex(256,256,(u,v)=>fbm(u*24,v*24,24,4),1,1,false),
  paper:tex(256,256,(u,v)=>abs(fbm(u*6,v*6,6,4)-.5)*2,1,1,false),
  bark:tex(128,256,(u,v)=>abs(fbm(u*16,v*5,16,4)-.5)*2.2,2,3,false)};
export const M=(color,o={})=>{const{b,bs=1,rep,...r}=o;const m=new THREE.MeshStandardMaterial({color,roughness:.8,...r});if(b){m.bumpMap=B[b];if(rep){m.bumpMap=B[b].clone();m.bumpMap.repeat.set(...rep)}m.bumpScale=bs}return m};
export function mesh(g,m,x=0,y=0,z=0,sh=true){const o=new THREE.Mesh(g,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=sh;return o}
export const G=(...c)=>{const g=new THREE.Group();c.forEach(o=>g.add(o));return g};
export const sph=(r,m,x,y,z,sx=1,sy=1,sz=1,q=20)=>{const o=mesh(new THREE.SphereGeometry(r,q,q*.75|0),m,x,y,z);o.scale.set(sx,sy,sz);return o};
export const box=(w,h,d,m,x,y,z,r=.03)=>mesh(r?new RoundedBoxGeometry(w,h,d,2,r):new THREE.BoxGeometry(w,h,d),m,x,y,z);
export const cyl=(a,b,h,m,x,y,z,q=20)=>mesh(new THREE.CylinderGeometry(a,b,h,q),m,x,y,z);
export const tube=(pts,r,m,seg=24,q=8)=>mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(p=>V(...p))),seg,r,q),m);
// sdf
export const el=(p,c,r)=>{const x=(p.x-c[0])/r[0],y=(p.y-c[1])/r[1],z=(p.z-c[2])/r[2],k=hypot(x,y,z),q=hypot(x/r[0],y/r[1],z/r[2]);return q<1e-6?-min(...r):k*(k-1)/q};
export const cap=(p,a,b,r,r2=r)=>{const d=[b[0]-a[0],b[1]-a[1],b[2]-a[2]],q=[p.x-a[0],p.y-a[1],p.z-a[2]],h=cl((q[0]*d[0]+q[1]*d[1]+q[2]*d[2])/(d[0]**2+d[1]**2+d[2]**2));return hypot(q[0]-d[0]*h,q[1]-d[1]*h,q[2]-d[2]*h)-lerp(r,r2,h)};
export const sm=(a,b,k)=>{const h=max(k-abs(a-b),0)/k;return min(a,b)-h*h*k*.25}, sx=(a,b,k)=>-sm(-a,-b,k);
const T_=V();
export function ray(f,c,d,R=2.4){let r=R;for(let i=0;i<70;i++){T_.set(c[0]+d.x*r,c[1]+d.y*r,c[2]+d.z*r);const s=f(T_);if(s<.0015||r<.02)break;r-=s*.75}return r}
export function star(f,c,m,{w=72,h=54,R=2.4,col,disp}={}){const g=new THREE.SphereGeometry(1,w,h),P=g.attributes.position,N=g.attributes.normal,C=col&&new Float32Array(P.count*3),d=V(),p=V(),q=V();
  for(let i=0;i<P.count;i++){d.fromBufferAttribute(P,i).normalize();let r=ray(f,c,d,R);p.set(c[0]+d.x*r,c[1]+d.y*r,c[2]+d.z*r);if(disp){r*=disp(p,d);p.set(c[0]+d.x*r,c[1]+d.y*r,c[2]+d.z*r)}P.setXYZ(i,p.x,p.y,p.z);
    if(!disp){const e=.004,k=f(p);N.setXYZ(i,f(q.set(p.x+e,p.y,p.z))-k,f(q.set(p.x,p.y+e,p.z))-k,f(q.set(p.x,p.y,p.z+e))-k)}
    if(C){const k=new THREE.Color().setRGB(...col(p,d),THREE.SRGBColorSpace);C.set([k.r,k.g,k.b],i*3)}}
  if(disp){g.computeVertexNormals();// weld seam
    for(let j=0;j<=h;j++){const a=j*(w+1),b=a+w;const n=V().fromBufferAttribute(N,a).add(q.fromBufferAttribute(N,b)).normalize();N.setXYZ(a,n.x,n.y,n.z);N.setXYZ(b,n.x,n.y,n.z)}}else g.normalizeNormals();
  if(C)g.setAttribute('color',new THREE.BufferAttribute(C,3));return mesh(g,m)}
// bendable limb
export class Limb{constructor(rs,m,seg=16,q=14){this.rs=rs;this.s=seg;this.q=q;const g=this.g=new THREE.CylinderGeometry(1,1,1,q,seg,true);this.o=mesh(g,m);this.o.frustumCulled=false}
  set(A,E,Bv){const P=this.g.attributes.position,N=this.g.attributes.normal,a=E.clone().lerp(A,.42),b=E.clone().lerp(Bv,.42),p=V(),T=V(),n=V(),bi=V(),r_=this.rs.length-1;
    const at=u=>{if(u<.3)return A.clone().lerp(a,u/.3);if(u>.7)return b.clone().lerp(Bv,(u-.7)/.3);const k=(u-.3)/.4;return a.clone().multiplyScalar((1-k)**2).addScaledVector(E,2*k*(1-k)).addScaledVector(b,k*k)};
    let i=0;for(let j=0;j<=this.s;j++){const u=j/this.s;p.copy(at(u));T.copy(at(min(1,u+.02))).sub(at(max(0,u-.02))).normalize();n.crossVectors(T,V(.05,.02,1)).normalize();bi.crossVectors(T,n);
      const k=u*r_,f=min(r_-1,floor(k)),r=lerp(this.rs[f],this.rs[f+1],k-f);
      for(let q=0;q<=this.q;q++,i++){const an=-q/this.q*2*PI,c=cos(an),s=sin(an);N.setXYZ(i,n.x*c+bi.x*s,n.y*c+bi.y*s,n.z*c+bi.z*s);P.setXYZ(i,p.x+N.getX(i)*r,p.y+N.getY(i)*r,p.z+N.getZ(i)*r)}}
    P.needsUpdate=N.needsUpdate=true}}
export function ik(A,Bv,l,bend){const d=Bv.clone().sub(A);let L=d.length();const m=2*l*.995;if(L>m){d.multiplyScalar(m/L);L=m}const end=A.clone().add(d),u=d.clone().normalize(),h=sqrt(max(0,l*l-L*L/4)),b=bend.clone().addScaledVector(u,-bend.dot(u)).normalize();return[A.clone().addScaledVector(d,.5).addScaledVector(b,h),end]}
export function loft(keys,m,{seg=30,q=36,wr=.012,seed=1}={}){const g=new THREE.CylinderGeometry(1,1,1,q,seg,true),P=g.attributes.position;const cr=new THREE.CatmullRomCurve3(keys.map(k=>V(k[1],k[0],k[2])));let i=0;
  for(let j=0;j<=seg;j++){const k=cr.getPoint(1-j/seg);for(let s=0;s<=q;s++,i++){const a=s/q*2*PI,c=cos(a),n=sin(a),e=.85,w=1+wr*8*(vn((s%q)/q*9+seed*7,k.y*7,0)-.5);P.setXYZ(i,k.z*Math.sign(c)*abs(c)**e*w,k.y,k.x*Math.sign(n)*abs(n)**e*w)}}
  g.computeVertexNormals();return mesh(g,m)}
export const glowTex=(()=>{const c=document.createElement('canvas');c.width=c.height=128;const x=c.getContext('2d'),g=x.createRadialGradient(64,64,0,64,64,64);g.addColorStop(0,'rgba(255,255,255,1)');g.addColorStop(.18,'rgba(255,255,255,.45)');g.addColorStop(.5,'rgba(255,255,255,.1)');g.addColorStop(1,'rgba(255,255,255,0)');x.fillStyle=g;x.fillRect(0,0,128,128);return new THREE.CanvasTexture(c)})();
export const glow=(col,s,op=1)=>{const o=new THREE.Sprite(new THREE.SpriteMaterial({map:glowTex,color:col,blending:THREE.AdditiveBlending,depthWrite:false,transparent:true,opacity:op,fog:false,toneMapped:false}));o.scale.setScalar(s);return o};
const D_=new THREE.Object3D();
export function inst(g,m,n,fn,sh=true){const o=new THREE.InstancedMesh(g,m,n);const C=new THREE.Color();for(let i=0;i<n;i++){D_.position.set(0,0,0);D_.rotation.set(0,0,0);D_.scale.set(1,1,1);const c=fn(D_,i);D_.updateMatrix();o.setMatrixAt(i,D_.matrix);if(c!=null)o.setColorAt(i,C.set(c))}o.castShadow=sh;o.receiveShadow=true;o.frustumCulled=false;return o}
export function heartGeo(r,d=.4){const s=new THREE.Shape();s.moveTo(0,-.95);s.bezierCurveTo(-1.5,.1,-.95,1.15,0,.45);s.bezierCurveTo(.95,1.15,1.5,.1,0,-.95);const g=new THREE.ExtrudeGeometry(s,{depth:d,bevelEnabled:true,bevelSize:.16,bevelThickness:.22,bevelSegments:5,curveSegments:16});g.translate(0,0,-d/2);g.scale(r,r,r);return g}
