import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptDecoder,MeshoptEncoder,MeshoptSimplifier} from 'meshoptimizer';import draco3d from 'draco3dgltf';import fs from 'fs';
import * as T from 'three';import {MeshBVH} from 'three-mesh-bvh';
await MeshoptEncoder.ready;await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'draco3d.decoder':await draco3d.createDecoderModule()});
export const R={paint:0,paint2:1,carbon:2,gloss:3,trim:4,rubber:5,rim:6,chrome:7,disc:8,caliper:9,glass:10,head:11,tail:12,lens:13,interior:14,housing:15,amber:16,plate:17,glow:18,skip:99};
const C={
 hyper:{name:'Hyperconcept',len:4.72,budget:[150e3,34e3],
  map:{blinn90:'rubber',blinn86:'rim',blinn85:'rim',rim_glow:'glow',blinn48:'chrome',blinn87:'chrome',blinn89:'disc',bolt:'chrome',blinn56:'gloss',blinn32:'glass',blinn27:'paint',blinn30:'trim',headlght_rough:'housing',blinn58:'tail',blinn33:'glass',lambert11:'trim',blinn57:'chrome',blinn51:'trim',taillight_basee:'gloss',blinn62:'trim',blinn69:'chrome',blinn55:'trim',blinn70:'carbon',taillight_base:'tail',metal_smooth:'chrome',metal_rough:'chrome',blinn42:'chrome',headlight_rough:'housing',Headlight_base:'gloss',headlight_smooth:'housing',fuck_you:'head',blinn39:'interior',blinn41:'interior',blinn43:'interior',blinn44:'interior',Board_ctrl:'interior',blinn47:'interior',blinn50:'interior',blinn52:'interior',blinn54:'chrome',blinn60:'interior',blinn61:'carbon',inner_metal:'trim',blinn66:'trim',blinn71:'glass',headlight_fiber:'gloss',basterd:'glass',taillight_glow:'tail',tyres1blinn18SG1:'skip'},
  node:[[/polySurface119_/,'interior'],[/polySurface117_|polySurface116_/,'interior']],
  wheel:/blinn90_0|blinn86_0|blinn85_0|rim_glow_0|group44_pCube11|racing_rims|pCylinder4_/, wy:[1.37],},
 rx7:{name:'RX-7 Tuned',len:4.42,budget:[140e3,32e3],
  map:{Body:'paint',Carbon_Fiber:'carbon',Black_Plastic:'trim',Window_Glass:'glass',Gkass:'glass',Black_Plastic_2:'trim',Brakelamp:'tail',Mirror:'chrome',Glass_2:'glass',Chrome_Orange:'amber',Chrome:'head',Exhaust:'chrome',Dark:'interior',Silver_Metallic:'disc',Disk:'disc',Disk_2:'trim',Zinc_001_001:'disc',Caliper:'caliper','screw-chrome':'skip',Connector_blue:'skip',Brass_pins:'skip',Rims:'rim',Rims_2:'rim','Material.001':'chrome',Tyres:'rubber',Carbon_Fiber_Wing:'carbon',Screw_dark_001_001:'skip'},
  wheel:/Object_(2[2-9]|3\d|4[0-8])$/},
 gtr:{name:'GT-R Widebody',len:4.72,rot:1,budget:[140e3,32e3],
  map:Object.fromEntries(Object.entries({aiStandardSurface40:'carbon',blinn111:'disc',blinn112:'rim',blinn113:'disc',blinn114:'chrome',headlight_box7:'gloss',aiStandardSurface39:'chrome',blinn115:'trim',lambert56:'interior',blinn116:'chrome',blinn117:'paint',blinn118:'tail',blinn119:'lens',blinn120:'trim',blinn121:'glass',blinn122:'carbon',blinn123:'glass',blinn124:'chrome',headlight_outliner4:'housing',blinn125:'housing',blinn126:'head',blinn127:'chrome'}).map(([k,v])=>['fuck_yopu_maya'+k,v]).concat([['lambert3','rubber']])),
  node:[[/polySurface1(55|59|60|61)_/,'caliper']],
  wheel:/pCylinder|polySurface1(55|59|60|61)_|group24[347]|group14_|pPipe/},
 p911:{name:'911 Carrera 4S',len:4.49,budget:[150e3,34e3],
  map:{window:'glass',plastic:'trim',paint:'paint',full_black:'interior',silver:'chrome',rubber:'rubber','Material.001':'caliper',Material:'skip',lights:'head',glass:'skip',tex_shiny:'tail',logo:'skip',license:'plate',coat:'skip'},
  node:[[/Cylinder\.00\d_0/,'rim'],[/Cylinder\.00\d_1/,'disc'],[/bumper_front\.009/,'skip'],[/boot\.003/,'gloss'],[/bumper_front\.001_[02]/,'trim'],[/bumper_front\.003_0/,'trim'],[/bumper_front\.004_0/,'housing']],
  wheel:/Cylinder\.00/},
 concept:{name:'Khronos Concept',len:4.55,budget:[190e3,36e3],
  map:{Mechanical:'trim',Glass:'glass','':'trim','Interior 1':'interior','Interior 3 Carmine':'interior',Floormat:'interior',Hardware:'chrome','Interior 2':'interior',Dashboard:'interior',License:'plate','Paint 2 Carmine':'paint2','Paint 1 Carmine':'paint',Signallight:'amber',Brakelight:'tail',Headlight:'head',Mirror:'chrome',Brake:'caliper',Disc:'disc','Panel Sides':'interior',Tireside:'rubber',Tiretread:'rubber',Rim2:'chrome',Rim1:'rim'},
  node:[[/^Interior/,'interior']],cabin:/^Interior/,wheel:/Wheel|^$/,wheelMat:/Tire/},
};
function bakeTris(d,c){const out=[];const s=d.getRoot().getDefaultScene()||d.getRoot().listScenes()[0];
 s.traverse(n=>{const m=n.getMesh();if(!m)return;const M=new T.Matrix4().fromArray(n.getWorldMatrix()),N=new T.Matrix3().getNormalMatrix(M),flip=M.determinant()<0;
  m.listPrimitives().forEach((p,pi)=>{const mat=p.getMaterial()?.getName()??'';let role=c.map[mat];if(role===undefined){console.log('unmapped',mat);role='trim'}
   for(const [re,r] of c.node||[])if(re.test(n.getName()))role=r;if(role==='skip')return;
   const wheel=c.wheelMat?(/^Wheel/.test(n.getName())||c.wheelMat.test(mat)):c.wheel.test(n.getName());
   const pa=p.getAttribute('POSITION'),na=p.getAttribute('NORMAL'),ix=p.getIndices();const cnt=ix?ix.getCount():pa.getCount();const P=new Float32Array(cnt*3),Q=new Float32Array(cnt*3);const v=new T.Vector3(),e=[0,0,0];
   for(let i=0;i<cnt;i++){let t=i;if(flip){const k=i%3;t=i-k+(k===1?2:k===2?1:0)}const j=ix?ix.getScalar(t):t;pa.getElement(j,e);v.fromArray(e).applyMatrix4(M);if(c.rot)v.set(v.z,v.y,-v.x);v.toArray(P,i*3);na.getElement(j,e);v.fromArray(e).applyMatrix3(N).normalize();if(c.rot)v.set(v.z,v.y,-v.x);v.toArray(Q,i*3)}
   out.push({role:R[role],wheel,cabin:c.cabin?.test(n.getName()),P,Q})})});return out}
