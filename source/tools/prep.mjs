import {NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS} from '@gltf-transform/extensions';
import {MeshoptDecoder,MeshoptEncoder,MeshoptSimplifier} from 'meshoptimizer';import draco3d from 'draco3dgltf';import fs from 'fs';
import {cut,rear,wing,yT} from './rear.mjs';import * as T from 'three';import {MeshBVH} from 'three-mesh-bvh';import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
await MeshoptEncoder.ready;await MeshoptSimplifier.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'draco3d.decoder':await draco3d.createDecoderModule()});
export const R={paint:0,paint2:1,carbon:2,gloss:3,trim:4,rubber:5,rim:6,chrome:7,disc:8,caliper:9,glass:10,head:11,tail:12,lens:13,interior:14,housing:15,amber:16,plate:17,glow:18,skip:99};
const C={
 hyper:{name:'Hyperconcept',len:4.72,budget:[150e3,34e3],
  map:{blinn90:'rubber',blinn86:'rim',blinn85:'rim',rim_glow:'glow',blinn48:'chrome',blinn87:'chrome',blinn89:'disc',bolt:'chrome',blinn56:'gloss',blinn32:'glass',blinn27:'paint',blinn30:'trim',headlght_rough:'housing',blinn58:'tail',blinn33:'glass',lambert11:'trim',blinn57:'chrome',blinn51:'trim',taillight_basee:'gloss',blinn62:'trim',blinn69:'trim',blinn55:'trim',blinn70:'carbon',taillight_base:'tail',metal_smooth:'chrome',metal_rough:'chrome',blinn42:'chrome',headlight_rough:'housing',Headlight_base:'gloss',headlight_smooth:'housing',fuck_you:'head',blinn39:'interior',blinn41:'interior',blinn43:'interior',blinn44:'interior',Board_ctrl:'interior',blinn47:'interior',blinn50:'interior',blinn52:'interior',blinn54:'chrome',blinn60:'interior',blinn61:'carbon',inner_metal:'trim',blinn66:'trim',blinn71:'glass',headlight_fiber:'gloss',basterd:'glass',taillight_glow:'tail',tyres1blinn18SG1:'skip'},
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
 concept:{name:'Khronos Concept',len:4.55,budget:[190e3,64e3],
  map:{Mechanical:'trim',Glass:'glass','':'trim','Interior 1':'interior','Interior 3 Carmine':'interior',Floormat:'interior',Hardware:'chrome','Interior 2':'interior',Dashboard:'interior',License:'plate','Paint 2 Carmine':'paint2','Paint 1 Carmine':'paint',Signallight:'gloss',Brakelight:'gloss',Headlight:'head',Mirror:'chrome',Brake:'caliper',Disc:'disc','Panel Sides':'interior',Tireside:'rubber',Tiretread:'rubber',Rim2:'chrome',Rim1:'rim'},
  node:[[/^Interior/,'interior']],cabin:/^Interior/,wheel:/Wheel|^$/,wheelMat:/Tire/},
};
function bakeTris(d,c){const out=[];const s=d.getRoot().getDefaultScene()||d.getRoot().listScenes()[0];
 s.traverse(n=>{const m=n.getMesh();if(!m)return;const M=new T.Matrix4().fromArray(n.getWorldMatrix()),N=new T.Matrix3().getNormalMatrix(M),flip=M.determinant()<0;
  m.listPrimitives().forEach((p,pi)=>{const mat=p.getMaterial()?.getName()??'';let role=c.map[mat];if(role===undefined){console.log('unmapped',mat);role='trim'}
   for(const [re,r] of c.node||[])if(re.test(n.getName()))role=r;if(role==='skip')return;
   const wheel=c.wheelMat?(/^Wheel/.test(n.getName())||c.wheelMat.test(mat)):c.wheel.test(n.getName());
   const pa=p.getAttribute('POSITION'),na=p.getAttribute('NORMAL'),ix=p.getIndices();const cnt=ix?ix.getCount():pa.getCount();const P=new Float32Array(cnt*3),Q=new Float32Array(cnt*3);const v=new T.Vector3(),e=[0,0,0];
   for(let i=0;i<cnt;i++){let t=i;if(flip){const k=i%3;t=i-k+(k===1?2:k===2?1:0)}const j=ix?ix.getScalar(t):t;pa.getElement(j,e);v.fromArray(e).applyMatrix4(M);if(c.rot)v.set(v.z,v.y,-v.x);v.toArray(P,i*3);na.getElement(j,e);v.fromArray(e).applyMatrix3(N).normalize();if(c.rot)v.set(v.z,v.y,-v.x);v.toArray(Q,i*3)}
   out.push({role:R[role],wheel,cabin:c.cabin?.test(n.getName()),P,Q,mat,node:n.getName()})})});return out}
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
 let extra=[],W3=[];const by={};const push=(role,q)=>{const r=by[role]??={P:[],Q:[]};const [a,b,c,d]=q;const n=new T.Vector3().crossVectors(new T.Vector3().subVectors(b,a),new T.Vector3().subVectors(d,a)).normalize();for(const v of [a,b,c,a,c,d]){r.P.push(v.x,v.y,v.z);r.Q.push(n.x,n.y,n.z)}};const V=(x,y,z)=>new T.Vector3(x,y,z);
 // sweep a closed cross-section along a list of frames
 const sweep=(role,rows)=>{for(let i=0;i<rows.length-1;i++){const a=rows[i],b=rows[i+1],m=a.length;for(let j=0;j<m;j++){const k=(j+1)%m;push(role,[a[j],a[k],b[k],b[j]])}}for(const [r,f] of [[rows[0],0],[rows.at(-1),1]])if(r.length===4)push(role,f?[r[0],r[1],r[2],r[3]]:[r[3],r[2],r[1],r[0]])};
 const span=(a,b,n)=>[...Array(n+1)].map((_,i)=>a+(b-a)*i/n);const sm=(l)=>l.map((v,i)=>v==null?null:(l[Math.max(0,i-1)]??v)*.25+v*.5+(l[Math.min(l.length-1,i+1)]??v)*.25);
 // front splitter
 {const xs=span(-.93,.93,40),z=(l=>{for(let i=0;i<8;i++)l=sm(l);return l})(xs.map(x=>Math.max(F(x,.23)??-9,F(x,.3)??-9,F(x,.38)??-9)));const rows=[];xs.forEach((x,i)=>{if(z[i]==null)return;const e=.045*(1-Math.pow(Math.abs(x)/.97,6)*.5);rows.push([V(x,.105,z[i]-.28),V(x,.105,z[i]+e),V(x,.127,z[i]+e*.96),V(x,.132,z[i]-.28)])});sweep(R.carbon,rows)}
 // lower intake with slats
 const panel=(role,x0,x1,y0,y1,out,Z,sg,nx=24,ny=4)=>{const xs=span(x0,x1,nx),ys=span(y0,y1,ny);const G=ys.map(y=>sm(xs.map(x=>Z(x,y))));for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const q=[[i,j],[i+1,j],[i+1,j+1],[i,j+1]].map(([a,b])=>G[b][a]==null?null:V(xs[a],ys[b],G[b][a]+sg*out));if(q.every(Boolean))push(role,sg>0?q:q.reverse())}};
 panel(R.gloss,-.56,.56,.215,.335,.006,F,1);for(const y of [.24,.272,.304])panel(R.carbon,-.55,.55,y,y+.012,.026,F,1,24,1);
 for(const s of [-1,1]){const a=.63*s,b=.86*s;panel(R.gloss,Math.min(a,b),Math.max(a,b),.225,.40,.006,F,1,8,5);panel(R.head,Math.min(.655*s,.668*s),Math.max(.655*s,.668*s),.245,.385,.014,F,1,1,6)}
 // skirts
 for(const s of [-1,1]){const zs=span(-.80,.98,24),x=sm(zs.map(z=>Sd(.235,z,s)??Sd(.3,z,s)));const rows=[];zs.forEach((z,i)=>{if(x[i]==null)return;const f=Math.min(1,(z+.86)/.25,(1.04-z)/.25),e=x[i]+s*(.012+.05*f);rows.push([V(x[i]-s*.14,.112,z),V(e,.118,z),V(e,.14,z),V(x[i]-s*.14,.15,z)])});sweep(R.carbon,rows)}
 {// smooth the old skin, then build the new tail on it
  const nx=41,ny=33,X0=-1.04,X1=1.04,Y0=.14,Y1=.92;let G=[];for(let j=0;j<ny;j++)for(let i=0;i<nx;i++){const x=X0+(X1-X0)*i/(nx-1),y=Y0+(Y1-Y0)*j/(ny-1);let z=B(x,Math.max(y,.24));G.push(z==null||z>-1.9?null:z)}
  for(let j=0;j<ny;j++)for(let i=0;i<nx;i++)if(G[j*nx+i]==null){let q=null;for(let r=1;r<nx&&q==null;r++)q=G[j*nx+i-r]??G[j*nx+i+r]??null;G[j*nx+i]=q??-2.1}
  for(let k=0;k<3;k++){const H=G.slice();for(let j=1;j<ny-1;j++)for(let i=1;i<nx-1;i++)H[j*nx+i]=G[j*nx+i]*.4+.15*(G[j*nx+i-1]+G[j*nx+i+1]+G[(j-1)*nx+i]+G[(j+1)*nx+i]);G=H}
  const cr=(a,b,c,d,t)=>b+.5*t*(c-a+t*(2*a-5*b+4*c-d+t*(3*(b-c)+d-a)));const B0=(x,y)=>{const u=Math.max(1,Math.min(nx-2.001,(x-X0)/(X1-X0)*(nx-1))),v=Math.max(1,Math.min(ny-2.001,(y-Y0)/(Y1-Y0)*(ny-1))),i=Math.floor(u),j=Math.floor(v);const row=q=>cr(G[q*nx+i-1],G[q*nx+i],G[q*nx+i+1],G[q*nx+Math.min(nx-1,i+2)],u-i);return cr(row(j-1),row(j),row(j+1),row(Math.min(ny-1,j+2)),v-j)};
  extra=rear({B0,R});W3=wing(R,{half:.84,z:-1.99,h:.21,chord:.26,posts:.46},Up);cut(body)}
 console.log('kit',Object.entries(by).map(([r,v])=>r+':'+v.P.length/9).join(' '),'rear z',B(0,.5),B(.5,.69),B(.4,.3));return [...Object.entries(by).map(([r,v])=>({role:+r,P:new Float32Array(v.P),Q:new Float32Array(v.Q)})),...extra,...W3]}
