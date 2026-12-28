// Parked cars: real everyday models (credits.html), drawn close up in full, further off in two lighter versions.
import * as T from 'three';import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';import {patch} from './gfx.js';import {LOW} from './lod.js';
let ptx={};
// registration plates the way each city issues them, sixteen numbers to a sheet
function plates(c,kei){const key=c+(kei?1:0);if(ptx[key])return ptx[key];const cv=document.createElement('canvas');cv.width=1024;cv.height=1024;const x=cv.getContext('2d');let q=c.length*977+(kei?5:1);const R=()=>(q=(q*16807)%2147483647)/2147483647,D=n=>Array.from({length:n},()=>Math.floor(R()*10)).join(''),A=n=>Array.from({length:n},()=>'ABCDEFGHJKLMNPRSTUVWXYZ'[Math.floor(R()*23)]).join('');
 for(let i=0;i<16;i++){const X=(i%4)*256,Y=(i>>2)*256;x.save();x.translate(X,Y);x.textAlign='center';x.textBaseline='middle';
  if(c==='lax'){const g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'#dfe6ee');g.addColorStop(1,'#f4f3ee');x.fillStyle=i===7?'#14171c':g;x.fillRect(0,0,256,256);x.fillStyle=i===7?'#e4b429':'#b3192b';x.font='italic 700 44px Georgia,serif';x.fillText('California',128,40);x.fillStyle=i===7?'#e4b429':'#1d2c6b';x.font='700 100px "Barlow Condensed",Arial Narrow,sans-serif';{const t='789'[Math.floor(R()*3)]+A(3)+D(3),w=x.measureText(t).width;x.save();x.translate(128,152);x.scale(232/w,1.55);x.fillText(t,0,0);x.restore()}x.fillStyle='#d6872a';x.fillRect(214,14,30,34);x.fillStyle='#2d6e3e';x.fillRect(12,14,30,34)}
  else if(c==='tlv'){x.fillStyle='#e6b414';x.fillRect(0,0,256,256);x.fillStyle='#123a8c';x.fillRect(0,0,30,256);x.fillStyle='#fff';x.font='700 26px Arial';x.fillText('IL',15,214);x.fillStyle='#fff';x.fillRect(4,34,22,46);x.fillStyle='#123a8c';x.fillRect(4,42,22,6);x.fillRect(4,66,22,6);x.fillStyle='#111';x.font='700 78px "Barlow Condensed",Arial Narrow,sans-serif';{const t=R()<.5?D(3)+'·'+D(2)+'·'+D(3):D(2)+'·'+D(3)+'·'+D(2),w=x.measureText(t).width;x.save();x.translate(143,134);x.scale(206/w,2.6);x.fillText(t,0,0);x.restore()}}
  else if(c==='ita'){x.fillStyle='#f2f2ee';x.fillRect(0,0,256,256);x.fillStyle='#1c3f94';x.fillRect(0,0,26,256);x.fillRect(230,0,26,256);x.fillStyle='#fff';x.font='700 24px Arial';x.fillText('I',13,206);x.fillText('SA',243,206);x.fillStyle='#111';x.font='700 90px "Barlow Condensed",Arial Narrow,sans-serif';{const t='ABCDEFG'[Math.floor(R()*7)]+A(1)+' '+D(3)+' '+A(2),w=x.measureText(t).width;x.save();x.translate(128,136);x.scale(188/w,2.5);x.fillText(t,0,0);x.restore()}}
  else{x.fillStyle=kei?'#e2b91c':'#eceee9';x.fillRect(0,0,256,256);x.fillStyle=kei?'#15171a':'#0f4a2c';x.font='700 54px "Noto Sans JP","Hiragino Sans","Yu Gothic",sans-serif';x.fillText(['品川','練馬','足立','世田谷','渋谷','杉並'][i%6]+' '+(kei?'58':'3')+D(kei?1:2),128,48);x.font='700 46px "Noto Sans JP","Hiragino Sans",sans-serif';x.fillText('さすせそたちつてとなにぬねのはひ'[i],30,160);x.font='700 124px "Barlow Condensed",Arial Narrow,sans-serif';{const t=D(2)+'-'+D(2),w=x.measureText(t).width;x.save();x.translate(150,168);x.scale(186/w,1.12);x.fillText(t,0,0);x.restore()}}
  x.strokeStyle='rgba(0,0,0,.35)';x.lineWidth=5;x.strokeRect(4,4,248,248);x.restore()}
 const t=new T.CanvasTexture(cv);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return ptx[key]=t}