const slots=[0,10,4,3,7,7,5,13,12,12,11,17,18,16,2,6,9,8,4,4,14];
function strada(id){const buf=fs.readFileSync(`/tmp/strada/public/models/${id}.car`);const ab=buf.buffer.slice(buf.byteOffset,buf.byteOffset+buf.length);const h=[...new Float32Array(ab,4,6)];console.log('strada',id,h);let p=28;const grp=[];for(let g=0;g<2;g++){const [n,i]=new Uint32Array(ab,p,2);p+=8;const v=new Int16Array(ab,p,n*8);p+=n*16;const ix=new Uint32Array(ab,p,i);p+=i*4;grp.push({v,ix})}
 const out=[];grp.forEach(({v,ix},g)=>{const by={};for(let t=0;t<ix.length;t+=3){const r=slots[v[ix[t]*8+6]]??4;(by[r]??=[]).push(ix[t],ix[t+1],ix[t+2])}
  for(const r in by){const a=by[r],P=new Float32Array(a.length*3),Q=new Float32Array(a.length*3);a.forEach((j,i)=>{for(let k=0;k<3;k++){const f=g===0&&k!==1?-1:1;P[i*3+k]=f*v[j*8+k]/12000;Q[i*3+k]=f*v[j*8+3+k]/32767}});out.push({role:+r,wheel:g===1,local:g===1,P,Q})}});
 return {tris:out,h}}
