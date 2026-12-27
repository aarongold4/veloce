// Everyday cars for the kerb: hatchbacks, saloons, SUVs, pickups, vans and kei cars, lofted from a handful of measurements each.
import * as T from 'three';import {patch} from './gfx.js';import {addLow} from './lod.js';
const S=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)},mx=(a,b,t)=>a+(b-a)*t;
// L length, W half width, H height, g ground clearance, wb wheelbase, r wheel radius, hn/hc bonnet height at nose and cowl, bl belt, dk rear deck height; the cabin: c cowl, r0/r1 roof front and rear, t tail of the glass
export const KIND={
 hatch:{L:4.12,W:.90,H:1.47,g:.15,wb:2.62,r:.328,hn:.80,hc:1.00,bl:.99,dk:1.02,c:1.04,r0:.24,r1:-1.36,t:-1.84,B:-.28,D:-1.18,fo:.82},
 mini:{L:3.62,W:.82,H:1.52,g:.15,wb:2.42,r:.300,hn:.83,hc:1.00,bl:.99,dk:1.02,c:1.00,r0:.34,r1:-1.36,t:-1.66,B:-.16,D:-1.02,fo:.64},
 sedan:{L:4.76,W:.925,H:1.44,g:.145,wb:2.84,r:.342,hn:.78,hc:.985,bl:.975,dk:1.045,c:1.06,r0:.16,r1:-1.02,t:-1.84,B:-.24,D:-1.16,fo:.86},
 wagon:{L:4.74,W:.92,H:1.48,g:.15,wb:2.82,r:.342,hn:.79,hc:.99,bl:.98,dk:1.01,c:1.06,r0:.18,r1:-1.86,t:-2.20,B:-.24,D:-1.16,fo:.87},
 suv:{L:4.64,W:.95,H:1.69,g:.205,wb:2.72,r:.378,hn:.99,hc:1.155,bl:1.14,dk:1.16,c:1.08,r0:.34,r1:-1.70,t:-2.14,B:-.22,D:-1.20,fo:.90,clad:1},
 cross:{L:4.44,W:.93,H:1.58,g:.195,wb:2.64,r:.372,hn:.93,hc:1.09,bl:1.08,dk:1.13,c:1.06,r0:.28,r1:-1.18,t:-2.00,B:-.24,D:-1.18,fo:.88,clad:1},
 pickup:{L:5.45,W:.98,H:1.86,g:.27,wb:3.45,r:.405,hn:1.12,hc:1.25,bl:1.23,dk:1.24,c:1.20,r0:.62,r1:-.62,t:-.78,B:.02,D:-9,fo:.96,bed:1,clad:1,vt:1},
 van:{L:4.95,W:.96,H:1.95,g:.19,wb:3.05,r:.342,hn:1.00,hc:1.21,bl:1.17,dk:1.17,c:1.62,r0:.92,r1:-2.26,t:-2.40,B:.36,D:-.88,fo:.92,vt:1},
 cargo:{L:5.05,W:.97,H:2.08,g:.19,wb:3.10,r:.342,hn:1.02,hc:1.25,bl:1.19,dk:1.19,c:1.60,r0:.92,r1:-2.38,t:-2.46,B:.36,D:-9,fo:.92,blank:1,vt:1},
 kei:{L:3.40,W:.74,H:1.74,g:.15,wb:2.48,r:.285,hn:.92,hc:1.06,bl:1.02,dk:1.02,c:1.20,r0:.82,r1:-1.46,t:-1.60,B:.04,D:-.96,fo:.46,vt:1}};
