// A car driven on another computer. Reports of where it was arrive some 20 times a second and a little late, so it is carried on from the
// last one along its own curve, and drawn at a place that slides toward that estimate instead of jumping to it.
const TAU=Math.PI*2,wrap=a=>{a=(a+Math.PI)%TAU;return (a<0?a+TAU:a)-Math.PI},cl=(x,a,b)=>Math.max(a,Math.min(b,x));
export const pack=(n,o,t)=>{const f=(x,d)=>+(+x||0).toFixed(d);return [n,f(t,0),f(o.x,2),f(o.z,2),f(o.yaw,3),f(o.vx,2),f(o.vz,2),f(o.w,2),f(o.steer,3),o.br>.1?1:0,f(o.rpm,0),f(o.dist,1),f(o.dmg,2),f(o.done,2)]};
export class Remote{
  constructor(tr,spec,now){Object.assign(this,{tr,spec,now});this.m=spec.mass;this.loose=1;this.clear()}
  clear(){this.x=this.z=this.y=this.yaw=this.vx=this.vz=this.w=this.u=this.steer=this.br=this.th=this.spin=this.dmg=this.roll=this.pitch=this.rv=this.pv=this.slope=0;this.rpm=this.spec.idle;this.impacts=[];this.q=null;this.own=0;this.done=0}
  place(s,l){this.clear();const a=this.tr.at(s);this.x=a.x-a.tz*l;this.z=a.z+a.tx*l;this.yaw=Math.atan2(a.tx,a.tz);this.dist=s;this.i=-1;this.look()}
  look(){const p=this.pr=this.tr.project(this.x,this.z,this.i);this.i=p.i;this.s=p.s;this.l=p.l;this.y=p.y;this.slope=p.slope}
  push(a){if(!Array.isArray(a)||a.length<14||!a.every(Number.isFinite))return;const [,t,x,z,yaw,vx,vz,w,steer,br,rpm,dist,dmg,done]=a;if(this.q&&t<=this.q.t)return;this.q={t,x,z,yaw,vx:cl(vx,-140,140),vz:cl(vz,-140,140),w:cl(w,-8,8),dist};this.steer=cl(steer,-.6,.6);this.br=br;this.rpm=cl(rpm,0,15000);if(dmg<=0&&this.dmg>0)this.mended=true;this.dmg=cl(dmg,0,1);if(done>0)this.done=done}
  step(dt){const q=this.q;if(q){const age=cl((this.now()-q.t)/1000,0,.45),a=q.w*age/2,c=Math.cos(a),s=Math.sin(a);/* velocity turned half-way through the bend it is in */let vx=q.vx*c+q.vz*s,vz=q.vz*c-q.vx*s;const stale=(this.now()-q.t)/1000;if(stale>=8||stale>.45&&q.vx*q.vx+q.vz*q.vz<=16){const f=Math.max(0,1-(stale-.45)/1.2);vx*=f;vz*=f}
      let X=q.x+vx*age,Z=q.z+vz*age,Y=q.yaw+q.w*age;
      // no word for a while, as when the race changes hands: keep to the road at a sensible pace instead of stopping dead in front of somebody
      if(stale>.45&&stale<8&&q.vx*q.vx+q.vz*q.vz>16){const c=this.co??={s:this.s,l:this.l,u:Math.hypot(q.vx,q.vz),d:this.dist},T=this.tr;c.u+=(Math.min(c.u,T.at(c.s+c.u*.6).v*.85)-c.u)*Math.min(1,dt*2.5);const d=c.u*dt;c.s+=d;c.d+=d;if(T.loop&&c.s>=T.len)c.s-=T.len;c.l+=(cl(c.l,-T.hw+1.4,T.hw-1.4)-c.l)*Math.min(1,dt*2);const b=T.at(c.s);X=b.x-b.tz*c.l;Z=b.z+b.tx*c.l;Y=Math.atan2(b.tx,b.tz);vx=b.tx*c.u;vz=b.tz*c.u}else this.co=null;const ex=X-this.x,ez=Z-this.z,far=ex*ex+ez*ez;const u0=this.u;
      if(far>100){this.x=X;this.z=Z;this.yaw=wrap(Y)}else{const hit=this.now()-this.own<260?.25:1,k=1-Math.exp(-dt*9*hit);this.vx+=(vx-this.vx)*Math.min(1,dt*22*hit);this.vz+=(vz-this.vz)*Math.min(1,dt*22*hit);this.x+=this.vx*dt+ex*k;this.z+=this.vz*dt+ez*k;this.yaw=wrap(this.yaw+(this.co?0:q.w*dt)+wrap(Y-this.yaw)*k)}
      this.w=q.w;this.dist=this.co?this.co.d:q.dist+Math.hypot(vx,vz)*age*(this.u<0?-1:1);this.u=this.vx*Math.sin(this.yaw)+this.vz*Math.cos(this.yaw);const ax=dt>0?cl((this.u-u0)/dt,-12,8):0;this.th=ax>0?1:0;this.sway(dt,this.u*q.w*.0052,-ax*.0035)}
    this.look();this.spin+=this.u*dt}
  sway(dt,r,p){this.rv+=((cl(r,-.06,.06)-this.roll)*95-this.rv*11)*dt;this.roll=cl(this.roll+this.rv*dt,-.16,.16);this.ap=(this.ap||0)+(cl(p,-.045,.045)-(this.ap||0))*Math.min(1,dt*6);this.pv+=((this.ap-this.pitch)*95-this.pv*11)*dt;this.pitch=cl(this.pitch+this.pv*dt,-.11,.11)}
  free(){}
  // a blow seen here shows at once; the damage itself is counted by the computer that drives the car
  hurt(j,dx,dz){this.own=this.now();if(j<1.2)return;const s=Math.sin(this.yaw),c=Math.cos(this.yaw);this.impacts.push([dx*c-dz*s,dx*s+dz*c,j])}
  told(x,z,j){if(this.now()-this.own>700&&[x,z,j].every(Number.isFinite))this.impacts.push([cl(x,-1,1),cl(z,-1,1),cl(j,0,30)])}
}
