// Car loading, the single-draw car material, and wheel assembly.
import * as T from 'three';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
import {FINISH,liveryTexture} from './paint.js';import {G as GG,patch,tex} from './gfx.js';import {addLow,useLow,lodReady} from './lod.js';import {cabin} from './cabins.js';import {tail} from './tail.js';import {driver} from './driver.js';

export const CARS=[
  {id:'hyper',name:'Hyperconcept',tag:'Mid-engine hypercar',hp:1020,mass:1340,top:372,grip:1.16,drive:'AWD',eng:'v10',idle:1100,red:9000,def:{color:'#0b5cff',finish:'pearl',livery:'none',accent:'#ff5a1f',rim:'#15171a',cal:'#ff5a1f'}},
  {id:'gtr',name:'GT-R Widebody',tag:'Twin-turbo street racer',hp:780,mass:1620,top:338,grip:1.1,drive:'AWD',eng:'v6',idle:950,red:7600,def:{color:'#d9dde2',finish:'metallic',livery:'shards',accent:'#1546ff',rim:'#c9ccd1',cal:'#e11b22'}},
  {id:'p911',name:'911 Carrera 4S',tag:'Flat-six all-rounder',hp:450,mass:1480,top:306,grip:1.07,drive:'AWD',eng:'f6',idle:900,red:7800,def:{color:'#0f3d2e',finish:'metallic',livery:'none',accent:'#e8c98a',rim:'#b9bcc2',cal:'#f0b400'}},
  {id:'rx7',name:'RX-7 Tuned',tag:'Rotary drift weapon',hp:520,mass:1230,top:300,grip:1.0,drive:'RWD',eng:'rotary',idle:1200,red:9200,def:{color:'#d4141c',finish:'candy',livery:'kaido',accent:'#ffffff',rim:'#f2f2f2',cal:'#ffd400'}},
  {id:'falco',name:'Verona Falco R',tag:'Naturally aspirated V10',hp:702,mass:1430,top:335,grip:1.14,drive:'RWD',eng:'v10',idle:1000,red:8850,def:{color:'#e8480c',finish:'metallic',livery:'none',accent:'#101114',rim:'#1b1c1f',cal:'#ffd400'}},
  {id:'strale',name:'Verona Strale 82',tag:'Analogue 80s wedge',hp:362,mass:1150,top:278,grip:.98,drive:'RWD',eng:'v6',idle:900,red:7200,def:{color:'#f4efe4',finish:'gloss',livery:'riviera',accent:'#e4572e',rim:'#c9a45c',cal:'#c01818'}},
  {id:'concept',name:'Concept GT',tag:'Hybrid prototype, centre seat',hp:860,mass:1510,top:345,grip:1.12,drive:'AWD',eng:'ev',idle:700,red:11000,def:{color:'#76838f',finish:'metallic',livery:'none',accent:'#08090a',rim:'#9a7440',cal:'#c01818'}},
];
const cache=new Map();
export function loadCarData(id,lod){
  const k=id+lod;if(!cache.has(k))cache.set(k,(async()=>{
    await Promise.all([MeshoptDecoder.ready,lodReady]);
    const b=await(await fetch(`a/cars/${k}.bin?v=${__V__}`)).arrayBuffer();const hl=new DataView(b).getUint32(0,true);
    const h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,hl)));const o=4+hl;h.g={};/* the Hyperconcept's front tyres filled their arches to the skin */if(id==='hyper')for(const w of h.wheels)if(w.z>0){w.r=.337;w.y=.337}
    for(const m of h.m){const vb=new Uint8Array(m.n*16);MeshoptDecoder.decodeVertexBuffer(vb,m.n,16,new Uint8Array(b,o+m.v[0],m.v[1]));
      const ib=new Uint8Array(m.i*4);MeshoptDecoder.decodeIndexBuffer(ib,m.i,4,new Uint8Array(b,o+m.x[0],m.x[1]));
      const g=new T.BufferGeometry();const i16=new T.InterleavedBuffer(new Int16Array(vb.buffer),8),i8=new T.InterleavedBuffer(new Int8Array(vb.buffer),16),u8=new T.InterleavedBuffer(new Uint8Array(vb.buffer),16);
      // de-quantise positions so bounds, shadows and depth passes need no special casing
      const p=new Float32Array(m.n*3);for(let i=0;i<m.n;i++)for(let j=0;j<3;j++)p[i*3+j]=i16.array[i*8+j]/32767*m.s;
      g.setAttribute('position',new T.BufferAttribute(p,3));g.setAttribute('normal',new T.InterleavedBufferAttribute(i8,3,8,true));g.setAttribute('fin',new T.InterleavedBufferAttribute(u8,2,12,false));
      g.setIndex(new T.BufferAttribute(new Uint32Array(ib.buffer),1));g.computeBoundingSphere();if(m.i>9000)addLow(g,Math.min(.5,(m.k==='body'?36000:9000)/m.i),.03);h.g[m.k]=g}
    {/* the wheel model is the rear one: how much each corner must scale it to match its own size */const g=h.g.wheel;g.computeBoundingBox();const R=Math.max(g.boundingBox.max.y,-g.boundingBox.min.y);for(const w of h.wheels){w.k=w.r/R;(globalThis.__wk??={})[id+(w.z>0?'F':'R')]=+w.k.toFixed(4)}}return h})());
  return cache.get(k)}