const cache={};
export async function autoGeo(id){return cache[id]??=(async()=>{await MeshoptDecoder.ready;const b=await(await fetch(`a/auto/${id}.bin?v=${__V__}`)).arrayBuffer(),hl=new Uint32Array(b,0,1)[0],h=JSON.parse(new TextDecoder().decode(new Uint8Array(b,4,hl))),B=4+hl,n=h.v,V=new Uint8Array(n*16),N=h.l.reduce((a,l)=>a+l[1],0),ix=new Uint8Array(N*4);
  MeshoptDecoder.decodeVertexBuffer(V,n,16,new Uint8Array(b,B+h.vb[0],h.vb[1]));MeshoptDecoder.decodeIndexBuffer(ix,N,4,new Uint8Array(b,B+h.ib[0],h.ib[1]));
  const I=new T.InterleavedBuffer(new Int16Array(V.buffer),8),A=new Int16Array(V.buffer),P=new Float32Array(n*3),Nn=new Int8Array(n*4),C=new Uint8Array(n*4),R=new Uint8Array(n*4),i8=new Int8Array(V.buffer);for(let i=0;i<n;i++){for(let k=0;k<3;k++){P[i*3+k]=A[i*8+k]/8192;Nn[i*4+k]=i8[i*16+8+k];C[i*4+k]=V[i*16+12+k]}C[i*4+3]=V[i*16+15];R[i*4]=V[i*16+6]}
  const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(Nn,4,true));g.setAttribute('ac',new T.BufferAttribute(C,4,true));g.setAttribute('ar',new T.BufferAttribute(R,4));g.setIndex(new T.BufferAttribute(new Uint32Array(ix.buffer),1));g.userData={h};return g})()}
const VP='attribute vec4 ac,ar;varying vec4 vC;varying vec3 vP;flat varying float vR,vD;',VT='vP=position;vC=ac;vR=ar.x;vD=fract(instanceMatrix[3].x*.731+instanceMatrix[3].z*.417);';
const FP='varying vec4 vC;varying vec3 vP;flat varying float vR,vD;float rr,me;vec3 em;';
export function autoMat(night,city){const ph=city==='tyo'?'vec2(.165,.082)':city==='lax'?'vec2(.155,.078)':'vec2(.258,.056)';
  return patch(new T.MeshStandardMaterial({side:T.DoubleSide,envMapIntensity:1.1}),{key:'auto'+(night?1:0)+city,uniforms:{pl:{value:plates(city==='ama'?'ita':city,false)}},vpars:VP,vert:VT,fpars:'uniform sampler2D pl;'+FP,
  color:`vec3 pc=diffuseColor.rgb,vc=pow(vC.rgb,vec3(2.2)),c=vc;rr=.5;me=0.;em=vec3(0.);int M=int(vR+.5);float ao=vC.a;bool in_=!gl_FrontFacing;
   if(in_&&M!=9){c=vec3(.012);rr=.95;}
   else if(M==0){c=pc;rr=vD<.55?.20:.27;me=vD<.55?0.:.28;float g=vP.y;c*=1.-.10*smoothstep(.55,.2,g);rr+=.25*smoothstep(.55,.18,g);c=mix(c,vec3(.20,.18,.15),.10*smoothstep(.6,.15,g)+.03*vnoise(vP.zy*3.+vD*40.));}
   else if(M==1){c=min(vc,vec3(.30))*.8+.012;rr=.62;}
   else if(M==2){c=vec3(.62,.63,.64);me=1.;rr=.16;}
   else if(M==3){c=vec3(.019,.0185,.018);rr=.88;c=mix(c,vec3(.10,.092,.08),.22*vnoise(vP.zy*14.+vD*20.));}
   else if(M==4){c=vD>.84?vec3(.05):vec3(.50,.51,.52);me=.75;rr=.34;c*=mix(.72,1.,vnoise(vP.zy*22.));}
   else if(M==5){c=vec3(.010,.013,.014);rr=.06;}
   else if(M==6){c=vec3(.42,.44,.46);rr=.08;}
   else if(M==7){c=vec3(.34,.012,.010)*(.75+.5*step(.5,fract(vP.y*34.)));rr=.10;em=c*.10;}
   else if(M==8){c=vec3(.62,.19,.015);rr=.12;}
   else if(M==9){vec2 pq=(vC.rg-.5)*vec2(.52,.165);vec2 pz=${ph};vec2 d=abs(pq)-pz;if(max(d.x,d.y)>.010)discard;c=vec3(.03);rr=.5;if(max(d.x,d.y)<0.){float pn=floor(vD*15.99);vec2 pu=clamp(pq/pz*.5+.5,.01,.99);vec2 s=vec2(.52,.165)/pz*.125;c=textureGrad(pl,vec2((mod(pn,4.)+pu.x)*.25,1.-(floor(pn/4.)+1.-pu.y)*.25),dFdx(vC.rg)*s,dFdy(vC.rg)*s).rgb*.82;rr=.4;}}
   else if(M==10){c=min(vc,vec3(.75));rr=.2;}
   else if(M==11){c=vec3(.55,.6,.65);me=1.;rr=.04;}
   else if(M==12){c=vec3(.66,.67,.68);me=.85;rr=.22;}
   diffuseColor.rgb=c;${night?'em+=c*vec3(1.,.80,.56)*.16;':''}`,
  rough:'roughnessFactor=rr;',metal:'metalnessFactor=me;',emis:'totalEmissiveRadiance+=em;',after:'{float a=mix(vR<.5?.62:.22,1.,vC.a);reflectedLight.indirectDiffuse*=a;reflectedLight.indirectSpecular*=mix(a,1.,.25);if(!gl_FrontFacing)reflectedLight.indirectSpecular*=.1;}'})}