function build(tris,budget){// tris: [{role,P,Q}] -> merged simplified
 let total=0;for(const t of tris)total+=t.P.length/9;const ratio=Math.min(1,budget/total);const pos=[],nor=[],role=[],idx=[];
 const by={};for(const t of tris)(by[t.role]??=[]).push(t);
 for(const r in by){let n=0;for(const t of by[r])n+=t.P.length;const P=new Float32Array(n),Q=new Float32Array(n);let o=0;for(const t of by[r]){P.set(t.P,o);Q.set(t.Q,o);o+=t.P.length}
  const map=new Map(),ix=new Uint32Array(n/3),vp=[],vn=[];for(let i=0;i<n/3;i++){const k=[0,1,2].map(j=>Math.round(P[i*3+j]*20000)).join()+'|'+[0,1,2].map(j=>Math.round(Q[i*3+j]*12)).join();let q=map.get(k);if(q===undefined){q=vp.length/3;map.set(k,q);for(let j=0;j<3;j++){vp.push(P[i*3+j]);vn.push(Q[i*3+j])}}ix[i]=q}
  const fp=new Float32Array(vp),fn=new Float32Array(vn);const w={0:1.6,1:1.4,10:1.5,14:.35,4:.7,5:.8,8:.4,9:.5}[r]||1;const tgt=Math.max(36,Math.floor(ix.length/3*Math.min(1,ratio*w))*3);
  let res=ix;if(tgt<ix.length)[res]=MeshoptSimplifier.simplifyWithAttributes(ix,fp,3,fn,3,[.35,.35,.35],null,tgt,.02,[]);
  if(tgt<res.length*.75){const [s2]=MeshoptSimplifier.simplifySloppy(ix,fp,3,null,tgt,.05);if(ratio<.12&&+r!==0&&+r!==10)res=s2}
  const base=pos.length/3;const used=new Map();for(const i of res){let q=used.get(i);if(q===undefined){q=pos.length/3;used.set(i,q);pos.push(fp[i*3],fp[i*3+1],fp[i*3+2]);nor.push(fn[i*3],fn[i*3+1],fn[i*3+2]);role.push(+r)}idx.push(q)}}
 return {pos:new Float32Array(pos),nor:new Float32Array(nor),role:new Uint8Array(role),idx:new Uint32Array(idx)}}
