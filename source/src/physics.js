// Player dynamics: grip-limited steering with a handbrake slide and damage. Nothing brakes or steers for you unless autopilot is on. Rivals run on track coordinates.
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),TAU=Math.PI*2;const wrap=a=>{a=(a+Math.PI)%TAU;return (a<0?a+TAU:a)-Math.PI};
export const GEARS=[3.4,2.35,1.75,1.36,1.09,.89,.74];
// Pull available to each car: strong off the line, tapering with speed.
export const pull=spec=>({cap:3.9+spec.hp/1020*1.9,K:78+spec.hp*.075,top:spec.top/3.6*.8});
export class Player{
  constructor(tr,spec,wet){this.tr=tr;this.spec=spec;this.wet=wet;this.A=18.4*spec.grip*(wet?.92:1);this.eng=pull(spec);this.assist=0;this.dmg=0;this.impacts=[];this.m=spec.mass;this.stun=0;this.reset(0,0)}
  reset(s,l){const a=this.tr.at(s);this.x=a.x-a.tz*l;this.z=a.z+a.tx*l;this.y=a.y;this.yaw=Math.atan2(a.tx,a.tz);this.u=0;this.v=0;this.r=0;this.vx=0;this.vz=0;this.stun=0;this.rv=0;this.pv=0;this.st=0;this.steer=0;this.i=this.tr.nearest(this.x,this.z);this.pr=this.tr.project(this.x,this.z,this.i);this.gear=0;this.rpm=this.spec.idle;this.th=0;this.br=0;this.slip=0;this.ax=0;this.ay=0;this.roll=0;this.pitch=0;this.hit=0;this.shift=0;this.spin=0;this.lap=0;this.ls=this.pr.s;this.drift=0;this.scrape=0;this.slope=0}
  step(inp,dt){const T=this.tr,S=this.spec,E=this.eng;const pr=this.pr=T.project(this.x,this.z,this.i);this.i=pr.i;const sp=Math.abs(this.u);let th=inp.th,br=inp.br,st=inp.st;
    const A=this.A*(1+.28*Math.min(1,sp/70));                 // lateral grip, m/s2, with downforce
    const kmax=Math.min(1/4.6,A*(1+.18*this.br*Math.min(1,Math.abs(this.st)))/Math.max(30,sp*sp));           // tightest arc the tyres will hold at this speed
    // autopilot only: follows the racing line and brakes for bends
    if(this.assist===2){const la=Math.max(7,sp*.5),q=T.at(pr.s+la),l=cl(q.line*.82+st*3.4,-T.hw+1.5,T.hw-1.5);const X=q.x-q.tz*l-this.x,Z=q.z+q.tx*l-this.z,e=wrap(Math.atan2(X,Z)-this.yaw);st=cl(-2*Math.sin(e)/Math.hypot(X,Z)/kmax*1.08,-1,1)}
    if(this.assist===2&&!inp.free){const m=.86;let vm=1e3;for(let q=2;q<150;q+=6)vm=Math.min(vm,Math.sqrt((T.at(pr.s+q).v*m)**2+2*8.4*q));if(sp>vm){th=0;br=Math.max(br,cl((sp-vm)*.4,0,1))}}
    this.th+=cl(th-this.th,-7*dt,2.6*dt);this.br+=cl(br-this.br,-10*dt,6*dt);
    // key presses become smooth wheel movement; the wheel returns faster than it winds on
    const back=st===0||Math.sign(st)!==Math.sign(this.st);this.st+=cl(st-this.st,-1,1)*Math.min(1,dt*(this.assist===2?14:back?13:8.2));
    const want=cl(this.st,-1,1)*kmax;
    const hb=inp.hb&&sp>5;this.drift+=((hb?1:0)-this.drift)*Math.min(1,dt*(hb?7:2.4));const D=this.drift;
    const rt=this.u*want*(1+(sp<15?1.5:.6)*D);this.stun=Math.max(0,this.stun-dt*(.75+this.stun*.5));const G=1-.9*Math.min(1,this.stun);this.r+=(rt-this.r)*Math.min(1,dt*(11-5*D)*G);this.yaw=wrap(this.yaw-this.r*dt);
    // the body carries a little sideways; the handbrake lets go of it
    this.v+=-this.u*this.r*dt*(.075+.8*D);this.v*=Math.exp(-dt*(7.5-6*D)*(.22+.78*G));this.v=cl(this.v,-sp*.62,sp*.62);
    let fx=0;const rev=this.u<.7&&br>.5&&th<.1;if(rev)this.br=0;const f=Math.max(0,1-Math.pow(sp/(E.top*(1-.3*this.dmg)),3));if(this.th>0)fx+=(1-.42*this.dmg)*Math.min(E.cap,E.K/Math.max(4,sp)*2.0)*f*this.th*(this.shift>0?.35:1);if(this.br>0&&!rev)fx-=Math.sign(this.u)*Math.min(Math.abs(this.u)/dt,(this.wet?9.4:10.8)*this.br);if(rev&&this.u>-11)fx-=4.6;
    if(this.th<.05&&sp>.5)fx-=Math.sign(this.u)*(.18+sp*sp*.00022);fx-=Math.sign(this.u)*D*2.6;
    this.u+=(fx-Math.sin(Math.atan(pr.slope))*6)*dt;if(this.th<.05&&!rev&&Math.abs(this.u)<.35)this.u=0;const ay=this.u*this.r;
    const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);this.vx=sy*this.u-cy*this.v;this.vz=cy*this.u+sy*this.v;this.x+=this.vx*dt;this.z+=this.vz*dt;
    this.ax+=(fx-this.ax)*Math.min(1,dt*8);this.ay+=(ay-this.ay)*Math.min(1,dt*8);this.steer=cl(want*2.62+(-this.v/Math.max(8,sp))*D,-.5,.5);
    const use=Math.abs(ay)/A;this.slip=Math.max(D>.15&&sp>6?.13+D*.3:0,use>.93?.13+(use-.93)*.8:0,this.br>.95&&sp>16?.16:0,this.th>.9&&sp<7&&sp>.5?.16:0);
    this.w=-this.r;const wh=walls(this,dt);if(wh){this.fromWorld();if(wh.j>.9)this.stun=Math.max(this.stun,Math.min(.7,wh.j*.05));if(wh.j>1.2)this.hit=Math.max(this.hit,wh.j);this.scrape=.1}
    const q=T.project(this.x,this.z,this.i);
    this.scrape=Math.max(0,this.scrape-dt);
    const rp=g=>S.red*.985*sp/E.top*GEARS[g]/GEARS[6];this.shift=Math.max(0,this.shift-dt);let rpm=rp(this.gear);if(this.shift<=0){if(rpm>S.red*.965&&this.gear<6&&this.th>.3){this.gear++;this.shift=.16}else if(this.gear>0&&rpm<S.red*(this.th>.6?.58:.42)){this.gear--;this.shift=.09}}rpm=rp(this.gear);const spin=sp<9&&this.th>.4?S.red*.5*(1-sp/9):0;this.rpm+=(Math.max(S.idle,rpm,spin)-this.rpm)*Math.min(1,dt*(this.shift>0?20:14));
    this.y=q.y;this.rv+=((cl(-this.ay*.0058,-.075,.075)-this.roll)*95-this.rv*11)*dt;this.roll=cl(this.roll+this.rv*dt,-.16,.16);this.pv+=((cl(-this.ax*.0046,-.045,.045)-this.pitch)*95-this.pv*11)*dt;this.pitch=cl(this.pitch+this.pv*dt,-.11,.11);this.spin+=this.u*dt;
    if(T.loop){const ds=q.s-this.ls;if(ds<-T.len/2)this.lap++;else if(ds>T.len/2)this.lap--}this.ls=q.s;this.pr=q;this.slope=q.slope}
  fromWorld(){const s=Math.sin(this.yaw),c=Math.cos(this.yaw);this.u=this.vx*s+this.vz*c;this.v=-this.vx*c+this.vz*s;this.r=-this.w}
  // record a blow arriving from world direction (dx,dz) pointing out of the car
  hurt(j,dx,dz){if(j<1.2)return;const s=Math.sin(this.yaw),c=Math.cos(this.yaw);this.dmg=Math.min(1,this.dmg+Math.max(0,j-1.5)*.013);this.impacts.push([dx*c-dz*s,dx*s+dz*c,j])}
  get dist(){return this.lap*this.tr.len+this.pr.s}
}
export class Rival{
  constructor(tr,spec,skill,i){Object.assign(this,{tr,spec,skill,i});this.eng=pull(spec);this.m=spec.mass;this.top=this.eng.top;this.off=(((i*7919)%100)/100-.5)*1.6;this.th=0;this.br=0;this.spin=0;this.clear()}
  clear(){this.roll=0;this.pitch=0;this.rv=0;this.pv=0;this.dmg=0;this.impacts=[];this.loose=0;this.yo=0;this.w=0;this.vx=0;this.vz=0;this.lost=0;this.steer=0}
  place(s,l){this.clear();this.s=s;this.l=l;this.vl=0;this.u=0;this.lap=0;this.dist=s;this.pose()}
  // what the driver wants: a speed and a lateral position
  aim(all,rub,go){const T=this.tr;let vt=1e3;for(let q=0;q<110;q+=7)vt=Math.min(vt,Math.sqrt((T.at(this.s+q).v*this.skill)**2+2*7.6*q));vt=Math.min(vt,this.top*(1-.4*this.dmg))*rub;let lt=T.at(this.s+Math.max(8,this.u*.5)).line*.92+this.off*.5;
    for(const o of all){if(o===this)continue;let ds=o.dist-this.dist;if(T.loop&&Math.abs(ds)>T.len/2)ds-=Math.round(ds/T.len)*T.len;if(ds>0&&ds<7+Math.max(0,this.u-o.u)*1.9+this.u*.14){const dl=o.l-lt;if(Math.abs(dl)<2.5){const room=T.hw-1.15,sd=o.l+2.6>room?-1:o.l-2.6<-room?1:Math.sign(this.l-o.l)||1;lt=o.l+sd*2.65;if(Math.abs(o.l-this.l)<2.15)vt=Math.min(vt,Math.sqrt(Math.max(0,o.u)**2+2*7*Math.max(0,ds-5.4)))}}else if(Math.abs(ds)<5&&Math.abs(o.l-this.l)<2.35)lt=this.l+Math.sign(this.l-o.l||1)*1.3}
    lt=Math.max(-T.hw+1.15,Math.min(T.hw-1.15,lt));if(!go)vt=0;if(!T.loop&&this.s>T.len-60)vt=Math.min(vt,Math.max(0,(T.len-14-this.i*5-this.s)*.7));return [vt,lt]}
  step(dt,all,pl,rub,go){const T=this.tr,a=T.at(this.s),[vt,lt]=this.aim(all,rub,go);const E=this.eng,pw=Math.min(E.cap,E.K/Math.max(4,this.u)*2)*Math.max(0,1-Math.pow(Math.max(0,this.u)/this.top,3))*(1-.4*this.dmg);
    if(this.loose>0){this.slide(dt,vt,lt,pw);return}
    const e=vt-this.u,ac=e>0?Math.min(pw,e*3):Math.max(-10.5,e*3.2);this.u=Math.max(0,this.u+ac*dt);this.th=ac>0?1:0;this.br=ac<-2.5?1:0;
    const ml=Math.min(3.6,this.u*.16);const vv=Math.max(-ml,Math.min(ml,(lt-this.l)*1.5));this.vl+=(vv-this.vl)*Math.min(1,dt*3.2);this.l+=this.vl*dt;this.l=Math.max(-T.hw+.95,Math.min(T.hw-.95,this.l));
    const ds=this.u*dt/Math.max(.4,1-this.l*a.k*-1);this.s+=ds;this.dist+=ds;if(T.loop&&this.s>=T.len)this.s-=T.len;this.spin+=this.u*dt;this.yo*=Math.exp(-dt*3.5);this.sway(dt,-a.k*this.u*this.u*.0045,-ac*.0035);this.rpm=this.spec.idle+(this.spec.red-this.spec.idle)*((this.u/this.top*6.2)%1*.4+.55);const y0=this.yaw;this.pose();if(this.yaw0!==undefined)this.w=wrap(this.yaw-y0)/dt}
  sway(dt,r,p){this.rv+=((cl(r,-.05,.05)-this.roll)*95-this.rv*11)*dt;this.roll=cl(this.roll+this.rv*dt,-.16,.16);this.pv+=((cl(p,-.045,.045)-this.pitch)*95-this.pv*11)*dt;this.pitch=cl(this.pitch+this.pv*dt,-.11,.11)}
  // knocked off line: a free body on four tyres until the driver has gathered it up
  slide(dt,vt,lt,pw){const T=this.tr;this.loose+=dt;const s=Math.sin(this.yaw),c=Math.cos(this.yaw);let u=this.vx*s+this.vz*c,v=this.vx*c-this.vz*s;const a=T.at(this.s),la=Math.max(6,Math.abs(u)*.55),q=T.at(this.s+la);const X=q.x-q.tz*lt-this.x,Z=q.z+q.tx*lt-this.z,err=wrap(Math.atan2(X,Z)-this.yaw);
    const beta=Math.abs(u)>2?Math.atan2(v,Math.abs(u)):0;let de=cl(err*1.1-this.w*.12,-.55,.55),fx=0;const bad=Math.abs(err)>.7;
    if(bad&&Math.abs(u)<4){/* turned round: three-point it back */fx=(Math.floor(this.loose/1.5)%2?-1:1)*4;de=(fx>0?1:-1)*Math.sign(err)*.55}else if(bad||Math.abs(beta)>.35)fx=-Math.sign(u)*5.5;else fx=u<vt?Math.min(pw,(vt-u)*3):Math.max(-9,(vt-u)*3);this.th=fx>0?1:0;this.br=fx<-2?1:0;
    const mu=9.4,hot=Math.max(.62,1-1.1*Math.exp(-this.loose*1.6)),k=1/(.5+Math.abs(u)*.09);const vf=v+this.w*1.32,vr=v-this.w*1.28,cd=Math.cos(de),sd=Math.sin(de);const sf=vf*cd-u*sd,Ff=-mu*.5*Math.tanh(sf*k),Fr=-mu*.5*hot*Math.tanh(vr*k);
    const ay=Ff*cd+Fr,ax=fx-Ff*sd;this.w+=(Ff*cd*1.32-Fr*1.28)/1.95*dt;u+=ax*dt;v+=ay*dt;this.vx=u*s+v*c;this.vz=u*c-v*s;this.x+=this.vx*dt;this.z+=this.vz*dt;this.yaw=wrap(this.yaw+this.w*dt);walls(this,dt);
    const p=T.project(this.x,this.z,this.h??-1);this.h=p.i;let ds=p.s-this.s;if(T.loop&&Math.abs(ds)>T.len/2)ds-=Math.round(ds/T.len)*T.len;if(Math.abs(ds)<30)this.dist+=ds;this.s=p.s;this.l=p.l;this.y=p.y;this.slope=p.slope;this.u=u;this.spin+=u*dt;this.steer=-de;this.sway(dt,-ay*.0058*-1,-ax*.0035);this.rpm=this.spec.red*.6;
    const h=wrap(this.yaw-Math.atan2(p.tx,p.tz));if(this.loose>.45&&Math.abs(h)<.16&&Math.abs(v)<.7&&Math.abs(this.w-(-p.k*u))<.35&&u>1&&Math.abs(p.l)<T.hw-.9){this.loose=0;this.vl=cl(this.vx*-p.tz+this.vz*p.tx,-3,3);this.u=u;const yr=Math.atan2(p.tx,p.tz)-Math.atan2(this.vl,Math.max(8,u));this.yo=wrap(this.yaw-yr);this.pose()}}
  free(){if(!this.loose){this.loose=.001;this.h=this.tr.nearest(this.x,this.z)}}
  hurt(j,dx,dz){if(j<1.2)return;const s=Math.sin(this.yaw),c=Math.cos(this.yaw);this.dmg=Math.min(1,this.dmg+Math.max(0,j-1.8)*.016);this.impacts.push([dx*c-dz*s,dx*s+dz*c,j])}
  pose(){const a=this.tr.at(this.s);this.x=a.x-a.tz*this.l;this.z=a.z+a.tx*this.l;this.y=a.y;this.slope=a.slope;this.steer=a.k*2.6+(this.vl/Math.max(6,this.u))*.8;this.yaw=wrap(Math.atan2(a.tx,a.tz)-Math.atan2(this.vl,Math.max(8,this.u))+this.yo);this.yaw0=1;this.vx=a.tx*this.u-a.tz*this.vl;this.vz=a.tz*this.u+a.tx*this.vl}
}
// ---- rigid contact. Bodies are boxes HX by HZ (half sizes) with mass m and yaw rate w.
const HX=.94,HZ=2.22,IN=(4*HX*HX+4*HZ*HZ)/12;
const corners=b=>{const s=Math.sin(b.yaw),c=Math.cos(b.yaw);return [[HX,HZ],[-HX,HZ],[HX,-HZ],[-HX,-HZ]].map(([x,z])=>[x*c+z*s,-x*s+z*c])};
// impulse on b at arm (rx,rz) along (nx,nz), with sliding friction; o is null for a wall
function strike(b,o,rx,rz,ox,oz,nx,nz,e,mu){const vb=[b.vx+b.w*rz,b.vz-b.w*rx],vo=o?[o.vx+o.w*oz,o.vz-o.w*ox]:[0,0];const rvx=vb[0]-vo[0],rvz=vb[1]-vo[1],vn=rvx*nx+rvz*nz;if(vn>=0)return 0;const tx=-nz,tz=nx,vt=rvx*tx+rvz*tz;const inv=(b,rx,rz,dx,dz)=>{const q=rz*dx-rx*dz;return 1/b.m+q*q/(b.m*IN)};
  const jn=-(1+e)*vn/(inv(b,rx,rz,nx,nz)+(o?inv(o,ox,oz,nx,nz):0));let jt=-vt/(inv(b,rx,rz,tx,tz)+(o?inv(o,ox,oz,tx,tz):0));jt=cl(jt,-mu*jn,mu*jn);const X=nx*jn+tx*jt,Z=nz*jn+tz*jt;b.vx+=X/b.m;b.vz+=Z/b.m;b.w+=(rz*X-rx*Z)/(b.m*IN);if(o){o.vx-=X/o.m;o.vz-=Z/o.m;o.w-=(oz*X-ox*Z)/(o.m*IN)}return -vn}
