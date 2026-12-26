// Cheap geometry for things too far away, or too indirect (shadows, reflections), to show detail.
import {BufferAttribute} from 'three';import {MeshoptSimplifier as S} from 'meshoptimizer/simplifier';
export const LOW={on:false};export const lodReady=S.ready;
// Append a simplified index list after the full one; draw ranges pick between them.
export function addLow(geo,ratio,err=.02){if(geo.userData.low)return geo;const ix=geo.index.array,n=ix.length,A=geo.attributes.position,P=A.array instanceof Float32Array&&A.itemSize===3&&!A.isInterleavedBufferAttribute?A.array:null;if(!P)return geo;const src=ix instanceof Uint32Array?ix:Uint32Array.from(ix);let [r]=S.simplify(src,P,3,Math.floor(n*ratio/3)*3,err,[]);if(r.length>n*ratio*1.6)[r]=S.simplifySloppy(src,P,3,null,Math.floor(n*ratio/3)*3,err*2);if(!r.length)return geo;const j=new Uint32Array(n+r.length);j.set(src);j.set(r,n);geo.setIndex(new BufferAttribute(j,1));geo.userData.low={full:[0,n],low:[n,r.length]};geo.setDrawRange(0,n);return geo}
export function useLow(m,dist){const L=m.geometry.userData.low;if(!L)return m;const full=()=>m.geometry.setDrawRange(...L.full),low=()=>m.geometry.setDrawRange(...L.low),sh=()=>m.geometry.setDrawRange(...(L.shadow||L.low));
  m.onBeforeShadow=sh;m.onAfterShadow=full;m.onBeforeRender=(r,s,cam)=>{let far=LOW.on;if(!far){const e=cam.matrixWorld.elements,b=m.isInstancedMesh?m.boundingSphere:null,w=m.matrixWorld.elements;const x=b?b.center.x:w[12],y=b?b.center.y:w[13],z=b?b.center.z:w[14];far=Math.hypot(x-e[12],y-e[13],z-e[14])-(b?b.radius:0)>dist*LOW.k}far?low():full()};return m}
LOW.k=1;