function build(k){const P=[],N=0,M=[],I=[];const put=(x,y,z,m)=>{P.push(x,y,z);M.push(m);return P.length/3-1};
 const zF=k.L/2,zR=-k.L/2;
 // --- lower body: a closed section carried along the car, turned in at both ends
 {const St=[],rn=.24;for(let i=0;i<=7;i++){const a=i/7*Math.PI/2;St.push([zR+rn*(1-Math.sin(a)),1-Math.cos(a),-1])}St.reverse();St.forEach(q=>q);const mid=[];const n=k.bed?74:58;for(let i=1;i<n;i++)mid.push([mx(zR+rn,zF-rn,i/n),0,0]);const A=[];for(let i=0;i<=7;i++){const a=(1-i/7)*Math.PI/2;A.push([zR+rn*(1-Math.sin(a)),1-Math.cos(a)])}for(const q of mid)A.push([q[0],0]);for(let i=0;i<=7;i++){const a=i/7*Math.PI/2;A.push([zF-rn*(1-Math.sin(a)),1-Math.cos(a)])}
  const J=26;const rows=[];for(const [z,e] of A){const t=z/(k.L/2);const w=k.W*(1-(t>0?.050:.062)*S(.52,1,Math.abs(t)))-e*.17;const fl=Math.max(...[zF-k.fo,zF-k.fo-k.wb].map(q=>Math.exp(-Math.pow(Math.abs(z-q)/(k.r*1.42),6))));const dr=(1-fl)*S(zF-k.fo+.2,zF-k.fo-k.r,z)*S(zF-k.fo-k.wb-.2,zF-k.fo-k.wb+k.r,z);let top=z>k.c?mx(k.hc,k.hn,Math.pow((z-k.c)/(zF-k.c),2.1)):z<k.t?k.dk-.05*S(k.t,zR,z)*(k.t-zR>.3?1:0):k.bl;top-=e*(t>0?.115:.09);const bot=k.g+.05*S(.6,1,Math.abs(t))+e*.10;const inb=k.bed&&z<k.t-.10&&z>zR+.12;
   const sec=[[0,bot],[w*.5,bot],[w-.16,bot],[w-.075,bot+.03],[w-.036,bot+.085],...[.10,.17,.25,.34,.43,.51,.58,.635,.67,.70,.76,.83].map(u=>{/* sill, scooped door, a crisp line, then the shoulder leaning in to the glass */const y=mx(bot,top-.05,u);let q=u<.18?mx(.030,.012,(u-.10)/.08):.010;q+=dr*.026*Math.exp(-Math.pow((u-.36)/.17,2));q-=.013*S(.60,.672,u)*(1-S(.672,.71,u));q+=.020*S(.672,.83,u);q-=fl*.016*(1-S(.45,.72,u))*S(.05,.2,u);return [w-q,y]}),[w-.036,top-.085],[w-.056,top-.045],[w-.090,top-.014],[w-.14,top]];
   if(inb){sec.push([w-.15,top-.002],[w-.155,top-.03],[w-.16,.70],[w-.17,.66],[w*.5,.655],[0,.655])}else{const cr=z>k.c?.040:z<k.t?.022:0;for(const f of [.82,.64,.46,.30,.15,0])sec.push([(w-.14)*f,top+cr*(1-f*f)+(z>k.c+.1?.016*S(.66,.52,f)*S(k.c,k.c+.35,z)*S(zF,zF-.4,z):0)])}
   const bow=(t>0?.135:.085)*S(.5,1,Math.abs(t));rows.push(sec.map(([x,y])=>[x,y,z-Math.sign(t)*bow*(x/k.W)**2-Math.sign(t)*S(.7,1,Math.abs(t))*.05*S(.5,.9,Math.abs(y-.55)/.45)]))}
  const nx=rows[0].length;for(const s of [1,-1]){const b=P.length/3;for(const r of rows)for(const [x,y,z] of r)put(x*s,y,z,0);for(let i=0;i<rows.length-1;i++)for(let j=0;j<nx-1;j++){const a=b+i*nx+j,c=a+nx;s>0?I.push(a,a+1,c,a+1,c+1,c):I.push(a,c,a+1,a+1,c,c+1)}
   for(const [i,f] of [[0,1],[rows.length-1,-1]]){const r=rows[i],o=P.length/3;const m=(nx/2)|0;for(let j=0;j<nx;j++){const [x,y,z]=r[j];put(x*s,y,z,0)}for(let j=0;j<m;j++){const a=o+j,c=o+nx-1-j;if(c-a<2)break;(s*f<0)?I.push(a,a+1,c,a+1,c-1,c):I.push(a,c,a+1,a+1,c,c-1)}}}}
 // --- the cabin: rings that lean in and round over into the roof
 {const h0=k.bl-.03,Q=72,V=16,b=P.length/3;for(let v=0;v<=V;v++){const u=v/V,q=Math.min(1,u/.80),o=Math.max(0,(u-.80)/.20)*Math.PI/2,ins=(1-Math.cos(o))*.15,y=mx(h0,k.H-.075,q)+Math.sin(o)*.060,bend=.05*Math.sin(q*Math.PI);
   const zf=mx(k.c+.06,k.r0,q)+bend*1.3-ins*1.4,zr=mx(k.t-.02,k.r1,q)-bend*(k.r1-k.t>.4?1.2:.4)+ins*1.2,w=mx(k.W-.085,k.W-(k.H>1.8?.17:.235),Math.pow(q,1.25))-ins,rc=.17;
   for(let i=0;i<Q;i++){const a=i/Q*Math.PI*2,c=Math.cos(a),s=Math.sin(a),e=.24,X=Math.sign(c)*Math.pow(Math.abs(c),e),Z=Math.sign(s)*Math.pow(Math.abs(s),e);const bz=Z>0?.13*(1-X*X)*0:0;put(X*w,y,mx(zr,zf,(Z+1)/2)-(Z>.3?(X*X)*.15*S(.3,1,Z):Z<-.3?-(X*X)*.06*S(.3,1,-Z):0),1)}}
  for(let v=0;v<V;v++)for(let i=0;i<Q;i++){const a=b+v*Q+i,c=b+v*Q+(i+1)%Q;I.push(a,a+Q,c,c,a+Q,c+Q)}
  // crowned roof panel
  let p=b+V*Q;for(let r=1;r<=4;r++){const f=1-r/4,o=P.length/3,zc=(k.r0+k.r1)/2;for(let i=0;i<Q;i++){const j=(b+V*Q+i)*3;put(P[j]*f,P[j+1]+.028*(1-f*f),mx(zc,P[j+2],f),1)}for(let i=0;i<Q;i++){const c=(i+1)%Q;I.push(p+i,o+i,p+c,p+c,o+i,o+c)}p=o}}
 // --- mirrors
 for(const s of [-1,1]){const g=new T.SphereGeometry(1,16,12);{const a=g.attributes.position,e=x=>Math.sign(x)*Math.pow(Math.abs(x),.55);for(let i=0;i<a.count;i++){let x=e(a.getX(i)),y=e(a.getY(i)),z=a.getZ(i);z=z<0?-Math.pow(-z,.35)*.42:z;const n=1-.22*Math.max(0,z);a.setXYZ(i,x*.112*n*(x*s<0?1.:.92),y*.071*n+(x*s<0?-.012:0),z*.085)}}g.translate(s*(k.W+.055),k.bl+.085,k.c-.44);{const st=new T.BoxGeometry(.16,.03,.06),b=P.length/3,p=st.attributes.position;st.translate(s*(k.W-.035),k.bl+.022,k.c-.425);for(let i=0;i<p.count;i++)put(p.getX(i),p.getY(i),p.getZ(i),4);for(const i of st.index.array)I.push(b+i)}const o=P.length/3,a=g.attributes.position;for(let i=0;i<a.count;i++)put(a.getX(i),a.getY(i),a.getZ(i),2);for(const i of g.index.array)I.push(o+i)}
 // --- wheels: tyre with a rounded shoulder, dished rim
 {const zw=[zF-k.fo,zF-k.fo-k.wb];for(const z of zw)for(const s of [-1,1]){const pr=[[.0,-.02],[.60,-.045],[.69,.0],[.72,.012],[.92,.016],[.985,-.008],[1,-.045],[1,-.17],[.95,-.21]],A=28,o=P.length/3;for(const [r,d] of pr)for(let i=0;i<=A;i++){const a=i/A*Math.PI*2;put(s*(k.W-.045+d),k.r+Math.cos(a)*r*k.r,z+Math.sin(a)*r*k.r,3)}for(let j=0;j<pr.length-1;j++)for(let i=0;i<A;i++){const a=o+j*(A+1)+i,c=a+A+1;s>0?I.push(a,a+1,c,a+1,c+1,c):I.push(a,c,a+1,a+1,c,c+1)}}}
 // --- the face in relief: hood lip, grille frame and bars, bumper intake with its lip, all laid on the nose as it was just shaped
 {const nI=I.length,tr=[];for(let i=0;i<nI;i+=3){const a=I[i],b=I[i+1],c=I[i+2];if(M[a]!==0||P[a*3+2]<zF-.75)continue;tr.push([a*3,b*3,c*3])}
  const Zf=(x,y)=>{x=Math.abs(x);let best=-9;for(const [a,b,c] of tr){const ax=P[a],ay=P[a+1],bx=P[b],by=P[b+1],cx=P[c],cy=P[c+1],d=(bx-ax)*(cy-ay)-(by-ay)*(cx-ax);if(Math.abs(d)<1e-9)continue;const u=((x-ax)*(cy-ay)-(y-ay)*(cx-ax))/d,v=((bx-ax)*(y-ay)-(by-ay)*(x-ax))/d;if(u<-.001||v<-.001||u+v>1.002)continue;const z=P[a+2]+u*(P[b+2]-P[a+2])+v*(P[c+2]-P[a+2]);if(z>best)best=z}return best};
  // a moulded strip following y(x) from x0 to x1, h high, standing d proud
  const strip=(x0,x1,yf,h,d,m,n=22,back=.02)=>{const o=P.length/3,S=[[-.5,-1],[-.5,.45],[-.30,1],[.30,1],[.5,.45],[.5,-1]];let ok=0;for(let i=0;i<=n;i++){const x=mx(x0,x1,i/n),y=yf(x),z=Zf(x,y);if(z>-5)ok++;const e=Math.min(1,Math.min(i,n-i)/1.5+.25);for(const [a,b] of S)put(x,y+a*h*e,z+(b<0?-back:b*d*e),m)}if(ok<=n){}for(let i=0;i<n;i++)for(let j=0;j<5;j++){const a=o+i*6+j,c=a+6;I.push(a,c,a+1,a+1,c,c+1)}};
  const post=(x,y0,y1,w,d,m)=>{const o=P.length/3;for(let i=0;i<=6;i++){const y=mx(y0,y1,i/6),z=Zf(x,y);put(x-w,y,z-.02,m);put(x-w,y,z+d,m);put(x+w,y,z+d,m);put(x+w,y,z-.02,m)}for(let i=0;i<6;i++)for(let j=0;j<3;j++){const a=o+i*4+j,c=a+4;I.push(a,a+1,c,a+1,c+1,c)}};
  const t0=k.hn,gy=t0-.165,gh=k.bed?.15:k.vt||k.clad?.095:.05,gw=k.W*(k.bed?.60:.50),ly=k.g+.215,lw=k.W*.60;
  strip(-k.W*.86,k.W*.86,x=>t0-.052-.05*(x/k.W)**2,.020,.011,6,34);// hood edge
  for(const s of [-1,1])strip(-gw,gw,()=>gy+s*gh,.016,.013,k.bed||k.clad||k.vt?5:4,24);for(const s of [-1,1])post(s*gw,gy-gh,gy+gh,.008,.013,k.bed||k.clad||k.vt?5:4);
  const nb=k.bed?5:k.vt||k.clad?4:2;for(let i=1;i<=nb;i++)strip(-gw+.012,gw-.012,()=>gy-gh+2*gh*i/(nb+1),.011,.007,4,20);
  strip(-lw,lw,()=>ly+.078,.016,.012,4,24);for(let i=0;i<3;i++)strip(-lw+.02,lw-.02,()=>ly-.045+i*.042,.010,.004,4,18);strip(-k.W*.78,k.W*.78,()=>k.g+.112,.030,.030,4,30,.05);
  for(const s of [-1,1]){const a=s*k.W*.70,b=s*k.W*.90;strip(Math.min(a,b),Math.max(a,b),()=>k.g+.30,.012,.010,4,8);}
  // rear: a lip along the bumper and a spoiler edge on the tailgate cars
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(P,3));g.setAttribute('pm',new T.Float32BufferAttribute(M,1));g.setIndex(I);g.computeVertexNormals();
 // the two halves meet on the centre line: make their normals agree
 {const n=g.attributes.normal,p=g.attributes.position;for(let i=0;i<p.count;i++)if(M[i]===0&&Math.abs(p.getX(i))<1e-4){const v=new T.Vector3(0,n.getY(i),n.getZ(i)).normalize();n.setXYZ(i,v.x,v.y,v.z)}}
 addLow(g,.22,.03);g.computeBoundingSphere();return g}
