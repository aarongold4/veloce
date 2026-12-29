// Connections between the players of one race. Everybody talks to the host, straight from computer to computer where the
// networks allow it, and otherwise through the small script on the web server (net.php) that also introduces them.
const URLN=()=>new URL(__BIN__?'../net.php':'net.php',document.baseURI).href;
const ICE=[{urls:['stun:stun.cloudflare.com:3478','stun:stun.l.google.com:19302']}];
export const WHY={none:'That race does not exist. Check the code, or ask for a new link.',full:'That race is full. Eight cars is the limit.',version:'The host is on a different version of the game. Both of you should reload the page.',soon:'That race is changing hands. Try again in a few seconds.',busy:'Too many tries. Wait a minute, then try again.',net:'The server did not answer. Check your connection and try again.'};
export class Net{
  // on: {msg(from,m), open(id), gone(id), lost(), host(oldId): this computer now runs the race, moved(oldId): another one does}
  constructor(on){this.on=on;this.p=new Map();this.code='';this.off=0;this.best=1e9;this.out=[];this.dead=false;this.quick=false}
  get host(){return !!this.id&&this.id===this.hid}
  // the host's clock, in milliseconds, as well as it can be known here
  now(){return performance.now()+this.off}
  async call(b,ms=9000){const c=new AbortController(),t=setTimeout(()=>c.abort(),ms);try{const r=await fetch(URLN(),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b),signal:c.signal});const j=await r.json();if(j.e)throw Object.assign(new Error(WHY[j.e]||WHY.net),{why:j.e});return j}catch(e){if(e.why)throw e;throw Object.assign(new Error(WHY.net),{why:'net'})}finally{clearTimeout(t)}}
  async make(){const r=await this.call({a:'new',v:__V__});this.enter(r)}
  enter(r){if(r.code)this.code=r.code;this.id=r.id;this.key=r.key;this.hid=r.h;if(!this.host)this.dial(this.peer(this.hid));this.loop()}
  // the open race, whichever it is
  async any(not){this.enter(await this.call({a:'pub',v:__V__,not}))}
  look(){return this.call({a:'look',v:__V__,not:this.code})}
  async join(code){const r=await this.call({a:'join',code,v:__V__});this.code=code;this.enter(r)}
  peer(id){let p=this.p.get(id);if(!p){p={id,ok:false,relay:false,ice:[],seen:performance.now(),born:performance.now()};this.p.set(id,p)}return p}
  rtc(p){const c=p.pc=new RTCPeerConnection({iceServers:ICE});c.onicecandidate=e=>{if(e.candidate)this.post(p.id,{k:'ice',c:e.candidate.toJSON()})};c.onconnectionstatechange=()=>{if(p.pc!==c)return;if(c.connectionState==='failed')this.viaServer(p)};return c}
  wire(p,ch){const slow=ch.label==='r';p[slow?'r':'f']=ch;ch.onopen=()=>{if(p.r?.readyState==='open'&&p.f?.readyState==='open'&&!p.relay)this.ready(p)};ch.onmessage=e=>{let m;try{m=JSON.parse(e.data)}catch{return}this.take(p,m)};ch.onclose=()=>{if(this.dead||p.relay||this.p.get(p.id)!==p||!p.ok)return;/* a line closes like this when the other side goes away: ask at once who is in charge now */if(!this.host&&p.id===this.hid)this.drop(p.id);else this.viaServer(p)}}
  async dial(p){try{const c=this.rtc(p);this.wire(p,c.createDataChannel('r'));this.wire(p,c.createDataChannel('f',{ordered:false,maxRetransmits:0}));await c.setLocalDescription();this.post(p.id,{k:'sdp',d:c.localDescription.toJSON()})}catch{this.viaServer(p)}setTimeout(()=>{if(!p.ok&&!this.dead&&this.p.get(p.id)===p)this.viaServer(p)},7000)}
  ready(p){if(p.ok)return;p.ok=true;p.seen=performance.now();this.on.open(p.id);if(!this.host){this.ping();for(let i=1;i<6;i++)setTimeout(()=>this.ping(),i*250);this.pt??=setInterval(()=>this.dead?clearInterval(this.pt):this.ping(),5000)}}
  viaServer(p){if(p.relay||this.dead)return;p.relay=true;this.post(p.id,{k:'relay'});this.kick();if(p.ok)return;this.ready(p)}
  ping(){this.send(this.hid,{k:'pi',t:performance.now()},true)}
  async signal(p,m){try{if(m.k==='relay'){if(!p.relay){p.relay=true;this.kick()}this.ready(p)}else if(m.k==='sdp'){const c=p.pc||this.rtc(p);if(this.host)c.ondatachannel=e=>this.wire(p,e.channel);await c.setRemoteDescription(m.d);for(const i of p.ice.splice(0))await c.addIceCandidate(i).catch(()=>{});if(this.host){await c.setLocalDescription();this.post(p.id,{k:'sdp',d:c.localDescription.toJSON()})}}else if(m.k==='ice'){if(p.pc?.remoteDescription)await p.pc.addIceCandidate(m.c).catch(()=>{});else p.ice.push(m.c)}}catch(e){console.warn('connection',e.message)}}
  take(p,m){if(this.dead||!m||typeof m!=='object')return;p.seen=performance.now();if(m.k==='pi'){this.send(p.id,{k:'po',t:m.t,h:this.now()},true);return}
    if(m.k==='po'){const n=performance.now(),r=n-m.t;if(!(r>=0&&Number.isFinite(m.h)))return;this.best*=1.02;if(r<=this.best){this.best=r;this.off=m.h+r/2-n}p.rtt=r;return}
    if(m.k==='bye'){this.drop(p.id);return}/* a message is proof enough that the way is open, even if this end has not been told so yet */if(!p.ok&&(p.relay||p.r?.readyState==='open'&&p.f?.readyState==='open'))this.ready(p);this.on.msg(p.id,m)}
  // until a round trip has been timed, any message stamped with the host's time will do
  hint(h){if(this.best>1e8&&Number.isFinite(h))this.off=h-performance.now()}
  drop(id){const p=this.p.get(id);if(!p)return;if(this.host)this.send(id,{k:'bye'});this.p.delete(id);setTimeout(()=>{try{p.pc?.close()}catch{}},400);if(this.host){if(p.ok)this.on.gone(id)}else if(id===this.hid)this.seek(id)}
  // whoever ran the race is out of reach: the server says who runs it now, which may be this computer
  async seek(lost){if(this.seeking||this.dead)return;this.seeking=true;for(let i=0;i<16&&!this.dead;i++){let r=null;try{r=await this.call({a:'next',code:this.code,id:this.id,key:this.key,lost},4000)}catch(e){if(e.why==='out'||e.why==='none')break}
      if(this.dead)return;if(r?.alive){/* still there, so only the direct line broke: carry on through the server */this.seeking=false;this.asked=performance.now();const p=this.peer(lost);if(!p.relay)this.viaServer(p);return}
      if(r?.h){this.out=[];this.hid=r.h;const o=this.p.get(lost);this.p.delete(lost);try{o?.pc?.close()}catch{}this.seeking=false;if(this.host){this.on.host(lost);this.kick()}else{this.on.moved(lost);this.dial(this.peer(r.h));this.kick()}return}
      await new Promise(k=>setTimeout(k,900))}
    this.seeking=false;if(!this.dead){this.close(false);this.on.lost()}}
  // during a race the host is heard twenty times a second, so a few silent seconds mean something is wrong
  silent(ms){if(this.host||this.seeking||this.dead)return;const p=this.p.get(this.hid),t=performance.now();if(p&&p.ok&&t-p.seen>ms&&t-(this.asked||0)>2500)this.seek(this.hid)}
  // m reaches the other side in order unless it is `fast`: then a late one is simply skipped
  send(id,m,fast){const p=this.p.get(id);if(!p||!p.ok)return;if(p.relay){this.post(id,m,fast);return}const c=fast?p.f:p.r;if(c?.readyState!=='open')return;if(fast&&c.bufferedAmount>40000)return;try{c.send(JSON.stringify(m))}catch{}}
  all(m,fast,not){for(const id of this.p.keys())if(id!==not)this.send(id,m,fast)}
  post(id,m,fast){if(fast)this.out=this.out.filter(o=>!(o[2]&&o[0]===id&&o[1].k===m.k));this.out.push([id,m,fast?1:0]);if(!fast)this.kick()}
  kick(){if(this.busy)return;clearTimeout(this.t);this.t=setTimeout(()=>this.loop(),15)}
  async loop(){if(this.dead||this.busy)return;this.busy=true;clearTimeout(this.t);const o=this.out.splice(0,60);let bad=0;
    try{const r=await this.call({a:'x',code:this.code,id:this.id,key:this.key,out:o});this.miss=0;for(const [f,m] of r.in||[]){if(this.dead)break;if(this.host&&m.k==='bye'){this.drop(f);continue}const p=this.host?this.peer(f):this.p.get(f);if(!p)continue;p.seen=performance.now();if(m.k==='sdp'||m.k==='ice'||m.k==='relay')await this.signal(p,m);else this.take(p,m)}}
    catch(e){bad=1;this.out=[...o.filter(m=>!m[2]),...this.out].slice(-200);if(e.why==='out'||e.why==='none'){/* the meeting point has closed; direct connections carry on without it */if([...this.p.values()].some(p=>p.ok&&!p.relay))this.miss=99;else{this.busy=false;if(!this.dead){this.close(false);this.on.lost()}return}}else this.miss=(this.miss||0)+1}
    this.busy=false;if(this.dead||this.miss>=99)return;const P=[...this.p.values()],t=performance.now();
    if(!this.host||P.length)for(const p of P)if(t-p.seen>(p.ok?45000:30000))this.drop(p.id);if(this.dead)return;
    const w=bad?Math.min(5000,500*this.miss):this.out.some(m=>!m[2])?20:P.some(p=>p.relay)?(this.quick?110:500):P.some(p=>!p.ok)?300:this.host?(this.quick?2500:900):15000;this.t=setTimeout(()=>this.loop(),w)}
  close(tell=true){if(this.dead)return;if(tell)this.all({k:'bye'});this.dead=true;clearTimeout(this.t);const b=JSON.stringify({a:'leave',code:this.code,id:this.id,key:this.key});if(this.code)try{navigator.sendBeacon(URLN(),new Blob([b],{type:'application/json'}))}catch{}const P=[...this.p.values()];setTimeout(()=>{for(const p of P)try{p.pc?.close()}catch{}},400)}
}