const jolt=(b,wx,wz,j)=>{const s=Math.sin(b.yaw),c=Math.cos(b.yaw),k=Math.min(1.5,j*.11);b.rv+=(wx*c-wz*s)*k;b.pv+=-(wx*s+wz*c)*k*.6};
export function walls(b,dt){const T=b.tr,q=T.project(b.x,b.z,b.h??b.i??-1),lim=T.hw+.93;if(Math.abs(q.l)<lim-2.45)return null;let hit=null;const C=corners(b);const px=-q.tz,pz=q.tx;let ex=0,worst=null;for(const [rx,rz] of C){const l=q.l+rx*px+rz*pz,o=Math.abs(l)-lim;if(o>0){const sg=Math.sign(l);if(o>ex){ex=o;worst=[rx,rz,sg]}}}if(!worst)return null;const sg=worst[2],nx=-px*sg,nz=-pz*sg;b.x+=nx*ex;b.z+=nz*ex;let j=0;for(const [rx,rz] of C)if(Math.abs(q.l+rx*px+rz*pz)>lim-.012)j=Math.max(j,strike(b,null,rx,rz,0,0,nx,nz,.12,.16));if(j>1.2){b.hurt(j,-nx,-nz);jolt(b,nx,nz,j)}return {j}}
// two cars: separating-axis test, then one impulse at the point where they touch
export function contact(p,o){const dx=o.x-p.x,dz=o.z-p.z;if(dx*dx+dz*dz>24)return 0;let best=1e9,n=null;for(const b of [p,o]){const s=Math.sin(b.yaw),c=Math.cos(b.yaw);for(const [ax,az] of [[c,-s],[s,c]]){let ra=0,rb=0;for(const [q,k] of [[p,0],[o,1]]){const S=Math.sin(q.yaw),K=Math.cos(q.yaw),r=Math.abs(K*ax-S*az)*HX+Math.abs(S*ax+K*az)*HZ;if(k)rb=r;else ra=r}const d=dx*ax+dz*az,pen=ra+rb-Math.abs(d);if(pen<=0)return 0;if(pen<best){best=pen;n=d>0?[-ax,-az]:[ax,az]}}}
  const [nx,nz]=n;/* n points from o to p */const inside=(b,x,z)=>{const s=Math.sin(b.yaw),c=Math.cos(b.yaw),X=x-b.x,Z=z-b.z;return Math.abs(X*c-Z*s)<HX+.03&&Math.abs(X*s+Z*c)<HZ+.03};let cx=0,cz=0,k=0;for(const [a,b] of [[p,o],[o,p]])for(const [x,z] of corners(a))if(inside(b,a.x+x,a.z+z)){cx+=a.x+x;cz+=a.z+z;k++}if(k){cx/=k;cz/=k}else{cx=(p.x+o.x)/2;cz=(p.z+o.z)/2}
  const mt=p.m+o.m;p.x+=nx*best*o.m/mt;p.z+=nz*best*o.m/mt;const ox0=o.x,oz0=o.z;if(o.loose){o.x-=nx*best*p.m/mt;o.z-=nz*best*p.m/mt}else if(o.tr){const c=o.tr.at(o.s);o.l+=-(nx*-c.tz+nz*c.tx)*best*p.m/mt}
  if(p.r!==undefined)p.w=-p.r;const v0=[o.vx,o.vz,o.w],q0=[p.vx,p.vz,p.w];const j=strike(p,o,cx-p.x,cz-p.z,cx-o.x,cz-o.z,nx,nz,.16,.28);if(!j){return 0}
  const dv=Math.hypot(o.vx-v0[0],o.vz-v0[1]),dw=Math.abs(o.w-v0[2]),dp=Math.hypot(p.vx-q0[0],p.vz-q0[1]),dq=Math.abs(p.w-q0[2]);
  if(o.loose||dv>.9||dw>.22)o.free?.();else{const c=o.tr.at(o.s);o.u=Math.max(0,o.vx*c.tx+o.vz*c.tz);o.vl=cl(o.vx*-c.tz+o.vz*c.tx,-3,3)}
  if(p.fromWorld){p.fromWorld();p.stun=Math.max(p.stun,Math.min(1,dp*.1+dq*.35));if(j>.8)p.hit=Math.max(p.hit,j*.8);p.scrape=Math.max(p.scrape,.08)}else if(dp>.9||dq>.22)p.free();
  if(j>1){p.hurt(j,-nx,-nz);o.hurt(j,nx,nz);jolt(p,nx,nz,j);jolt(o,-nx,-nz,j)}return j}