// Aero and lighting for the Concept GT, shaped by casting rays at the real bodywork.
function dress(body){let n=0;for(const t of body)if(t.role!==10&&!t.cabin)n+=t.P.length;const P=new Float32Array(n);let o=0;for(const t of body)if(t.role!==10&&!t.cabin){P.set(t.P,o);o+=t.P.length}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));const bvh=new MeshBVH(g),ray=new T.Ray();
 const hit=(ox,oy,oz,dx,dy,dz)=>{ray.origin.set(ox,oy,oz);ray.direction.set(dx,dy,dz);const h=bvh.raycastFirst(ray,T.DoubleSide);return h?h.point:null};
 const F=(x,y)=>hit(x,y,4,0,0,-1)?.z,B=(x,y)=>hit(x,y,-4,0,0,1)?.z,Sd=(y,z,s)=>hit(4*s,y,z,-s,0,0)?.x,Up=(x,z)=>hit(x,3,z,0,-1,0)?.y;
 const by={};const push=(role,q)=>{const r=by[role]??={P:[],Q:[]};const [a,b,c,d]=q;const n=new T.Vector3().crossVectors(new T.Vector3().subVectors(b,a),new T.Vector3().subVectors(d,a)).normalize();for(const v of [a,b,c,a,c,d]){r.P.push(v.x,v.y,v.z);r.Q.push(n.x,n.y,n.z)}};const V=(x,y,z)=>new T.Vector3(x,y,z);
 // sweep a closed cross-section along a list of frames
 const sweep=(role,rows)=>{for(let i=0;i<rows.length-1;i++){const a=rows[i],b=rows[i+1],m=a.length;for(let j=0;j<m;j++){const k=(j+1)%m;push(role,[a[j],a[k],b[k],b[j]])}}for(const [r,f] of [[rows[0],0],[rows.at(-1),1]])if(r.length===4)push(role,f?[r[0],r[1],r[2],r[3]]:[r[3],r[2],r[1],r[0]])};
 const span=(a,b,n)=>[...Array(n+1)].map((_,i)=>a+(b-a)*i/n);const sm=(l)=>l.map((v,i)=>v==null?null:(l[Math.max(0,i-1)]??v)*.25+v*.5+(l[Math.min(l.length-1,i+1)]??v)*.25);
 // front splitter
 {const xs=span(-.93,.93,40),z=(l=>{for(let i=0;i<8;i++)l=sm(l);return l})(xs.map(x=>Math.max(F(x,.23)??-9,F(x,.3)??-9,F(x,.38)??-9)));const rows=[];xs.forEach((x,i)=>{if(z[i]==null)return;const e=.045*(1-Math.pow(Math.abs(x)/.97,6)*.5);rows.push([V(x,.105,z[i]-.28),V(x,.105,z[i]+e),V(x,.127,z[i]+e*.96),V(x,.132,z[i]-.28)])});sweep(R.carbon,rows)}
 // lower intake with slats
 const panel=(role,x0,x1,y0,y1,out,Z,sg,nx=24,ny=4)=>{const xs=span(x0,x1,nx),ys=span(y0,y1,ny);const G=ys.map(y=>sm(xs.map(x=>Z(x,y))));for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const q=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]].map(([a,b])=>G[b][a]==null?null:V(xs[a],ys[b],G[b][a]+sg*out));if(q.every(Boolean))push(role,sg>0?q:q.reverse())}};
 panel(R.gloss,-.56,.56,.215,.335,.006,F,1);for(const y of [.24,.272,.304])panel(R.carbon,-.55,.55,y,y+.012,.026,F,1,24,1);
 for(const s of [-1,1]){const a=.63*s,b=.86*s;panel(R.gloss,Math.min(a,b),Math.max(a,b),.225,.40,.006,F,1,8,5);panel(R.head,Math.min(.655*s,.668*s),Math.max(.655*s,.668*s),.245,.385,.014,F,1,1,6)}
 // rear light bar
 panel(R.gloss,-.86,.86,.655,.725,.004,B,-1,48,3);panel(R.tail,-.84,.84,.683,.697,.011,B,-1,48,1);
 // diffuser, fins, exhausts
 {const xs=span(-.74,.74,24),z=sm(xs.map(x=>B(x,.30)??B(x,.36)));const rows=[];xs.forEach((x,i)=>{if(z[i]==null)return;rows.push([V(x,.125,z[i]+.5),V(x,.255,z[i]-.045),V(x,.275,z[i]-.04),V(x,.15,z[i]+.5)])});sweep(R.carbon,rows);for(const x of [-.6,-.36,-.12,.12,.36,.6]){const q=B(x,.30);if(q==null)continue;const t=.006;const A=[V(x-t,.115,q+.46),V(x-t,.15,q-.045),V(x-t,.262,q-.055),V(x-t,.14,q+.46)],C=A.map(v=>v.clone().setX(x+t));push(R.carbon,A);push(R.carbon,[...C].reverse());for(let j=0;j<4;j++){const k=(j+1)%4;push(R.carbon,[A[k],A[j],C[j],C[k]])}}
  for(const s of [-1,1])for(const dx of [.40,.535]){const cx=s*dx,cy=.335,q=(B(cx,cy)??-2.2)-.035;const ring=(r,z)=>span(0,Math.PI*2,28).slice(0,-1).map(a=>V(cx+Math.cos(a)*r*1.12,cy+Math.sin(a)*r,z));const tube=(role,rows)=>{for(let i=0;i<rows.length-1;i++)for(let j=0;j<28;j++){const k=(j+1)%28;push(role,[rows[i][j],rows[i][k],rows[i+1][k],rows[i+1][j]])}};tube(R.chrome,[ring(.050,q+.13),ring(.052,q+.005),ring(.049,q),ring(.045,q+.004),ring(.043,q+.02)]);tube(R.trim,[ring(.043,q+.02),ring(.041,q+.14)]);const c=V(cx,cy,q+.12);const e=ring(.041,q+.12);for(let j=0;j<28;j++)push(R.rubber,[c,e[(j+1)%28],e[j],c])}}
 // skirts
 for(const s of [-1,1]){const zs=span(-.80,.98,24),x=sm(zs.map(z=>Sd(.235,z,s)??Sd(.3,z,s)));const rows=[];zs.forEach((z,i)=>{if(x[i]==null)return;const f=Math.min(1,(z+.86)/.25,(1.04-z)/.25),e=x[i]+s*(.012+.05*f);rows.push([V(x[i]-s*.14,.112,z),V(e,.118,z),V(e,.14,z),V(x[i]-s*.14,.15,z)])});sweep(R.carbon,rows)}
 // ducktail: a blade that lifts off the rear deck
 {const xs=span(-.76,.76,40);let edge=xs.map(x=>{for(let z=-1.55;z>-2.25;z-=.01){const y=Up(x,z),y2=Up(x,z-.05);if(y==null||y2==null)return z;if((y-y2)/.05>.62)return z}return null});for(let i=0;i<10;i++)edge=sm(edge);const rows=[];xs.forEach((x,i)=>{const z=edge[i];if(z==null)return;const y=Up(x,z),y1=Up(x,z+.16);if(y==null||y1==null)return;const l=.062*Math.sqrt(Math.max(0,1-Math.pow(Math.abs(x)/.78,6)));rows.push([V(x,y1-.012,z+.16),V(x,y1+.005,z+.15),V(x,y+.010+l,z-.055),V(x,y-.02+l*.5,z-.05)])});console.log('ducktail',rows.length);if(rows.length>4)sweep(R.carbon,rows)}
 console.log('kit',Object.entries(by).map(([r,v])=>r+':'+v.P.length/9).join(' '),'rear z',B(0,.5),B(.5,.69),B(.4,.3));return Object.entries(by).map(([r,v])=>({role:+r,P:new Float32Array(v.P),Q:new Float32Array(v.Q)}))}
