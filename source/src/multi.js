// Racing against other people. Two ways in: the open race, which anyone can drop into at any moment, and private races by link or code.
// One player's computer runs each race and drives the computer cars; if that player goes, another's takes over where it left off.
import {Net,WHY} from './net.js';import {pack} from './remote.js';import {FINISH,LIVERIES} from './paint.js';
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
// words that do not belong over a car in a game anyone can join, kept scrambled here so nobody has to read them
const rot=s=>s.replace(/[a-z]/g,c=>String.fromCharCode((c.charCodeAt(0)-84)%26+97)),BAD=rot('shpx shx phag avtt snttbg snt xvxr fcvp puvax jrgonpx ergneq fuvg ovgpu juber fyhg pbpx qvpx chffl cravf intvan encr encvfg uvgyre anmv crqb phz wvmm qvyqb cbea avttre genaal pbba tbbx entcurnq fjnfgvxn').split(' ');
const ANY=rot('shpx shxxre phag avtt snttbg jrgonpx ergneq ovgpu juber fyhg chffl uvgyre jvmm qvyqb genaal entcurnq fjnfgvxn encvfg').split(' '),re=(b,f)=>new RegExp(f(b.replace(/(.)\1/g,'$1{2,}').replace(/([a-z])(?!\{)/g,'$1+')));
const TESTS=BAD.map(b=>re(b,x=>`^${x}(s|er|ers|y|ing)?$`)),INSIDE=ANY.map(b=>re(b,x=>x));
const rude=s=>{const t=s.toLowerCase().normalize('NFKD').replace(/[\u0300-\u036f]/g,'').replace(/[@4]/g,'a').replace(/3/g,'e').replace(/[1!|]/g,'i').replace(/0/g,'o').replace(/[5$]/g,'s').replace(/7/g,'t'),j=t.replace(/[^a-z]/g,'');return INSIDE.some(r=>r.test(j))||[...t.split(/[^a-z]+/),j].some(w=>TESTS.some(r=>r.test(w)))};
export const cleanName=s=>{const n=String(s??'').replace(/[\u0000-\u001f<>&"\u200b-\u200f\u202a-\u202e]+/g,'').replace(/\s+/g,' ').trim().slice(0,14);return rude(n)?'Driver':n};
const HEX=/^#[0-9a-f]{6}$/i;
// Another player's paint, with anything that is not a known paint option replaced
export const cleanSpec=(d,s)=>{const o={...d,num:27,wing:''};if(s&&typeof s==='object'){for(const k of ['color','accent','rim','cal'])if(HEX.test(s[k]))o[k]=s[k];if(Object.hasOwn(FINISH,s.finish))o.finish=s.finish;if(LIVERIES.some(l=>l.id===s.livery))o.livery=s.livery;const n=parseInt(s.num);if(n>=0&&n<100)o.num=n;o.wing=s.wing==='1'?'1':''}return o};
const AIN=['Rossi','Tanaka','Levi','Moreau','Schmidt','Okafor','Silva','Novak'];
// everybody in much the same machine: only the looks, the sound and the driver differ
export const EQUAL={hp:702,mass:1430,top:335,grip:1.12};
export const TEAMS=['Red','Blue'],PTS=[10,8,6,5,4,3,2,1];
// the open race goes round the places in this order, some two or three minutes each
const TOUR=[['tyo',1],['ama',1],['tlv',1],['lax',1]],REST=12000;
// H: {S,CARS,TR,store,specOf,race(R),menu(),stop(),early(),order(),...}
export function multi(H){const {S,CARS,TR,store}=H;let net=null,list=[],cfg=null,racing=false,R=null,sent=0,mine='',note='',busy=false,rid=0,held=null,worker=null,score=[0,0],leg=0,hiT=0,quit='';
  const me=()=>({name:mine,car:S.car,spec:H.specOf(S.car)});const okCar=c=>CARS.some(x=>x.id===c)?c:'falco',def=c=>CARS.find(x=>x.id===okCar(c)).def;
  const okCfg=c=>({track:TR.some(t=>t[0]===c?.track)?c.track:'tlv',laps:[1,2,3,5].includes(c?.laps)?c.laps:3,ai:c?.ai?1:0,diff:[0,1,2].includes(c?.diff)?c.diff:1,eq:c?.eq?1:0,pub:c?.pub?1:0,leg:(c?.leg|0)%TOUR.length});
  // the race's track and laps replace your own only while you are in it; your settings come back afterwards
  const lend=()=>{held??={track:S.track,laps:S.laps,diff:S.diff};S.track=cfg.track;S.laps=cfg.laps;S.diff=cfg.diff;H.early()},give=()=>{if(held){Object.assign(S,held);held=null}};
  const M={get on(){return !!net},get race(){return R},get held(){return held},cfgEq:()=>!!cfg?.eq,get pub(){return !!cfg?.pub},get host(){return !!net?.host},get score(){return score},get net(){return net},now:()=>net?net.now():performance.now(),open,leave,showLobby,play,
    // where the open race goes next
    next(){return TOUR[(cfg.leg+1)%TOUR.length][0]},
    // called by the game once this computer has the track ready
    loaded(){if(!R)return;R.ready=true;if(net.host){R.wait.delete(net.id);check()}else net.send(net.hid,{k:'loaded',rid:R.rid})},
    // a driver who came in during the race is ready to take the wheel of the car kept for them
    take(){if(!R||R.take==null)return;const e=R.grid[R.take];R.take=null;e.hold=null;Object.assign(e,{ai:0,id:net.id,...me()});if(net.host)net.all({k:'seat',rid:R.rid,e:bare(e)});else net.send(net.hid,{k:'take',rid:R.rid,n:e.n})},
    // cars: the list of cars this computer is in charge of, as [entry number, state]
    tick(cars,hits){if(!net||!R)return;const t=net.now();for(const h of hits)out({k:'hit',rid:R.rid,n:h[0],h:h.slice(1)});if(t-sent<48)return;sent=t;
      if(net.host){const L=[];for(const [n,o,rm] of cars)if(rm){if(o.q)L.push([n,Math.round(o.q.t),o.q.x,o.q.z,o.q.yaw,o.q.vx,o.q.vz,o.q.w,o.steer,o.br,Math.round(o.rpm),o.q.dist,o.dmg,o.done||0])}else L.push(pack(n,o,t));net.all({k:'snap',rid:R.rid,c:L},true)}else{if(cars[0]){const [n,o]=cars[0];net.send(net.hid,{k:'s',rid:R.rid,c:pack(n,o,t)},true)}if(R.at&&t>R.at)net.silent(3500);if(t-(M.pt||0)>2500){M.pt=t;net.ping()}}},
    // someone crossed the line: sent so that it cannot get lost
    done(n,t){out({k:'done',rid:R?.rid,n,t:+t.toFixed(3)});R?.fin.add(n)},
    back(){if(net?.host){net.all({k:'back',rid:R?.rid});end()}else{R=null;net.quick=false;H.stop();showLobby()}},
    // racers still on the road, other than computer cars
    left(){return R?R.grid.filter(e=>!e.ai&&!e.gone&&!R.fin.has(e.n)).length:0},
    // out of the open race for not driving
    idle(){leave();quit='You were away for a minute, so a computer driver took your car.'}};
  const out=m=>!net?0:net.host?net.all(m):net.send(net.hid,m);
  const bare=({n,ai,k,id,name,car,spec,team})=>({n,ai,k,id,name,car,spec,team});
  const okEntry=(e,n)=>({n,ai:e.ai?1:0,k:Math.abs(e.k|0)%8,id:e.ai?undefined:String(e.id),name:cleanName(e.name),car:okCar(e.car),spec:e.spec?cleanSpec(def(e.car),e.spec):null,team:e.team===1?1:e.team===0?0:undefined});
  const entry=id=>R?.grid.find(e=>e.id===id&&!e.gone&&!e.ai);
  function check(){if(!R||R.at||!R.ready)return;if(R.wait.size&&performance.now()<R.late){M.waiting?.([...R.wait].map(i=>entry(i)?.name).filter(Boolean));return}R.at=net.now()+4600;net.all({k:'go',rid:R.rid,at:R.at,h:net.now()})}
  setInterval(()=>{if(!net)return;if(R&&net.host&&!R.at)check();if(net.host&&cfg?.pub)umpire();
    /* a first greeting can get lost while the line is being laid: say it again until it is answered */if(!net.host&&hiT&&performance.now()-hiT>1500){hiT=performance.now();net.send(net.hid,{k:'hi',...me()})}},400);
  function end(){R=null;racing=false;net.quick=false;H.stop();share();showLobby()}
  const shuffle=a=>{for(let i=a.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[a[i],a[j]]=[a[j],a[i]]}return a};
  function start(){if(!net?.host||busy)return;const P=list.filter(p=>p.on);if(P.length<2)return;const hs=shuffle(P.slice(0,8));
    const grid=[],nA=cfg.ai?8-hs.length:0,first=Math.random()*CARS.length|0;for(let k=0;k<nA;k++)grid.push({ai:1,k,name:AIN[k],car:CARS[(first+k)%CARS.length].id});for(const p of hs)grid.push({id:p.id,k:7,name:p.name,car:p.car,spec:p.spec});send(grid)}
  const send=grid=>{grid.forEach((e,n)=>e.n=n);racing=true;share();net.all({k:'start',rid:++rid,cfg,grid:grid.map(bare)});go({rid,grid})};
  function go(m){R={rid:m.rid,me:net.id,get host(){return !!net?.host},grid:m.grid,at:m.at||0,take:m.take??null,pub:!!cfg.pub,ready:false,over:0,first:0,fin:new Set(m.fin||[]),wait:new Set(m.grid.filter(e=>!e.ai).map(e=>e.id)),late:performance.now()+(cfg.pub?35000:90000)};net.quick=true;busy=false;lend();$('#net').hidden=true;H.race(R)}
  // ---- the open race
  const people=()=>list.filter(p=>p.on);
  // two sides, never more than one player apart: a newcomer goes to the smaller one, and between races the last to join changes over if need be
  const side=()=>{const n=[0,0];for(const p of people())if(p.team!=null)n[p.team]++;return n};
  const enlist=p=>{if(p.team==null){const n=side();p.team=n[0]===n[1]?(Math.random()<.5?0:1):n[0]<n[1]?0:1}};
  function openRace(){const P=people();for(const p of P)enlist(p);let n=side();while(Math.abs(n[0]-n[1])>1){const big=n[0]>n[1]?0:1,p=P.filter(p=>p.team===big).pop();p.team=1-big;n=side()}
    const [track,laps]=TOUR[leg%TOUR.length];cfg=okCfg({track,laps,ai:1,diff:1,eq:1,pub:1,leg});leg++;
    // the sides alternate down the grid, computer cars ahead of the players on each
    const first=Math.random()*CARS.length|0,q=[0,1].map(t=>shuffle(P.filter(p=>p.team===t)).slice(0,4).map(p=>({id:p.id,name:p.name,car:p.car,spec:p.spec,team:t}))),flip=Math.random()<.5?0:1,grid=[];let k=0;for(let i=0;i<8;i++){const t=(i+flip)%2,row=i>>1,h=q[t][row-(4-q[t].length)];grid.push(h?{...h,k}:{ai:1,k,name:AIN[k],car:CARS[(first+k)%CARS.length].id,team:t});k++}
    send(grid)}
  // keeps the open race turning: closes a race once the players are in, counts the points, starts the next
  async function umpire(){if(busy)return;const t=net.now();if(!R){if(people().length)openRace();return}if(!R.at)return;
    if(!R.over){const hum=R.grid.filter(e=>!e.ai);if(!R.first&&hum.some(e=>R.fin.has(e.n)))R.first=t;const all=hum.every(e=>R.fin.has(e.n));if(R.first&&(all&&(t-R.first>9000||R.grid.every(e=>e.gone||R.fin.has(e.n))&&t-R.first>1500)||t-R.first>40000)||t-R.at>420000){const o=H.order(),pts=[0,0];o.forEach((n,i)=>{const e=R.grid[n];if(e)pts[e.team]+=PTS[i]||0});if(pts[0]!==pts[1])score[pts[0]>pts[1]?0:1]++;over({o,pts,score,at:t+REST});net.all({k:'over',rid:R.rid,o,pts,score,at:R.over,h:t})}return}
    if(t<R.over)return;
    // nobody else here: see whether people are racing in another room before starting again
    if(people().length<2){busy=true;const r=await net.look().catch(()=>null);busy=false;if(!net)return;if(r?.free&&r.on){const n=net;net=null;R=null;n.close();quit='';play(true,n.code);return}}openRace()}
  function over(m){R.over=m.at;R.res={o:m.o,pts:m.pts};score=m.score;H.over(R)}
  // a car for someone who arrives during a race: a computer car of their side, as near as possible to where the players are
  function reserve(id,p){enlist(p);if(!R||R.over)return;const free=R.grid.filter(e=>e.ai&&!e.gone&&!e.hold&&!R.fin.has(e.n));if(!free.length)return;const e=H.near(free.filter(e=>e.team===p.team).length?free.filter(e=>e.team===p.team):free);p.team=e.team;e.hold=id;net.send(id,{k:'start',rid:R.rid,cfg,grid:R.grid.map(bare),at:R.at,take:e.n,fin:[...R.fin],h:net.now()})}
  // the wheel changes hands: to a player, or back to the computer
  function seat(e,to){Object.assign(e,to);net.all({k:'seat',rid:R.rid,e:bare(e)});M.onSeat?.(e)}
  function gone(id){const e=entry(id);list=list.filter(p=>p.id!==id);if(R)for(const g of R.grid)if(g.hold===id)g.hold=null;if(e){R.wait.delete(id);if(cfg.pub)seat(e,{ai:1,id:undefined,name:AIN[e.k]});else{e.gone=true;net.all({k:'gone',rid:R.rid,n:e.n})}M.onGone?.(e,cfg.pub);check()}share()}
  const share=()=>{if(net?.host){net.all({k:'lobby',l:people().map(({id,name,car,spec,team})=>({id,name,car,spec,team})),cfg,racing,score,leg,over:R?.over||0,h:net.now()});draw()}};
  // the first message can overtake the news that the connection is open, so either one signs a player in
  const chair=id=>{let p=list.find(p=>p.id===id);if(!p){p={id,name:'',car:'falco',on:false};list.push(p)}return p};
  function got(from,m){if(net.host){const p=m.k==='hi'?chair(from):list.find(p=>p.id===from);
      if(m.k==='hi'&&p){const fresh=!p.on;p.name=cleanName(m.name)||'Player '+from;let n=2;const b=p.name.slice(0,11);while(list.some(q=>q!==p&&q.on&&q.name===p.name))p.name=b+' '+n++;p.car=okCar(m.car);p.spec=cleanSpec(def(p.car),m.spec);p.on=true;if(cfg.pub&&!entry(from)&&!R?.grid.some(e=>e.hold===from))reserve(from,p);else if(R&&entry(from))net.send(from,{k:'grid',rid:R.rid,grid:R.grid.map(bare),fin:[...R.fin],at:R.at,h:net.now()});share();if(fresh&&cfg.pub)news(p.name+' joined '+TEAMS[p.team]);return}
      if(!R||m.rid!==R.rid)return;
      if(m.k==='take'){const e=R.grid[m.n];if(e&&(!e.hold||e.hold===from)&&e.ai&&!R.fin.has(e.n)&&p){e.hold=null;seat(e,{ai:0,id:from,name:p.name,car:p.car,spec:p.spec})}else net.send(from,{k:'nope',rid:R.rid});return}
      if(m.k==='loaded'){R.wait.delete(from);if(R.at)net.send(from,{k:'go',rid:R.rid,at:R.at,h:net.now()});check();return}
      const e=entry(from);if(!e)return;
      if(m.k==='s'&&Array.isArray(m.c)&&m.c[0]===e.n)M.onCar?.(m.c);
      else if(m.k==='hit'&&m.n===e.n&&Array.isArray(m.h)){M.onHit?.(e.n,m.h);net.all({k:'hit',rid:R.rid,n:e.n,h:m.h},false,from)}
      else if(m.k==='done'&&m.n===e.n&&Number.isFinite(m.t)){R.fin.add(e.n);M.onDone?.(e.n,m.t);net.all({k:'done',rid:R.rid,n:e.n,t:m.t},false,from)}
      return}
    if(m.k==='lobby'&&Array.isArray(m.l)){hiT=0;net.hint(m.h);list=m.l.slice(0,8).map(p=>({id:String(p.id),name:cleanName(p.name),car:okCar(p.car),spec:cleanSpec(def(p.car),p.spec),team:p.team===1?1:p.team===0?0:undefined,on:true}));if(Array.isArray(m.score))score=m.score.map(x=>x|0).slice(0,2);leg=m.leg|0;racing=!!m.racing;if(!R){cfg=okCfg(m.cfg);give();lend();if(cfg.pub)note=m.over?'You are in. The next race starts in a few seconds.':'You are in. Finding you a car.'}draw();return}
    if(m.k==='news'){H.toast(cleanName(String(m.n))+' joined '+TEAMS[m.t===1?1:0]);return}
    if(m.k==='start'&&Array.isArray(m.grid)&&m.grid.length<=8){if(R&&!cfg.pub)return;net.hint(m.h);cfg=okCfg(m.cfg);const g=m.grid.map(okEntry),take=Number.isInteger(m.take)&&g[m.take]?.ai?m.take:null;if(take!=null||g.some(e=>e.id===net.id)){racing=true;rid=m.rid;H.leaveGarage();go({rid:m.rid,grid:g,at:Number.isFinite(m.at)?m.at:0,take,fin:Array.isArray(m.fin)?m.fin:[]})}return}
    if(!R||m.rid!==R.rid)return;
    if(m.k==='go'&&Number.isFinite(m.at)){net.hint(m.h);R.at=m.at;M.waiting?.(null)}else if(m.k==='snap'&&Array.isArray(m.c)){const mn=entry(net.id)?.n;for(const c of m.c.slice(0,8))if(Array.isArray(c)&&c[0]!==mn)M.onCar?.(c)}
    else if(m.k==='grid'&&Array.isArray(m.grid)){/* where everything stands, from whoever has just taken over */if(m.at>0)R.at=m.at;for(const n of m.fin||[])R.fin.add(n);for(const g of m.grid.slice(0,8)){const e=R.grid[g?.n];if(!e||g.id===net.id||e.id===net.id)continue;const x=okEntry(g,g.n);if(x.id!==e.id||!!x.ai!==!!e.ai){Object.assign(e,x);M.onSeat?.(e)}}}
    else if(m.k==='seat'&&R.grid[m.e?.n]){const e=R.grid[m.e.n],x=okEntry(m.e,m.e.n);if(x.id===net.id)return;const was=e.id;Object.assign(e,x);if(was===net.id){/* the host had given up on us: come back in as a newcomer */net.send(net.hid,{k:'hi',...me()});return}M.onSeat?.(e)}
    else if(m.k==='nope'){R.take=null;M.onNope?.()}
    else if(m.k==='over'&&Array.isArray(m.o)&&Array.isArray(m.pts)&&Number.isFinite(m.at))over({o:m.o.filter(n=>R.grid[n]),pts:m.pts.map(x=>x|0),score:(m.score||score).map(x=>x|0),at:m.at});
    else if(m.k==='hit'&&Array.isArray(m.h))M.onHit?.(m.n,m.h);else if(m.k==='done'&&Number.isFinite(m.t)){R.fin.add(m.n);M.onDone?.(m.n,m.t)}
    else if(m.k==='gone'){const e=R.grid[m.n];if(e){e.gone=true;M.onGone?.(e)}}
    else if(m.k==='back'){R=null;racing=false;net.quick=false;H.stop();showLobby()}}
  const news=()=>{const p=people().at(-1);if(!p)return;H.toast(p.name+' joined '+TEAMS[p.team]);net.all({k:'news',rid:R?.rid,n:p.name,t:p.team},false,p.id)};
  const greet=()=>{hiT=performance.now();net.send(net.hid,{k:'hi',...me()});busy=false;if(!cfg?.pub)note='';draw()};
  const hooks={msg(f,m){try{got(f,m)}catch(e){console.error(e)}},open(id){if(net.host){chair(id);share()}else greet()},gone,
    // this computer runs the race from here on
    host(old){hiT=0;if(!R)rid=Math.random()*1e6|0;gone(old);if(R){if(!R.at){R.wait=new Set();R.late=0}M.onHost?.();if(R.first===0&&R.grid.some(e=>!e.ai&&R.fin.has(e.n)))R.first=net.now()}
      // whoever has not found their way here in a while has left as well
      const n=net;setTimeout(()=>{if(net!==n)return;for(const p of [...list])if(p.id!==n.id&&!n.p.get(p.id)?.ok)gone(p.id)},14000);if(!cfg.pub&&!R)draw()},
    moved(){},
    lost(){const was=R,pub=cfg?.pub;net=null;racing=false;list=[];busy=false;hiT=0;if(was){R=null;/* the race goes on alone, still over its own laps */M.onHostGone?.(was)}else give();note=was?'':pub?'The connection was lost. Try again.':'The host has left, so this race is closed.';if(!was){H.leaveGarage();cfg=null;draw();$('#net').hidden=false}}};
  async function begin(text,f){if(busy)return;busy=true;note=text;draw();const n=new Net(hooks);net=n;try{await f(n);if(net!==n){n.close();return}if(n.host){busy=false;return true}}catch(e){if(net===n)net=null;n.dead=true;busy=false;note=e.message;draw()}}
  async function play(again,not){cfg=null;list=[];score=[0,0];leg=Math.random()*TOUR.length|0;hiT=0;if(again){H.stop();$('#net').hidden=false}cfg={pub:1,leg:0};const h=await begin('Joining the open race',n=>n.any(not));if(!net){cfg=null;draw();return}if(h){list=[{id:net.id,...me(),on:true}];rid=Math.random()*1e6|0;openRace()}}
  async function make(){cfg=null;const h=await begin('Opening a race',n=>n.make());if(!h)return;rid=Math.random()*1e6|0;cfg=okCfg({...store.get('net',{track:S.track,laps:S.laps,ai:1,diff:S.diff,eq:1}),pub:0});list=[{id:net.id,...me(),on:true}];lend();note='';draw()}
  async function join(code){if(busy)return;code=String(code).toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,5);if(code.length<5){note='A race code has five letters or numbers.';draw();return}cfg=null;await begin('Joining '+code,n=>n.join(code))}
  function leave(){const n=net;net=null;R=null;racing=false;list=[];cfg=null;hiT=0;give();busy=false;note='';n?.close()}
  const link=()=>{const u=new URL(location.pathname,location.origin);u.searchParams.set('race',net.code);return u.href};
  function showLobby(){$('#net').hidden=false;draw()}
  function open(code){mine=store.get('name','');note=quit;quit='';$('#net').hidden=false;draw();$('#non').textContent='';
    if(!net)new Net({}).call({a:'look',v:__V__}).then(r=>{if(r.on>0&&!net)$('#non').textContent=r.on===1?'One person is racing now.':r.on+' people are racing now.'}).catch(()=>{});
    // everybody has to run the same version, so a page left open since before an update is refreshed first
    if(import.meta.env.PROD&&!net)fetch('v.txt?'+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(v=>{let seen='';try{seen=sessionStorage.veloceV}catch{}if(v&&v.length<20&&v.trim()!==__V__&&seen!==v&&!busy&&!net){try{sessionStorage.veloceV=v}catch{}location.replace(location.pathname+'?u='+Date.now()+(code?'&race='+code:''))}}).catch(()=>{});
    if(code){$('#ncode').value=code;if(mine)join(code);else{note='Enter your name to join race '+code+'.';draw();$('#nname').focus()}}else if(!mine)$('#nname').focus()}
  // the lobby is rebuilt only where something changed, so an open list or a half-typed name is left alone
  const put=(q,h)=>{const e=$(q);if(e.dataset.h!==h){e.dataset.h=h;e.innerHTML=h}};
  function draw(){$('#nhero').style.backgroundImage=`linear-gradient(#07080bc4,#07080be6),url(a/ui/${cfg?.track&&!cfg.pub?cfg.track:S.track}.webp?v=${__V__})`;const inn=net&&cfg&&!cfg.pub&&list.length;$('#nin').hidden=!!inn;$('#nlob').hidden=!inn;$('#nh').textContent=inn?'Race with friends':'Multiplayer';$('#nnote').textContent=note;for(const b of document.querySelectorAll('#nin button'))b.disabled=busy&&b.id!=='nclose'||!!net&&b.id!=='nclose';if(!$('#nname').value&&mine)$('#nname').value=mine;if(!inn)return;
    $('#ncodeb').textContent=net.code;const hs=net.host;
    put('#nlist',list.map(p=>`<li><b>${esc(p.name||'Joining')}${p.id===net.id?' (you)':''}</b><span>${esc(CARS.find(c=>c.id===p.car).name)}${p.id===net.hid?', host':''}</span></li>`).join('')+(list.length<8?`<li class="free">${8-list.length} ${list.length===7?'place':'places'} free</li>`:''));
    const op=(k,n,l)=>`<label><span>${n}</span>${hs?`<select data-n="${k}">${l.map(([v,x])=>`<option value="${v}" ${cfg[k]===v?'selected':''}>${x}</option>`).join('')}</select>`:`<b>${l.find(x=>x[0]===cfg[k])?.[1]}</b>`}</label>`;
    put('#nopt',op('track','Track',TR.map(t=>[t[0],t[1]]))+(cfg.track!=='ama'?op('laps','Laps',[[1,'1'],[2,'2'],[3,'3'],[5,'5']]):'')+op('eq','Cars',[[1,'Equal speed'],[0,'Real power']])+op('ai','Computer cars',[[1,'Fill the grid'],[0,'None']])+(cfg.ai?op('diff','Computer drivers',[[0,'Easy'],[1,'Normal'],[2,'Hard']]):''));
    put('#ncar',CARS.map(c=>`<option value="${c.id}" ${c.id===S.car?'selected':''}>${c.name}</option>`).join(''));$('#ncar').value=S.car;
    const on=list.filter(p=>p.on!==false).length,g=$('#nstart');g.hidden=!hs;g.disabled=on<2;$('#nwait').textContent=hs?(on<2?'Send the link to a friend. You can start as soon as someone joins.':''):racing?'A race is on. You are in the next one.':'The host starts the race.'}
  const recar=()=>{if(!net)return;if(net.host){Object.assign(list.find(p=>p.id===net.id),me());share()}else net.send(net.hid,{k:'hi',...me()})};M.recar=recar;
  const named=()=>{const v=$('#nname').value;mine=cleanName(v);if(!mine||rude(v)){note=mine?'Please pick another name.':'Enter your name first.';mine='';draw();$('#nname').focus();return false}store.set('name',mine);return true};
  $('#nplay').onclick=()=>named()&&play();$('#nmake').onclick=()=>named()&&make();$('#njoin').onclick=()=>named()&&join($('#ncode').value);$('#ncode').onkeydown=e=>{if(e.key==='Enter')$('#njoin').click()};$('#nname').onkeydown=e=>{if(e.key==='Enter')$($('#ncode').value?'#njoin':'#nplay').click()};
  const plain=()=>history.replaceState(null,'',location.pathname);
  $('#nclose').onclick=()=>{leave();$('#net').hidden=true;plain();H.menu()};$('#nleave').onclick=()=>{leave();plain();draw();H.menu()};
  $('#nstart').onclick=start;$('#npaint').onclick=()=>{$('#net').hidden=true;H.garage()};$('#ncar').onchange=e=>{S.car=okCar(e.target.value);H.save();recar();draw()};
  $('#nopt').onchange=e=>{const k=e.target.dataset.n;if(!net?.host||!k)return;const v=e.target.value;cfg=okCfg({...cfg,[k]:isNaN(+v)?v:+v});store.set('net',cfg);give();lend();share()};
  $('#ncopy').onclick=async()=>{const b=$('#ncopy'),u=link();try{await navigator.clipboard.writeText(u);b.textContent='Link copied'}catch{b.textContent='Copy it from below';$('#nlink').hidden=false;$('#nlink').value=u;$('#nlink').select()}setTimeout(()=>b.textContent='Copy link',2500)};
  addEventListener('pagehide',()=>net?.close());
  // a page in the background is not drawn, but its share of the race has to go on: this clock keeps running there
  M.pulse=f=>{try{worker=new Worker(URL.createObjectURL(new Blob(['setInterval(()=>postMessage(0),50)'],{type:'text/javascript'})));worker.onmessage=()=>{if(document.hidden&&R)f()}}catch{}};
  return M}