// Hyperconcept: the struts from the roof to the rear haunches stood over open air. Close them with a painted inner wall and a black quarter panel outside.
function sails(body){const P=[],roles=[];for(const t of body)if(t.role!==10)for(let i=0;i<t.P.length;i+=9){for(let j=0;j<9;j++)P.push(t.P[i+j]);roles.push(t.role)}const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));const bvh=new MeshBVH(g,{indirect:true}),ray=new T.Ray();
 const at=(x,z)=>{ray.origin.set(x,3,z);ray.direction.set(0,-1,0);return bvh.raycast(ray,T.DoubleSide).sort((a,b)=>a.distance-b.distance).map(h=>({y:h.point.y,r:roles[h.faceIndex]}))};
 const strut=(x,z)=>{const h=at(x,z);if(h.length<3||h[0].r!==0||h[1].r!==0||h[0].y-h[1].y>.06||h[0].y-h[1].y<.002)return null;const d=h.find((q,i)=>i>1&&q.y<h[1].y-.004);return d&&h[0].y>.8?{u:h[1].y,d:d.y}:null};
 const rows=[];for(let z=-.34;z>=-1.27;z-=.0155){let a=null,b=null;for(let x=.50;x<.93;x+=.004){const q=strut(x,z);if(q){a??={x,...q};b={x,...q}}else if(a&&x-b.x>.02)break}if(a&&b.x-a.x>.012)rows.push({z,a,b})}
 const sm=(k,e)=>{for(let n=0;n<3;n++){const v=rows.map(r=>r[k][e]);rows.forEach((r,i)=>r[k][e]=(v[Math.max(0,i-1)]+2*v[i]+v[Math.min(v.length-1,i+1)])/4)}};for(const k of ['a','b'])sm(k,'x');console.log('sails',rows.length,rows[0].z.toFixed(2),rows.at(-1).z.toFixed(2),rows.filter((_,i)=>i%8===0).map(r=>[r.z,r.a.x,r.a.u,r.a.d,r.b.x,r.b.u,r.b.d].map(v=>v.toFixed(2)).join(' ')).join(' | '));
 const out={};const quad=(role,q,n)=>{const r=out[role]??={P:[],Q:[]};for(const v of [q[0],q[1],q[2],q[0],q[2],q[3]]){r.P.push(...v);r.Q.push(...n)}};
 for(const s of [1,-1])for(let i=0;i<rows.length-1;i++){const p=rows[i],q=rows[i+1];
  const w=(role,k,ox,nx,ny)=>{const A=[s*(p[k].x+ox),p[k].u+.006,p.z],B=[s*(q[k].x+ox),q[k].u+.006,q.z],C=[s*(q[k].x+ox),q[k].d-.03,q.z],D=[s*(p[k].x+ox),p[k].d-.03,p.z];quad(role,(s*nx>0)?[A,B,C,D].reverse():[A,B,C,D],[s*nx,ny,0])};
  w(R.paint,'a',.006,-.96,.28);if(p.z<-.44)w(R.trim,'a',.022,.96,.28)}
 return Object.entries(out).map(([r,v])=>({role:+r,P:new Float32Array(v.P),Q:new Float32Array(v.Q)}))}