const cache={};export const vehicle=id=>cache[id]??=build(KIND[id]);
let ptx={};
// registration plates the way each city issues them, sixteen numbers to a sheet
function plates(c,kei){const key=c+(kei?1:0);if(ptx[key])return ptx[key];const cv=document.createElement('canvas');cv.width=1024;cv.height=1024;const x=cv.getContext('2d');let q=c.length*977+(kei?5:1);const R=()=>(q=(q*16807)%2147483647)/2147483647,D=n=>Array.from({length:n},()=>Math.floor(R()*10)).join(''),A=n=>Array.from({length:n},()=>'ABCDEFGHJKLMNPRSTUVWXYZ'[Math.floor(R()*23)]).join('');
 for(let i=0;i<16;i++){const X=(i%4)*256,Y=(i>>2)*256;x.save();x.translate(X,Y);x.textAlign='center';x.textBaseline='middle';
  if(c==='lax'){const g=x.createLinearGradient(0,0,0,256);g.addColorStop(0,'#dfe6ee');g.addColorStop(1,'#f4f3ee');x.fillStyle=i===7?'#14171c':g;x.fillRect(0,0,256,256);x.fillStyle=i===7?'#e4b429':'#b3192b';x.font='italic 700 44px Georgia,serif';x.fillText('California',128,40);x.fillStyle=i===7?'#e4b429':'#1d2c6b';x.font='700 100px "Barlow Condensed",Arial Narrow,sans-serif';{const t='789'[Math.floor(R()*3)]+A(3)+D(3),w=x.measureText(t).width;x.save();x.translate(128,152);x.scale(232/w,1.55);x.fillText(t,0,0);x.restore()}x.fillStyle='#d6872a';x.fillRect(214,14,30,34);x.fillStyle='#2d6e3e';x.fillRect(12,14,30,34)}
  else if(c==='tlv'){x.fillStyle='#e6b414';x.fillRect(0,0,256,256);x.fillStyle='#123a8c';x.fillRect(0,0,30,256);x.fillStyle='#fff';x.font='700 26px Arial';x.fillText('IL',15,214);x.fillStyle='#fff';x.fillRect(4,34,22,46);x.fillStyle='#123a8c';x.fillRect(4,42,22,6);x.fillRect(4,66,22,6);x.fillStyle='#111';x.font='700 78px "Barlow Condensed",Arial Narrow,sans-serif';{const t=R()<.5?D(3)+'·'+D(2)+'·'+D(3):D(2)+'·'+D(3)+'·'+D(2),w=x.measureText(t).width;x.save();x.translate(143,134);x.scale(206/w,2.6);x.fillText(t,0,0);x.restore()}}
  else{x.fillStyle=kei?'#e2b91c':'#eceee9';x.fillRect(0,0,256,256);x.fillStyle=kei?'#15171a':'#0f4a2c';x.font='700 54px "Noto Sans JP","Hiragino Sans","Yu Gothic",sans-serif';x.fillText(['品川','練馬','足立','世田谷','渋谷','杉並'][i%6]+' '+(kei?'58':'3')+D(kei?1:2),128,48);x.font='700 46px "Noto Sans JP","Hiragino Sans",sans-serif';x.fillText('さすせそたちつてとなにぬねのはひ'[i],30,160);x.font='700 124px "Barlow Condensed",Arial Narrow,sans-serif';{const t=D(2)+'-'+D(2),w=x.measureText(t).width;x.save();x.translate(150,168);x.scale(186/w,1.12);x.fillText(t,0,0);x.restore()}}
  x.strokeStyle='rgba(0,0,0,.35)';x.lineWidth=5;x.strokeRect(4,4,248,248);x.restore()}
 const t=new T.CanvasTexture(cv);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return ptx[key]=t}
