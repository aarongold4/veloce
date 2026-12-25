// Player dynamics: grip-limited steering with a handbrake slide and damage. Nothing brakes or steers for you unless autopilot is on. Rivals run on track coordinates.
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),TAU=Math.PI*2;const wrap=a=>{a=(a+Math.PI)%TAU;return (a<0?a+TAU:a)-Math.PI};
export const GEARS=[3.4,2.35,1.75,1.36,1.09,.89,.74];
// Pull available to each car: strong off the line, tapering with speed.
export const pull=spec=>({cap:3.9+spec.hp/1020*1.9,K:78+spec.hp*.075,top:spec.top/3.6*.8});
export class Player{
  constructor(tr,spec,wet){this.tr=tr;this.spec=spec;this.wet=wet;this.A=18.4*spec.grip*(wet?.92:1);this.eng=pull(spec);this.assist=0;this.dmg=0;this.impacts=[];this.reset(0,0)}
  reset(s,l){const a=this.tr.at(s);this.x=a.x-a.tz*l;this.z=a.z+a.tx*l;this.y=a.y;this.yaw=Math.atan2(a.tx,a.tz);this.u=0;this.v=0;this.r=0;this.vx=0;this.vz=0;this.st=0;this.steer=0;this.i=this.tr.nearest(this.x,this.z);this.pr=this.tr.project(this.x,this.z,this.i);this.gear=0;this.rpm=this.spec.idle;this.th=0;this.br=0;this.slip=0;this.ax=0;this.ay=0;this.roll=0;this.pitch=0;this.hit=0;this.shift=0;this.spin=0;this.lap=0;this.ls=this.pr.s;this.drift=0;this.scrape=0;this.slope=0}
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
    const rt=this.u*want*(1+(sp<15?1.5:.6)*D);this.r+=(rt-this.r)*Math.min(1,dt*(11-5*D));this.yaw=wrap(this.yaw-this.r*dt);
    // the body carries a little sideways; the handbrake lets go of it
    this.v+=-this.u*this.r*dt*(.075+.8*D);this.v*=Math.exp(-dt*(7.5-6*D));this.v=cl(this.v,-sp*.62,sp*.62);
    let fx=0;const rev=this.u<.7&&br>.5&&th<.1;if(rev)this.br=0;const f=Math.max(0,1-Math.pow(sp/(E.top*(1-.3*this.dmg)),3));if(this.th>0)fx+=(1-.42*this.dmg)*Math.min(E.cap,E.K/Math.max(4,sp)*2.0)*f*this.th*(this.shift>0?.35:1);if(this.br>0&&!rev)fx-=Math.sign(this.u)*Math.min(Math.abs(this.u)/dt,(this.wet?9.4:10.8)*this.br);if(rev&&this.u>-11)fx-=4.6;
    if(this.th<.05&&sp>.5)fx-=Math.sign(this.u)*(.18+sp*sp*.00022);fx-=Math.sign(this.u)*D*2.6;
    this.u+=(fx-Math.sin(Math.atan(pr.slope))*6)*dt;const ay=this.u*this.r;
    const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);this.vx=sy*this.u-cy*this.v;this.vz=cy*this.u+sy*this.v;this.x+=this.vx*dt;this.z+=this.vz*dt;
    this.ax+=(fx-this.ax)*Math.min(1,dt*8);this.ay+=(ay-this.ay)*Math.min(1,dt*8);this.steer=cl(want*2.62+(-this.v/Math.max(8,sp))*D,-.5,.5);
    const use=Math.abs(ay)/A;this.slip=Math.max(D>.15&&sp>6?.13+D*.3:0,use>.93?.13+(use-.93)*.8:0,this.br>.95&&sp>16?.16:0,this.th>.9&&sp<7&&sp>.5?.16:0);
    // walls: the body is a box, so the nose, tail or flank touches depending on which way you point
    const q=T.project(this.x,this.z,this.i),rel=wrap(this.yaw-Math.atan2(q.tx,q.tz)),ext=Math.abs(Math.cos(rel))*.96+Math.abs(Math.sin(rel))*2.2,lim=T.hw+.93-ext;
    if(Math.abs(q.l)>lim){const sg=Math.sign(q.l),ex=Math.abs(q.l)-lim,nx=q.tz*sg,nz=-q.tx*sg;this.x+=nx*ex;this.z+=nz*ex;const vn=this.vx*nx+this.vz*nz;if(vn<0){const vt=this.vx*q.tx+this.vz*q.tz,imp=-vn,f2=vt*(1-Math.min(.35,imp*.02)-dt*.18);this.vx=q.tx*f2+nx*imp*.2;this.vz=q.tz*f2+nz*imp*.2;const s2=Math.sin(this.yaw),c2=Math.cos(this.yaw);this.u=this.vx*s2+this.vz*c2;this.v=(-this.vx*c2+this.vz*s2)*.5;
      // the corner that hit is pushed round; away from the wall you keep full control
      const nose=Math.abs(Math.sin(rel))>.02?Math.sign(Math.sin(rel)*Math.cos(rel)):0;this.yaw=wrap(this.yaw-nose*Math.min(Math.abs(Math.asin(Math.sin(rel))),dt*Math.min(4,Math.max(0,sp-7)*.2)+Math.min(.2,Math.max(0,imp-2)*.012)));this.r*=.6;
      if(imp>1.2){this.hit=Math.max(this.hit,imp);const f=Math.cos(rel)*(-sg),lx=nx*-1,lz=nz*-1;this.hurt(imp,lx,lz)}this.scrape=.12}}
    this.scrape=Math.max(0,this.scrape-dt);
    const rp=g=>S.red*.985*sp/E.top*GEARS[g]/GEARS[6];this.shift=Math.max(0,this.shift-dt);let rpm=rp(this.gear);if(this.shift<=0){if(rpm>S.red*.965&&this.gear<6&&this.th>.3){this.gear++;this.shift=.16}else if(this.gear>0&&rpm<S.red*(this.th>.6?.58:.42)){this.gear--;this.shift=.09}}rpm=rp(this.gear);const spin=sp<9&&this.th>.4?S.red*.5*(1-sp/9):0;this.rpm+=(Math.max(S.idle,rpm,spin)-this.rpm)*Math.min(1,dt*(this.shift>0?20:14));
    this.y=q.y;this.roll+=(cl(-this.ay*.0058,-.075,.075)-this.roll)*Math.min(1,dt*6);this.pitch+=(cl(-this.ax*.0046,-.045,.045)-this.pitch)*Math.min(1,dt*6);this.spin+=this.u*dt;
    if(T.loop){const ds=q.s-this.ls;if(ds<-T.len/2)this.lap++;else if(ds>T.len/2)this.lap--}this.ls=q.s;this.pr=q;this.slope=q.slope}
  // record a blow arriving from world direction (dx,dz) pointing out of the car
  hurt(j,dx,dz){if(j<1.2)return;const s=Math.sin(this.yaw),c=Math.cos(this.yaw);this.dmg=Math.min(1,this.dmg+Math.max(0,j-1.5)*.013);this.impacts.push([dx*c-dz*s,dx*s+dz*c,j])}
  get dist(){return this.lap*this.tr.len+this.pr.s}
}
export class Rival{
  constructor(tr,spec,skill,i){Object.assign(this,{tr,spec,skill,i});this.eng=pull(spec);this.top=this.eng.top;this.off=(((i*7919)%100)/100-.5)*1.6;this.th=0;this.br=0;this.spin=0;this.yo=0;this.roll=0;this.pitch=0;this.bump=0;this.dmg=0;this.wob=0;this.wv=0;this.impacts=[]}
  place(s,l){this.s=s;this.l=l;this.vl=0;this.u=0;this.lap=0;this.dist=s;this.pose()}
  step(dt,all,pl,rub,go){const T=this.tr;const a=T.at(this.s);let vt=1e3;for(let q=0;q<110;q+=7)vt=Math.min(vt,Math.sqrt((T.at(this.s+q).v*this.skill)**2+2*7.6*q));vt=Math.min(vt,this.top*(1-.35*this.dmg))*rub*(1-Math.min(.6,Math.abs(this.wob)));this.wv+=(-this.wob*14-this.wv*3.4)*dt;this.wob+=this.wv*dt;let lt=T.at(this.s+Math.max(8,this.u*.5)).line*.92+this.off*.5;
    // traffic: look for a gap when closing on somebody
    for(const o of all){if(o===this)continue;let ds=o.dist-this.dist;if(T.loop&&Math.abs(ds)>T.len/2)ds-=Math.round(ds/T.len)*T.len;if(ds>0&&ds<6+Math.max(0,this.u-o.u)*1.4+this.u*.12){const dl=o.l-lt;if(Math.abs(dl)<2.3){const sd=o.l>0?-1:1;lt=o.l+sd*2.5;if(ds<5.4&&Math.abs(o.l-this.l)<1.95)vt=Math.min(vt,o.u*.97)}}else if(Math.abs(ds)<4.7&&Math.abs(o.l-this.l)<2.25){lt=this.l+Math.sign(this.l-o.l||1)*1.2}}
    lt=Math.max(-T.hw+1.15,Math.min(T.hw-1.15,lt));if(!go)vt=0;if(!T.loop&&this.s>T.len-60)vt=Math.min(vt,Math.max(0,(T.len-14-this.i*5-this.s)*.7));const acc=Math.min(this.eng.cap,this.eng.K/Math.max(4,this.u)*2)*Math.max(0,1-Math.pow(this.u/this.top,3));const e=vt-this.u;const ac=e>0?Math.min(acc,e*3):Math.max(-10.5,e*3.2);this.u=Math.max(0,this.u+ac*dt);this.th=ac>0?1:0;this.br=ac<-2.5?1:0;
    const ml=Math.min(3.6,this.u*.16);const vv=Math.max(-ml,Math.min(ml,(lt-this.l)*1.5));this.vl+=(vv-this.vl)*Math.min(1,dt*3.2);this.l+=this.vl*dt+this.bump*dt;this.bump*=1-Math.min(1,dt*4);this.l=Math.max(-T.hw+.95,Math.min(T.hw-.95,this.l));
    const ds=this.u*dt/Math.max(.4,1-this.l*a.k*-1);this.s+=ds;this.dist+=ds;if(T.loop&&this.s>=T.len)this.s-=T.len;this.spin+=this.u*dt;this.roll+=(Math.max(-.05,Math.min(.05,-a.k*this.u*this.u*.0045))-this.roll)*Math.min(1,dt*5);this.pitch+=(-ac*.0035-this.pitch)*Math.min(1,dt*6);this.rpm=this.spec.idle+(this.spec.red-this.spec.idle)*((this.u/this.top*6.2)%1*.4+.55);this.pose()}
  pose(){const a=this.tr.at(this.s);this.x=a.x-a.tz*this.l;this.z=a.z+a.tx*this.l;this.y=a.y;this.slope=a.slope;this.steer=a.k*2.6+(this.vl/Math.max(6,this.u))*.8;this.yaw=Math.atan2(a.tx,a.tz)-Math.atan2(this.vl,Math.max(8,this.u))+this.wob}
  hurt(j,dx,dz){if(j<1.2)return;const s=Math.sin(this.yaw),c=Math.cos(this.yaw);this.dmg=Math.min(1,this.dmg+Math.max(0,j-1.5)*.016);this.impacts.push([dx*c-dz*s,dx*s+dz*c,j])}
}
export function contact(p,o){// player against rival, both as two discs
  const T=p.tr;for(const a of [1.15,-1.15])for(const b of [1.15,-1.15]){const x1=p.x+Math.sin(p.yaw)*a,z1=p.z+Math.cos(p.yaw)*a,x2=o.x+Math.sin(o.yaw)*b,z2=o.z+Math.cos(o.yaw)*b;let dx=x1-x2,dz=z1-z2;const d=Math.hypot(dx,dz);if(d>=1.98||d<1e-3)continue;dx/=d;dz/=d;const pen=1.98-d;p.x+=dx*pen*.6;p.z+=dz*pen*.6;const c=T.at(o.s);const ln=-dx*-c.tz-dz*c.tx;o.l+=-(dx*-c.tz+dz*c.tx)*pen*.4;const ovx=c.tx*o.u,ovz=c.tz*o.u;const rel=(p.vx-ovx)*dx+(p.vz-ovz)*dz;if(rel<0){const J=-rel*.66;p.vx+=dx*J;p.vz+=dz*J;const s=Math.sin(p.yaw),k=Math.cos(p.yaw);p.u=p.vx*s+p.vz*k;p.v=-p.vx*k+p.vz*s;const along=dx*c.tx+dz*c.tz;o.u=Math.max(0,o.u-along*J*.75);o.bump-=(dx*-c.tz+dz*c.tx)*J*.6;p.r+=(a>0?1:-1)*(dx*-k+dz*s)*J*.075;if(J>1){p.hit=Math.max(p.hit,J);const lat=dx*-c.tz+dz*c.tx;o.wv+=(b>0?1:-1)*lat*Math.min(3.2,J*.34);p.hurt(J,-dx,-dz);o.hurt(J,dx,dz)}}}}