function join(a,b){if(!b)return a;const n=a.pos.length/3,c=(x,y)=>{const r=new x.constructor(x.length+y.length);r.set(x);r.set(y,x.length);return r};return {pos:c(a.pos,b.pos),nor:c(a.nor,b.nor),role:c(a.role,b.role),idx:c(a.idx,b.idx.map(i=>i+n))}}
function bvhOf(ms){let n=0;for(const m of ms)n+=m.idx.length;const P=new Float32Array(n*3);let o=0;for(const m of ms)for(const i of m.idx){P[o++]=m.pos[i*3];P[o++]=m.pos[i*3+1];P[o++]=m.pos[i*3+2]}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));return new MeshBVH(g)}
const dirs=[...Array(28)].map((_,i)=>{const z=1-(i+.5)/28,a=i*2.39996,r=Math.sqrt(1-z*z);return [r*Math.cos(a),r*Math.sin(a),z]});
function ao(m,bvh,off=[0,0,0]){const n=m.pos.length/3;const A=new Uint8Array(n);const ray=new T.Ray(),t=new T.Vector3(),b=new T.Vector3(),N=new T.Vector3();
 for(let i=0;i<n;i++){N.fromArray(m.nor,i*3).normalize();if(!(N.length()>.5)){A[i]=255;continue}t.set(Math.abs(N.x)>.7?0:1,Math.abs(N.x)>.7?1:0,0).cross(N).normalize();b.crossVectors(N,t);let s=0;ray.origin.fromArray(m.pos,i*3);ray.origin.x+=off[0];ray.origin.y+=off[1];ray.origin.z+=off[2];ray.origin.addScaledVector(N,.006);
  for(const d of dirs){ray.direction.set(0,0,0).addScaledVector(t,d[0]).addScaledVector(b,d[1]).addScaledVector(N,d[2]);let D=.9;if(ray.direction.y<0){D=Math.min(D,1e3);const g=-ray.origin.y/ray.direction.y;if(g<1.2)s+=.75*(1-g/1.2)}
   const h=bvh.raycastFirst(ray,T.DoubleSide,0,.9);if(h)s+=1-h.distance/.9*.6}
  A[i]=Math.round(255*Math.max(.04,1-s/dirs.length))}return A}
