// Everything you hear: modelled engines, turbo, gearshifts, tyres, road, wind, rivals going past and the cabin around you.
import {offload} from './load.js';import {MOTORS,STEPS,render} from './engine.js';
const SR=32000,store=new Map();
// the same loops made beside the page, all engines at once
const made=new Map(),make=id=>{if(store.has(id))return;if(!made.has(id)){const m=MOTORS[id]||MOTORS.p911,go=l=>Promise.all(STEPS.map(s=>offload('engine',{m,rpm:s*m.red,load:l,sr:SR},()=>render(m,s*m.red,l,SR))));made.set(id,Promise.all([go(1),go(0)]).then(([on,off])=>{if(!store.has(id))store.set(id,{m,on,off})}))}return made.get(id)};
const loops=id=>{if(!store.has(id)){const m=MOTORS[id]||MOTORS.p911;store.set(id,{m,on:STEPS.map(s=>render(m,s*m.red,1,SR)),off:STEPS.map(s=>render(m,s*m.red,0,SR))})}return store.get(id)};
class Voice{
  constructor(c,id,dest,lite){this.c=c;this.id=id;const L=loops(id);this.m=L.m;this.out=c.createGain();this.out.gain.value=0;this.out.connect(dest);this.n=[];
    for(const k of lite?['on']:['on','off'])L[k].forEach((l,i)=>{const b=l.buf??=(()=>{const q=c.createBuffer(1,l.data.length,SR);q.copyToChannel(l.data,0);return q})();const s=c.createBufferSource();s.buffer=b;s.loop=true;const g=c.createGain();g.gain.value=0;s.connect(g).connect(this.out);s.start(0,Math.random()*b.duration);this.n.push({s,g,rpm:l.rpm,i,on:k==='on'})});this.lite=lite}
  set(rpm,load,vol,dop=1){const t=this.c.currentTime,x=Math.log(Math.max(500,rpm)),R=STEPS.map(s=>Math.log(s*this.m.red));let j=0;while(j<R.length-2&&x>R[j+1])j++;const f=Math.max(0,Math.min(1,(x-R[j])/(R[j+1]-R[j])));
    for(const q of this.n){let w=q.i===j?Math.cos(f*1.5708):q.i===j+1?Math.sin(f*1.5708):0;if(!this.lite)w*=q.on?Math.sin(load*1.5708):Math.cos(load*1.5708)*.8;q.g.gain.setTargetAtTime(w,t,.022);if(w>0)q.s.playbackRate.setTargetAtTime(Math.max(.3,Math.min(3,rpm/q.rpm*dop)),t,.022)}
    this.out.gain.setTargetAtTime(vol,t,.03)}
  stop(){const t=this.c.currentTime;this.out.gain.setTargetAtTime(0,t,.05);for(const q of this.n)q.s.stop(t+.4);setTimeout(()=>this.out.disconnect(),600)}}
