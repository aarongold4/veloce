// Shared uniforms, material patching and atmosphere.
import * as T from 'three';import {file,offload} from './load.js';
export const G={uTime:{value:0},uSun:{value:new T.Vector3(0,1,0)},uFogA:{value:new T.Color()},uFogB:{value:new T.Color()},uFogD:{value:.0008},uFogH:{value:.004},uWet:{value:0},uFar:{value:0},uNight:{value:0},uRefl:{value:null},uReflM:{value:new T.Matrix4()},uReflOn:{value:0},uRear:{value:null},uRearM:{value:new T.Matrix4()},uRearOn:{value:0},uMc:{value:[0,1,2].map(()=>new T.Vector3())},uMn:{value:[0,1,2].map(()=>new T.Vector4())},uRes:{value:new T.Vector2(1,1)},uRooms:{value:null}};
const PARS=`uniform float uTime,uFogD,uFogH,uWet,uNight,uReflOn;uniform vec3 uSun,uFogA,uFogB;uniform vec2 uRes;varying vec3 vW;
vec3 atmos(vec3 c,vec3 p){vec3 v=p-cameraPosition;float d=length(v);v/=d;float h=exp(-max(0.,p.y)*uFogH);float f=1.-exp(-d*uFogD*mix(.45,1.,h));float s=pow(max(0.,dot(v,uSun)),6.);return mix(c,mix(uFogA,uFogB,s),f);}
float hash1(float n){return fract(sin(n)*43758.5453);}float hash2(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vnoise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hash2(i),hash2(i+vec2(1,0)),f.x),mix(hash2(i+vec2(0,1)),hash2(i+vec2(1,1)),f.x),f.y);}
float vnoiseX(vec2 p){return vnoise(p);}
float fbm(vec2 p){return vnoise(p)*.5+vnoise(p*2.03+7.)*.25+vnoise(p*4.1+3.)*.125+vnoise(p*8.2)*.0625;}
`;
// The same noise worked out once into a repeating tile. Ground, rock, road and facades look it up instead of recomputing it dozens of times per pixel.
const NZ=!/[?&]nonz/.test(location.search);let nzT;
function noiseTile(){if(nzT)return nzT;const N=1024,P=64,c=N/P,d=new Uint16Array(N*N*4),L=[1,2,4,8].map(m=>{const n=P*m,a=new Float32Array(n*n);let q=1234567+m*7919;for(let i=0;i<n*n;i++){q=(q*1664525+1013904223)>>>0;a[i]=q/4294967296}return [m,n,a]}),W=[.5,.25,.125,.0625];
  const f=new Float32Array(N*N),g=new Float32Array(N*N);L.forEach(([m,n,a],o)=>{const X=new Int32Array(N),X1=new Int32Array(N),F=new Float32Array(N);for(let i=0;i<N;i++){const p=(i+.5)/c*m,k=Math.floor(p),r=p-k;X[i]=k%n;X1[i]=(k+1)%n;F[i]=r*r*(3-2*r)}for(let y=0;y<N;y++){const y0=X[y]*n,y1=X1[y]*n,v=F[y];for(let x=0;x<N;x++){const u=F[x],A=a[y0+X[x]],B=a[y0+X1[x]],C=a[y1+X[x]],D=a[y1+X1[x]];const t=A+(B-A)*u,w=C+(D-C)*u,z=t+(w-t)*v,i=y*N+x;f[i]+=z*W[o];if(!o)g[i]=z}}});
  for(let i=0;i<N*N;i++){d[i*4]=T.DataUtils.toHalfFloat(f[i]);d[i*4+1]=T.DataUtils.toHalfFloat(g[i]);d[i*4+3]=15360}
  const t=new T.DataTexture(d,N,N,T.RGBAFormat,T.HalfFloatType);t.wrapS=t.wrapT=T.RepeatWrapping;t.magFilter=T.LinearFilter;t.minFilter=T.LinearMipmapLinearFilter;t.generateMipmaps=true;t.anisotropy=4;t.needsUpdate=true;return nzT=t}