export function vehicleMat(id,night,city='lax'){const k=KIND[id],f=x=>(+x).toFixed(3),zF=k.L/2,w0=zF-k.fo,w1=w0-k.wb,ph=city==='tlv'?'vec2(.260,.057)':city==='lax'?'vec2(.155,.078)':'vec2(.165,.082)';
 const plate=(cy,sg)=>`{vec2 pq=vec2(vP.x*${sg},y-(${cy}));vec2 pz=${ph};if(bxf(pq,vec2(0.),pz+.012,.012)<0.){c=vec3(.05);rr=.5;if(bxf(pq,vec2(0.),pz,.008)<0.){float pn=floor(vD*15.99);vec2 pu=clamp(pq/pz*.5+.5,.01,.99);vec2 px=vec2(1.,1.)/1.;c=textureGrad(pl,vec2((mod(pn,4.)+pu.x)*.25,1.-(floor(pn/4.)+1.-pu.y)*.25),vec2(dFdx(pq.x),dFdx(pq.y))/pz*.125,vec2(dFdy(pq.x),dFdy(pq.y))/pz*.125).rgb*.82;rr=.42;}}}`;
 return patch(new T.MeshStandardMaterial({roughness:.3,metalness:0,side:T.DoubleSide,envMapIntensity:1.15}),{key:'veh'+id+(night?1:0)+city,uniforms:{pl:{value:plates(city,city==='tyo'&&id==='kei')}},vpars:'attribute float pm;varying vec3 vP,vNo,vVL;flat varying float vM,vD;',vert:'vP=position;vVL=transpose(mat3(instanceMatrix))*((instanceMatrix*vec4(position,1.)).xyz-cameraPosition);vNo=normal;vM=pm;vD=fract(instanceMatrix[3].x*.731+instanceMatrix[3].z*.417);',
 fpars:'uniform sampler2D pl;float glsF;varying vec3 vVL;varying vec3 vP,vNo;flat varying float vM,vD;float rr,me;vec3 em;float bxf(vec2 p,vec2 c,vec2 h,float r){vec2 d=abs(p-c)-h+r;return length(max(d,0.))+min(max(d.x,d.y),0.)-r;}',
 color:`vec3 pc=diffuseColor.rgb,c=pc;rr=.26;me=.0;em=vec3(0.);glsF=0.;float ax=abs(vP.x),y=vP.y,z=vP.z,aa=max(length(fwidth(vP)),.0015);vec3 n=normalize(vNo);bool in_=!gl_FrontFacing;int M=int(vM+.5);
  vec3 dk=vec3(.018,.019,.021),gl=vec3(.012,.015,.018);
  if(M==0){float dw=min(length(vec2(y-${f(k.r)},z-(${f(w0)}))),length(vec2(y-${f(k.r)},z-(${f(w1)}))));float R=${f(k.r*1.17)};
   if(dw<R&&ax>${f(k.W*.62)}&&y<${f(k.r*2.4)})discard;
   if(in_){c=vec3(.006);rr=1.;}
   else{float side=step(.62,abs(n.x));
    ${k.bed?`if(z<${f(k.t-.1)}&&z>${f(-zF+.12)}&&ax<${f(k.W-.149)}&&y<${f(k.dk-.004)}){c=dk*(1.+.6*step(.5,fract(vP.x*7.)));rr=.8;}else`:''}
    {if(y<${f(k.g+.115)}||(dw<R+${k.clad?'.055':'.012'}&&side>.5)${k.clad?`||(side>.5&&y<${f(k.g+.19)})`:''}){c=dk;rr=.7;}
     if(side>.5){ // doors, handles and sill
      float lz=min(min(abs(z-(${f(k.c-.22)})),abs(z-(${f(k.B)}))),abs(z-(${f(k.D)}+${k.D>-5?'(y<'+f(k.r*2.1)+'?(.0+.34*smoothstep('+f(k.r*2.1)+','+f(k.r)+',y)):0.)':'0.'})));float dr=step(${f(k.g+.17)},y)*step(z,${f(k.c-.2)})*step(${f(k.D>-5?k.D-.02:k.B-.02)},z);float ln=smoothstep(.0055+aa,.0035,lz)*dr;ln=max(ln,smoothstep(.0055+aa,.0035,abs(y-${f(k.g+.175)}))*step(z,${f(k.c-.22)})*step(${f(k.D>-5?k.D:k.B)},z));c=mix(c,vec3(.006),ln*.9);
      float hb=min(bxf(vec2(z,y),vec2(${f(k.B+.17)},${f(k.bl-.15)}),vec2(.085,.014),.012),${k.D>-5?`bxf(vec2(z,y),vec2(${f(k.D+.18)},${f(k.bl-.15)}),vec2(.085,.014),.012)`:'9.'});if(hb<0.){c=pc*1.25+.03;}else if(hb<.012)c*=.55;
      c*=1.-.16*smoothstep(.03,.0,abs(y-${f(k.bl-.235)}+.02*z));}
     // nose
     if(z>${f(zF-.62)}){vec2 q=vec2(ax,y);float t0=${f(k.hn)},fr=step(.35,n.z);
      float hl=bxf(vec2(ax,y+.10*(ax-${f(k.W*.75)})*-1.),vec2(${f(k.W*.80)},t0-${k.vt?'.175':'.135'}),vec2(${f(k.W*.21)},${k.vt?'.060':'.038'}),.022);
      if(hl<0.&&y<t0){float hy=y-(t0-${k.vt?'.175':'.135'})+(ax-${f(k.W*.75)})*-.10;vec2 l1=vec2(ax-${f(k.W*.85)},hy),l2=vec2(ax-${f(k.W*.71)},hy);float d1=length(l1),d2=length(l2),R0=${k.vt?'.046':'.029'};c=mix(vec3(.030,.032,.036),vec3(.16,.165,.175),.5+.5*sin(ax*90.+hy*40.));/* reflector bowl, then two projector eyes with a bright ring */
       for(int e=0;e<2;e++){float dd=e==0?d1:d2;vec2 lv=e==0?l1:l2;if(dd<R0*1.18)c=vec3(.40,.41,.43);if(dd<R0){float g3=smoothstep(R0,.0,dd);c=mix(vec3(.02,.025,.035),vec3(.10,.13,.18),g3);c+=vec3(.75)*smoothstep(R0*.32,R0*.10,length(lv-vec2(.35,.40)*R0));c+=vec3(.20,.22,.26)*smoothstep(R0*.5,R0*.2,length(lv+vec2(.35,.45)*R0));}}
       if(vD>.4&&hl>-.017&&hl<-.006&&hy<.01)c=vec3(.78,.80,.84);if(ax>${f(k.W*.955)})c=mix(c,vec3(.42,.19,.02),.75);c*=1.-.7*smoothstep(-.006,.0,hl);rr=.06;}
      else if(hl<.008&&y<t0)c=vec3(.01);
      else if(fr>.5){float gr=bxf(q,vec2(0.,t0-.165),vec2(${f(k.W*(k.bed?.60:.50))},${k.bed?'.15':k.vt||k.clad?'.095':'.05'}),.03);if(gr<0.){c=dk*(.6+1.6*step(.55,fract(y*${k.bed?'14.':'28.'})));rr=.45;if(gr>-.016){c=vec3(.42);rr=.2;me=.8;}if(length(q-vec2(0.,t0-.165))<.052){c=vec3(.55);me=.8;rr=.2;}}
       float lo=bxf(q,vec2(0.,${f(k.g+.215)}),vec2(${f(k.W*.64)}-.35*abs(y-${f(k.g+.15)}),.075),.03);if(lo<0.){c=dk*(.35+.55*step(.5,fract(y*26.)));rr=.75;}
       if(bxf(q,vec2(${f(k.W*.80)},${f(k.g+.22)}),vec2(.07,.045),.03)<0.){c=vec3(.10);rr=.2;}
       ${plate(f((k.g+.215+k.hn-.165)/2+.02),'1.')}}}
     // tail
     if(z<${f(-zF+.50)}){vec2 q=vec2(ax,y);float t0=${f(k.dk)},fr=step(.35,-n.z);
      float tl=${k.vt?`bxf(q,vec2(${f(k.W*.90)},t0-.23),vec2(.085,.19),.03)`:`bxf(q,vec2(${f(k.W*.80)},t0-.17),vec2(${f(k.W*.25)},.050),.022)`};
      if(tl<0.){vec2 tq=vec2(ax-${k.vt?f(k.W*.90):f(k.W*.80)},y-(t0-${k.vt?'.23':'.17'}));vec2 th=${k.vt?'vec2(.085,.19)':`vec2(${f(k.W*.25)},.050)`};vec2 tu=tq/th;float ra=${k.vt?'tu.y':'(1.-2.*step(0.,tu.x))*abs(tu.x)*-1.'};
       vec3 deep=vec3(.085,.004,.004),lens=vec3(.40,.014,.010);float pr=.5+.5*sin(tq.x*420.)*sin(tq.y*420.);c=mix(deep,lens,.45+.35*pr);/* moulded red lens over a dark box */
       ${k.vt?`if(tu.y<-.18&&tu.y>-.50){c=vec3(.42,.42,.43)*(.6+.5*pr);}else if(tu.y<=-.50){c=vec3(.50,.20,.02)*(.55+.55*pr);}
       else if(vD<.5){float bz=abs(fract((tu.y+.18)*3.2)-.5);c=mix(c,vec3(.74,.05,.035),smoothstep(.20,.10,bz));}else{float rg=abs(length(tq-vec2(0.,.085))-.048);c=mix(c,vec3(.78,.06,.04),smoothstep(.012,.005,rg));}
       if(abs(tu.y+.18)<.02||abs(tu.y+.50)<.02)c=vec3(.012);`
       :`if(tu.x<-.62){c=vec3(.34,.33,.34)*(.6+.5*pr);}else if(tu.x>.80){c=vec3(.42,.12,.02)*(.55+.55*pr);}
       else if(vD<.5){float bz=min(abs(tu.y-.42),abs(tu.y+.36));c=mix(c,vec3(.78,.055,.04),smoothstep(.20,.11,bz));}else{float rg=min(abs(length(tq+vec2(.045,0.))-.036),abs(length(tq-vec2(.055,0.))-.036));c=mix(c,vec3(.80,.06,.04),smoothstep(.011,.005,rg));}
       if(abs(tu.x+.62)<.018||abs(tu.x-.80)<.018)c=vec3(.012);`}
       c+=vec3(.16,.13,.13)*smoothstep(.72,.88,tu.y)*smoothstep(1.,.92,tu.y);c*=.62+.38*smoothstep(-.002,-.018,tl);if(tl>-.007)c=vec3(.012,.008,.008);rr=.07;}
      else if(fr>.5){${k.vt?'':`if(vD>.5&&abs(y-(t0-.17))<.020&&ax<${f(k.W*.6)}){float sb=smoothstep(.020,.012,abs(y-(t0-.17)));c=mix(vec3(.02),vec3(.36,.012,.010),sb);rr=.08;}else `}if(y<${f(k.g+.24)}){c=dk;rr=.65;}${plate(f(k.dk-(k.vt?.36:.27)),'-1.')}float b=smoothstep(.006+aa,.003,abs(y-${f(k.g+.36)}));c=mix(c,vec3(.006),b*.8);if(length(q-vec2(0.,t0-.085))<.034){c=vec3(.5);me=.8;rr=.2;}}}
     // bonnet and boot shuts
     if(n.y>.5&&z>${f(k.c)}){float b=smoothstep(.006+aa,.003,abs(ax-${f(k.W-.20)}+.03*(z-${f(k.c)})));c=mix(c,vec3(.006),b*.8*step(z,${f(zF-.20)}));}
    }}}
  else if(M==1){ // cabin
   float q=clamp((y-${f(k.bl-.03)})/${f(k.H-.075-k.bl+.03)},0.,1.);float zf=mix(${f(k.c+.06)},${f(k.r0)},q),zr=mix(${f(k.t-.02)},${f(k.r1)},q);bool sd=abs(n.x)>.60;float g=0.;
   if(in_){c=vec3(.006);rr=1.;}
   else if(y<${f(k.H-.085)}&&n.y<.965){
    if(sd){float lo=y-${f(k.bl+.022)},hi=${f(k.H-.135)}-y;float a=min(lo,hi);float f0=zf-.17-z,r0=z-zr-${k.H>1.8?'.16':k.t<k.r1-.4?'.10':'.20'};a=min(a,min(f0,r0));${k.blank?`a=min(a,z-(${f(k.B+.02)}));`:''}
     float bp=abs(z-(${f(k.B)}))-.036;${k.D>-5&&k.H<1.8?`bp=min(bp,abs(z-(${f(k.D-.03)}))-.022);`:k.D>-5?`bp=min(bp,abs(z-(${f(k.D)}))-.03);`:''}g=step(0.,a)*step(0.,bp);if(a>-.018&&g<.5)c=vec3(.012),rr=.35;}
    else{float hw=mix(${f(k.W-.085)},${f(k.W-(k.H>1.8?.17:.235))},q);float a=min(min(y-${f(k.bl+.03)},${f(k.H-.125)}-y),hw-.10-ax);${k.blank?'if(n.z<0.)a=-1.;':''}g=step(0.,a);if(a>-.022&&g<.5){c=vec3(.012);rr=.35;}}
    if(g>.5){ // glass: look through it at the seats and out of the far windows, with the street mirrored on top
     vec3 rd=normalize(vVL);float best=9.;vec3 ic=vec3(0.);float sx=rd.x<0.?-1.:1.;
     float bl=${f(k.bl)},tp=${f(k.H-.13)},B=${f(k.B)},D=${f(k.D>-5?k.D:k.B-1.0)};
     float tf=(sx*${f(k.W-.17)}-vP.x)/(abs(rd.x)<.001?.001*sx:rd.x);vec3 hf=vP+rd*tf;float zfr=${f((k.c+k.r0)/2-.05)},zre=${f((k.t+k.r1)/2+.05)};
     vec3 sky=${night?'vec3(.030,.034,.045)':'uFogA*1.05+vec3(.03)'},trim=vec3(.022,.021,.020);
     if(tf>0.&&hf.z<zfr&&hf.z>zre){bool w=hf.y>bl+.03&&hf.y<tp&&abs(hf.z-B)>.05&&abs(hf.z-D)>.04${k.blank?'&&hf.z>B':''};ic=w?mix(vec3(.05,.052,.05),sky,smoothstep(bl-.05,bl+.30,hf.y+rd.y*2.))*.62:trim;}
     else{float zt=rd.z>0.?zfr:zre;float te=(zt-vP.z)/(abs(rd.z)<.001?.001:rd.z);vec3 he=vP+rd*te;ic=(te>0.&&he.y>bl+.06&&he.y<tp${k.blank?'&&rd.z>0.':''})?sky*.55:trim;}
     if(rd.y>.02){float tr=(tp+.03-vP.y)/rd.y;vec3 hr=vP+rd*tr;if(tr<min(tf,3.)&&abs(hr.x)<${f(k.W-.2)})ic=vec3(${night?'.020':'.085'});}
     // seats: a back and a head-rest, tried as slabs across and along the car
     for(int r=0;r<2;r++){float zs=(r==0?B-.02:${k.blank?'99.':'D+.10'});if(zs>50.)continue;
      for(int e=0;e<2;e++){float cx=e==0?.36:-.36;
       float t1=(zs-vP.z)/(abs(rd.z)<.001?.001:rd.z);vec3 a=vP+rd*t1;float d1=min(bxf(vec2(a.x-cx,a.y),vec2(0.,bl-.02),vec2(.235,.20),.07),bxf(vec2(a.x-cx,a.y),vec2(0.,bl+.245),vec2(.125,.075),.04));
       float t2=(cx-vP.x)/(abs(rd.x)<.001?.001:rd.x);vec3 b=vP+rd*t2;float ln=(b.y-bl)*-.22;float d2=min(bxf(vec2(b.z-zs-ln,b.y),vec2(0.,bl-.02),vec2(.085,.20),.05),bxf(vec2(b.z-zs-ln,b.y),vec2(0.,bl+.245),vec2(.050,.075),.03));
       float sh=vD<.3?.10:vD<.6?.045:.024;if(t1>0.&&t1<best&&d1<0.){best=t1;ic=vec3(sh)*vec3(1.05,1.,.93)*(.55+.5*smoothstep(bl-.2,bl+.3,a.y));}if(t2>0.&&t2<best&&d2<0.){best=t2;ic=vec3(sh)*(.35+.45*smoothstep(bl-.2,bl+.3,b.y));}}}
     // dash top and wheel
     {float zd=${f(k.r0+.42)};float t3=(zd-vP.z)/(abs(rd.z)<.001?.001:rd.z);vec3 a=vP+rd*t3;if(t3>0.&&t3<best&&abs(a.x)<${f(k.W-.2)}&&a.y<bl+.03)ic=vec3(.018);float wd=abs(length((a-vec3(.36,bl+.0,zd)).xy)-.17);if(t3>0.&&t3<best&&wd<.016)ic=vec3(.012);}
     vec3 tn=vD>.55?vec3(.48,.51,.50):vec3(.78,.84,.82);if(!sd&&n.z<0.||(sd&&vP.z<B))tn*=${k.D>-5&&k.H>1.6?'.42':'.80'};
     // the mirrored street: a ragged roofline, sky above, road below
     vec3 rf=reflect(rd,n);float az=atan(rf.x,rf.z),hz=.10+.20*vnoise(vec2(az*5.+vD*40.+vW.x*.02,3.))+.10*vnoise(vec2(az*17.+vD*9.,7.));float el=rf.y;vec3 sk=${night?'vec3(.035,.038,.055)':'mix(uFogA*1.15,uFogB*1.0+vec3(.05,.08,.14),smoothstep(.05,.7,el))'};vec2 wq=vec2(az*20.,el*26.),wf=abs(fract(wq)-.5);float wa=max(fwidth(wq.x),fwidth(wq.y)),wdw=step(.62,hash2(floor(wq)+floor(vD*31.)))*(1.-smoothstep(.27,.27+min(.5,wa),max(wf.x,wf.y)));wdw=mix(wdw,.12,smoothstep(.35,1.,wa));vec3 bd=${night?'mix(vec3(.010),mix(vec3(.62,.44,.24),vec3(.40,.48,.58),step(.6,hash2(floor(wq)*1.7))),wdw*step(.02,el))':'mix(vec3(.10,.095,.085),vec3(.17,.16,.145),wdw)'};vec3 rfc=el<0.?vec3(${night?'.012':'.055'}):mix(bd,sk,smoothstep(hz-.02,hz+.02,el));
     float nv=clamp(-dot(rd,n),0.,1.),F=.045+.955*pow(1.-nv,5.);c=vec3(.004);em=ic*tn*(1.-F)+rfc*(F*1.25+.075);glsF=1.;${night?'':'em*=1.;'}rr=.05;}}
   if(y>${f(k.H-.085)}&&g<.5&&vD>.72&&!in_){float rl=abs(ax-${f(k.W-.33)});if(rl<.018){c=vec3(.03);rr=.4;}}}
  else if(M==4){c=dk;rr=.55;}else if(M==5){c=vD<.4?vec3(.022):vec3(.52,.53,.54);me=vD<.4?0.:.85;rr=.22;}else if(M==6){c=pc;rr=.26;}else if(M==2){c=y<${f(k.bl+.052)}?dk:pc;if(n.z<-.80){vec2 mq=vec2(ax-${f(k.W+.055)},y-${f(k.bl+.082)});float md=bxf(mq,vec2(0.),vec2(.092,.052),.03);if(md<0.){float my=smoothstep(-.02,.012,mq.y+.10*(vD-.5));c=vec3(.004);em=${night?'mix(vec3(.006),vec3(.035,.038,.05),my)':'mix(vec3(.075,.072,.068),uFogA*1.05+vec3(.05),my)'};rr=.05;glsF=1.;}else{c=dk;rr=.4;}}}
  else{float zc=abs(z-(${f(w0)}))<abs(z-(${f(w1)}))?${f(w0)}:${f(w1)};vec2 p=vec2(z-(zc),y-${f(k.r)})/${f(k.r)};float d=length(p),a=atan(p.y,p.x);
   if(d>.70){c=vec3(.017)*(1.+.5*step(.5,fract(a*18.))*step(.97,d));rr=.85;}else{float ns=vD<.35?5.:vD<.7?10.:7.;float sp=abs(fract(a/6.2831853*ns)-.5)*2.;float on=step(mix(.62,.40,d/.7),sp);on=max(on,step(d,.17));on=max(on,step(.62,d));vec3 rm=vD>.85?vec3(.03):vec3(.44,.45,.46);c=mix(vec3(.010),rm*(.75+.35*sp),on);if(d<.07)c=vec3(.08);rr=mix(.8,.28,on);me=on*(vD>.85?.2:.75);if(length(vec2(d-.115,fract(a/6.2831853*5.)-.5)*vec2(1.,.4))<.022)c=vec3(.05);}
   if(abs(n.x)<.3&&d<.93)c=vec3(.01);}
  float dirt=smoothstep(${f(k.g+.45)},${f(k.g)},y)*.25*(M==0?1.:0.)*(rr>.6?.22:1.);c=mix(c,vec3(.16,.14,.115),dirt*(.4+.6*vnoise(vec2(z*6.,y*9.))));diffuseColor.rgb=c;${night?'em+=c*vec3(1.,.80,.56)*.18;':''}`,
 rough:'roughnessFactor=rr;',metal:'metalnessFactor=me;',emis:'totalEmissiveRadiance+=em;',after:'if(glsF>.5){reflectedLight.indirectSpecular*=.12;reflectedLight.indirectDiffuse*=0.;}'})}