export function autoGlass(night){const m=new T.MeshStandardMaterial({side:T.FrontSide,transparent:true,depthWrite:false,envMapIntensity:1.25,blending:T.CustomBlending,blendSrc:T.OneFactor,blendDst:T.OneMinusSrcAlphaFactor});
  return patch(m,{key:'autogl'+(night?1:0),vpars:VP,vert:VT,fpars:FP+'float ga;',color:`bool ln=vR>5.5;ga=ln?.10:(vP.z<.15?mix(.52,.86,step(.45,vD)):.40);diffuseColor=vec4(ln?vec3(.05):vec3(.006,.009,.009),1.);rr=ln?.05:.03;`,rough:'roughnessFactor=rr;',metal:'metalnessFactor=0.;',
   out:'{vec3 V=normalize(cameraPosition-vW);float f=pow(1.-clamp(abs(dot(V,normalize(cross(dFdx(vW),dFdy(vW))))),0.,1.),5.);diffuseColor.a=clamp(ga+f*.8,0.,1.);}'})}
// What stands at the kerb in each place, and the colours people actually buy. 'moto' is a row of scooters in one car's space.
const MIX={ama:[['f500',.17],['panda',.19],['uno',.14],['micra',.08],['smart',.09],['golf',.08],['mini',.06],['damas',.04],['moto',.15]],
 tlv:[['mazda3',.13],['micra',.09],['vitara',.12],['cx5',.10],['juke',.09],['golf',.09],['smart',.05],['mini',.05],['tesla',.07],['sentra',.08],['damas',.03],['moto',.10]],
 tyo:[['damas',.22],['sylphy',.15],['micra',.13],['mazda3',.13],['vitara',.10],['juke',.09],['mini',.06],['smart',.03],['moto',.09]],
 lax:[['malibu',.13],['tesla',.16],['cx5',.14],['tiguan',.10],['eclass',.11],['sentra',.12],['pickup',.13],['mazda3',.06],['mini',.05]]};
const COL=[['#e9e9e5',.17],['#dfe0dc',.07],['#9a9da0',.13],['#6f7377',.09],['#3e4246',.10],['#17181a',.13],['#23395a',.08],['#4f7393',.05],['#6f1517',.08],['#8c8371',.03],['#2d4236',.03],['#a31a1a',.04]],
 ITA=[['#ece6d2',.22],['#a81e1c',.18],['#5f8fa8',.14],['#e8e8e4',.12],['#c9b45a',.06],['#2f4a38',.08],['#26364f',.08],['#8f9396',.12]],VES=[['#d9e2dc',.2],['#a31c1a',.2],['#7fa79a',.18],['#e6dcc0',.16],['#1b1d20',.12],['#2c4a6e',.14]];