const NP='uniform sampler2D uNz;float fbT(vec2 p){return texture2D(uNz,p*.015625,-.5).r;}float vnT(vec2 p){return texture2D(uNz,p*.015625,-.5).g;}\n';
// Which textures each patched material uses, so a location can hand all of them back.
export const OWN=new WeakMap();
export function release(root){const T2=t=>{if(t?.isTexture&&!t.isRenderTargetTexture&&t!==nzT)t.dispose()},keep=new Set(Object.values(G));const U=u=>{for(const k in u){const x=u[k];if(!x||keep.has(x))continue;for(const v of [].concat(x.value??[]))T2(v)}};root.traverse(o=>{o.geometry?.dispose();if(o.isInstancedMesh)o.dispose();if(o.isLight)o.dispose?.();for(const m of [].concat(o.material||[],o.customDepthMaterial||[])){for(const p in m)T2(m[p]);U(m.uniforms);U(OWN.get(m));m.dispose()}})}
export function patch(m,{key='',uniforms={},vpars='',vert='',vnorm='',fpars='',color='',rough='',metal='',normal='',emis='',after='',out=''}={}){
  OWN.set(m,{...OWN.get(m),...uniforms});const prev=m.onBeforeCompile;const has=prev&&prev!==T.Material.prototype.onBeforeCompile;
  m.onBeforeCompile=(s,r)=>{if(has)prev(s,r);Object.assign(s.uniforms,G,uniforms);
    s.vertexShader='varying vec3 vW;uniform float uTime;\n'+vpars+'\n'+s.vertexShader.replace('#include <beginnormal_vertex>','#include <beginnormal_vertex>\n'+vnorm).replace('#include <begin_vertex>','#include <begin_vertex>\n'+vert).replace('#include <project_vertex>',`#include <project_vertex>
    {vec4 w4=vec4(transformed,1.);
    #ifdef USE_INSTANCING
    w4=instanceMatrix*w4;
    #endif
    vW=(modelMatrix*w4).xyz;}`);
    const nz=NZ&&/^(terr|cliff|road|gnd|fac|tyo|sea)/.test(key);if(nz)s.uniforms.uNz={value:noiseTile()};let f=fpars+'\n'+s.fragmentShader;const R=(a,b)=>{if(b)f=f.replace(a,a+'\n'+b)};
    R('#include <color_fragment>',color);R('#include <roughnessmap_fragment>',rough);R('#include <metalnessmap_fragment>',metal);R('#include <normal_fragment_maps>',normal);R('#include <emissivemap_fragment>',emis);R('#include <aomap_fragment>',after);
    f=f.replace('#include <opaque_fragment>',out+'\n#include <opaque_fragment>\ngl_FragColor.rgb=atmos(min(gl_FragColor.rgb,vec3(18.)),vW);').replace('#include <fog_fragment>','');if(nz)f=NP+f.replace(/\bfbm\(/g,'fbT(').replace(/\bvnoise\(/g,'vnT(');s.fragmentShader=PARS+f};
  const ck=has?m.customProgramCacheKey():'';m.customProgramCacheKey=()=>ck+key;return m}
// On hosts that shrink large pictures (which would ruin the maps and layered sheets kept in them) they are stored as .webp.bin and handed over whole.
export const pic=__BIN__?async u=>{const r=await fetch(u.replace('.webp','.webp.bin'));if(!r.ok)throw new Error('picture '+u);return URL.createObjectURL(new Blob([await r.arrayBuffer()],{type:'image/webp'}))}:async u=>u;
const tl=new T.TextureLoader();
// Pictures are unpacked ahead of time on another thread where the browser does that faithfully; otherwise the first frame that shows one has to stop for it.
const UA=navigator.userAgent,AHEAD=typeof createImageBitmap==='function'&&!(/^((?!chrome|android).)*safari/i.test(UA)&&+(UA.match(/Version\/(\d+)/)?.[1]||0)<17)&&+(UA.match(/Firefox\/(\d+)/)?.[1]||99)>=98;
const ahead=async(n,t,flip,keep)=>{const r=await fetch(file('t/'+n+'.webp'));if(!r.ok)throw new Error('picture '+n);const b=await createImageBitmap(await r.blob(),{imageOrientation:flip?'flipY':'none',premultiplyAlpha:'none',colorSpaceConversion:'none'});t.image=b;t.flipY=false;/* once it is on the graphics chip the unpacked copy only takes up memory. `keep` is for pictures that outlive a track: those are sent again after each clear-out */if(!keep)t.onUpdate=()=>{t.onUpdate=null;b.close()}};
export let ANISO=8;
export function tex(n,{srgb=false,rep=true,aniso=ANISO,flip=true,keep=false}={}){if(AHEAD){const t=new T.Texture();return ahead(n,t,flip,keep).then(()=>{if(srgb)t.colorSpace=T.SRGBColorSpace;if(rep)t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=aniso;t.needsUpdate=true;return t})}return new Promise((ok,no)=>pic('a/t/'+n+'.webp?v='+__V__).then(u=>tl.load(u,t=>{if(__BIN__)URL.revokeObjectURL(u);if(srgb)t.colorSpace=T.SRGBColorSpace;if(rep)t.wrapS=t.wrapT=T.RepeatWrapping;t.anisotropy=aniso;t.flipY=flip;t.needsUpdate=true;ok(t)},undefined,no),no))}
export async function pbr(n){const [d,o,a]=await Promise.all([tex(n+'_diff',{srgb:true}),tex(n+'_nor'),tex(n+'_arm')]);return {d,n:o,a}}
export async function img(n){const i=new Image();/* decode() can be put off for half a minute while the page is not in front, so never wait for it once the file is here */const here=new Promise((ok,no)=>{i.onload=ok;i.onerror=()=>no(new Error('picture '+n))});pic('a/t/'+n+'.webp?v='+__V__).then(u=>i.src=u,i.onerror);await here;await Promise.race([i.decode().catch(()=>{}),new Promise(r=>setTimeout(r,250))]);return i}
// slice a vertical strip into a texture array
// asked for early, when the race is started, and picked up when the building work gets there
const early=new Map();export function strip(name,layers){if(!early.has(name))early.set(name,offload('strip',{u:new URL(file('t/'+name+'.webp'),document.baseURI).href,layers},async()=>{const i=await img(name),w=i.width,h=i.height/layers;const c=document.createElement('canvas');c.width=w;c.height=i.height;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(i,0,0);const src=x.getImageData(0,0,w,i.height).data,d=new Uint8Array(w*h*4*layers);
  for(let l=0;l<layers;l++)for(let y=0;y<h;y++)d.set(src.subarray((l*h+h-1-y)*w*4,(l*h+h-y)*w*4),(l*h+y)*w*4);return {d,w,h}}));return early.get(name)}
export async function arrayTex(name,layers,srgb,rep){const {d,w,h}=await strip(name,layers);early.delete(name);
  const t=new T.DataArrayTexture(d,w,h,layers);t.format=T.RGBAFormat;t.colorSpace=srgb?T.SRGBColorSpace:'';t.minFilter=T.LinearMipmapLinearFilter;t.magFilter=T.LinearFilter;t.wrapS=t.wrapT=rep?T.RepeatWrapping:T.MirroredRepeatWrapping;t.generateMipmaps=true;t.anisotropy=ANISO;t.needsUpdate=true;return t}
export function sky(t,o){const m=new T.ShaderMaterial({side:T.BackSide,depthWrite:false,uniforms:{t:{value:t},rot:{value:o.rot},M:{value:o.M},gain:{value:new T.Color(...o.gain)},...G},vertexShader:'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
  fragmentShader:`varying vec3 d;uniform sampler2D t;uniform float rot,M,uFogD,uNight,uTime;
  float sh(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
  float sn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(sh(i),sh(i+vec2(1.,0.)),f.x),mix(sh(i+vec2(0.,1.)),sh(i+1.),f.x),f.y);}
  float sfb(vec2 p){float a=.5,r=0.;for(int i=0;i<5;i++){r+=a*sn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.3;a*=.5;}return r;}
  uniform vec3 gain,uFogA,uFogB,uSun;void main(){vec3 v=normalize(d);float e=asin(clamp(v.y,-1.,1.));float u=atan(v.z,v.x)/6.2831853+.5+rot;float vv=(1.5707963-max(e,.004))/(3.14159265*.53);vec2 uv=vec2(fract(u),1.-vv);
  vec2 dx=dFdx(vec2(u,vv)),dy=dFdy(vec2(u,vv));if(abs(dx.x)>.5)dx.x=0.;if(abs(dy.x)>.5)dy.x=0.;vec3 c=pow(textureGrad(t,uv,dx,dy).rgb,vec3(2.6))*M*gain;${o.cap?`c*=min(1.,${o.cap.toFixed(3)}/max(.0001,max(c.r,max(c.g,c.b))));`:''}float s=max(0.,dot(v,uSun));${o.rich?`{/* hold cloud shape near the sun, and split the light: gold where it is lit, blue where it is not */float L=dot(c,vec3(.3,.55,.15));float near=pow(s,3.);float L2=L*mix(1.,.62,near);L2=L2/(1.+max(0.,L2-.34)*.80);float con=smoothstep(.10,.62,L2);c*=L2/max(L,1e-4);c=mix(vec3(dot(c,vec3(.3,.55,.15))),c,1.18);c*=mix(mix(vec3(.80,.94,1.18),vec3(.88,.84,.94),near),mix(vec3(1.03,1.,.96),vec3(1.12,.95,.74),pow(s,2.)),con);}`:''}c+=uFogB*(pow(s,${o.rich?'5200.':'900.'})*${o.rich?'3.':'1.'}+${o.rich?'pow(s,180.)*.05':'0.'})*${(o.disc||0).toFixed(1)};float h=exp(-max(v.y,0.)*${o.haze.toFixed(1)});c=mix(c,mix(uFogA,uFogB,pow(s,6.)),h*${o.hz.toFixed(2)});if(uNight>.5){// the city lights the bottom of the sky and the underside of thin cloud
   vec3 e=normalize(d);float h=max(e.y,0.);vec2 cp=e.xz/(h+.16);float cl=smoothstep(.42,.78,sfb(cp*.75+uTime*.0015)*.72+sfb(cp*2.3+9.)*.34);float az=.72+.28*sin(atan(e.x,e.z)*2.+1.);c+=vec3(.088,.058,.044)*exp(-h*8.)*1.25*az+vec3(.044,.034,.036)*exp(-h*2.4)*az;c+=cl*vec3(.092,.071,.070)*exp(-h*1.5)*smoothstep(.0,.06,h)*(.55+.45*az);}
  gl_FragColor=vec4(c,1.);}`});
  const s=new T.Mesh(new T.IcosahedronGeometry(1,5),m);s.frustumCulled=false;s.renderOrder=-10;s.scale.setScalar(5000);return s}

// Where every car stands, so the road itself can darken under tyres and sills and glow behind the lamps.
export const CARS_ON=8,GROUND={uCar:{value:Array.from({length:8},()=>new T.Vector4(1e6,1e6,0,1))},uCarB:{value:Array.from({length:8},()=>new T.Vector4())},uCon:{value:null},uLa:{value:Array.from({length:8},()=>new T.Vector4(1e6,1e6,1e6,1e6))}};
