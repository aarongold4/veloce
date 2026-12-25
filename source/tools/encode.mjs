import {MeshoptEncoder} from 'meshoptimizer';import fs from 'fs';import {execSync} from 'child_process';await MeshoptEncoder.ready;
for(const k of process.argv.slice(2)){
 execSync(`python3 -c "
import numpy as np,json
d=np.load('data/${k}_b.npz')
for n in 'PNULS':d[n].tofile('/tmp/${k}_'+n)"`);
 const F=n=>{const b=fs.readFileSync(`/tmp/${k}_${n}`);return n==='L'||n==='S'?new Uint8Array(b):new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length))};const P=F('P'),N=F('N'),U=F('U'),L=F('L'),S=F('S');const CS=k==='ama'?128:160;const ch=new Map();const nt=P.length/9;
 for(let t=0;t<nt;t++){const x=(P[t*9]+P[t*9+3]+P[t*9+6])/3,z=(P[t*9+2]+P[t*9+5]+P[t*9+8])/3;const key=Math.floor(x/CS)+','+Math.floor(z/CS);(ch.get(key)||ch.set(key,[]).get(key)).push(t)}
 const bufs=[];let off=0;const push=b=>{const o=off,p=(4-b.length%4)%4;bufs.push(Buffer.from(b),Buffer.alloc(p));off+=b.length+p;return [o,b.length]};const us=k==='tyo'?32767:1024;const chunks=[];let tv=0;
 for(const [key,ts] of ch){const [cx,cz]=key.split(',').map(v=>(+v+.5)*CS);const map=new Map(),idx=new Uint32Array(ts.length*3),vs=[];let top=0,o=0;
  for(const t of ts)for(let i=t*3;i<t*3+3;i++){const a=[Math.round((P[i*3]-cx)*64),Math.round(P[i*3+1]*64),Math.round((P[i*3+2]-cz)*64),L[i],S[i],Math.round(U[i*2]*us),Math.round(U[i*2+1]*us),Math.round(N[i*3]*127),Math.round(N[i*3+1]*127),Math.round(N[i*3+2]*127)];top=Math.max(top,P[i*3+1]);const h=a.join();let q=map.get(h);if(q===undefined){q=vs.length;map.set(h,q);vs.push(a)}idx[o++]=q}
  const [rm,un]=MeshoptEncoder.reorderMesh(idx,true,true);const vb=new ArrayBuffer(un*16),i16=new Int16Array(vb),u8=new Uint8Array(vb),i8=new Int8Array(vb);vs.forEach((a,i)=>{const q=rm[i];if(q===0xffffffff)return;i16[q*8]=a[0];i16[q*8+1]=a[1];i16[q*8+2]=a[2];u8[q*16+6]=a[3];u8[q*16+7]=a[4];i16[q*8+4]=a[5];i16[q*8+5]=a[6];i8[q*16+12]=a[7];i8[q*16+13]=a[8];i8[q*16+14]=a[9]});tv+=un;
  chunks.push({x:cx,z:cz,t:Math.ceil(top),n:un,i:idx.length,v:push(MeshoptEncoder.encodeVertexBuffer(new Uint8Array(vb),un,16)),d:push(MeshoptEncoder.encodeIndexBuffer(new Uint8Array(idx.buffer),idx.length,4))})}
 let terr=null;if(k==='ama'){execSync(`python3 -c "
import pickle,json,numpy as np
c=pickle.load(open('data/ama_terr.pkl','rb'));json.dump([[float(a),float(b),float(s),int(m)] for a,b,s,m,h in c],open('/tmp/terr.json','w'));np.concatenate([h.ravel() for *_,h in c]).astype('f4').tofile('/tmp/terr.f')"`);
  const M=JSON.parse(fs.readFileSync('/tmp/terr.json')),b=fs.readFileSync('/tmp/terr.f'),H=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length));const q=new Int16Array(Math.ceil(H.length/2)*2);H.forEach((h,i)=>q[i]=Math.round(h*32));terr={c:M,n:q.length/2,v:push(MeshoptEncoder.encodeVertexBuffer(new Uint8Array(q.buffer),q.length/2,4))}}
 const hd=Buffer.from(JSON.stringify({chunks,terr,us}));const pad=Buffer.alloc((4-hd.length%4)%4,32);const l=Buffer.alloc(4);l.writeUInt32LE(hd.length+pad.length);const all=Buffer.concat([l,hd,pad,...bufs]);fs.mkdirSync('../veloce/a/city',{recursive:true});fs.writeFileSync(`../veloce/a/city/${k}.bin`,all);console.log(k,chunks.length,'chunks',nt,'tris',tv,'verts',all.length/1e6,'MB');
 if(fs.existsSync(`data/${k}_mod_f.bin`)){const f=fs.readFileSync(`data/${k}_mod_f.bin`),b=fs.readFileSync(`data/${k}_mod_b.bin`);fs.writeFileSync(`../veloce/a/city/${k}_mod.bin`,Buffer.concat([f,b]));console.log(k,'modules',b.length/2)}
 fs.copyFileSync(`data/${k}_city.json`,`../veloce/a/city/${k}.json`);fs.copyFileSync(`data/${k}_g.webp`,`../veloce/a/city/${k}_g.webp`)}
