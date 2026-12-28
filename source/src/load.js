// Getting files early and unpacking them off the main thread.
import {PRE} from './pre.js';
const ok=typeof Worker==='function'&&typeof OffscreenCanvas==='function'&&typeof createImageBitmap==='function';
const pool=[],wait=new Map();let n=0;
// Hands a job to the least busy worker. Without workers, or if one fails, `plain` does the same work here.
export function offload(job,a,plain){if(!ok)return Promise.resolve().then(plain);
  if(!pool.length)try{for(let i=0;i<Math.max(1,Math.min(4,(navigator.hardwareConcurrency||4)-2));i++){const w=new Worker(new URL('./work.js',import.meta.url),{type:'module'}),q={w,busy:0};w.onmessage=e=>{const p=wait.get(e.data.id);if(!p)return;wait.delete(e.data.id);q.busy--;e.data.x?p[1](new Error(e.data.x)):p[0](e.data.r)};w.onerror=()=>{q.busy=1e9;for(const [k,p] of wait)if(p[2]===q){wait.delete(k);p[1](new Error('worker'))}};pool.push(q)}}catch{return Promise.resolve().then(plain)}
  const q=pool.reduce((a,b)=>b.busy<a.busy?b:a);if(q.busy>=1e8)return Promise.resolve().then(plain);q.busy++;
  return new Promise((y,x)=>{const id=++n;wait.set(id,[y,x,q]);q.w.postMessage({id,job,a})}).catch(()=>plain())}
// Large data files are stored gzipped where that pays; the first two bytes say so.
export async function grab(u){const r=await fetch(u);if(!r.ok)throw new Error('file '+u);const b=await r.arrayBuffer(),h=new Uint8Array(b,0,2);if(h[0]!==31||h[1]!==139)return {arrayBuffer:()=>b};if(typeof DecompressionStream!=='function'){const o=(await import('three/addons/libs/fflate.module.js')).gunzipSync(new Uint8Array(b));return {arrayBuffer:()=>o.buffer.slice(o.byteOffset,o.byteOffset+o.byteLength)}}return {arrayBuffer:()=>new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}}
export const file=n=>'a/'+n+(__BIN__&&n.endsWith('.webp')?'.bin':'')+'?v='+__V__;
// Starts bringing in what a track needs while the menu is still open, a few files at a time; `now` opens the tap once the race is started.
let list=[],on=0,want=4;const had=new Set();
const pump=()=>{while(on<want&&list.length){const f=list.shift();if(had.has(f))continue;had.add(f);on++;fetch(file(f),{priority:want>4?'auto':'low'}).then(r=>r.arrayBuffer()).catch(()=>{}).finally(()=>{on--;pump()})}};
export function early(track,car,ids,now){if(!import.meta.env.PROD)return;const c=navigator.connection;if(!now&&(c?.saveData||/2g|3g/.test(c?.effectiveType||'')))return;want=now?16:4;
  const cab={hyper:'m/cab_hyper.glb',concept:'m/cockpit.glb',p911:'m/cab_corsa.bin'}[car]||`m/cab_${car}.bin`;
  list=[...(PRE[track]||[]),`cars/${car}0.bin`,cab,...ids.filter(i=>i!==car).map(i=>`cars/${i}1.bin`)].filter(f=>!had.has(f));pump()}
