// Player dynamics: two-axle slip model with load transfer, plus optional assists. Rivals run on track coordinates.
const cl=(x,a,b)=>Math.max(a,Math.min(b,x)),TAU=Math.PI*2;const wrap=a=>{a=(a+Math.PI)%TAU;return (a<0?a+TAU:a)-Math.PI};
export const GEARS=[3.4,2.35,1.75,1.36,1.09,.89,.74];
export class Player{
  constructor(tr,spec,wet){this.tr=tr;this.spec=spec;this.wet=wet;this.mu=1.42*spec.grip*(wet?.88:1);const top=spec.top/3.6;this.P=spec.hp*745.7*.86/spec.mass;this.drag=this.P/Math.pow(top,3);this.assist=1;this.reset(0,0)}
  reset(s,l){const a=this.tr.at(s);this.x=a.x-a.tz*l;this.z=a.z+a.tx*l;this.y=a.y;this.yaw=Math.atan2(a.tx,a.tz);this.u=0;this.v=0;this.r=0;this.steer=0;this.i=this.tr.nearest(this.x,this.z);this.pr=this.tr.project(this.x,this.z,this.i);this.gear=0;this.rpm=this.spec.idle;this.th=0;this.br=0;this.slip=0;this.ax=0;this.ay=0;this.roll=0;this.pitch=0;this.hit=0;this.shift=0;this.spin=0;this.lap=0;this.ls=this.pr.s}
  step(inp,dt){const T=this.tr,S=this.spec;const pr=this.pr=T.project(this.x,this.z,this.i);this.i=pr.i;const ty=Math.atan2(pr.tx,pr.tz);const sp=Math.abs(this.u);
    let th=inp.th,br=inp.br,st=inp.st;this.th+=cl(th-this.th,-6*dt,4.5*dt);
    // steering
    const maxD=cl(.52-.0125*sp,.055,.52)*(1+Math.min(.5,Math.abs(this.v)/Math.max(8,sp)*2.4));let tgt=st*maxD;
    const ahead=T.at(pr.s+cl(sp*.42,3,26)),kf=ahead.k;const err=wrap(Math.atan2(ahead.tx,ahead.tz)-this.yaw);
    if(this.assist>0&&sp>4){const G=this.assist===2?1:.52;const ltarget=this.assist===2?cl(ahead.line*.75+st*4.2,-T.hw+1.3,T.hw-1.3):pr.l;const latE=this.assist===2?(ltarget-pr.l):0;const want=-kf*2.62*1.06*G+cl(err*.55,-.2,.2)*G*(this.assist===2?1:Math.abs(st)>.1?.35:1)-0;const corr=this.assist===2?-cl(latE*.028,-.14,.14)*cl(18/sp,.3,1):0;
      // yaw angle grows toward +x from +z, so right-hand steering lowers yaw
      tgt=this.assist===2?-(want+corr):tgt*.86-want*(1-Math.abs(st)*.35);
      if(this.assist===2){const la=Math.max(7,sp*.52),q=T.at(pr.s+la),l=cl(q.line*.82+st*3.6,-T.hw+1.5,T.hw-1.5);const X=q.x-q.tz*l-this.x,Z=q.z+q.tx*l-this.z,e=wrap(Math.atan2(X,Z)-this.yaw);tgt=-Math.atan(5.5*Math.sin(e)/Math.hypot(X,Z))*(1.12+sp*.004)}
      if(this.assist===2&&!inp.free){let vmax=1e3;for(let q=0;q<140;q+=6)vmax=Math.min(vmax,Math.sqrt(T.at(pr.s+q).v**2*.77+2*6.8*q));if(sp>vmax){th=0;br=Math.max(br,cl((sp-vmax)*.35,0,1))}}}
    if(this.assist<2){const b=Math.atan2(this.v,Math.max(6,sp));tgt+=b*(this.assist?.55:.28)}
    tgt=cl(tgt,-.55,.55);this.br+=cl(br-this.br,-9*dt,7*dt);this.steer+=cl(tgt-this.steer,-3.4*dt*(1.3-Math.min(1,sp/90)),3.4*dt*(1.3-Math.min(1,sp/90)));
    // body frame: u forward, v to the right, r clockwise (rightward) yaw rate
    const a=1.22,b=1.38,L=a+b,g=9.81,D=this.steer;const down=.0011*this.u*this.u;const N=g+down*g*.12*1;const Nf=N*(b/L)-this.ax*.17,Nr=N*(a/L)+this.ax*.17;const mu=this.mu*(Math.abs(pr.l)>T.hw?.82:1);
    const ug=Math.max(1.5,sp);const af=Math.atan2(this.v+a*this.r,ug)-D*Math.sign(this.u||1),ar=Math.atan2(this.v-b*this.r,ug);const cur=x=>Math.sin(1.42*Math.atan(11*x));
    let fx=0;const rev=this.u<.6&&br>.5&&th<.1;if(this.th>0)fx+=Math.min(this.P/Math.max(5,sp),mu*(S.drive==='AWD'?N*.93:Nr*1.12))*this.th*(this.shift>0?.25:1);if(this.br>0&&!rev)fx-=Math.sign(this.u)*Math.min(Math.abs(this.u)/dt,mu*N*.98*this.br);if(rev&&this.u>-9)fx-=4.5;fx-=this.drag*this.u*Math.abs(this.u)+this.u*.012+(this.th<.05&&sp>1?Math.sign(this.u)*.55:0);
    const hb=inp.hb&&sp>3;if(hb)fx-=Math.sign(this.u)*3.4;const ell=cl(1-Math.pow(Math.abs(fx)/(mu*N*1.25),2),.32,1);
    const Ff=-mu*Nf*cur(af)*Math.sqrt(cl(ell+.25,0,1)),Fr=-mu*Nr*cur(ar)*(hb?.42:Math.sqrt(ell))*1.03;
    const k=cl((sp-1.5)/4,0,1);const ay=Ff*Math.cos(D)+Fr;const Iz=1.62;let dr=(a*Ff*Math.cos(D)-b*Fr)/Iz;
    this.u+=(fx+this.v*this.r-Math.sin(Math.atan(pr.slope))*g*.8)*dt;this.v+=(ay-this.u*this.r)*dt*k;this.r+=dr*dt*k;const kr=this.u*Math.tan(D)/L;this.r+=(kr-this.r)*(1-k)*Math.min(1,dt*14);this.v*=1-(1-k)*Math.min(1,dt*12);
    if(this.assist>0){const lim=.30;const be=Math.atan2(this.v,Math.max(4,sp));if(Math.abs(be)>lim&&!hb)this.r+=cl((Math.abs(be)-lim)*Math.sign(be)*5,-3,3)*dt*3}
    this.r*=1-dt*.35;this.yaw=wrap(this.yaw-this.r*dt);
    const sy=Math.sin(this.yaw),cy=Math.cos(this.yaw);this.vx=sy*this.u-cy*this.v;this.vz=cy*this.u+sy*this.v;this.x+=this.vx*dt;this.z+=this.vz*dt;
    this.ax+=(fx-this.ax)*Math.min(1,dt*9);this.ay+=(ay-this.ay)*Math.min(1,dt*9);this.slip=Math.max(Math.abs(ar)*(sp>5?1:0),hb&&sp>5?.35:0,Math.abs(fx)>mu*N*.92&&sp>2?.17:0);
    // walls
    const q=T.project(this.x,this.z,this.i),lim=T.hw+.95-.98;if(Math.abs(q.l)>lim){const sg=Math.sign(q.l),ex=Math.abs(q.l)-lim;const nx=q.tz*sg,nz=-q.tx*sg;this.x+=nx*ex;this.z+=nz*ex;const vn=this.vx*nx+this.vz*nz;if(vn<0){const vt=this.vx*q.tx+this.vz*q.tz;const imp=-vn;const nvn=imp*.22,f=vt*(1-Math.min(.35,imp*.022)-dt*.35);this.vx=q.tx*f+nx*nvn;this.vz=q.tz*f+nz*nvn;const s2=Math.sin(this.yaw),c2=Math.cos(this.yaw);this.u=this.vx*s2+this.vz*c2;this.v=-this.vx*c2+this.vz*s2;const dy=wrap(Math.atan2(q.tx*Math.sign(vt||1),q.tz*Math.sign(vt||1))-this.yaw);this.yaw=wrap(this.yaw+dy*Math.min(1,dt*9+imp*.03));this.r*=.6;if(imp>1.2)this.hit=Math.max(this.hit,imp);this.scrape=.12}}
    this.scrape=Math.max(0,(this.scrape||0)-dt);
    // drivetrain
    const rp=g=>S.red*.985*Math.abs(this.u)/(S.top/3.6)*GEARS[g]/GEARS[6];this.shift=Math.max(0,this.shift-dt);let rpm=rp(this.gear);if(this.shift<=0){if(rpm>S.red*.965&&this.gear<6&&this.th>.3){this.gear++;this.shift=.13;this.up=1}else if(this.gear>0&&rpm<S.red*(this.th>.6?.58:.42)){this.gear--;this.shift=.09}}rpm=rp(this.gear);const spin=this.u<9&&this.th>.4?(S.red*.55*(1-this.u/9)):0;const want=Math.max(S.idle,rpm,spin);this.rpm+=(want-this.rpm)*Math.min(1,dt*(this.shift>0?22:16));
    this.y=q.y;this.roll+=(cl(-this.ay*.0052,-.06,.06)-this.roll)*Math.min(1,dt*7);this.pitch+=(cl(-this.ax*.0042,-.04,.04)-this.pitch)*Math.min(1,dt*7);this.spin+=this.u*dt;
    // laps
    if(T.loop){let ds=q.s-this.ls;if(ds<-T.len/2)this.lap++;else if(ds>T.len/2)this.lap--}this.ls=q.s;this.pr=q;this.slope=q.slope}
  get dist(){return this.lap*this.tr.len+this.pr.s}
}
export class Rival{
  constructor(tr,spec,skill,i){Object.assign(this,{tr,spec,skill,i});this.pw=spec.hp*745.7*.84/spec.mass;this.top=spec.top/3.6;this.off=(((i*7919)%100)/100-.5)*1.6;this.th=0;this.br=0;this.spin=0;this.yo=0;this.roll=0;this.pitch=0;this.bump=0}
  place(s,l){this.s=s;this.l=l;this.vl=0;this.u=0;this.lap=0;this.dist=s;this.pose()}
  step(dt,all,pl,rub,go){const T=this.tr;const a=T.at(this.s);let vt=1e3;for(let q=0;q<110;q+=7)vt=Math.min(vt,Math.sqrt((T.at(this.s+q).v*this.skill)**2+2*7.6*q));vt=Math.min(vt,this.top)*rub;let lt=T.at(this.s+Math.max(8,this.u*.5)).line*.92+this.off*.5;
    // traffic: look for a gap when closing on somebody
    for(const o of all){if(o===this)continue;let ds=o.dist-this.dist;if(T.loop&&Math.abs(ds)>T.len/2)ds-=Math.round(ds/T.len)*T.len;if(ds>0&&ds<6+Math.max(0,this.u-o.u)*1.4+this.u*.12){const dl=o.l-lt;if(Math.abs(dl)<2.3){const sd=o.l>0?-1:1;lt=o.l+sd*2.5;if(ds<5.4&&Math.abs(o.l-this.l)<1.95)vt=Math.min(vt,o.u*.97)}}else if(Math.abs(ds)<4.7&&Math.abs(o.l-this.l)<2.25){lt=this.l+Math.sign(this.l-o.l||1)*1.2}}
    lt=Math.max(-T.hw+1.15,Math.min(T.hw-1.15,lt));if(!go)vt=0;if(!T.loop&&this.s>T.len-60)vt=Math.min(vt,Math.max(0,(T.len-14-this.i*5-this.s)*.7));const acc=Math.min(this.pw/Math.max(6,this.u),10.5)-this.pw/Math.pow(this.top,3)*this.u*this.u;const e=vt-this.u;const ac=e>0?Math.min(acc,e*3):Math.max(-10.5,e*3.2);this.u=Math.max(0,this.u+ac*dt);this.th=ac>0?1:0;this.br=ac<-2.5?1:0;
    const ml=Math.min(3.6,this.u*.16);const vv=Math.max(-ml,Math.min(ml,(lt-this.l)*1.5));this.vl+=(vv-this.vl)*Math.min(1,dt*3.2);this.l+=this.vl*dt+this.bump*dt;this.bump*=1-Math.min(1,dt*4);this.l=Math.max(-T.hw+.95,Math.min(T.hw-.95,this.l));
    const ds=this.u*dt/Math.max(.4,1-this.l*a.k*-1);this.s+=ds;this.dist+=ds;if(T.loop&&this.s>=T.len)this.s-=T.len;this.spin+=this.u*dt;this.roll+=(Math.max(-.05,Math.min(.05,-a.k*this.u*this.u*.0045))-this.roll)*Math.min(1,dt*5);this.pitch+=(-ac*.0035-this.pitch)*Math.min(1,dt*6);this.rpm=this.spec.idle+(this.spec.red-this.spec.idle)*((this.u/this.top*6.2)%1*.4+.55);this.pose()}
  pose(){const a=this.tr.at(this.s);this.x=a.x-a.tz*this.l;this.z=a.z+a.tx*this.l;this.y=a.y;this.slope=a.slope;this.steer=a.k*2.6+(this.vl/Math.max(6,this.u))*.8;this.yaw=Math.atan2(a.tx,a.tz)-Math.atan2(this.vl,Math.max(8,this.u))}
}
export function contact(p,o){// player against rival, both as two discs
  const T=p.tr;for(const a of [1.15,-1.15])for(const b of [1.15,-1.15]){const x1=p.x+Math.sin(p.yaw)*a,z1=p.z+Math.cos(p.yaw)*a,x2=o.x+Math.sin(o.yaw)*b,z2=o.z+Math.cos(o.yaw)*b;let dx=x1-x2,dz=z1-z2;const d=Math.hypot(dx,dz);if(d>=1.98||d<1e-3)continue;dx/=d;dz/=d;const pen=1.98-d;p.x+=dx*pen*.6;p.z+=dz*pen*.6;const c=T.at(o.s);const ln=-dx*-c.tz-dz*c.tx;o.l+=-(dx*-c.tz+dz*c.tx)*pen*.4;const ovx=c.tx*o.u,ovz=c.tz*o.u;const rel=(p.vx-ovx)*dx+(p.vz-ovz)*dz;if(rel<0){const J=-rel*.62;p.vx+=dx*J;p.vz+=dz*J;const s=Math.sin(p.yaw),k=Math.cos(p.yaw);p.u=p.vx*s+p.vz*k;p.v=-p.vx*k+p.vz*s;const along=dx*c.tx+dz*c.tz;o.u=Math.max(0,o.u-along*J*.75);o.bump-=(dx*-c.tz+dz*c.tx)*J*.6;p.r+=(a>0?1:-1)*(dx*-k+dz*s)*J*.045;if(J>1)p.hit=Math.max(p.hit,J)}}}