const pickW=(l,r)=>{for(const [a,w] of l){if(r<w)return a;r-=w}return l[0][0]};
export function assign(k,park){const S=[];park.forEach((p,i)=>{const h=Math.abs(Math.sin(p[0]*12.9898+p[2]*78.233)*43758.5453)%1,h2=(h*977.13)%1,h3=(h*331.7)%1;let id=pickW(MIX[k],h);const q=[park[i-1],park[i+1]].map(o=>o?Math.hypot(o[0]-p[0],o[2]-p[2]):99),near=Math.min(...q);if(id==='pickup'&&near<5.7)id='cx5';if(id==='moto'&&near<4)id='smart';
  if(id==='moto'){const f=[Math.sin(p[3]),Math.cos(p[3])],n=3+Math.floor(h2*2.99);for(let j=0;j<n;j++){const o=(j-(n-1)/2)*.92+((h3*(j+3)*7.7)%1-.5)*.16;S.push([p[0]+f[0]*o,p[1],p[2]+f[1]*o,p[3]+1.32+((h3*(j+1)*13.3)%1-.5)*.16,k==='ama'?'vespa':(j+Math.floor(h2*9))%3?'vino':'vespa',pickW(VES,(h2*(j+1)*5.37)%1)])}return}
  S.push([p[0],p[1]+.005,p[2],p[3],id,pickW(k==='ama'&&'f500 panda uno'.includes(id)?ITA:COL,h2)])});return S}
// list: [x,y,z,yaw,id,colour]
export async function autos(W,list){const ids=[...new Set(list.map(p=>p[4]))],night=!!W.C.night,geo=await Promise.all(ids.map(autoGeo)),mat=autoMat(night,W.k),gls=autoGlass(night),V=[],o=new T.Object3D(),col=new T.Color();
  ids.forEach((id,q)=>{const L=list.filter(p=>p[4]===id),n=L.length,G=geo[q],h=G.userData.h,M=new Float32Array(n*16),K=new Float32Array(n*3),P=new Float32Array(n*3);
    L.forEach((p,i)=>{o.position.set(p[0],p[1],p[2]);o.rotation.set(0,p[3],h.moto?.0:0);o.updateMatrix();M.set(o.matrix.elements,i*16);col.set(p[5]).toArray(K,i*3);P.set([p[0],p[1]+.7,p[2]],i*3)});
    const mk=(r,m,sh)=>{const g=new T.BufferGeometry();for(const a in G.attributes)g.setAttribute(a,G.attributes[a]);g.setIndex(G.index);const at=l=>g.setDrawRange(...h.l[l]);at(r);const x=new T.InstancedMesh(g,m,n);x.instanceMatrix.usage=T.DynamicDrawUsage;x.instanceColor=new T.InstancedBufferAttribute(new Float32Array(n*3),3);x.instanceColor.usage=T.DynamicDrawUsage;x.frustumCulled=false;x.castShadow=sh>=0&&!night;x.receiveShadow=true;if(sh>=0){x.onBeforeShadow=()=>at(sh);x.onAfterShadow=()=>at(r)}x.onBeforeRender=()=>at(LOW.on&&r<2?r+1:r);W.scene.add(x);return {q:x,sig:-1}};
    V.push({n,M,K,P,small:h.moto?.6:1,op:[mk(0,mat,1),mk(1,mat,2),mk(2,mat,-1)],gl:[mk(3,gls,-1),mk(4,gls,-1)]})});
  const N=W.C.night?17:20,F1=60,FAR=300;let lx=1e9,lz=0,lf=0,lg=0;const pick=[[],[],[]];
  const put=(m,v,a)=>{let s=a.length;for(const i of a)s=(s*31+i+1)|0;if(s===m.sig)return;m.sig=s;a.forEach((i,j)=>{m.q.instanceMatrix.array.set(v.M.subarray(i*16,i*16+16),j*16);m.q.instanceColor.array.set(v.K.subarray(i*3,i*3+3),j*3)});m.q.count=a.length;m.q.visible=a.length>0;m.q.instanceMatrix.needsUpdate=m.q.instanceColor.needsUpdate=true};
  W.autos=cam=>{const p=cam.position,e=cam.matrixWorld.elements,fx=-e[8],fy=-e[9],fz=-e[10];if(Math.hypot(p.x-lx,p.z-lz)<1&&fx*lf+fz*lg>.99*Math.hypot(fx,fz)*Math.hypot(lf,lg))return;lx=p.x;lz=p.z;lf=fx;lg=fz;
    for(const v of V){pick[0].length=pick[1].length=pick[2].length=0;for(let i=0;i<v.n;i++){const x=v.P[i*3]-p.x,y=v.P[i*3+1]-p.y,z=v.P[i*3+2]-p.z,r=Math.hypot(x,y,z)/LOW.k/v.small;if(r>FAR||(r>40&&x*fx+y*fy+z*fz<0))continue;pick[r<N?0:r<F1?1:2].push(i)}
      for(let l=0;l<3;l++){put(v.op[l],v,pick[l]);if(l<2)put(v.gl[l],v,pick[l])}}};
  W.autoV=V}
