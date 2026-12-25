// Track centreline, racing line and spatial lookup.
export class Track{
  constructor(d){this.d=d;this.loop=d.loop;this.hw=d.hw;const n=this.n=d.pts.length;this.step=2;this.x=new Float32Array(n);this.y=new Float32Array(n);this.z=new Float32Array(n);d.pts.forEach((p,i)=>{this.x[i]=p[0];this.y[i]=p[1];this.z[i]=p[2]});
    this.tx=new Float32Array(n);this.tz=new Float32Array(n);this.k=new Float32Array(n);const I=i=>this.loop?(i+n)%n:Math.max(0,Math.min(n-1,i));this.I=I;
    for(let i=0;i<n;i++){const a=I(i-1),b=I(i+1),dx=this.x[b]-this.x[a],dz=this.z[b]-this.z[a],l=Math.hypot(dx,dz)||1;this.tx[i]=dx/l;this.tz[i]=dz/l}
    for(let i=0;i<n;i++){const a=I(i-2),b=I(i+2);const c=this.tx[a]*this.tz[b]-this.tz[a]*this.tx[b];this.k[i]=Math.asin(Math.max(-1,Math.min(1,c)))/((b-a+n)%n||1)/2}
    this.len=(this.loop?n:n-1)*2;this.cell=24;this.grid=new Map();for(let i=0;i<n;i++){const k=this.key(this.x[i],this.z[i]);(this.grid.get(k)||this.grid.set(k,[]).get(k)).push(i)}
    this.racing()}
  key(x,z){return (Math.floor(x/this.cell)+4096)*8192+Math.floor(z/this.cell)+4096}
  // lateral offset l is positive to the driver's right
  racing(){const n=this.n,I=this.I,W=this.hw-1.7;let l=new Float32Array(n);const px=i=>this.x[i]-this.tz[i]*l[i],pz=i=>this.z[i]+this.tx[i]*l[i];
    for(const st of [24,12,6,3,1])for(let it=0;it<260;it++)for(let i=0;i<n;i++){const a=I(i-st),b=I(i+st);if(a===i||b===i)continue;const mx=(px(a)+px(b))/2-this.x[i],mz=(pz(a)+pz(b))/2-this.z[i];const t=-mx*this.tz[i]+mz*this.tx[i];l[i]+=(Math.max(-W,Math.min(W,t))-l[i])*.55}
    this.line=l;const v=this.v=new Float32Array(n);for(let i=0;i<n;i++){const a=I(i-3),b=I(i+3);const x0=px(a),z0=pz(a),x1=px(i),z1=pz(i),x2=px(b),z2=pz(b);const ar=Math.abs((x1-x0)*(z2-z0)-(z1-z0)*(x2-x0)),q=Math.hypot(x1-x0,z1-z0)*Math.hypot(x2-x1,z2-z1)*Math.hypot(x2-x0,z2-z0);const k=q?2*ar/q:0;v[i]=Math.min(92,Math.sqrt(12.2/(k+1e-4)))}
    for(let r=0;r<2;r++)for(let i=n-1;i>=0;i--){if(!this.loop&&i===n-1)continue;v[i]=Math.min(v[i],Math.sqrt(v[I(i+1)]**2+2*8.6*2))}}
  nearest(x,z,h=-1){let best=1e9,bi=0;if(h>=0){for(let k=-14;k<=22;k++){const i=this.I(h+k),d=(this.x[i]-x)**2+(this.z[i]-z)**2;if(d<best){best=d;bi=i}}if(best<900)return bi}
    best=1e12;const c=this.cell;for(let r=1;r<6&&best>1e11;r++)for(let a=-r;a<=r;a++)for(let b=-r;b<=r;b++){const g=this.grid.get(this.key(x+a*c,z+b*c));if(g)for(const i of g){const d=(this.x[i]-x)**2+(this.z[i]-z)**2;if(d<best){best=d;bi=i}}}return bi}
  // height of the road mesh itself at a point: the same triangles that are drawn, highest one wins where a hairpin overlaps
  surface(x,z,h){const i0=this.nearest(x,z,h),w=this.hw+.6;let best=null;const P=(j,l)=>[this.x[j]-this.tz[j]*l,this.z[j]+this.tx[j]*l,this.y[j]];const tri=(a,b,c)=>{const d=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(Math.abs(d)<1e-9)return;const u=((b[1]-c[1])*(x-c[0])+(c[0]-b[0])*(z-c[1]))/d,v=((c[1]-a[1])*(x-c[0])+(a[0]-c[0])*(z-c[1]))/d;if(u<-1e-6||v<-1e-6||u+v>1+1e-6)return;const y=u*a[2]+v*b[2]+(1-u-v)*c[2];if(best===null||y>best)best=y};
    for(let q=-6;q<6;q++){let i=i0+q;if(!this.loop&&(i<0||i>=this.n-1))continue;i=this.I(i);const j=this.I(i+1),a=P(i,-w),b=P(i,w),c=P(j,-w),d=P(j,w);tri(a,b,c);tri(b,d,c)}return best??this.project(x,z,h).y}
  // continuous projection: s along, l lateral, y height, slope
  project(x,z,h){const i=this.nearest(x,z,h),dx=x-this.x[i],dz=z-this.z[i];const a=dx*this.tx[i]+dz*this.tz[i],l=-dx*this.tz[i]+dz*this.tx[i];const s=i*2+a;return {i,s,l,...this.at(s)}}
  at(s){const n=this.n;let f=s/2;if(this.loop)f=((f%n)+n)%n;else f=Math.max(0,Math.min(n-1.001,f));const i=Math.floor(f),j=this.I(i+1),t=f-i,m=(a)=>a[i]+(a[j]-a[i])*t;let tx=m(this.tx),tz=m(this.tz);const q=Math.hypot(tx,tz)||1;return {x:m(this.x),y:m(this.y),z:m(this.z),tx:tx/q,tz:tz/q,k:m(this.k),slope:(this.y[j]-this.y[i])/2,line:m(this.line),v:m(this.v)}}
}
