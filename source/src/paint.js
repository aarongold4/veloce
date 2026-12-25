// Paint finishes and procedurally drawn liveries. Sheet layout (v up): 0-.3 right side, .3-.6 left side, .6-1 top view. u runs tail to nose.
import * as T from 'three';
export const FINISH={
  gloss:{n:'Gloss',m:0,r:.55,cc:1,ccr:.02,flake:0},
  metallic:{n:'Metallic',m:.8,r:.38,cc:1,ccr:.02,flake:.9,flop:.55,k:.95},
  pearl:{n:'Pearl',m:.45,r:.3,cc:1,ccr:.02,flake:.55,flop:.32,k:.75,shift:'pearl'},
  candy:{n:'Candy',m:.95,r:.22,cc:1,ccr:.015,flake:.35,flop:.8,k:1.05},
  chameleon:{n:'Colour-shift',m:.85,r:.26,cc:1,ccr:.02,flake:.5,flop:1.5,shift:'flip'},
  satin:{n:'Satin',m:.55,r:.42,cc:.25,ccr:.42,flake:0},
  matte:{n:'Matte',m:.05,r:.62,cc:0,ccr:.6,flake:0},
  chrome:{n:'Chrome',m:1,r:.045,cc:.3,ccr:.02,flake:0,chrome:1},
  carbon:{n:'Carbon fibre',m:.3,r:.36,cc:1,ccr:.02,flake:0,carbon:1},
};
export const COLORS=['#d4141c','#ff4d00','#ff7a00','#ffc400','#c6e000','#1f9d3a','#0f3d2e','#00a7a0','#22b8ff','#0b5cff','#101a5c','#7a5cff','#b0179a','#ff5fa2','#5a1220','#8a5a33','#c9a45c','#f4efe4','#ffffff','#d9dde2','#8b9099','#3d434b','#0b0c0e'];
const W=2048,H=2048,S=H*.3,TP=H*.4; // panel heights
let noise=1;const rnd=()=>{noise=(noise*16807)%2147483647;return noise/2147483647};
// Each livery receives (c: context, w,h, spec, P) with panel-local coordinates; P='side'|'top'; x: tail->nose, y: down
const poly=(c,p,f)=>{c.fillStyle=f;c.beginPath();p.forEach(([x,y],i)=>i?c.lineTo(x,y):c.moveTo(x,y));c.closePath();c.fill()};
const mix=(a,b,t)=>'#'+new T.Color(a).lerp(new T.Color(b),t).getHexString();
const lum=c=>{const k=new T.Color(c);return k.r*.3+k.g*.6+k.b*.1};
const LIV={
  none:{n:'None'},
  stripes:{n:'Twin stripes',top(c,w,h,s){c.fillStyle=s.accent;for(const y of [.375,.535])c.fillRect(0,h*y,w,h*.09);c.fillRect(0,h*.355,w,h*.008);c.fillRect(0,h*.637,w,h*.008)},side(c,w,h,s){c.fillStyle=s.accent;c.fillRect(w*.2,h*.8,w*.6,h*.03);c.fillRect(w*.2,h*.845,w*.6,h*.012)},text:[['VELOCE',.5,.735,.075]]},
  gt:{n:'GT racer',num:1,top(c,w,h,s){poly(c,[[w*.62,0],[w*.74,0],[w*.9,h*.5],[w*.74,h],[w*.62,h],[w*.78,h*.5]],s.accent);poly(c,[[0,0],[w*.2,0],[w*.3,h*.5],[w*.2,h],[0,h]],s.accent);c.fillStyle='#fff';c.fillRect(w*.42,h*.3,w*.1,h*.4)},
    side(c,w,h,s){poly(c,[[0,h],[0,h*.15],[w*.2,h*.15],[w*.34,h]],s.accent);poly(c,[[w*.36,h],[w*.23,h*.15],[w*.255,h*.15],[w*.39,h]],'#ffffff');poly(c,[[w*.62,h],[w*.75,h*.3],[w*.8,h*.3],[w*.67,h]],s.accent)},text:[['NOTTE',.17,.74,.12],['AZZURRA',.8,.86,.07]]},
  endurance:{n:'Endurance',num:1,top(c,w,h,s){for(let i=0;i<7;i++){c.fillStyle=mix(s.accent,'#ffffff',i/7);c.fillRect(w*(.03+i*.028),0,w*.019,h)}c.fillStyle=s.accent;c.fillRect(w*.72,0,w*.05,h);c.fillStyle='#fff';c.fillRect(w*.78,0,w*.015,h)},
    side(c,w,h,s){for(let i=0;i<9;i++){const x=w*(.04+i*.032);poly(c,[[x,h],[x+w*.12,h*.1],[x+w*.142,h*.1],[x+w*.022,h]],mix(s.accent,'#ffffff',i/9))}c.fillStyle=s.accent;c.fillRect(w*.4,h*.86,w*.45,h*.05)},text:[['KAIDO OIL',.66,.8,.085]]},
  shards:{n:'Shards',top(c,w,h,s){noise=77;for(let i=0;i<46;i++){const x=rnd()*w,y=rnd()*h,l=w*(.05+rnd()*.2),k=h*(.03+rnd()*.13);poly(c,[[x,y],[x+l,y+k*.4],[x+l*.3,y+k]],[s.accent,mix(s.accent,'#000',.55),mix(s.accent,'#fff',.35),'#0c0d11'][i%4])}},
    side(c,w,h,s){noise=191;for(let i=0;i<54;i++){const x=rnd()*w*.95,t=1-x/w,y=h*(.25+rnd()*.7),l=w*(.06+rnd()*.24)*(.3+t),k=h*(.05+rnd()*.24);poly(c,[[x,y],[x+l,y-k*.55],[x+l*.45,y+k*.3]],[s.accent,mix(s.accent,'#000',.55),mix(s.accent,'#fff',.35),'#0c0d11'][i%4])}}},
  hexcamo:{n:'Hex camo',both(c,w,h,s){noise=5;const r=w*.0135;for(let j=-1;j*r*1.5<h+r;j++)for(let i=-1;i*r*1.732<w+r;i++){const x=(i+(j&1)/2)*r*1.732,y=j*r*1.5;const f=Math.sin(x*.011+j*.13)+Math.sin(y*.017-x*.006)+rnd()*.9;if(f<.35)continue;c.fillStyle=f>1.7?s.accent:f>1.05?mix(s.accent,s.color,.45):mix(s.color,'#000',.5);c.beginPath();for(let a=0;a<6;a++){const q=a*Math.PI/3+Math.PI/6;c.lineTo(x+Math.cos(q)*r*.94,y+Math.sin(q)*r*.94)}c.fill()}}},
  kaido:{n:'Kaido 峠',num:0,top(c,w,h,s){c.save();c.translate(w*.8,h*.5);c.beginPath();c.arc(0,0,h*.24,0,7);c.fillStyle=s.accent;c.fill();c.restore();petals(c,w,h,s,60,3)},
    side(c,w,h,s){const g=c.createLinearGradient(0,0,w*.7,0);g.addColorStop(0,'#0a0a0d');g.addColorStop(.55,'#0a0a0dcc');g.addColorStop(1,'#0a0a0d00');poly(c,[[0,h],[0,h*.2],[w*.45,h*.42],[w*.85,h]],g);petals(c,w*.75,h,s,70,9)},text:[['峠最速',.34,.76,.24,'"Hiragino Mincho ProN","Noto Serif CJK JP",serif']]},
  riviera:{n:'Riviera',top(c,w,h,s){[s.accent,mix(s.accent,'#ffc400',.55),'#1f6f8b'].forEach((k,i)=>{c.fillStyle=k;c.fillRect(0,h*(.36+i*.1),w,h*.082)})},side(c,w,h,s){[s.accent,mix(s.accent,'#ffc400',.55),'#1f6f8b'].forEach((k,i)=>{c.fillStyle=k;c.fillRect(0,h*(.62+i*.065),w,h*.05)})}},
  topo:{n:'Contour',both(c,w,h,s){c.strokeStyle=s.accent;c.lineWidth=w*.0016;const f=(x,y)=>Math.sin(x*3.1+y*1.7)+Math.sin(y*5.3-x*2.2+1)+Math.sin(x*6.7+y*3.9)*.45;const n=230,m=Math.round(n*h/w);for(let L=-2.2;L<2.3;L+=.19){c.beginPath();for(let i=0;i<n;i++)for(let j=0;j<m;j++){const X=i/n*4,Y=j/n*4,d=4/n;const a=f(X,Y)-L,b=f(X+d,Y)-L,e=f(X+d,Y+d)-L,g=f(X,Y+d)-L;const p=[];if(a*b<0)p.push([i+a/(a-b),j]);if(b*e<0)p.push([i+1,j+b/(b-e)]);if(g*e<0)p.push([i+g/(g-e),j+1]);if(a*g<0)p.push([i,j+a/(a-g)]);if(p.length>1){c.moveTo(p[0][0]/n*w,p[0][1]/n*w);c.lineTo(p[1][0]/n*w,p[1][1]/n*w)}}c.stroke()}}},
  fade:{n:'Pixel fade',num:1,both(c,w,h,s){noise=31;const q=w/110;for(let i=0;i<110;i++)for(let j=0;j*q<h;j++){if(rnd()>1.15-i/62)c.clearRect(0,0,0,0);else{c.fillStyle=rnd()<.18?mix(s.accent,'#fff',.3):s.accent;c.fillRect(i*q,j*q,q+1,q+1)}}}},
  duo:{n:'Two-tone',both(c,w,h,s,P){if(P==='top'){c.fillStyle=s.accent;c.fillRect(0,0,w*.68,h)}else{poly(c,[[0,0],[w*.7,0],[w*.7,h*.38],[w*.64,h*.5],[0,h*.56]],s.accent);c.strokeStyle='#ffffff88';c.lineWidth=h*.012;c.beginPath();c.moveTo(0,h*.575);c.lineTo(w*.645,h*.515);c.lineTo(w*.71,h*.39);c.stroke()}}},
  splash:{n:'Splatter',both(c,w,h,s){noise=1234;for(let i=0;i<190;i++){const t=rnd(),x=w*t*t*.95,y=rnd()*h,r=h*(.008+Math.pow(rnd(),5)*.17);c.fillStyle=i%5?s.accent:mix(s.accent,'#fff',.4);c.beginPath();c.arc(x,y,r,0,7);c.fill();for(let k=0;k<5;k++){const a=rnd()*7,d=r*(1.1+rnd()*1.6);c.beginPath();c.arc(x+Math.cos(a)*d,y+Math.sin(a)*d,r*.16*rnd(),0,7);c.fill()}}}},
};
function petals(c,w,h,s,n,seed){noise=seed;for(let i=0;i<n;i++){const x=rnd()*w,y=rnd()*h,r=h*(.014+rnd()*.03);c.save();c.translate(x,y);c.rotate(rnd()*7);c.fillStyle=i%3?'#ffb7cf':'#ffe3ec';c.beginPath();c.ellipse(0,0,r,r*.5,0,0,7);c.fill();c.restore()}}
export const LIVERIES=Object.entries(LIV).map(([id,l])=>({id,name:l.n,num:l.num!==undefined}));
const store=new Map();
export function liveryTexture(spec){
  const L=LIV[spec.livery];if(!L||spec.livery==='none')return null;const key=[spec.livery,spec.accent,spec.color,spec.num].join();
  if(store.has(key))return store.get(key);
  const cv=document.createElement('canvas');cv.width=W;cv.height=H;const c=cv.getContext('2d');
  // canvas y=0 is v=1 with flipY. top panel: v .6-1 => y 0..TP ; left v .3-.6 => TP..TP+S ; right => TP+S..H
  const panel=(y,h,fn)=>{c.save();c.beginPath();c.rect(0,y,W,h);c.clip();c.translate(0,y);fn();c.restore()};
  panel(0,TP,()=>(L.top||L.both).call(L,c,W,TP,spec,'top'));
  for(const k of [0,1])panel(TP+S*k,S,()=>{(L.side||L.both).call(L,c,W,S,spec,'side')});
  const text=(k,t,x,y,size,font,col)=>{c.save();c.translate(W*x,TP+S*(k+y));if(k===0)c.scale(-1,1);/* left side seen with nose at left */c.scale(.45*(W/S)*.5,1);c.fillStyle=col;c.textAlign='center';c.textBaseline='middle';c.font=`italic 900 ${S*size*1.05}px ${font||'"Arial Black",Arial,sans-serif'}`;c.fillText(t,0,0);c.restore()};
  const ink=lum(spec.color)>.35?'#0c0d10':'#ffffff';
  for(const k of [0,1]){for(const [t,x,y,s,f] of L.text||[])text(k,t,x,y,s,f,ink);
    if(L.num!==undefined){const n=String(spec.num??7);c.save();c.translate(W*.52,TP+S*(k+.63));if(k===0)c.scale(-1,1);c.fillStyle='#fff';c.beginPath();c.ellipse(0,0,W*.062,S*.215,0,0,7);c.fill();c.scale(W/S*.225,1);c.fillStyle='#0c0d10';c.textAlign='center';c.textBaseline='middle';c.font=`900 ${S*.3}px "Arial Black",Arial,sans-serif`;c.fillText(n,0,S*.015);c.restore()}}
  if(L.num!==undefined){c.save();c.translate(W*.8,TP*.5);c.rotate(Math.PI/2);c.fillStyle='#fff';c.beginPath();c.ellipse(0,0,TP*.15,W*.058,0,0,7);c.fill();c.fillStyle='#0c0d10';c.textAlign='center';c.textBaseline='middle';c.font=`900 ${W*.075}px "Arial Black",Arial,sans-serif`;c.fillText(String(spec.num??7),0,W*.004);c.restore()}
  const t=new T.CanvasTexture(cv);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;
  if(store.size>14){const k=store.keys().next().value;store.get(k).dispose();store.delete(k)}store.set(key,t);return t}
