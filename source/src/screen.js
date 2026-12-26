// One big, clean windscreen for the cars whose own bodywork boxed the driver in: slim pillars at the sides, the roof edge up out of the way.
import * as T from 'three';import {patch} from './gfx.js';
// anything above the dash line and ahead of the driver's shoulders goes; the inside mirror is kept and lifted to the top of the glass
export const line=e=>e.y-.105;
export function clear(group,eye,{lift=0,keep=.62,mt=.075}={}){group.updateMatrixWorld(true);const inv=group.matrixWorld.clone().invert(),y0=line(eye),v=new T.Vector3(),cuts=[],mb=new T.Box3();
  group.traverse(o=>{if(!o.isMesh||o.userData.keep)return;const g=o.geometry,P=g.attributes.position,ix=g.index;if(!P)return;const M=inv.clone().multiply(o.matrixWorld),n=P.count,X=new Float32Array(n*3),bad=new Uint8Array(n);let any=0;
    for(let i=0;i<n;i++){v.fromBufferAttribute(P,i).applyMatrix4(M);X[i*3]=v.x;X[i*3+1]=v.y;X[i*3+2]=v.z;
      const mir=lift>0&&Math.abs(v.x)<.17&&v.y>eye.y-.08&&v.y<eye.y+mt&&v.z>eye.z+.18&&v.z<eye.z+.62;
      if(mir){bad[i]=2;mb.expandByPoint(v)}else if(v.y>y0&&v.z>eye.z-.7&&Math.abs(v.x)<keep+.4){bad[i]=1;any=1}}
    if(!any)return;const src=ix?ix.array:Uint32Array.from({length:n},(_,i)=>i),R=g.drawRange,out=[],lifted=new Set();for(let i=0;i<src.length;i+=3){const a=bad[src[i]],b=bad[src[i+1]],c=bad[src[i+2]];if(a===1||b===1||c===1)continue;out.push(src[i],src[i+1],src[i+2])}
    const q=new T.BufferGeometry();for(const k in g.attributes)q.setAttribute(k,g.attributes[k]);if(lift>0&&bad.includes(2)){const c=P.clone();for(let i=0;i<n;i++)if(bad[i]===2)c.setY(i,c.getY(i)+lift);q.setAttribute('position',c)}q.setIndex(new T.BufferAttribute(new Uint32Array(out),1));q.boundingBox=g.boundingBox;q.boundingSphere=g.boundingSphere;cuts.push([o,g,q])});
  const f=on=>{for(const [o,a,b] of cuts)o.geometry=on?b:a};f.mirror=mb.isEmpty()?null:{c:mb.getCenter(new T.Vector3()),top:Math.min(mb.max.y,mb.min.y+mt+.012)+lift};return f}
function sweep(pts,rx,ry,seg=72){const c=new T.CatmullRomCurve3(pts,false,'centripetal'),P=[],ix=[],S=14,t=new T.Vector3(),n=new T.Vector3(),b=new T.Vector3(),mid=new T.Vector3(0,pts[0].y,pts[0].z-1.2);
  for(let i=0;i<=seg;i++){const p=c.getPoint(i/seg);c.getTangent(i/seg,t);n.copy(mid).sub(p);n.addScaledVector(t,-n.dot(t)).normalize();b.crossVectors(t,n);for(let j=0;j<=S;j++){const a=j/S*6.28318,q=p.clone().addScaledVector(b,Math.cos(a)*rx).addScaledVector(n,Math.sin(a)*ry);P.push(q.x,q.y,q.z);if(i<seg&&j<S){const k=i*(S+1)+j;ix.push(k,k+1,k+S+1,k+1,k+S+2,k+S+1)}}}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(ix);g.computeVertexNormals();return g}
export function windscreen(eye,{wb=.80,wt=.67,zb=.84,mirror=false,tint=0x17181a}={}){const G=new T.Group();const m=patch(new T.MeshStandardMaterial({color:tint,roughness:.93,side:T.DoubleSide,envMapIntensity:.55}),{key:'pil',color:'diffuseColor.rgb*=.86+.28*vnoise(vW.xy*420.+vW.z*310.);'}),dark=patch(new T.MeshStandardMaterial({color:0x050506,roughness:.45,side:T.DoubleSide}),{key:'pil2'});
  const yb=line(eye)-.045,yt=eye.y+.285,zt=eye.z+.36,Z=eye.z+zb,V=(x,y,z)=>new T.Vector3(x,y,z);const add=(g,q=m)=>{const o=new T.Mesh(g,q);o.userData.keep=1;o.castShadow=false;o.receiveShadow=true;G.add(o);return o};
  const side=s=>[V(s*(wb+.03),yb-.10,Z+.06),V(s*wb,yb,Z),V(s*(wb*.45+wt*.55+.028),(yb+yt)/2+.012,(Z+zt)/2+.012),V(s*(wt+.012),yt-.045,zt+.055),V(s*(wt-.05),yt,zt)];
  const L=side(1),R=side(-1).reverse();add(sweep([...L,V(.3,yt+.014,zt+.018),V(0,yt+.018,zt+.022),V(-.3,yt+.014,zt+.018),...R],.034,.022,120));
  // black ceramic edge of the glass, just outside the trim
  add(sweep([...L,V(.3,yt+.014,zt+.018),V(0,yt+.018,zt+.022),V(-.3,yt+.014,zt+.018),...R].map(p=>V(p.x*1.012,p.y+.004,p.z+.024)),.040,.004,120),dark);
  // roof lining running back over the driver's head, and the rails along the tops of the doors
  {const P=[],ix=[],nx=16,nz=8;for(let j=0;j<=nz;j++)for(let i=0;i<=nx;i++){const u=i/nx*2-1,t=j/nz;P.push(u*(wt+.03*t),yt+.018-.05*u*u*u*u+.022*Math.sin(t*2.6),zt+.02-t*1.25);if(i<nx&&j<nz){const k=j*(nx+1)+i;ix.push(k,k+1,k+nx+1,k+1,k+nx+2,k+nx+1)}}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setIndex(ix);g.computeVertexNormals();add(g)}
  for(const s of [1,-1]){add(sweep([V(s*wb,yb,Z+.02),V(s*(wb+.012),yb+.006,Z-.4),V(s*(wb+.012),yb+.012,Z-1.0),V(s*wb,yb+.02,Z-1.6)],.05,.034,30));add(sweep([V(s*wt,yt-.03,zt+.03),V(s*(wt+.03),yt-.02,zt-.4),V(s*(wt+.03),yt-.03,zt-1.2)],.035,.022,24));add(sweep([V(s*(wt+.03),yt,eye.z-.42),V(s*wb,yb,eye.z-.36)],.055,.02,8))}
  if(mirror){const a=V(mirror.c.x,mirror.top-.012,mirror.c.z),b=V(mirror.c.x,yt+.01,zt+.02);add(sweep([a,a.clone().lerp(b,.5).add(V(0,0,.012)),b],.013,.009,10),dark)}
  return G}