const N=19;
// role: colour, metalness, roughness, clearcoat
const base=[[0,0,0,0,.3,1],[0,0,0,0,.3,1],[.012,.012,.014,.35,.36,1],[.006,.006,.007,.1,.12,1],[.016,.016,.018,0,.62,0],[.011,.011,.012,0,.86,0],[.1,.1,.11,.92,.24,.4],[.78,.79,.8,1,.09,0],[.36,.35,.34,.95,.38,0],[.6,.02,.02,.2,.32,1],[.004,.005,.006,0,.03,0],[.9,.93,1,.1,.1,1],[.35,.004,.006,.0,.12,1],[.2,.004,.006,.2,.12,1],[.018,.017,.017,0,.72,0],[.45,.46,.48,1,.16,0],[.9,.32,.03,0,.2,1],[.8,.8,.78,0,.4,.6],[.02,.02,.02,0,.4,0]];
const VDECL=`varying vec3 vW2;uniform float uRimR,uTyH;attribute vec2 fin;varying vec3 vObj;varying vec3 vON;varying float vAO;flat varying int vRole;varying vec3 lampEye;
`;
const FDECL=`uniform sampler2D uRear;uniform mat4 uRearM;uniform float uRearOn;uniform vec3 uMc[3];uniform vec4 uMn[3];varying vec3 vW2;uniform float uSp,uBlur,uRimR,uDirt,uTyH;uniform sampler2D uTy;uniform vec4 uIn;uniform vec3 uCol[${N}];uniform vec4 uMR[${N}];uniform sampler2D uLiv;uniform vec3 uMin,uSpan;uniform vec4 uPaint;uniform vec3 uShift;uniform float uFlop,uBrake,uHead,uCarbonBody,uLivOn,uLivT,uLamp;uniform vec3 uGlow;uniform samplerCube uProbe;uniform float uProbeOn;uniform vec2 uYaw;
vec3 probe(vec3 d,float r){d=vec3(d.x*uYaw.y-d.z*uYaw.x,d.y,d.x*uYaw.x+d.z*uYaw.y);return textureLod(uProbe,vec3(-d.x,d.yz),r*7.).rgb;}
varying vec3 vObj;varying vec3 vON;varying float vAO;flat varying int vRole;varying vec3 lampEye;
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
vec3 h33(vec3 p){p=fract(p*vec3(.1031,.103,.0973));p+=dot(p,p.yxz+33.33);return fract((p.xxy+p.yxx)*p.zyx)-.5;}
float weave(vec3 p,vec3 n){vec3 a=abs(n);vec2 q=a.y>.6?p.xz:(a.x>.6?p.zy:p.xy);q*=260.;vec2 c=floor(q);float t=mod(c.x+c.y,4.);float w=t<2.?1.:0.;vec2 f=fract(q)-.5;float s=w>.5?1.-abs(f.x)*1.4:1.-abs(f.y)*1.4;return s*(w>.5?1.:.45);}
vec4 liveryAt(vec3 p,vec3 n){vec3 q=(p-uMin)/uSpan;float top=smoothstep(.52,.68,abs(n.y)+.12*step(.86,q.y));
 vec2 ut=vec2(q.z,.6+q.x*.4);vec2 us=vec2(q.z,(p.x>0.?.3:0.)+q.y*.3);
 vec4 A=texture2D(uLiv,ut),B=texture2D(uLiv,us);
 float end=smoothstep(.72,.92,abs(n.z));vec4 L=mix(B,A,max(top,end));if(uLivT<.5&&p.z<0.)L.a*=1.-smoothstep(.30,.62,-n.z);return L;}
`;
// Crash damage: each blow is a sphere of bent metal in the car's own space.
const ND=10,DU=()=>({uDent:{value:Array.from({length:ND},()=>new T.Vector4(0,0,0,.001))},uDir:{value:Array.from({length:ND},()=>new T.Vector4())}});
const DP=`uniform vec4 uDent[${ND}],uDir[${ND}];
float dh(vec3 p){p=fract(p*.3183+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float dn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(dh(i),dh(i+vec3(1,0,0)),f.x),mix(dh(i+vec3(0,1,0)),dh(i+vec3(1,1,0)),f.x),f.y),mix(mix(dh(i+vec3(0,0,1)),dh(i+vec3(1,0,1)),f.x),mix(dh(i+vec3(0,1,1)),dh(i+vec3(1,1,1)),f.x),f.y),f.z);}
float dw(int i,vec3 p){vec3 q=p-uDent[i].xyz;q.y*=.8;return smoothstep(uDent[i].w,uDent[i].w*.12,length(q)+(dn(p*5.+float(i))-.5)*.22);}
`;
const DV='for(int i=0;i<'+ND+';i++)if(uDir[i].w>0.){float f=dw(i,position);if(f>0.)transformed+=uDir[i].xyz*f*(.55+.9*dn(position*7.+float(i)*3.));}';
function dentable(m,d,body){const p=m.onBeforeCompile,k=m.customProgramCacheKey();m.onBeforeCompile=(s,r)=>{p(s,r);Object.assign(s.uniforms,d);
  s.vertexShader=DP+(body?'':'varying vec3 vObj;\n')+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\n'+DV+(body?'':'vObj=position;'));
  s.fragmentShader=DP+(body?'':'varying vec3 vObj;\n')+s.fragmentShader;
  const pre='float bent=0.,raw=0.;for(int i=0;i<'+ND+';i++)if(uDir[i].w>0.){float f=dw(i,vObj);bent=max(bent,f*uDir[i].w);}';
  if(body)s.fragmentShader=s.fragmentShader.replace('diffuseColor.rgb=rc;',`${pre}
      if(bent>.01&&(R<=4||R==11||R==12||R==13||R==16)){float sc=dn(vObj*vec3(9.,60.,7.)),pt=dn(vObj*23.);raw=smoothstep(.62,.74,bent*.75+sc*.3+pt*.12);float gr=smoothstep(.35,.9,bent)*(.4+.6*pt);
        if(R<=3){rc=mix(rc,vec3(.17,.17,.175)*(.5+.9*pt),raw*.9);mr.x=mix(mr.x,.75,raw);mr.y=mix(mr.y,.5,max(raw,gr*.5));mr.z*=1.-max(raw,gr*.6);}rc*=1.-gr*.55;if(R>=11){rc=mix(rc,vec3(.02),smoothstep(.3,.6,bent));}}
      diffuseColor.rgb=rc;`).replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      if(bent>.01){float e=.012;vec3 q=vObj*7.;float n0=dn(q);vec3 g=vec3(dn(q+vec3(e*7.,0,0))-n0,dn(q+vec3(0,e*7.,0))-n0,dn(q+vec3(0,0,e*7.))-n0)/e;normal=normalize(normal-(normalMatrix2(g))*.05*bent);}`).replace('void main() {','uniform mat4 modelViewMatrix;vec3 normalMatrix2(vec3 g){return mat3(modelViewMatrix)*g;}\nvoid main() {').replace('vec3(1.,.96,.9)*(uIn.w>.5?.12:1.)*uHead*5.','vec3(1.,.96,.9)*(uIn.w>.5?.12:1.)*uHead*5.*(1.-smoothstep(.3,.5,bent))').replace('(.55*uHead+.42+uBrake*2.6);}','(.55*uHead+.42+uBrake*2.6)*(1.-.9*smoothstep(.3,.55,bent));}');
  else s.fragmentShader=s.fragmentShader.replace('#include <opaque_fragment>',`${pre}if(bent>.15){vec2 u=vObj.zx*9.+vObj.y*7.;vec2 c=floor(u);float m1=9.,m2=9.;for(int j=-1;j<2;j++)for(int i=-1;i<2;i++){vec2 b=vec2(i,j);vec2 o=vec2(dh(vec3(c+b,1.)),dh(vec3(c+b,2.)));float l=length(b+o-fract(u));if(l<m1){m2=m1;m1=l;}else m2=min(m2,l);}float ck=smoothstep(.09,.0,m2-m1)*smoothstep(.15,.45,bent);outgoingLight=mix(outgoingLight,vec3(.42),ck*.75);diffuseColor.a=mix(diffuseColor.a,1.,ck);}
#include <opaque_fragment>`)};
  m.customProgramCacheKey=()=>k+'dent';return m}
// raised sidewall lettering
let tyT;function tyreText(){if(tyT)return tyT;const cv=document.createElement('canvas');cv.width=1024;cv.height=64;const x=cv.getContext('2d');x.fillStyle='#000';x.fillRect(0,0,1024,64);x.fillStyle='#fff';x.textBaseline='middle';x.font='italic 900 56px "Arial Black",Arial,sans-serif';x.fillText('VELOCE',40,34);x.font='700 34px Arial,sans-serif';x.fillText('CORSA GT',360,34);x.font='600 26px Arial,sans-serif';x.fillText('295/30 ZR20 101Y',640,34);tyT=new T.CanvasTexture(cv);tyT.anisotropy=8;return tyT}
// What a spinning rim looks like to the eye: every spoke smeared into a ring of the same average metal.
function smear(geo){if(geo.userData.smear)return geo.userData.smear;const P=geo.attributes.position,F=geo.attributes.fin,I=geo.index.array,n=geo.userData.low?.full?.[1]??I.length;let R=9;for(let i=0;i<P.count;i++)if(Math.round(F.getX(i))===5)R=Math.min(R,Math.hypot(P.getY(i),P.getZ(i)));if(R>1)R=.24;let Ro=0;for(let i=0;i<P.count;i++)Ro=Math.max(Ro,Math.hypot(P.getY(i),P.getZ(i)));
 const NB=22,A=new Float32Array(NB),X=new Float32Array(NB),a=new T.Vector3(),b=new T.Vector3(),c=new T.Vector3();for(let i=0;i<n;i+=3){const r=Math.round(F.getX(I[i]));if(r!==6&&r!==7&&r!==3&&r!==2)continue;a.fromBufferAttribute(P,I[i]);b.fromBufferAttribute(P,I[i+1]);c.fromBufferAttribute(P,I[i+2]);const q=((b.y-a.y)*(c.z-a.z)-(b.z-a.z)*(c.y-a.y))/2,m=a.clone().add(b).add(c).multiplyScalar(1/3);const area=Math.abs(q),k=Math.floor(Math.hypot(m.y,m.z)/R*NB);if(k<0||k>=NB||area<1e-9)continue;if(m.x<0)continue;A[k]+=area;X[k]+=area*m.x}
 const cov=A.map((v,q)=>Math.min(1,v/(Math.PI*((R*(q+1)/NB)**2-(R*q/NB)**2))/1.6)),xs=X.map((v,i)=>A[i]>1e-6?v/A[i]:-1);for(let i=1;i<NB;i++)if(xs[i]<0)xs[i]=xs[i-1];for(let i=NB-2;i>=0;i--)if(xs[i]<0)xs[i]=xs[i+1];for(let r=0;r<3;r++)for(const z of [cov,xs]){const y=z.slice();for(let i=0;i<NB;i++)z[i]=(y[Math.max(0,i-1)]+2*y[i]+y[Math.min(NB-1,i+1)])/4}const V=[],N=[],AL=[],ix=[],S=56;for(let k=0;k<=NB;k++){const q=Math.min(NB-1,k),x=xs[q];const r=R*.95*k/NB,cv=Math.max(.16,cov[q]);for(let s=0;s<=S;s++){const t=s/S*Math.PI*2;V.push(x,Math.cos(t)*r,Math.sin(t)*r);const tl=.18;N.push(.98,Math.cos(t)*tl,Math.sin(t)*tl);AL.push(cv);if(k<NB&&s<S){const o=k*(S+1)+s;ix.push(o,o+S+1,o+1,o+1,o+S+1,o+S+2)}}}
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(V,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('al',new T.Float32BufferAttribute(AL,1));g.setIndex(ix);return geo.userData.smear={g,R,H:Ro-R}}
export const PROBE={t:{value:null},on:{value:0}};let blank;
export function carMaterial(lod,still){
  const m=new T.MeshPhysicalMaterial({side:T.DoubleSide,clearcoat:1,clearcoatRoughness:.03,roughness:.3,metalness:.5,envMapIntensity:1});
  blank??=(()=>{const t=new T.DataTexture(new Uint8Array(4),1,1);t.needsUpdate=true;return t})();
  const u=m.userData.u={uCol:{value:base.map(b=>new T.Vector3(b[0],b[1],b[2]))},uMR:{value:base.map(b=>new T.Vector4(b[3],b[4],b[5],0))},uLiv:{value:blank},uMin:{value:new T.Vector3()},uSpan:{value:new T.Vector3(1,1,1)},uPaint:{value:new T.Vector4()},uShift:{value:new T.Vector3()},uFlop:{value:0},uBrake:{value:0},uHead:{value:1},uCarbonBody:{value:0},uGlow:{value:new T.Vector3()},uLivOn:{value:0},uLivT:{value:0},uLamp:{value:0},uYaw:{value:new T.Vector2(0,1)},uIn:{value:new T.Vector4(0,0,0,0)},uSp:{value:0},uBlur:{value:0},uRimR:{value:0},uTyH:{value:.1},uDirt:{value:0},uTy:{value:tyreText()},uRear:GG.uRear,uRearM:GG.uRearM,uRearOn:GG.uRearOn,uMc:GG.uMc,uMn:GG.uMn,uProbe:still?{value:null}:PROBE.t,uProbeOn:still?{value:0}:PROBE.on};
  m.onBeforeCompile=s=>{Object.assign(s.uniforms,u);
    s.vertexShader=VDECL+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvObj=position;vW2=(modelMatrix*vec4(position,1.)).xyz;vON=normal;vRole=int(fin.x+.5);vAO=fin.y/255.;lampEye=transpose(mat3(modelMatrix))*(cameraPosition-modelMatrix[3].xyz);if(uRimR>0.&&vRole==5){vec3 dn=normalize(transpose(mat3(modelMatrix))*vec3(0.,-1.,0.));float R0=uRimR+uTyH,sq=.011,h=dot(position.yz,dn.yz),lim=R0-sq,rr=length(position.yz);float near=smoothstep(R0*.80,R0*.985,h);float mid=clamp((rr-uRimR)/uTyH,0.,1.);transformed.x+=sign(position.x)*near*.017*sin(mid*3.1416)*step(.045,abs(position.x));if(h>lim)transformed.yz-=dn.yz*(h-lim);}');
    s.fragmentShader=FDECL+s.fragmentShader
     .replace('#include <color_fragment>',`
      int R=vRole;vec3 rc=uCol[R];vec4 mr=uMR[R];float ccR=.03;vec3 oN=normalize(vON);float isP=R==0?1.:0.;float fl=0.;
      float sparkle=0.;
      if(R<=1){ if(R==0&&uLivOn>.5){vec4 L=liveryAt(vObj,oN);rc=mix(rc,L.rgb,L.a);mr.x=mix(mr.x,min(mr.x,.35),L.a);isP=1.-L.a;}
        ccR=uPaint.w;
        if(uCarbonBody>.5&&isP>.5){float w=weave(vObj*.8,oN);rc*=.35+.9*w;} }
      bool inner=false;if(uIn.w>.5){if(R==14||R==17)discard;if(vObj.y>uIn.y-.105&&vObj.z<uIn.z+1.0&&abs(vObj.x)<.80)discard;inner=dot(uIn.xyz-vObj,oN)<0.&&vObj.z<uIn.z+1.05&&abs(vObj.x)<1.02;inner=inner||(R<=1&&vObj.y>uIn.y-.24&&vObj.z<uIn.z+.88&&abs(vObj.x)<.74);if(inner){rc=vec3(.019,.019,.02)*(.8+.4*h31(floor(vObj*900.)));mr=vec4(0.,.93,0.,0.);isP=0.;R=4;}}
      if(R==2){float w=weave(vObj,oN);rc=vec3(.007)+vec3(.045)*w;mr.y=mix(.5,.28,w);}
      if(uBlur>.02&&(R==6||R==7||R==3||R==2||R==0||R==1||(R==8&&uSp>.5&&vObj.x>.05))&&uRimR>0.){vec2 q=vObj.yz;float rr=length(q);if(rr<uRimR*(.95-.09*abs(dot(oN.yz,q/max(rr,1e-4))))&&rr>.04&&h31(floor(vObj*700.))<uBlur)discard;}
      if(R==12){rc=vec3(.085,.0015,.002);mr.y=.09;}if(R==13)rc=vec3(.10,.002,.003);
      if(R==5){float rr=length(vObj.yz),an=atan(vObj.z,vObj.y),far=clamp(length(fwidth(vObj))*120.,0.,1.);float side=smoothstep(.45,.75,abs(oN.x));float gv=smoothstep(.36,.45,abs(fract(vObj.x/.048+.5)-.5)),sp=smoothstep(.84,.92,fract(an*13.+abs(vObj.x)*14.));vec3 td=vec3(.040,.039,.038)*(1.-.8*max(gv,sp*.7)*(1.-far));
       float h=(rr-uRimR)/max(.02,uTyH);float rb=.5+.5*sin(h*88.);vec3 sw=vec3(.0165)*(1.+.35*rb*(1.-far)*step(.62,h));if(uRimR>0.){float tx=texture2D(uTy,vec2(fract(an*sign(oN.x)*.31831+.5),clamp((h-.22)/.36,0.,1.))).r*step(.22,h)*step(h,.58);sw=mix(sw,vec3(.046),tx*.8);}rc=mix(td,sw,side);float du=fbm(vec2(an*5.,vObj.x*30.+rr*24.));rc=mix(rc,vec3(.062,.055,.046),(.12+.5*smoothstep(.45,.75,du))*uDirt*mix(.8,.45,side));mr.y=mix(.93,.72,side);}
      if(R<=1&&uIn.w<.5&&abs(uLamp-1.)>.5&&uRimR<=0.&&vObj.y>.34&&abs(vObj.z)<1.75&&dot(oN,normalize(lampEye-vObj))<-.06&&dot(lampEye-vObj,vec3(vObj.x,vObj.y-.6,vObj.z*.35))<0.){/* the back of a body panel, seen through a window: cloth and moulded trim, not paint */rc=vec3(.020,.0195,.019)*(.8+.4*h31(floor(vObj*620.)));mr=vec4(0.,.9,0.,0.);isP=0.;R=4;}
      if(uDirt>0.&&R<=4&&uRimR<=0.){float gd=smoothstep(.60,.12,vObj.y);float gn=fbm(vec2(vObj.z*3.1,vObj.y*7.)+vObj.x)*.65+fbm(vObj.zy*17.)*.45;float gr=clamp(gd*gn*1.5-.12,0.,1.)*uDirt;rc=mix(rc,vec3(.105,.092,.075),gr*.5);mr.y=mix(mr.y,.78,gr);mr.x*=1.-gr*.7;mr.z*=1.-gr*.8;}
      diffuseColor.rgb=rc;`)
     .replace('#include <roughnessmap_fragment>','float roughnessFactor=mr.y;')
     .replace('#include <metalnessmap_fragment>','float metalnessFactor=mr.x;')
     .replace('#include <normal_fragment_maps>',`#include <normal_fragment_maps>
      float nv=clamp(dot(normal,normalize(vViewPosition)),0.,1.);
      if(R<=1&&uPaint.z>0.){float px=length(fwidth(vObj));float a=uPaint.z*smoothstep(.006,.0004,px);vec3 c=floor(vObj*900.);vec3 c2=floor(vObj*310.);normal=normalize(normal+h33(c)*a*.20+h33(c2)*uPaint.z*.075*smoothstep(.0035,.0004,px));sparkle=a;}
      if(R<=1&&isP>.01){float f=pow(1.-nv,1.6);diffuseColor.rgb=mix(diffuseColor.rgb,uShift,clamp(f*uFlop,0.,1.)*isP);diffuseColor.rgb*=mix(1.,.72+.5*nv,min(1.,uPaint.z));}`)
     .replace('#include <emissivemap_fragment>',`
      if(R==11&&vObj.z>0.)totalEmissiveRadiance+=vec3(1.,.96,.9)*(uIn.w>.5?.12:1.)*uHead*5.*mix(1.,.30+1.5*smoothstep(.46,.20,length(fract(vec2(vObj.x*62.,vObj.y*62.+.5*mod(floor(vObj.x*62.),2.)))-.5)),smoothstep(.006,.0015,length(fwidth(vObj))));
      if(R==12){float lp=length(fwidth(vObj)),fine=1.-smoothstep(.0012,.0045,lp);vec3 lv=normalize(vObj-lampEye);vec2 q0=vObj.xy+lv.xy/max(.25,abs(lv.z))*.014;
        // moulded prisms at the back of the lamp, seen through the lens, then the light guides in front of them
        vec2 pc=abs(fract(q0*vec2(118.,118.))-.5);float pr=mix(.62,1.25*smoothstep(.62,.05,pc.x+pc.y),fine);float g=1.;
        if(uLamp>2.5&&uLamp<3.5){float y=vObj.y;float a=abs(vObj.x);if(a>.36&&y>.60){float c=.735-(a-.42)*.10;float b1=smoothstep(.0075,.0045,abs(y-c-.012)),b2=smoothstep(.0075,.0045,abs(y-c+.022));float rim=smoothstep(.03,.0,a-.44)*0.;g=max(max(b1,b2)*1.9,.0)+rim;}else if(y<.60)g=0.;else g=1.;}
        float dots=mix(1.,.72+.42*pow(.5+.5*cos(vObj.x*700.),2.),fine);
        totalEmissiveRadiance+=vec3(1.,.016,.008)*pr*(.035+.10*uHead+uBrake*.55);
        totalEmissiveRadiance+=mix(vec3(1.,.012,.006),vec3(1.,.10,.05),.6*g*.5)*g*dots*(.55*uHead+.42+uBrake*2.6);}
      if(R==13)totalEmissiveRadiance+=vec3(1.,.006,.004)*uBrake*.6;
      if(R==18)totalEmissiveRadiance+=uGlow*2.2;`)
     .replace('#include <lights_physical_fragment>',`#include <lights_physical_fragment>
      material.clearcoat=mr.z;material.clearcoatRoughness=clamp(ccR+geometryRoughness,.08,1.);`)
     .replace('#include <lights_fragment_maps>',`#include <lights_fragment_maps>
      if(uProbeOn>.5){vec3 wr=inverseTransformDirection(reflect(-geometryViewDir,geometryNormal),viewMatrix),wc=inverseTransformDirection(reflect(-geometryViewDir,geometryClearcoatNormal),viewMatrix);radiance=probe(wr,material.roughness);if(vRole<=1){float pk=smoothstep(.0045,.0008,length(fwidth(vObj)));wc+=pk*.011*(vec3(fbm(vObj.zy*62.),fbm(vObj.xz*62.+3.),fbm(vObj.yx*62.+7.))-.47);}vec3 cr=probe(wc,ccR*1.6);float nr=5.*uNight*(1.-smoothstep(1.6,3.4,length(vViewPosition)));cr/=1.+cr*nr;radiance/=1.+radiance*nr;clearcoatRadiance=cr*(1.35+.8*smoothstep(.6,2.5,max(cr.r,max(cr.g,cr.b))));}`)
     .replace('#include <opaque_fragment>',`if(uIn.w>.5&&vRole==7&&abs(vObj.x)>.78&&uProbeOn>.5){vec3 mn=dot(normal,vViewPosition)<0.?-normal:normal;outgoingLight=probe(inverseTransformDirection(reflect(-normalize(vViewPosition),mn),viewMatrix),0.)*.85;{int mk=distance(vW2,uMc[2])<distance(vW2,uMc[1])?2:1;if(distance(vW2,uMc[mk])<.2){vec3 rr0=reflect(normalize(vW2-cameraPosition),normalize(uMn[mk].xyz+(vW2-uMc[mk])*uMn[mk].w));vec4 rq=uRearM*vec4(rr0,0.);vec2 ru=rq.xy/max(rq.w,1e-4)*.5+.5;vec2 re=min(ru,1.-ru);outgoingLight=mix(outgoingLight,texture2D(uRear,clamp(ru,.002,.998)).rgb*.86,uRearOn*step(.001,rq.w)*smoothstep(-.02,.05,min(re.x,re.y)));}}}
#include <opaque_fragment>`)
     .replace('#include <aomap_fragment>',`float ao=vRole<=4?pow(vAO,1.35):vAO;reflectedLight.indirectDiffuse*=ao;float so=clamp(pow(nv+ao,exp2(-16.*material.roughness-1.))-1.+ao,0.,1.);reflectedLight.indirectSpecular*=mix(so,1.,.12);reflectedLight.directDiffuse*=mix(.55,1.,ao);if(uNight>.5)reflectedLight.directDiffuse=reflectedLight.directDiffuse/(1.+dot(reflectedLight.directDiffuse,vec3(.33))*1.3);clearcoatSpecularDirect=min(clearcoatSpecularDirect,vec3(mix(3.,1.2,uNight)));reflectedLight.directSpecular=min(reflectedLight.directSpecular,vec3(mix(3.,.9,uNight)));clearcoatSpecularIndirect*=clamp(ao*1.25-.05,0.,1.);`);
  };
  m.customProgramCacheKey=()=>'car';
  return m}
export function glassMaterial(){
  return new T.MeshPhysicalMaterial({color:0x030405,metalness:0,roughness:.02,transparent:true,opacity:.86,envMapIntensity:1.25,clearcoat:0,ior:1.6,specularIntensity:1})}
function glassProbe(m,yaw,clear,inn){return patch(m,{key:'g'+(clear?1:0),uniforms:{uIn:inn,uProbe:PROBE.t,uProbeOn:PROBE.on,uYaw:yaw},fpars:'uniform vec4 uIn;uniform samplerCube uProbe;uniform float uProbeOn;uniform vec2 uYaw;',color:'if(uIn.w>.5&&abs(vObj.x)<.84)discard;float lampC=step(vObj.z,-1.72)*step(vObj.y,.92);',out:`if(uProbeOn>.5){vec3 wv=normalize(vW-cameraPosition),wn=inverseTransformDirection(normal,viewMatrix);if(dot(wn,wv)>0.)wn=-wn;vec3 d=reflect(wv,wn);float F=.05+.95*pow(1.-max(0.,-dot(wv,wn)),5.);d=vec3(d.x*uYaw.y-d.z*uYaw.x,d.y,d.x*uYaw.x+d.z*uYaw.y);vec3 rf=textureLod(uProbe,vec3(-d.x,d.yz),.6).rgb;outgoingLight=diffuseColor.rgb*.4+rf*F*1.15+min(totalSpecular,vec3(3.));diffuseColor.a=clamp(mix(${clear?'.26':'.64'},.16,lampC)+F,0.,1.);if(uIn.w>.5){outgoingLight=rf*.85;diffuseColor.a=1.;}}`})}

const lin=c=>new T.Color(c);
export function applySpec(mats,spec,data){
  for(const m of mats){const u=m.userData.u,F=FINISH[spec.finish]||FINISH.gloss;const c=lin(spec.color);const put=(i,c,k=1)=>u.uCol.value[i].set(c.r*k,c.g*k,c.b*k);
    if(F.chrome){const g=(c.r+c.g+c.b)/3;put(0,{r:.35+c.r*.6,g:.35+c.g*.6,b:.35+c.b*.6})}else put(0,c,F.k||1);
    put(1,lin(spec.accent));put(6,lin(spec.rim));put(9,lin(spec.cal));
    if(F.carbon){const l=.06;put(0,{r:.02+c.r*l*2,g:.02+c.g*l*2,b:.02+c.b*l*2})}
    u.uCarbonBody.value=F.carbon?1:0;
    u.uMR.value[0].set(F.m,F.r,F.cc,0);u.uMR.value[1].set(.3,.3,1,0);u.uPaint.value.set(0,0,F.flake,F.ccr);
    const rl=lin(spec.rim),dark=rl.r+rl.g+rl.b<.2;u.uMR.value[6].set(dark?.5:.95,dark?.3:.2,.5,0);
    u.uFlop.value=F.flop||0;const hsl={};c.getHSL(hsl);const s=new T.Color();if(F.shift==='pearl')s.setHSL((hsl.h+.07)%1,Math.min(1,hsl.s*.9),Math.min(.8,hsl.l+.28));else if(F.shift==='flip')s.setHSL((hsl.h+.38)%1,.95,.42);else s.setHSL(hsl.h,Math.min(1,hsl.s*1.1),hsl.l*.45);u.uShift.value.set(s.r,s.g,s.b);
    const g=lin(spec.accent);u.uGlow.value.set(g.r,g.g,g.b);
    u.uMin.value.fromArray(data.min);u.uSpan.value.set(data.max[0]-data.min[0],data.max[1]-data.min[1],data.max[2]-data.min[2]);
    const t=liveryTexture(spec);u.uLiv.value=t||blank;u.uLivOn.value=t?1:0;u.uLivT.value=/riviera|stripe|twin|heritage/i.test(spec.livery)?1:0}
}
export async function makeCar(id,spec,lod=0){
  const d=await loadCarData(id,lod);const g=new T.Group();const dents=DU(),mat=dentable(patch(carMaterial(lod),{key:'w'}),dents,true),open=id==='concept'&&lod===0,glass=dentable(glassProbe(glassMaterial(),mat.userData.u.uYaw,open,mat.userData.u.uIn),dents,false);if(open)glass.opacity=.3;const cab=open?await cabin('concept',{paint:spec.color}):null;
  const body=new T.Group();g.add(body);mat.userData.u.uLamp.value={hyper:1,gtr:2,p911:3,rx7:4,falco:5,strale:6,concept:7}[id]||0;const wm=patch(carMaterial(lod),{key:'w'});wm.userData.u.uYaw=mat.userData.u.uYaw;wm.userData.u.uBrake=mat.userData.u.uBrake;const sm=smear(d.g.wheel);wm.userData.u.uRimR.value=sm.R;wm.userData.u.uSp.value=id==='falco'?1:0;wm.userData.u.uTyH.value=sm.H;
  const smM=patch(new T.MeshStandardMaterial({metalness:.85,roughness:.34,transparent:true,depthWrite:false,side:T.DoubleSide}),{key:'smear',uniforms:{uBlur:wm.userData.u.uBlur},vpars:'attribute float al;varying float vA;',vert:'vA=al;',fpars:'varying float vA;uniform float uBlur;',color:'diffuseColor.a=vA*uBlur;if(diffuseColor.a<.01)discard;',out:'outgoingLight*=.85;'});
  const mk=(geo,m)=>{const o=new T.Mesh(geo,m);o.castShadow=true;o.receiveShadow=true;return useLow(o,38)};
  const bodyM=mk(d.g.body,mat);body.add(bodyM);const gl=mk(d.g.glass,glass);gl.renderOrder=3;gl.castShadow=true;body.add(gl);
  const wg=d.g.wing?mk(d.g.wing,mat):null;if(wg){wg.name='wing';body.add(wg)}
  const wheels=d.wheels.map((w,i)=>{const hub=new T.Group();hub.position.set(w.x,w.y,w.z);hub.scale.set(1,w.k,w.k);const spin=new T.Group();const m=mk(d.g.wheel,wm);if(w.x<0)m.rotation.y=Math.PI;spin.add(m);hub.add(spin);const sr=new T.Mesh(sm.g,smM);sr.renderOrder=2;sr.receiveShadow=true;if(w.x<0)sr.rotation.y=Math.PI;sr.visible=false;hub.add(sr);if(d.g.cal){const c=mk(d.g.cal,mat);if(w.x<0)c.rotation.y=Math.PI;hub.add(c)}g.add(hub);return {hub,spin,sr,r:w.r,front:i<2}});
  {const q=tail(id,[d.g.body,d.g.glass]);if(q)body.add(q)}
  const dv=driver(id,[d.g.body,d.g.glass],spec);if(dv)body.add(dv);
  if(cab){cab.exterior(false);body.add(cab.group)}
  const roll=(u,dirt)=>{const k=Math.max(0,Math.min(1,(Math.abs(u)-6)/9));wm.userData.u.uBlur.value=k*k*(3-2*k);for(const w of wheels)w.sr.visible=k>.02;mat.userData.u.uDirt.value=wm.userData.u.uDirt.value=dirt};/* room between tyre and bodywork: the body may not lean further than this */const car={id,cab,dv,gap:{hyper:.024,concept:.040,gtr:.046,p911:.028,rx7:.028,falco:.06,strale:.036}[id]||.03,roll,wm,group:g,body,wheels,mat,glass,data:d,spec,nd:0,
    // j: closing speed in m/s; (x,z): direction of the blow in car space
    dent(x,z,j){const l=Math.hypot(x,z)||1;x/=l;z/=l;const hx=(d.max[0]-d.min[0])/2,hz=(d.max[2]-d.min[2])/2,cz=(d.max[2]+d.min[2])/2,k=Math.min(hx/Math.max(.001,Math.abs(x)),hz/Math.max(.001,Math.abs(z)));const px=x*k*.96+(Math.abs(z)>.7?(Math.random()-.5)*hx:0),pz=z*k*.96+cz+(Math.abs(x)>.7?(Math.random()-.5)*hz*1.1:0),py=.42+Math.random()*.28;
      const D=dents.uDent.value,V=dents.uDir.value;let i=-1;for(let q=0;q<ND;q++)if(V[q].w>0&&Math.hypot(D[q].x-px,D[q].z-pz)<.45)i=q;if(i<0)i=car.nd++%ND;const s=Math.min(1,.3+j*.075),dp=Math.min(.24,.03+j*.017),o=V[i].w>0;
      D[i].set(px,py,pz,Math.min(.82,Math.max(o?D[i].w:0,.4+j*.032)));V[i].set(-x*dp+(o?V[i].x*.6:0),-dp*.12,-z*dp+(o?V[i].z*.6:0),Math.min(1.1,s+(o?V[i].w*.5:0)))
      const pl=body.getObjectByName('plate');if(pl&&pz*pl.position.z>0&&Math.abs(px)<.7&&Math.abs(z)>.5)pl.visible=false;const L=Math.hypot(V[i].x,V[i].z);if(L>.3){V[i].x*=.3/L;V[i].z*=.3/L}V[i].x=Math.max(-.13,Math.min(.13,V[i].x));},
    // part-way through a repair: every dent is pulled out by the same share
    ease(k){for(const v of dents.uDir.value)v.multiplyScalar(k)},hurt(){return dents.uDir.value.some(v=>v.w>.01)},
    mend(){car.nd=0;const pl=body.getObjectByName('plate');if(pl)pl.visible=true;for(const v of dents.uDir.value)v.set(0,0,0,0)},view(cb){const sh=!!cb?.shell;for(const o of body.children)if(o!==cb?.group&&o!==cab?.group){if(o===bodyM){o.visible=true;mat.colorWrite=mat.depthWrite=!cb||sh}else if(o===gl)o.visible=!cb||sh;else if(o===wg)o.visible=!!car.spec.wing&&(!cb||sh);else o.visible=!cb}for(const w of wheels)w.hub.visible=!cb;car.inside(sh?cb.eye:null)},inside(e){const u=mat.userData.u.uIn.value;if(e)u.set(e.x,e.y,e.z,1);else u.w=0},setSpec(s){car.spec=s;if(wg)wg.visible=!!s.wing;dv?.userData.dress(s);applySpec([mat,wm],s,d);smM.color.set(s.rim)}};car.setSpec(spec);return car}

// One light mesh for a whole parked car: body, glass and wheels together.
export async function parkedGeo(id){const d=await loadCarData(id,1);const P=[],N=[],F=[],I=[];const add=(g,m)=>{const L=g.userData.low?.low||[0,g.index.count],ix=g.index.array,A=g.attributes,map=new Map(),v=new T.Vector3(),n=new T.Vector3(),nm=new T.Matrix3().getNormalMatrix(m);for(let i=L[0];i<L[0]+L[1];i++){const k=ix[i];let q=map.get(k);if(q===undefined){q=P.length/3;map.set(k,q);v.fromBufferAttribute(A.position,k).applyMatrix4(m);n.fromBufferAttribute(A.normal,k).applyMatrix3(nm).normalize();P.push(v.x,v.y,v.z);N.push(n.x,n.y,n.z);F.push(A.fin.getX(k),A.fin.getY(k))}I.push(q)}};
  const M=new T.Matrix4();add(d.g.body,M);add(d.g.glass,M);for(const w of d.wheels){const m=new T.Matrix4().makeRotationY(w.x<0?Math.PI:0).setPosition(w.x,w.y,w.z).scale(new T.Vector3(1,w.k,w.k));add(d.g.wheel,m)}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('normal',new T.Float32BufferAttribute(N,3));g.setAttribute('fin',new T.Float32BufferAttribute(F,2));g.setIndex(I);addLow(g,Math.min(.5,7800/I.length),.08);g.computeBoundingSphere();return {g,d}}
export function parkedMat(d,color,finish='gloss'){const m=patch(carMaterial(1,true),{key:'pk'});applySpec([m],{color,finish,livery:'none',accent:'#101114',rim:'#8d9298',cal:'#222428'},d);const u=m.userData.u;u.uHead.value=0;return m}