function ao2(m,bvh){const a=ao(m,bvh);const inv={...m,nor:m.nor.map(x=>-x)};const b=ao(inv,bvh);for(let i=0;i<a.length;i++)if(m.role[i]<=3&&b[i]>a[i]+40)a[i]=b[i];return a}
function pack(ms){// quantize & encode
 const head=[],bufs=[];let off=0;const push=b=>{const o=off;const pad=(4-b.length%4)%4;bufs.push(Buffer.from(b),Buffer.alloc(pad));off+=b.length+pad;return [o,b.length]};
 for(const m of ms){let max=0;for(const v of m.pos)max=Math.max(max,Math.abs(v));const n=m.pos.length/3;const [rm,un]=MeshoptEncoder.reorderMesh(m.idx,true,true);const vb=new ArrayBuffer(un*16),i16=new Int16Array(vb),i8=new Int8Array(vb),u8=new Uint8Array(vb);
  for(let i=0;i<n;i++){const k=rm[i];if(k===0xffffffff)continue;for(let j=0;j<3;j++){i16[k*8+j]=Math.round(m.pos[i*3+j]/max*32767);i8[k*16+8+j]=Math.round(m.nor[i*3+j]*127)}u8[k*16+12]=m.role[i];u8[k*16+13]=m.ao[i]}
  const V=MeshoptEncoder.encodeVertexBuffer(new Uint8Array(vb),un,16),I=MeshoptEncoder.encodeIndexBuffer(new Uint8Array(m.idx.buffer.slice(0)),m.idx.length,4);
  head.push({k:m.k,n:un,i:m.idx.length,s:max,v:push(V),x:push(I)})}
 return {head,body:Buffer.concat(bufs)}}