export class Audio{
  constructor(){this.on=true;this.load=0;this.boost=0;this.rv=[];this.ls=0}
  start(){if(this.c){this.c.resume();return}const A=window.AudioContext||window.webkitAudioContext;if(!A)return;const c=this.c=new A(),G=(v,d)=>{const g=c.createGain();g.gain.value=v;d&&g.connect(d);return g},F=(t,f,q,d,db=0)=>{const b=c.createBiquadFilter();b.type=t;b.frequency.value=f;b.Q.value=q;b.gain.value=db;d&&b.connect(d);return b};
    const cp=c.createDynamicsCompressor();cp.threshold.value=-14;cp.ratio.value=3.5;cp.attack.value=.004;cp.release.value=.18;cp.connect(c.destination);this.m=G(0,cp);
    // the car: straight to you outside, through glass and trim inside
    this.room=F('peaking',135,.9,this.m,0);this.cab=F('lowpass',9000,.5,this.room);this.eb=G(1,this.cab);
    // a short echo off the walls beside the road
    const ir=c.createBuffer(2,c.sampleRate*.7|0,c.sampleRate);for(let k=0;k<2;k++){const d=ir.getChannelData(k);let l=0;for(let i=0;i<d.length;i++){const t=i/c.sampleRate;l+=((Math.random()*2-1)-l)*.35;d[i]=l*Math.exp(-t*8)*(t<.012?0:1)}}const cv=c.createConvolver();cv.buffer=ir;this.echo=G(.10,this.m);cv.connect(this.echo);this.eb.connect(cv);this.cv=cv;
    // noises
    const N=c.sampleRate*3,X=c.sampleRate*.12|0,mk=f=>{const a=new Float32Array(N+X);f(a);const b=c.createBuffer(1,N,c.sampleRate),d=b.getChannelData(0);for(let i=0;i<N;i++){const k=i/X*1.5708;d[i]=i<X?a[i]*Math.sin(k)+a[N+i]*Math.cos(k):a[i]}return b};
    this.n=mk(d=>{let l=0;for(let i=0;i<d.length;i++){const w=Math.random()*2-1;l=(l+.04*w)/1.04;d[i]=w*.4+l*3}});this.br=mk(d=>{let l=0;for(let i=0;i<d.length;i++){l=(l+.02*(Math.random()*2-1))/1.02;d[i]=l*7}});
    // tyre cry: a wavering pitch with grit in it, rather than a hiss
    this.cry=mk(d=>{let ph=0,f=0,g=0,h=0,z=0;const per=k=>Math.round(k*3)/3*6.2832;for(let i=0;i<d.length;i++){const t=i/c.sampleRate;z+=((Math.random()*2-1)-z)*.02;f=760*(1+.035*Math.sin(per(5.3)*t)+.025*Math.sin(per(11.7)*t+1)+z*.9);ph+=f/c.sampleRate*6.2832;const w=Math.random()*2-1;h+=(w-h)*.28;g=.62+.38*Math.sin(per(23)*t+2*Math.sin(per(3)*t));d[i]=(Math.sin(ph)+.45*Math.sin(ph*2.01)+.22*Math.sin(ph*3.03)+h*.9)*g*.34}});
    const ns=(buf,type,f,q,to)=>{const s=c.createBufferSource();s.buffer=buf;s.loop=true;const g=G(0,to||this.m),b=F(type,f,q,g);s.connect(b);s.start(0,Math.random()*2);return {s,b,g}};
    this.wind=ns(this.n,'bandpass',420,.45);this.road=ns(this.br,'lowpass',240,.5);this.hiss=ns(this.n,'bandpass',2600,.5);this.sk=ns(this.cry,'lowpass',3200,.4);this.scr=ns(this.n,'bandpass',2100,1.1);this.trb=ns(this.n,'bandpass',3600,9,this.eb);this.wh=c.createOscillator();this.whg=G(0,this.eb);this.wh.type='sine';this.wh.connect(this.whg);this.wh.start();this.mo=c.createOscillator();this.mog=G(0,this.eb);this.mo.type='triangle';this.mo.connect(this.mog);this.mo.start();this.F=F;this.G=G}
  // rendered while the track loads, so nothing stutters later
  prepare(ids){return Promise.all(ids.map(make))}
  engine(id){if(!this.c)return;if(this.v?.id!==id){this.v?.stop();this.v=new Voice(this.c,id,this.eb)}for(const r of this.rv)r.v.stop();this.rv=[];this.boost=0;this.ls=0}
  burst(f,q,v,d,type='bandpass',to=this.eb,buf=this.n){const c=this.c,t=c.currentTime,s=c.createBufferSource(),g=this.G(0,to),b=this.F(type,f,q,g);s.buffer=buf;s.connect(b);g.gain.setValueAtTime(0,t);g.gain.linearRampToValueAtTime(v,t+.004);g.gain.exponentialRampToValueAtTime(.0008,t+d);s.start(t,Math.random()*2);s.stop(t+d+.05)}
  set(o){if(!this.c||!this.v)return;const c=this.c,t=c.currentTime,S=(p,v,k=.05)=>p.setTargetAtTime(v,t,k),{rpm,th,sp,slip,scrape,wet,inside,cut,dt=.016}=o,m=this.v.m,rr=rpm/m.red;S(this.m.gain,this.on?.85:0);
    const want=cut?0:Math.max(rpm<m.red*.16?.25:0,th),was=this.load;this.load+=(want-this.load)*Math.min(1,dt*(want>this.load?14:20));const ld=Math.max(0,Math.min(1,this.load));
    const v=(.30+.46*ld)*(.62+.5*Math.min(1,rr))*(inside?.80:1);this.v.set(rpm,ld,cut?v*.45:v);
    S(this.cab.frequency,inside?1500+1700*ld+900*rr:7500+4500*ld);S(this.room.gain,inside?5:1.5);S(this.echo.gain,inside?.03:.15);
    // gear change: a brief lift, a thump through the car, and on turbo cars the valve letting go
    if(cut&&!this.cut){this.burst(110,.8,inside?.5:.28,.10,'lowpass',this.eb,this.br);if(m.turbo&&this.boost>.35)this.burst(2900,.9,.07*m.turbo*this.boost,.22)}this.cut=cut;
    // lifting off at high revs: unburnt fuel popping in the pipe
    if(was>.55&&want<.15&&rr>.55&&!cut){const n=1+Math.round(Math.random()*3*m.pop);for(let i=0;i<n;i++)setTimeout(()=>this.c&&this.on&&this.burst(260+Math.random()*320,.7,(.16+Math.random()*.2)*m.pop*(inside?.6:1),.05+Math.random()*.05,'lowpass'),70+i*(60+Math.random()*90));if(m.turbo&&this.boost>.4)this.burst(3100,.8,.08*m.turbo*this.boost,.3)}
    if(m.turbo){this.boost+=((ld*Math.min(1,rr*1.7))-this.boost)*Math.min(1,dt*(ld>.5?1.7:3.5));S(this.wh.frequency,2600+this.boost*5200);S(this.whg.gain,this.boost**2*.006*m.turbo);S(this.trb.b.frequency,2400+this.boost*3000);S(this.trb.g.gain,this.boost**2*.05*m.turbo)}else{S(this.whg.gain,0);S(this.trb.g.gain,0)}
    S(this.mo.frequency,140+sp*26);S(this.mog.gain,m.motor?Math.min(.035,sp*.0011)*(.35+.65*ld):0);
    const k=inside?.55:1;S(this.wind.g.gain,Math.min(.24,sp*sp*.00004)*k);S(this.wind.b.frequency,300+sp*7);S(this.road.g.gain,Math.min(.42,sp*.0085)*(inside?1.25:1));S(this.road.b.frequency,150+sp*3.5);S(this.hiss.g.gain,(wet?Math.min(.11,sp*.0026):Math.min(.025,sp*.0005))*k);
    const q=Math.max(0,Math.min(1,(slip-.12)*4.2))*Math.min(1,sp/12);S(this.sk.g.gain,q*q*(wet?.05:.20)*k,.07);S(this.sk.s.playbackRate,.82+q*.22+sp*.0016,.09);if(wet)S(this.hiss.g.gain,.05+q*.12);S(this.scr.g.gain,scrape?.13*k:0,.03)}
  // the two nearest rivals, placed left or right, rising in pitch as they come and dropping as they go
  others(L,inside){if(!this.c||!this.v)return;const c=this.c,t=c.currentTime;for(const r of this.rv)r.used=0;for(const o of L.slice(0,2)){if(o.d>75)continue;let r=this.rv.find(r=>r.k===o.k);if(!r){if(!store.has(o.id))continue;const p=c.createStereoPanner(),f=this.F('lowpass',6000,.5,p);p.connect(this.m);p.connect(this.cv);r={k:o.k,p,f,v:new Voice(c,o.id,f,true)};this.rv.push(r)}r.used=1;r.p.pan.setTargetAtTime(Math.max(-.85,Math.min(.85,o.pan)),t,.08);r.f.frequency.setTargetAtTime((inside?1500:6500)/(1+o.d*.02),t,.08);r.v.set(o.rpm,1,.34*(inside?.55:1)/(1+(o.d/7)**1.5),Math.max(.8,Math.min(1.25,1/(1+o.away/340))))}
    this.rv=this.rv.filter(r=>{if(r.used)return 1;r.v.stop();setTimeout(()=>r.p.disconnect(),700)})}
  hush(){if(this.c)this.m.gain.setTargetAtTime(0,this.c.currentTime,.08)}
  hit(v){if(!this.c||!this.on)return;const g=Math.min(.8,.14+v*.055);this.burst(150+v*22,.7,g,.28,'lowpass',this.m,this.br);this.burst(900+Math.random()*500,1.4,g*.35,.11,'bandpass',this.m);if(v>4)this.burst(3400,.8,g*.22,.35,'bandpass',this.m)}
  // an air wrench rattling, a panel popping back, and the last bolt
  wrench(){if(!this.c||!this.on)return;for(let i=0;i<7;i++)setTimeout(()=>{this.burst(1500+Math.random()*500,3,.16,.035,'bandpass',this.m);this.burst(190,1,.16,.04,'lowpass',this.m,this.br)},i*33)}
  pop(last){if(!this.c||!this.on)return;this.burst(last?240:320,1.4,.5,.12,'lowpass',this.m,this.br);this.burst(last?2100:1250,5,.22,last?.22:.09,'bandpass',this.m)}
  beep(f,l=.16){if(!this.c||!this.on)return;const c=this.c,o=c.createOscillator(),g=c.createGain();o.frequency.value=f;g.gain.setValueAtTime(.13,c.currentTime);g.gain.exponentialRampToValueAtTime(.001,c.currentTime+l);o.connect(g).connect(this.m);this.m.gain.setTargetAtTime(this.on?.85:0,c.currentTime,.01);o.start();o.stop(c.currentTime+l)}
}