// GT-R: the source car is a bare shell. Give it a floor, bulkheads, seats, dash, console and wheel; the shader trims the back of the panels.
// Falco and Strale were modelled with solid panels behind the glass: open the windows so the cabin shows.
function windows(body){const G=[];for(const t of body)if(t.role===10)for(const v of t.P)G.push(v);const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(G,3));const bv=new MeshBVH(g),q=new T.Vector3(),hit={};const near=(x,y,z,d)=>{q.set(x,y,z);const h=bv.closestPointToPoint(q,hit,0,d);return !!h&&h.distance<d};let cut=0,N=0;
 for(const t of body){if(t.role===10||t.role===4||t.role===7||t.role===5)continue;const P=[],Q=[];const go=(p,n,k)=>{const cx=(p[0]+p[3]+p[6])/3,cy=(p[1]+p[4]+p[7])/3,cz=(p[2]+p[5]+p[8])/3;let L=0,li=0;for(let e=0;e<3;e++){const a=e*3,b=(e+1)%3*3,l=Math.hypot(p[a]-p[b],p[a+1]-p[b+1],p[a+2]-p[b+2]);if(l>L){L=l;li=e}}
   if(cy<.6||!near(cx,cy,cz,.045+L*.6)){P.push(...p);Q.push(...n);return}
   if(L>.022&&k<9){const a=li*3,b=(li+1)%3*3,c=(li+2)%3*3,m=[0,1,2].map(j=>(p[a+j]+p[b+j])/2),mn=[0,1,2].map(j=>(n[a+j]+n[b+j])/2);const A=[p[a],p[a+1],p[a+2]],B=[p[b],p[b+1],p[b+2]],C=[p[c],p[c+1],p[c+2]],An=[n[a],n[a+1],n[a+2]],Bn=[n[b],n[b+1],n[b+2]],Cn=[n[c],n[c+1],n[c+2]];go([...A,...m,...C],[...An,...mn,...Cn],k+1);go([...m,...B,...C],[...mn,...Bn,...Cn],k+1);return}
   // behind the pane, not beside it: the closest point must be on the pane's face, straight out from here
   q.set(cx,cy,cz);const h=bv.closestPointToPoint(q,hit,0,.05);if(h){const fi=h.faceIndex*3,ix=g.index.array,V=i=>new T.Vector3().fromArray(G,ix[fi+i]*3),fn=V(1).sub(V(0)).cross(V(2).sub(V(0))).normalize(),d=q.clone().sub(h.point);if(h.distance<.045&&(h.distance<.002||Math.abs(d.normalize().dot(fn))>.9)){cut++;return}}P.push(...p);Q.push(...n)};
  for(let i=0;i<t.P.length;i+=9)go([...t.P.slice(i,i+9)],[...t.Q.slice(i,i+9)],0);N+=P.length/9;t.P=new Float32Array(P);t.Q=new Float32Array(Q)}
 console.log('windows opened',cut,'left',N)}