const want=process.argv.slice(2);
for(const id of want){let tris,cfg,wh;
 if(id==='falco'||id==='strale'){const s=strada(id==='falco'?1:2);tris=s.tris;cfg={name:id==='falco'?'Verona Falco R':'Verona Strale 82',budget:[190e3,40e3]};wh=s.h}
 else{cfg=C[id];tris=bakeTris(await io.read(`cars/${id}.glb`),cfg)}
 const body=tris.filter(t=>!t.wheel),W=tris.filter(t=>t.wheel);
 const box=new T.Box3(),v=new T.Vector3();for(const t of body)if(t.role===0)for(let i=0;i<t.P.length;i+=3)box.expandByPoint(v.fromArray(t.P,i));for(const t of body)if(t.role!==0)for(let i=0;i<t.P.length;i+=30)box.expandByPoint(v.fromArray(t.P,i));
 let wheels,wgeo,cal=[],kit=[];
 if(!wh){// find centres from tyre tris
  const cs=[0,1,2,3].map(()=>new T.Box3());const mz=(()=>{const b=new T.Box3();for(const t of W)if(t.role===5)for(let i=0;i<t.P.length;i+=3)b.expandByPoint(v.fromArray(t.P,i));return b})();const cx=(mz.min.x+mz.max.x)/2,cz=(mz.min.z+mz.max.z)/2;
  for(const t of W)if(t.role===5)for(let i=0;i<t.P.length;i+=3){v.fromArray(t.P,i);cs[(v.z>cz?0:2)+(v.x>cx?0:1)].expandByPoint(v)}
  const L=box.max.z-box.min.z,S=cfg.len/L;const gy=mz.min.y;const midz=(box.max.z+box.min.z)/2;const X=p=>{for(let i=0;i<p.length;i+=3){p[i]=(p[i]-cx)*S;p[i+1]=(p[i+1]-gy)*S;p[i+2]=(p[i+2]-midz)*S}};
  wheels=cs.map(b=>{const c=b.getCenter(new T.Vector3());return {x:(c.x-cx)*S,y:(c.y-gy)*S,z:(c.z-midz)*S,r:(b.max.y-b.min.y)/2*S}});
  // pick rear-left (index2: x>0) wheel triangles
  const rl=wheels[2];const sel=[];for(const t of W){X(t.P);const a=[],q=[];for(let i=0;i<t.P.length;i+=9){const x=(t.P[i]+t.P[i+3]+t.P[i+6])/3,z=(t.P[i+2]+t.P[i+5]+t.P[i+8])/3;if(x>0&&z<0){for(let j=0;j<9;j++){a.push(t.P[i+j]-[rl.x,rl.y,rl.z][j%3]);q.push(t.Q[i+j])}}}if(a.length)sel.push({role:t.role,P:new Float32Array(a),Q:new Float32Array(q)})}
  if(id==='concept'){console.log('FIT',JSON.stringify({S,cx,gy,mz:midz}));fs.writeFileSync('../veloce/source/src/fit.js',`export const FIT=${JSON.stringify({S,cx,gy,mz:midz})};\n`);}
  cal=sel.filter(t=>t.role===9);wgeo=sel.filter(t=>t.role!==9);for(const t of body)X(t.P);if(id==='concept')kit=dress(body);
 }else{wgeo=W;const [offset,radius,fr,rear,front]=wh;/* print */wheels=[[1,-front,fr],[-1,-front,fr],[1,-rear,radius],[-1,-rear,radius]].map(([s,z,r])=>({x:s*offset,y:r,z,r}));cal=wgeo.filter(t=>t.role===9);wgeo=wgeo.filter(t=>t.role!==9)}
 const files=[];for(const [lod,b] of cfg.budget.entries()){const g=body.filter(t=>t.role===10),nb=body.filter(t=>t.role!==10&&!(t.cabin&&lod===0));const wb=lod?9e3:26e3;
  const B=join(build(nb,b),kit.length?build(kit,1e9):null),G=build(g,lod?1200:6000),Wm=build(wgeo,wb),K=cal.length?build(cal,lod?300:3000):null;
  const bvh=bvhOf([B,G]),wbvh=bvhOf([Wm]);B.ao=ao2(B,bvh);G.ao=new Uint8Array(G.pos.length/3).fill(255);Wm.ao=ao(Wm,wbvh,[0,0,0]).map(a=>Math.min(255,a+20));if(K)K.ao=new Uint8Array(K.pos.length/3).fill(190);
  B.k='body';G.k='glass';Wm.k='wheel';const ms=[B,G,Wm];if(K){K.k='cal';ms.push(K)}
  const p=pack(ms);const bb=new T.Box3().setFromArray(B.pos);const hdr=Buffer.from(JSON.stringify({id,name:cfg.name,wheels,min:bb.min.toArray(),max:bb.max.toArray(),m:p.head}));const pad=Buffer.alloc((4-hdr.length%4)%4,32);const h=Buffer.concat([hdr,pad]);const l=Buffer.alloc(4);l.writeUInt32LE(h.length);
  fs.writeFileSync(`out/cars/${id}${lod}.bin`,Buffer.concat([l,h,p.body]));console.log(id,lod,'body',B.idx.length/3|0,'glass',G.idx.length/3|0,'wheel',Wm.idx.length/3|0,(h.length+p.body.length)/1e6,'MB',bb.min.toArray().map(x=>+x.toFixed(2)),bb.max.toArray().map(x=>+x.toFixed(2)))}
 console.log(JSON.stringify(wheels.map(w=>Object.values(w).map(x=>+x.toFixed(3)))))}
