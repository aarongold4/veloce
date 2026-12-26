// Engine sound from first principles: every cylinder fires a pressure pulse into its bank's exhaust pipe, the pipe rings, and the silencer rounds it off.
// Loops are rendered at several engine speeds, on and off the throttle, and blended while driving.
export const MOTORS={
  falco:{fire:[0,72,144,216,288,360,432,504,576,648],bank:[0,1,0,1,0,1,0,1,0,1],red:8850,len:[.92,.98],r:.60,peaks:[[240,1.1,4],[980,1.3,5],[2300,1.6,3]],lp:[1500,6800],vary:.10,rasp:.30,sub:.10,pop:.8},
  hyper:{fire:[0,72,144,216,288,360,432,504,576,648],bank:[0,1,0,1,0,1,0,1,0,1],red:9000,len:[1.05,1.16],r:.58,peaks:[[190,1.1,5],[760,1.3,4],[1900,1.5,2]],lp:[1300,5600],vary:.09,rasp:.24,sub:.14,pop:.6},
  strale:{fire:[0,90,180,270,360,450,540,630],bank:[0,1,0,1,0,1,0,1],red:7200,len:[1.35,1.52],r:.62,peaks:[[170,1.1,5],[620,1.4,5],[1500,1.6,3]],lp:[1100,5000],vary:.17,rasp:.30,sub:.20,pop:.7},
  p911:{fire:[0,120,240,360,480,600],bank:[0,1,0,1,0,1],red:7800,len:[1.18,1.42],r:.64,peaks:[[210,1.2,5],[830,1.3,6],[1750,1.6,3]],lp:[1200,5400],vary:.13,rasp:.34,sub:.26,pop:.6},
  gtr:{fire:[0,120,240,360,480,600],bank:[0,1,0,1,0,1],red:7600,len:[1.75,1.95],r:.56,peaks:[[120,1.0,6],[430,1.2,5],[1150,1.5,1]],lp:[850,3600],vary:.15,rasp:.24,sub:.30,pop:1,turbo:1},
  rx7:{fire:[0,180,360,540],bank:[0,1,0,1],red:9200,len:[1.55,1.62],r:.66,peaks:[[160,1.0,4],[560,1.3,6],[1350,1.5,5]],lp:[1300,5200],vary:.24,rasp:.42,sub:.16,pop:1.2,turbo:.9},
  concept:{fire:[0,90,240,330,480,570],bank:[0,1,0,1,0,1],red:11000,len:[1.0,1.08],r:.52,peaks:[[150,1.0,5],[540,1.2,4],[1400,1.5,2]],lp:[900,4200],vary:.10,rasp:.20,sub:.24,pop:.4,turbo:.8,motor:1}};
export const STEPS=[.115,.19,.30,.45,.65,.93];
const rng=s=>()=>{s=(s*1664525+1013904223)>>>0;return s/4294967296};
export function render(m,rpm,load,sr=32000,dur=1.15){const R=rng((rpm*7+load*991)|0),cyc=120/rpm,C=Math.max(4,Math.round(dur/cyc)),L=Math.round(C*cyc*sr),E=[new Float32Array(L),new Float32Array(L)],per=L/C;
  // blowdown lasts about a sixth of a turn, a little shorter on full throttle
  const w=60/rpm*.19*(load>.5?.85:1.15),a=Math.max(1.6,w*.20*sr),N=Math.ceil(a*13),gain=m.fire.map(()=>1+(R()-.5)*m.vary);
  for(let c=0;c<C;c++)m.fire.forEach((f,i)=>{const idle=Math.max(0,1-rpm/m.red/.24),amp=gain[i]*(1+(R()-.5)*(m.vary*.9+idle*.35+(load<.5?.22:0))),t0=(c+f/720+(R()-.5)*(.0016+idle*.004))*per,e=E[m.bank[i]],j0=Math.floor(t0),fr=t0-j0;let nz=0;
    for(let n=1;n<N;n++){const x=(n-fr)/a,p=x*Math.exp(1-x),q=x>1.6?(x-1.6)*.55*Math.exp(1-(x-1.6)*.55)*.42:0;nz+=(R()*2-1-nz)*.55;e[(((j0+n)%L)+L)%L]+=amp*(p-q+nz*p*m.rasp*(load>.5?1:.5))}});
  const out=new Float32Array(L);
  for(let b=0;b<2;b++){const e=E[b],D=Math.round(2*m.len[b]/510*sr),y=new Float32Array(D+1);let k=0,lp=0;const bal=b?.86:1;for(let pass=0;pass<2;pass++)for(let n=0;n<L;n++){const d=y[k];lp+=(d-lp)*.42;const v=e[n]-m.r*lp;y[k]=v;k=(k+1)%D;if(pass)out[n]+=(v+d*.35)*bal}}
  // half-order rumble that gives each layout its beat, then the silencer's own resonances
  if(m.sub)for(let n=0;n<L;n++)out[n]+=m.sub*(Math.sin(n/per*Math.PI*2*m.fire.length/2)*.8+Math.sin(n/per*Math.PI*2+1)*.25)*(load>.5?1:.7);
  const bi=(b0,b1,b2,a1,a2)=>{let x1=0,x2=0,y1=0,y2=0;for(let p=0;p<2;p++)for(let n=0;n<L;n++){const x=p?T[n]:out[n],y=b0*x+b1*x1+b2*x2-a1*y1-a2*y2;x2=x1;x1=x;y2=y1;y1=y;if(p)out[n]=y;else T[n]=out[n]}};const T=new Float32Array(L);
  for(const [f,q,db] of m.peaks){const A=10**(db/40),w0=2*Math.PI*f/sr,al=Math.sin(w0)/2/q,c=Math.cos(w0),a0=1+al/A;bi((1+al*A)/a0,-2*c/a0,(1-al*A)/a0,-2*c/a0,(1-al/A)/a0)}
  const pass=(f,hi)=>{const w0=2*Math.PI*Math.min(f,sr*.45)/sr,al=Math.sin(w0)/1.414,c=Math.cos(w0),a0=1+al;hi?bi((1+c)/2/a0,-(1+c)/a0,(1+c)/2/a0,-2*c/a0,(1-al)/a0):bi((1-c)/2/a0,(1-c)/a0,(1-c)/2/a0,-2*c/a0,(1-al)/a0)};
  // upper harmonics that carry on small speakers
  {const A=10**((load>.5?13:9)/40),w0=2*Math.PI*620/sr,c=Math.cos(w0),al=Math.sin(w0)/2*Math.SQRT2,q=2*Math.sqrt(A)*al,a0=(A+1)-(A-1)*c+q;bi(A*((A+1)+(A-1)*c+q)/a0,-2*A*((A-1)+(A+1)*c)/a0,A*((A+1)+(A-1)*c-q)/a0,2*((A-1)-(A+1)*c)/a0,((A+1)-(A-1)*c-q)/a0)}
  pass(70,true);pass(m.lp[0]+(m.lp[1]-m.lp[0])*(load>.5?.35+.65*rpm/m.red:.12+.2*rpm/m.red));
  let s=0;for(const v of out)s+=v*v;const g=.36/Math.sqrt(s/L);let s2=0;for(let n=0;n<L;n++){out[n]=Math.tanh(out[n]*g*(load>.5?1.9:1.3));s2+=out[n]**2}const g2=.20/Math.sqrt(s2/L);for(let n=0;n<L;n++)out[n]*=g2;return {data:out,rpm:C*120/(L/sr)}}