// their cabins: two shell seats, dash, console, wheel, floor and a bulkhead in front of the engine
function coupe(id){const out={P:[],Q:[]},put=(geo,x,y,z,rx=0,ry=0,rz=0)=>{geo=geo.index?geo.toNonIndexed():geo;geo.applyMatrix4(new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ')),new T.Vector3(1,1,1)));out.P.push(...geo.attributes.position.array);out.Q.push(...geo.attributes.normal.array)},rb=(w,h,d,r)=>new RoundedBoxGeometry(w,h,d,3,r);
 for(const s of [-1,1]){const x=s*.345,z=-.22;put(rb(.42,.14,.48,.06),x,.40,z+.05,-.12);put(rb(.38,.54,.11,.05),x,.70,z-.25,-.30);for(const e of [-1,1])put(rb(.08,.48,.16,.038),x+e*.195,.68,z-.19,-.30,e*-.25);put(rb(.23,.14,.085,.04),x,1.0,z-.36,-.24)}
 put(rb(1.30,.15,.38,.07),0,.80,.62,.10);put(rb(.40,.08,.24,.038),.345,.875,.54,.12);put(rb(.20,.20,1.0,.05),0,.44,.02);
 put(new T.TorusGeometry(.170,.016,10,36),.345,.804,.30,.42);for(const a of [0,2.1,-2.1])put(new T.BoxGeometry(.03,.15,.012),.345+Math.sin(a)*.085,.804-Math.cos(a)*.078,.30-Math.cos(a)*.035,.42,0,a);
 put(new T.BoxGeometry(1.34,.03,1.5),0,.24,.1);put(new T.BoxGeometry(1.24,.66,.03),0,.60,-.74,-.12);
 return [{role:R.interior,P:new Float32Array(out.P),Q:new Float32Array(out.Q)}]}
function saloon(){const out={P:[],Q:[]},emit=(p,n)=>{out.P.push(...p);out.Q.push(...n)};
 const put=(geo,x,y,z,rx=0,ry=0,rz=0)=>{geo=geo.index?geo.toNonIndexed():geo;geo.applyMatrix4(new T.Matrix4().compose(new T.Vector3(x,y,z),new T.Quaternion().setFromEuler(new T.Euler(rx,ry,rz,'YXZ')),new T.Vector3(1,1,1)));const p=geo.attributes.position,q=geo.attributes.normal;for(let i=0;i<p.count;i++)emit([p.getX(i),p.getY(i),p.getZ(i)],[q.getX(i),q.getY(i),q.getZ(i)])},rb=(w,h,d,r)=>new RoundedBoxGeometry(w,h,d,3,r);
 for(const s of [-1,1]){const x=s*.37,z=-.30;put(rb(.44,.15,.50,.06),x,.36,z+.05,-.12);put(rb(.40,.56,.12,.055),x,.66,z-.27,-.30);for(const e of [-1,1]){put(rb(.085,.50,.17,.04),x+e*.205,.64,z-.21,-.30,e*-.25);put(rb(.08,.13,.46,.04),x+e*.21,.42,z+.06,-.12)}put(rb(.30,.12,.11,.05),x,.93,z-.375,-.30);put(rb(.24,.14,.09,.042),x,1.0,z-.385,-.22)}
 put(rb(1.42,.16,.42,.07),0,.80,.70,.10);put(rb(.44,.09,.26,.04),.37,.885,.60,.12);put(rb(.30,.32,.12,.04),0,.66,.52,-.28);put(rb(.22,.20,1.05,.05),0,.42,.02);put(new T.CylinderGeometry(.016,.02,.16,10),0,.58,.18,-.1);put(new T.SphereGeometry(.03,12,8),0,.665,.17);
 put(new T.TorusGeometry(.172,.017,10,40),.37,.80,.30,.42);for(const a of [0,2.1,-2.1])put(new T.BoxGeometry(.03,.15,.012),.37+Math.sin(a)*.085,.80-Math.cos(a)*.085*Math.cos(.42),.30-Math.cos(a)*.085*Math.sin(.42),.42,0,a);put(new T.CylinderGeometry(.05,.06,.05,18).rotateX(Math.PI/2),.37,.80,.31,.42);
 put(new T.BoxGeometry(1.40,.03,2.0),0,.215,.0);put(new T.BoxGeometry(1.30,.62,.03),0,.52,-.86);put(new T.BoxGeometry(1.30,.10,.55),0,.80,-1.02);put(new T.BoxGeometry(1.34,.58,.03),0,.50,.96);
 console.log('saloon',out.P.length/9);return [{role:R.interior,P:new Float32Array(out.P),Q:new Float32Array(out.Q)}]}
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
const WING={hyper:(a,b,m)=>m==='blinn70'||(m==='blinn61'&&a.y>.8&&b.z<-1.76),gtr:(a,b,m)=>b.z<-1.7&&((a.y>.95)||(/aiStandardSurface40/.test(m)&&a.y>.88)),rx7:(a,b,m)=>m==='Carbon_Fiber_Wing',falco:(a,b)=>(a.y>.86&&b.z<=-1.9)||(a.y>1.05&&b.z<-1.75),strale:null};
const want=process.argv.slice(2);
for(const id of want){let tris,cfg,wh;
 if(id==='falco'||id==='strale'){const s=strada(id==='falco'?1:2);tris=s.tris;cfg={name:id==='falco'?'Verona Falco R':'Verona Strale 82',budget:[190e3,44e3]};wh=s.h}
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
  fs.writeFileSync(`out/fit_${id}.json`,JSON.stringify({S,cx,gy,mz:midz}));
  if(id==='concept'){console.log('FIT',JSON.stringify({S,cx,gy,mz:midz}));fs.writeFileSync('../veloce/source/src/fit.js',`export const FIT=${JSON.stringify({S,cx,gy,mz:midz})};\n`);}
  cal=sel.filter(t=>t.role===9);wgeo=sel.filter(t=>t.role!==9);for(const t of body)X(t.P);if(id==='concept')kit=dress(body);if(id==='hyper')kit=sails(body);if(id==='gtr')kit=saloon();
 }else{wgeo=W;const [offset,radius,fr,rear,front]=wh;/* print */wheels=[[1,-front,fr],[-1,-front,fr],[1,-rear,radius],[-1,-rear,radius]].map(([s,z,r])=>({x:s*offset,y:r,z,r}));cal=wgeo.filter(t=>t.role===9);wgeo=wgeo.filter(t=>t.role!==9);windows(body);kit=coupe(id)}

 if(process.env.LIST){const F=JSON.parse(process.env.LIST);for(const t of body){const n=t.P.length/9,id=new Map(),par=[];const f=a=>{while(par[a]!==a)a=par[a]=par[par[a]];return a};const vid=i=>{const k=Math.round(t.P[i]*4000)+','+Math.round(t.P[i+1]*4000)+','+Math.round(t.P[i+2]*4000);let q=id.get(k);if(q===undefined){q=par.length;par.push(q);id.set(k,q)}return q};const V3=[];for(let i=0;i<n;i++){const a=vid(i*9),b=vid(i*9+3),c=vid(i*9+6);V3.push(a);par[f(a)]=f(b);par[f(b)]=f(c)}const B={};for(let i=0;i<n;i++){const r=f(V3[i]);const b=B[r]??={n:0,b:new T.Box3()};b.n++;for(let j=0;j<9;j+=3)b.b.expandByPoint(v.fromArray(t.P,i*9+j))}for(const b of Object.values(B))if(b.b.max.y>F[0]&&b.b.min.z<F[1]&&b.b.max.z<F[2]&&b.b.min.y>F[3])console.log(t.role,t.mat,(t.node||'').slice(-40),b.n,b.b.min.toArray().map(x=>x.toFixed(2)).join(),b.b.max.toArray().map(x=>x.toFixed(2)).join())}continue}
 const wings=[];{const F=WING[id];if(F)for(const t of body){if(t.role===10)continue;const n=t.P.length/9,idm=new Map(),par=[];const f=a=>{while(par[a]!==a)a=par[a]=par[par[a]];return a};const vid=i=>{const k=Math.round(t.P[i]*4000)+','+Math.round(t.P[i+1]*4000)+','+Math.round(t.P[i+2]*4000);let q=idm.get(k);if(q===undefined){q=par.length;par.push(q);idm.set(k,q)}return q};const V3=[];for(let i=0;i<n;i++){const a=vid(i*9),b=vid(i*9+3),c=vid(i*9+6);V3.push(a);par[f(a)]=f(b);par[f(b)]=f(c)}const B={};for(let i=0;i<n;i++){const b=B[f(V3[i])]??=new T.Box3();for(let j=0;j<9;j+=3)b.expandByPoint(v.fromArray(t.P,i*9+j))}const on={};let c=0;for(const r in B)if(F(B[r].min,B[r].max,t.mat||'')){on[r]=1;c++}if(!c)continue;const w={P:[],Q:[]},k={P:[],Q:[]};for(let i=0;i<n;i++){const o=on[f(V3[i])]?w:k;for(let j=0;j<9;j++){o.P.push(t.P[i*9+j]);o.Q.push(t.Q[i*9+j])}}wings.push({role:t.role,P:new Float32Array(w.P),Q:new Float32Array(w.Q)});t.P=new Float32Array(k.P);t.Q=new Float32Array(k.Q)}
  if(id==='p911'||id==='strale'){let n=0;for(const t of body)if(t.role!==10)n+=t.P.length;const P=new Float32Array(n);let o=0;for(const t of body)if(t.role!==10){P.set(t.P,o);o+=t.P.length}const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));const bv=new MeshBVH(g),ry=new T.Ray();const Up=(x,z)=>{ry.origin.set(x,3,z);ry.direction.set(0,-1,0);const h=bv.raycastFirst(ry,T.DoubleSide);return h?.point.y};wings.push(...wing(R,id==='p911'?{half:.74,z:-1.86,h:.25,chord:.27,posts:.40}:{half:.78,z:-1.86,h:.2,chord:.30,posts:.44,neck:false,paint:true,aoa:.1},Up))}
  for(const t of kit.filter(t=>t.wing))wings.push(t);kit=kit.filter(t=>!t.wing);console.log('wing',id,wings.reduce((a,t)=>a+t.P.length/9,0))}
 const files=[];for(const [lod,b] of cfg.budget.entries()){const g=body.filter(t=>t.role===10),nb=body.filter(t=>t.role!==10&&!(t.cabin&&lod===0));const wb=lod?9e3:26e3;
  const fine=lod&&(id==='falco'||id==='strale');/* keep the window seals crisp on the rivals' lighter model */const B=join(fine?join(build(nb.filter(t=>t.role!==4),b),build(nb.filter(t=>t.role===4),16e3)):build(nb,b),kit.length?build(kit,1e9):null),G=build(g,lod?1200:6000),Wm=build(wgeo,wb),K=cal.length?build(cal,lod?300:3000):null;
  const bvh=bvhOf([B,G]),wbvh=bvhOf([Wm]);B.ao=ao2(B,bvh);G.ao=new Uint8Array(G.pos.length/3).fill(255);Wm.ao=ao(Wm,wbvh,[0,0,0]).map(a=>Math.min(255,a+20));if(K)K.ao=new Uint8Array(K.pos.length/3).fill(190);
  B.k='body';G.k='glass';Wm.k='wheel';const ms=[B,G,Wm];if(K){K.k='cal';ms.push(K)}if(wings.length){const w=build(wings,lod?1600:16e3);w.ao=ao(w,bvhOf([w,B]));w.k='wing';ms.push(w)}
  const p=pack(ms);const bb=new T.Box3().setFromArray(B.pos);const hdr=Buffer.from(JSON.stringify({id,name:cfg.name,wheels,min:bb.min.toArray(),max:bb.max.toArray(),m:p.head}));const pad=Buffer.alloc((4-hdr.length%4)%4,32);const h=Buffer.concat([hdr,pad]);const l=Buffer.alloc(4);l.writeUInt32LE(h.length);
  fs.writeFileSync(`out/cars/${id}${lod}.bin`,Buffer.concat([l,h,p.body]));console.log(id,lod,'body',B.idx.length/3|0,'glass',G.idx.length/3|0,'wheel',Wm.idx.length/3|0,(h.length+p.body.length)/1e6,'MB',bb.min.toArray().map(x=>+x.toFixed(2)),bb.max.toArray().map(x=>+x.toFixed(2)))}
 console.log(JSON.stringify(wheels.map(w=>Object.values(w).map(x=>+x.toFixed(3)))))}
