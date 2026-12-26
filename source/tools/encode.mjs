import {MeshoptEncoder} from 'meshoptimizer';import fs from 'fs';import {execSync} from 'child_process';await MeshoptEncoder.ready;
for(const k of process.argv.slice(2)){
 execSync(`python3 -c "
import numpy as np,json
d=np.load('data/${k}_b.npz')
for n in 'PNULS':d[n].tofile('/tmp/${k}_'+n)"`);
 const F=n=>{const b=fs.readFileSync(`/tmp/${k}_${n}`);return n==='L'||n==='S'?new Uint8Array(b):new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};const P=F('P'),N=F('N'),U=F('U'),L=F('L'),S=F('S');const CS=k==='ama'?128:160;const ch=new Map();const nt=P.length/9;
 for(let t=0;t<nt;t++){const x=(P[t*9]+P[t*9+3]+P[t*9+6])/3,z=(P[t*9+2]+P[t*9+5]+P[t*9+8])/3;const key=Math.floor(x/CS)+','+Math.floor(z/CS);(ch.get(key)||ch.set(key,[]).get(key)).push(t)}
 const bufs=[];let off=0;const push=b=>{const o=off,p=(4-b.length%4)%4;bufs.push(Buffer.from(b),Buffer.alloc(p));off+=b.length+p;return [o,b.length]};const us=1024;const chunks=[];let tv=0;
 for(const [key,ts] of ch){const [cx,cz]=key.split(',').map(v=>(+v+.5)*CS);const map=new Map(),idx=new Uint32Array(ts.length*3),vs=[];let top=0,o=0;
  for(const t of ts)for(let i=t*3;i<t*3+3;i++){const a=[Math.round((P[i*3]-cx)*64),Math.round(P[i*3+1]*64),Math.round((P[i*3+2]-cz)*64),L[i],S[i],Math.round(U[i*2]*us),Math.round(U[i*2+1]*us),Math.round(N[i*3]*127),Math.round(N[i*3+1]*127),Math.round(N[i*3+2]*127)];top=Math.max(top,P[i*3+1]);const h=a.join();let q=map.get(h);if(q===undefined){q=vs.length;map.set(h,q);vs.push(a)}idx[o++]=q}
  const [rm,un]=MeshoptEncoder.reorderMesh(idx,true,true);const vb=new ArrayBuffer(un*16),i16=new Int16Array(vb),u8=new Uint8Array(vb),i8=new Int8Array(vb);vs.forEach((a,i)=>{const q=rm[i];if(q===0xffffffff)return;i16[q*8]=a[0];i16[q*8+1]=a[1];i16[q*8+2]=a[2];u8[q*16+6]=a[3];u8[q*16+7]=a[4];i16[q*8+4]=a[5];i16[q*8+5]=a[6];i8[q*16+12]=a[7];i8[q*16+13]=a[8];i8[q*16+14]=a[9]});tv+=un;
  chunks.push({x:cx,z:cz,t:Math.ceil(top),n:un,i:idx.length,v:push(MeshoptEncoder.encodeVertexBuffer(new Uint8Array(vb),un,16)),d:push(MeshoptEncoder.encodeIndexBuffer(new Uint8Array(idx.buffer),idx.length,4))})}
 let terr=null;if(k==='ama'){execSync(`python3 -c "
import pickle,json,numpy as np
c=pickle.load(open('data/ama_terr.pkl','rb'));json.dump([[float(a),float(b),float(s),int(m)] for a,b,s,m,h in c],open('/tmp/terr.json','w'));np.concatenate([h.ravel() for *_,h in c]).astype('f4').tofile('/tmp/terr.f')"`);
  const M=JSON.parse(fs.readFileSync('/tmp/terr.json')),b=fs.readFileSync('/tmp/terr.f'),H=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));const q=new Int16Array(Math.ceil(H.length/2)*2);H.forEach((h,i)=>q[i]=Math.round(h*32));terr={c:M,n:q.length/2,v:push(MeshoptEncoder.encodeVertexBuffer(new Uint8Array(q.buffer),q.length/2,4))}}
 // the limestone sheet: grid pieces of 48 x 46 with a full and a one-in-three index
 let rock=null;if(k==='ama'){execSync(`python3 -c "
import numpy as np
d=np.load('data/ama_rock.npz')
for n in 'PNUVAM':d[n].astype('f4').tofile('/tmp/rk_'+n)
d['K'].astype('u1').tofile('/tmp/rk_K');open('/tmp/rk_s','w').write('%d %d'%d['U'].shape)"`);const [m,r]=fs.readFileSync('/tmp/rk_s','utf8').split(' ').map(Number);const R=n=>{const b=fs.readFileSync('/tmp/rk_'+n);return new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};const P=R('P'),N=R('N'),U=R('U'),V=R('V'),A=R('A'),M=R('M'),K=fs.readFileSync('/tmp/rk_K');rock=[];let tt=0;
  for(let a0=0;a0<m-1;a0+=48){const a1=Math.min(m-1,a0+48),W=a1-a0+1,ids=new Map(),vs=[];const at=(a,b)=>{const q=a*r+b;let v=ids.get(q);if(v===undefined){v=vs.length;ids.set(q,v);vs.push(q)}return v};const ix=[];const build=st=>{const n0=ix.length;for(let a=a0;a<a1;a+=st)for(let b=0;b<r-1;b+=st){const c=Math.min(a1,a+st),d=Math.min(r-1,b+st);if(!(K[a*r+b]||K[c*r+b]||K[a*r+d]||K[c*r+d]))continue;const p=at(a,b),q=at(c,b),s=at(a,d),t=at(c,d);const f=(i,j,l)=>{const g=v=>[P[vs[v]*3],P[vs[v]*3+1],P[vs[v]*3+2]],A=g(i),B=g(j),C=g(l),u=B.map((x,z)=>x-A[z]),w=C.map((x,z)=>x-A[z]),n=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]],o=vs[i]*3;(n[0]*N[o]+n[1]*N[o+1]+n[2]*N[o+2])<0?ix.push(i,l,j):ix.push(i,j,l)};if((a/st+b/st)&1){f(p,q,t);f(p,t,s)}else{f(p,q,s);f(q,t,s)}}return ix.length-n0};
   const full=build(1);if(!full)continue;const low=build(3);let lo=[1e9,1e9,1e9],hi=[-1e9,-1e9,-1e9];for(const q of vs)for(let c=0;c<3;c++){lo[c]=Math.min(lo[c],P[q*3+c]);hi[c]=Math.max(hi[c],P[q*3+c])}const c0=lo.map((v,i)=>Math.round((v+hi[i])/2)),u0=Math.floor(U[vs[0]]/16.5)*16.5;
   const vb=new ArrayBuffer(vs.length*16),i16=new Int16Array(vb),i8=new Int8Array(vb),u8=new Uint8Array(vb);vs.forEach((q,i)=>{for(let c=0;c<3;c++){i16[i*8+c]=Math.round((P[q*3+c]-c0[c])*128);i8[i*16+8+c]=Math.round(N[q*3+c]*127)}i16[i*8+3]=Math.round((U[q]-u0)*256);i8[i*16+11]=Math.round(M[q]*127);i16[i*8+6]=Math.round(V[q]*256);u8[i*16+14]=Math.round(A[q]*255)});tt+=full/3;
   rock.push({c:c0,n:vs.length,f:full,l:low,v:push(MeshoptEncoder.encodeVertexBuffer(new Uint8Array(vb),vs.length,16)),d:push(MeshoptEncoder.encodeIndexBuffer(new Uint8Array(Uint32Array.from(ix).buffer),ix.length,4))})}console.log('rock',rock.length,'pieces',tt,'tris')}
 const hd=Buffer.from(JSON.stringify({chunks,terr,us,rock}));const pad=Buffer.alloc((4-hd.length%4)%4,32);const l=Buffer.alloc(4);l.writeUInt32LE(hd.length+pad.length);const all=Buffer.concat([l,hd,pad,...bufs]);fs.mkdirSync('../veloce/a/city',{recursive:true});fs.writeFileSync(`../veloce/a/city/${k}.bin`,all);console.log(k,chunks.length,'chunks',nt,'tris',tv,'verts',all.length/1e6,'MB');
 if(fs.existsSync(`data/${k}_mod_f.bin`)){const f=fs.readFileSync(`data/${k}_mod_f.bin`),b=fs.readFileSync(`data/${k}_mod_b.bin`);fs.writeFileSync(`../veloce/a/city/${k}_mod.bin`,Buffer.concat([f,b]));console.log(k,'modules',b.length/2)}
 fs.copyFileSync(`data/${k}_city.json`,`../veloce/a/city/${k}.json`);fs.copyFileSync(`data/${k}_g.webp`,`../veloce/a/city/${k}_g.webp`)}
