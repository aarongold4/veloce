// Turn a licensed everyday-car model into one light parked car: outside surfaces only, one role per surface, three levels of detail, a cabin, plates.
import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';import {MeshoptDecoder,MeshoptEncoder,MeshoptSimplifier as S} from 'meshoptimizer';import draco3d from 'draco3dgltf';import sharp from 'sharp';import fs from 'fs';import {execFileSync} from 'child_process';import * as T from 'three';import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
await MeshoptEncoder.ready;await S.ready;const PF=['Prune','Permissive'];
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'draco3d.decoder':await draco3d.createDecoderModule()});
const R={paint:0,trim:1,chrome:2,rubber:3,rim:4,glass:5,lens:6,red:7,amber:8,plate:9,gloss:10,mirror:11,lamp:12,skip:99};
const lum=c=>c[0]*.3+c[1]*.59+c[2]*.11,sat=c=>Math.max(...c)-Math.min(...c);
const wh=c=>lum(c)<.16?'rubber':'rim';
import {C} from './parked_cfg.mjs';
async function build(id,c){
 const d=await io.read(`/tmp/dl/obj/glb/${c.src}.glb`),mats=d.getRoot().listMaterials(),tx=new Map();
 for(const m of mats){const t=m.getBaseColorTexture();if(t&&!tx.has(t)){const im=await sharp(t.getImage()).removeAlpha().raw().toBuffer({resolveWithObject:true});tx.set(t,{d:im.data,w:im.info.width,h:im.info.height,c:im.info.channels})}}
 const P=[],N=[],Q=[],K=[];// position, normal, colour, role — three corners each
 const s=d.getRoot().getDefaultScene()||d.getRoot().listScenes()[0],v=new T.Vector3();
 s.traverse(n=>{const me=n.getMesh();if(!me)return;const M=new T.Matrix4().fromArray(n.getWorldMatrix()),NM=new T.Matrix3().getNormalMatrix(M),flip=M.determinant()<0;
  for(const p of me.listPrimitives()){const mt=p.getMaterial(),mi=mats.indexOf(mt);let role=c.map[mi]??'trim';if(role==='skip')continue;const f=mt?.getBaseColorFactor()??[1,1,1,1],tex=tx.get(mt?.getBaseColorTexture()),A=p.getAttribute('POSITION'),B=p.getAttribute('NORMAL'),U=p.getAttribute('TEXCOORD_0'),V=p.getAttribute('COLOR_0'),I=p.getIndices(),nI=I?I.getCount():A.getCount();if(p.getMode()!==4)continue;const e=[],q=[],lin=x=>x<=.0031308?x*12.92:1.055*x**(1/2.4)-.055;
   for(let i=0;i+2<nI;i+=3){const k=[0,1,2].map(j=>I?I.getScalar(i+j):i+j);if(flip)k.reverse();const col=[0,0,0],cs=[];
    if(tex&&U){const uv=k.map(j=>U.getElement(j,[]));for(let j=0;j<3;j++){let a=[0,0,0];for(const w of [.6,.8]){let u=0,t=0;for(let l=0;l<3;l++){const g=l===j?w:(1-w)/2;u+=uv[l][0]*g;t+=uv[l][1]*g}u-=Math.floor(u);t-=Math.floor(t);const o=(Math.min(tex.h-1,t*tex.h|0)*tex.w+Math.min(tex.w-1,u*tex.w|0))*tex.c;for(let l=0;l<3;l++)a[l]+=tex.d[o+l]/510}cs.push(a.map((x,l)=>x*lin(f[l])))}}
    else for(let j=0;j<3;j++){let a=f.slice(0,3).map(lin);if(V){V.getElement(k[j],q);a=q.slice(0,3).map(lin)}cs.push(a)}
    for(const a of cs)for(let l=0;l<3;l++)col[l]+=a[l]/3;
    const L=[];for(const j of k){A.getElement(j,e);v.fromArray(e).applyMatrix4(M);L.push(v.x,v.y,v.z)}
    const r=typeof role==='function'?role(col,L):role;if(r==='skip')continue;P.push(...L);
    for(const j of k){if(B){B.getElement(j,e);v.fromArray(e).applyMatrix3(NM).normalize()}else v.set(0,1,0);N.push(v.x,v.y,v.z)}for(const a of cs)Q.push(...a);K.push(R[r])}}});
 let n=K.length;const src=n;
 // pick one car out of a scene that holds several
 let keep=new Uint8Array(n).fill(1);if(c.pick)for(let i=0;i<n;i++)keep[i]=c.pick([0,1,2].map(k=>(P[i*9+k]+P[i*9+3+k]+P[i*9+6+k])/3))?1:0;
 // size and direction from body and wheels: nose to +z, wheels on the ground, real length
 const mm=[[1e9,-1e9],[1e9,-1e9],[1e9,-1e9]],bb=(f)=>{const m=[[1e9,-1e9],[1e9,-1e9],[1e9,-1e9]];for(let i=0;i<n;i++)if(keep[i]&&f(i))for(let j=0;j<3;j++)for(let k=0;k<3;k++){const x=P[i*9+j*3+k];if(x<m[k][0])m[k][0]=x;if(x>m[k][1])m[k][1]=x}return m};
 const b=bb(i=>K[i]===0||K[i]===1&&!c.noTrimBox||K[i]===10),w0=bb(i=>K[i]===3),w=w0[1][0]<1e8?w0:bb(()=>1);let ax=c.yaw??((b[0][1]-b[0][0])>(b[2][1]-b[2][0])?90:0);if(c.back)ax+=180;
 const len=Math.max(b[0][1]-b[0][0],b[2][1]-b[2][0]),k=c.len/len,cx=(b[0][0]+b[0][1])/2,cz=(b[2][0]+b[2][1])/2,rot=new T.Matrix4().makeRotationY(ax*Math.PI/180).multiply(new T.Matrix4().makeScale(k,k,k)).multiply(new T.Matrix4().makeTranslation(-cx,-w[1][0],-cz)),rn=new T.Matrix3().getNormalMatrix(rot);
 for(let i=0;i<n*3;i++){v.set(P[i*3],P[i*3+1],P[i*3+2]).applyMatrix4(rot);P[i*3]=v.x;P[i*3+1]=v.y;P[i*3+2]=v.z;v.set(N[i*3],N[i*3+1],N[i*3+2]).applyMatrix3(rn).normalize();N[i*3]=v.x;N[i*3+1]=v.y;N[i*3+2]=v.z}
 const H=(b[1][1]-w[1][0])*k,Wd=k*Math.min(b[0][1]-b[0][0],b[2][1]-b[2][0]);
 // glass sorts itself into windows, lamp covers and door mirrors by where each connected pane sits
 {const id=new Map(),par=[];const find=a=>{while(par[a]!==a)a=par[a]=par[par[a]];return a};const key=(i)=>Math.round(P[i*3]*500)+','+Math.round(P[i*3+1]*500)+','+Math.round(P[i*3+2]*500);const vi=[];
  for(let i=0;i<n;i++)if(keep[i]&&K[i]===5){const a=[0,1,2].map(j=>{const q=key(i*3+j);let o=id.get(q);if(o===undefined){o=par.length;par.push(o);id.set(q,o)}return o});par[find(a[1])]=find(a[0]);par[find(a[2])]=find(a[0]);vi.push([i,a[0]])}
  const g=new Map();for(const [i,a] of vi){const r=find(a);let q=g.get(r);if(!q)g.set(r,q={t:[],y0:9,y1:-9,x:0,z:0,z0:9,z1:-9});q.t.push(i);for(let j=0;j<3;j++){const y=P[i*9+j*3+1],z=P[i*9+j*3+2];q.y0=Math.min(q.y0,y);q.y1=Math.max(q.y1,y);q.z0=Math.min(q.z0,z);q.z1=Math.max(q.z1,z);q.x+=Math.abs(P[i*9+j*3])/3;q.z+=z/3}}
  for(const q of g.values()){q.x/=q.t.length;q.z/=q.t.length;const cy=(q.y0+q.y1)/2;let r=5;if(cy<H*(c.belt??.62))r=q.z>0?6:(c.rearLens??7);else if(q.x>Wd*.46&&q.y1-q.y0<.22)r=11;if(c.dbg)console.log(q.t.length,cy.toFixed(2),q.x.toFixed(2),q.z.toFixed(2),r);for(const i of q.t)K[i]=r}}
 if(c.tyre){const q={};for(let i=0;i<n;i++)if(keep[i]&&(K[i]===3||K[i]===4)){const k=(P[i*9]>0?1:0)+(P[i*9+2]>0?2:0),b=q[k]??=[9,-9,9,-9];for(let j=0;j<3;j++){const y=P[i*9+j*3+1],z=P[i*9+j*3+2];b[0]=Math.min(b[0],y);b[1]=Math.max(b[1],y);b[2]=Math.min(b[2],z);b[3]=Math.max(b[3],z)}}for(let i=0;i<n;i++)if(keep[i]&&(K[i]===3||K[i]===4)){const b=q[(P[i*9]>0?1:0)+(P[i*9+2]>0?2:0)],y=(P[i*9+1]+P[i*9+4]+P[i*9+7])/3-(b[0]+b[1])/2,z=(P[i*9+2]+P[i*9+5]+P[i*9+8])/3-(b[2]+b[3])/2;K[i]=Math.hypot(y,z)>c.tyre*(b[1]-b[0])/2?3:4}}
 for(let i=0;i<n;i++){const z=P[i*9+2]+P[i*9+5]+P[i*9+8];if(K[i]===7&&z>0)K[i]=6;else if(K[i]===6&&z<0)K[i]=7}
 if(c.pillar)for(let i=0;i<n;i++)if(K[i]===2){const y=(P[i*9+1]+P[i*9+4]+P[i*9+7])/3;if(y>H*c.pillar)K[i]=1,Q.fill(.05,i*9,i*9+9)}
 // leave out what nobody can see
 const vis=(cls)=>{const m=[];for(let i=0;i<n;i++)if(keep[i])m.push(i);const o=Buffer.alloc(4+m.length*73);o.writeInt32LE(m.length,0);const F=new Float32Array(m.length*18);m.forEach((i,a)=>{for(let j=0;j<9;j++){F[a*9+j]=P[i*9+j];F[m.length*9+a*9+j]=N[i*9+j]}o[4+m.length*72+a]=cls(K[i])});Buffer.from(F.buffer).copy(o,4);fs.writeFileSync('/tmp/vi',o);execFileSync('./vis',['/tmp/vi','/tmp/vo']);const r=fs.readFileSync('/tmp/vo'),b=r.buffer.slice(r.byteOffset,r.byteOffset+r.length);return {m,F:new Int32Array(b,0,m.length),B:new Int32Array(b,m.length*4,m.length),A:new Float32Array(b,m.length*8)}};
 const V=vis(k=>k===6?2:0);const p=[],nn=[],cc=[],ao=[],kk=[];V.m.forEach((i,a)=>{if(V.F[a]+V.B[a]<(c.min??1))return;const fl=V.B[a]>V.F[a]*1.5&&K[i]!==6&&K[i]!==5;const o=fl?[0,2,1]:[0,1,2];const g=[0,1,2].map(q=>P[i*9+q]),e1=[3,4,5].map((q,h)=>P[i*9+q]-g[h]),e2=[6,7,8].map((q,h)=>P[i*9+q]-g[h]);let fn=new T.Vector3(...e1).cross(new T.Vector3(...e2));if(fn.length()<1e-10)return;fn.normalize();if(fl)fn.negate();
  for(const j of o){const x=i*3+j;p.push(P[x*3],P[x*3+1],P[x*3+2]);v.set(N[x*3],N[x*3+1],N[x*3+2]);if(v.dot(fn)<0)v.negate();if(c.flat||!(v.length()>.5)||v.dot(fn)<.25)v.copy(fn);nn.push(v.x,v.y,v.z);cc.push(Q[x*3],Q[x*3+1],Q[x*3+2]);ao.push(V.A[a*3+j])}kk.push(K[i])});
 n=kk.length;
 // weld: corners that meet at a point and face much the same way become one
 const vm=new Map(),vp=[],vn=[],vc=[],vr=[],va=[],vk=[],ref=[];const ix=[[],[]];for(let i=0;i<n;i++){const l=kk[i]===5||kk[i]===6?1:0,tint=kk[i]===1||kk[i]===10;for(let j=0;j<3;j++){const q=i*3+j;const cq=tint?[0,1,2].map(h=>Math.round(Math.min(1,cc[q*3+h])*5)):0;const key=[0,1,2].map(h=>Math.round(p[q*3+h]*2500)).join()+','+kk[i]+','+cq;let L=vm.get(key);if(!L)vm.set(key,L=[]);let o=-1;for(const g of L)if(ref[g*3]*nn[q*3]+ref[g*3+1]*nn[q*3+1]+ref[g*3+2]*nn[q*3+2]>(c.crease??.72)){o=g;break}
  if(o<0){o=vk.length;L.push(o);for(let h=0;h<3;h++){vp.push(p[q*3+h]);vn.push(nn[q*3+h]);ref.push(nn[q*3+h]);vc.push(cc[q*3+h])}vk.push(kk[i]);va.push(ao[q]);vr.push(1)}else{const w=vr[o]++;va[o]=(va[o]*w+ao[q])/(w+1);for(let h=0;h<3;h++)vn[o*3+h]+=nn[q*3+h]}ix[l].push(o)}}
 for(let i=0;i<vk.length;i++){const l=Math.hypot(vn[i*3],vn[i*3+1],vn[i*3+2])||1;for(let h=0;h<3;h++)vn[i*3+h]/=l}
 const FP=new Float32Array(vp),FA=new Float32Array(vk.length*5);for(let i=0;i<vk.length;i++){for(let h=0;h<3;h++)FA[i*5+h]=vn[i*3+h];FA[i*5+3]=vk[i];FA[i*5+4]=va[i]}
 const simp=(I,t,e=.05,lock=null,wn=c.wn??.35)=>{I=Uint32Array.from(I);if(I.length<=t*3)return I;let [r,er]=S.simplifyWithAttributes(I,FP,3,FA,5,[wn,wn,wn,0,wn*.6],lock,t*3,e,PF);return r};
 const bud=c.bud??[17000,7600,1900],wb=c.wbud??[5200,1500,260];const isW=i=>vk[i]===3||vk[i]===4,B0=[],W0=[];for(let i=0;i<ix[0].length;i+=3)(isW(ix[0][i])?W0:B0).push(ix[0][i],ix[0][i+1],ix[0][i+2]);
 const b0=simp(B0,bud[0],c.err??.004),b1=simp(b0,bud[1],.012,null,.5),b2=simp(b1,bud[2],.05,null,.25),q0=simp(W0,wb[0],.004,null,.2),q1=simp(q0,wb[1],.1,null,.15),q2=simp(q1,wb[2],.3,null,.05),o0=[...b0,...q0],o1=[...b1,...q1],o2=[...b2,...q2],g0=simp(ix[1],900,.02),g1=simp(g0,280,.03);
 // cabin: seats, dash and wheel, fitted to the window openings
 const add=(g,r,col)=>{g=g.index?g:g;const A=g.attributes.position,B=g.attributes.normal,o=vk.length;for(let i=0;i<A.count;i++){vp.push(A.getX(i),A.getY(i),A.getZ(i));vn.push(B.getX(i),B.getY(i),B.getZ(i));vc.push(...col);vk.push(r);va.push(.55)}return Array.from(g.index?g.index.array:[...Array(A.count).keys()],x=>x+o)};
 const c0=[],c1=[];if(!c.moto){let y0=9,zf=-9,zr=9,x1=0,zt=9;for(const i of g0)if(vk[i]===5&&vp[i*3+1]>H*.84)zt=Math.min(zt,vp[i*3+2]);for(const i of g0)if(vk[i]===5){y0=Math.min(y0,vp[i*3+1]);zf=Math.max(zf,vp[i*3+2]);zr=Math.min(zr,vp[i*3+2]);if(vp[i*3+1]>H*.8)x1=Math.max(x1,Math.abs(vp[i*3]))}
  const by=c.by??y0,W=x1*.5*.86,z1=zf-(c.seat??1.42),seats=c.seats??[0,-.86];const box=(w,h,l,r,x,y,z,rx=0,seg=2)=>{const g=seg?new RoundedBoxGeometry(w,h,l,seg,r):new T.BoxGeometry(w,h,l);g.rotateX(rx);g.translate(x,y,z);return g};const cl=c.seatCol??[.13,.125,.12],dk=[.075,.075,.08];
  for(const [L,sg] of [[c0,2],[c1,0]]){for(const dz of seats){const bench=dz<0,z=bench?Math.max(z1+dz,zt+.10):z1+dz;for(const x of [-W,W]){L.push(...add(box(bench?W*1.6:Math.min(.48,W*1.3),.60,.15,.06,x*(bench?.9:1),by-.12,z,-.20,sg),1,cl));L.push(...add(box(.25,.17,.10,.045,x,by+.285,z-.075,-.12,sg),1,cl))}}
   L.push(...add(box(W*3.1,.20,.50,.06,0,by-.075,zf-.52,.10,sg),1,dk));L.push(...add(box(W*3.2,.05,Math.max(.6,zf-zr-1.2),.02,0,by-.46,(zf+zr)/2-.1,0,0),1,[.05,.05,.05]))}
  const t=new T.TorusGeometry(.175,.016,6,20);t.rotateX(-.42);t.translate((c.rhd?-1:1)*W,by+.02,zf-.86);c0.push(...add(t,1,[.05,.05,.05]))}
 // number plates, laid on whatever is at the nose and tail
 const pl=[];const face=(dir,y)=>{let z=-9;const zz=[];for(const x of [-.2,0,.2]){let m=-9;for(let i=0;i<o0.length;i+=3){const [a,b,q]=[o0[i],o0[i+1],o0[i+2]];const X=[a,b,q].map(h=>vp[h*3]),Y=[a,b,q].map(h=>vp[h*3+1]),Z=[a,b,q].map(h=>vp[h*3+2]*dir);const D=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(Math.abs(D)<1e-9)continue;for(const yy of [y-.05,y,y+.05]){const u=((x-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(yy-Y[0]))/D,w=((X[1]-X[0])*(yy-Y[0])-(x-X[0])*(Y[1]-Y[0]))/D;if(u>=0&&w>=0&&u+w<=1)m=Math.max(m,Z[0]+u*(Z[1]-Z[0])+w*(Z[2]-Z[0]))}}zz.push(m)}return Math.max(...zz)};
 if(c.plate!==null)for(const [dir,y] of [[1,c.plate?.[0]??.45],[-1,c.plate?.[1]??.8]]){if(!y)continue;const z=face(dir,y)+.012,o=vk.length;for(const [a,b2] of [[0,0],[1,0],[1,1],[0,1]]){vp.push((a-.5)*.52*dir,y+(b2-.5)*.165,z*dir);vn.push(0,0,dir);vc.push(a,b2,0);vk.push(9);va.push(1)}pl.push(o,o+1,o+2,o,o+2,o+3)}
 const L=[[...o0,...c0,...pl],[...o1,...c1,...pl],[...o2,...g1.filter((x,i)=>vk[g1[i-i%3]]===5)],[...g0],[...g1]];
 // pack
 const all=Uint32Array.from(L.flat()),rm=new Map(),out=new Uint32Array(all.length);const comp=MeshoptEncoder.reorderMesh(all.slice(),true,true);const RM=comp[0],un=comp[1];for(let i=0;i<all.length;i++)out[i]=RM[all[i]];
 const vb=new Uint8Array(un*16),i16=new Int16Array(vb.buffer),i8=new Int8Array(vb.buffer);for(let i=0;i<vk.length;i++){const o=RM[i];if(o>=un)continue;for(let h=0;h<3;h++){i16[o*8+h]=Math.round(vp[i*3+h]*8192);i8[o*16+8+h]=Math.round(vn[i*3+h]*127);vb[o*16+12+h]=Math.round(Math.max(0,Math.min(1,vc[i*3+h]))*255)}vb[o*16+6]=vk[i];vb[o*16+15]=Math.round(va[i]*255)}
 const ev=MeshoptEncoder.encodeVertexBuffer(vb,un,16);let o=0;const lv=L.map(l=>{const a=[o,l.length];o+=l.length;return a});
 for(const [a,m] of lv){const q=S;const [sub]=[out.slice(a,a+m)];out.set(sub,a)}
 const ei=MeshoptEncoder.encodeIndexBuffer(new Uint8Array(out.buffer),out.length,4);const h=JSON.stringify({v:un,l:lv,vb:[0,ev.length],ib:[ev.length,ei.length],H:+H.toFixed(3),W:+Wd.toFixed(3),L:c.len,moto:c.moto?1:0});const hb=Buffer.from(h.padEnd(Math.ceil((h.length+4)/4)*4-4+0));const hd=Buffer.alloc(4);hd.writeUInt32LE(hb.length);
 fs.writeFileSync(`out/pk/${id}.bin`,Buffer.concat([hd,hb,ev,ei]));console.log(id.padEnd(9),src,'->',n,'| lod',lv.map(x=>x[1]/3|0).join(' '),'| size',(ev.length+ei.length>>10)+'K','H',H.toFixed(2),'W',Wd.toFixed(2))}
const ids=process.argv.slice(2);for(const id of ids.length?ids:Object.keys(C))try{await build(id,C[id])}catch(e){console.log(id,e.stack.slice(0,400))}