// what is parked where, and the colours people actually buy
const MIX={lax:[['suv',.20],['cross',.13],['sedan',.19],['pickup',.12],['hatch',.08],['wagon',.05],['van',.06],['cargo',.04]],tlv:[['hatch',.19],['mini',.17],['cross',.15],['suv',.10],['sedan',.15],['wagon',.05],['van',.05],['cargo',.05]],tyo:[['kei',.25],['sedan',.15],['mini',.08],['hatch',.11],['van',.16],['cargo',.05],['wagon',.07],['cross',.08]]};
const COL=['#e9e9e5','#e4e4e0','#9a9da0','#6f7377','#3e4246','#17181a','#1b1d20','#23395a','#5b7f9f','#6f1517','#8c8371','#2d4236','#a34a1f'],WGT=[.15,.06,.12,.08,.09,.11,.04,.10,.06,.09,.05,.03,.02];
const pick=(l,r)=>{for(const [a,w] of l){if(r<w)return a;r-=w}return null};
export const assign=(k,p)=>{const h=Math.abs(Math.sin(p[0]*12.9898+p[2]*78.233)*43758.5453)%1,h2=(h*977.13)%1;return [pick(MIX[k]||[],h),pick(COL.map((c,i)=>[c,WGT[i]]),h2)||COL[0]]};
export {T};
