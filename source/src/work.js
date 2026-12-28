// Runs beside the page, on the computer's other cores: unpacks layered pictures and renders engine loops, so neither holds up the loading screen.
import {render} from './engine.js';
const pixels=async u=>{const r=await fetch(u);if(!r.ok)throw new Error('picture '+u);const b=await createImageBitmap(new Blob([await r.arrayBuffer()],{type:'image/webp'})),c=new OffscreenCanvas(b.width,b.height),x=c.getContext('2d',{willReadFrequently:true});x.drawImage(b,0,0);b.close();return [x.getImageData(0,0,c.width,c.height).data,c.width,c.height]};
const DO={
  // a vertical strip of pictures into the layers of one texture
  async strip({u,layers}){const [s,w,H]=await pixels(u),h=H/layers,d=new Uint8Array(w*h*4*layers);for(let l=0;l<layers;l++)for(let y=0;y<h;y++)d.set(s.subarray((l*h+h-1-y)*w*4,(l*h+h-y)*w*4),(l*h+y)*w*4);return [{d,w,h},[d.buffer]]},
  // two-wide sheets of colour and shading into layers, shading in the alpha channel
  async people({c,a,n,S}){const [[C,w],[A]]=await Promise.all([pixels(c),pixels(a)]),d=new Uint8Array(S*S*4*n);for(let l=0;l<n;l++){const sx=l%2*S,sy=(l>>1)*S,o=l*S*S*4;for(let y=0;y<S;y++)for(let x=0;x<S;x++){const q=((sy+y)*w+sx+x)*4,p=o+(y*S+x)*4;d[p]=C[q];d[p+1]=C[q+1];d[p+2]=C[q+2];d[p+3]=A[q]}}return [{d},[d.buffer]]},
  async engine({m,rpm,load,sr}){const r=render(m,rpm,load,sr);return [r,[r.data.buffer]]}};
onmessage=async e=>{const {id,job,a}=e.data;try{const [r,t]=await DO[job](a);postMessage({id,r},t)}catch(x){postMessage({id,x:String(x?.message||x)})}};
