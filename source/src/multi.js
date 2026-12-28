// Racing with friends: the lobby, who is in it, and what the computers tell each other before, during and after a race.
import {Net,WHY} from './net.js';import {pack} from './remote.js';import {FINISH,LIVERIES} from './paint.js';
const $=s=>document.querySelector(s),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
export const cleanName=s=>String(s??'').replace(/[\u0000-\u001f<>&"\u200b-\u200f\u202a-\u202e]+/g,'').replace(/\s+/g,' ').trim().slice(0,14);
const HEX=/^#[0-9a-f]{6}$/i;
// Another player's paint, with anything that is not a known paint option replaced
export const cleanSpec=(d,s)=>{const o={...d,num:27,wing:''};if(s&&typeof s==='object'){for(const k of ['color','accent','rim','cal'])if(HEX.test(s[k]))o[k]=s[k];if(Object.hasOwn(FINISH,s.finish))o.finish=s.finish;if(LIVERIES.some(l=>l.id===s.livery))o.livery=s.livery;const n=parseInt(s.num);if(n>=0&&n<100)o.num=n;o.wing=s.wing==='1'?'1':''}return o};
const AIN=['Rossi','Tanaka','Levi','Moreau','Schmidt','Okafor','Silva'];
// everybody in much the same machine: only the looks, the sound and the driver differ
export const EQUAL={hp:702,mass:1430,top:335,grip:1.12};
// H: {S,CARS,TR,store,specOf,race(R),menu(),lobbyCar(),stop(),early(track)}
export function multi(H){const {S,CARS,TR,store}=H;let net=null,list=[],cfg=null,racing=false,R=null,sent=0,mine='',note='',busy=false,rid=0,held=null,worker=null;
  const me=()=>({name:mine,car:S.car,spec:H.specOf(S.car)});const okCar=c=>CARS.some(x=>x.id===c)?c:'falco';
  const okCfg=c=>({track:TR.some(t=>t[0]===c?.track)?c.track:'tlv',laps:[1,2,3,5].includes(c?.laps)?c.laps:3,ai:c?.ai?1:0,diff:[0,1,2].includes(c?.diff)?c.diff:1,eq:c?.eq?1:0});
  // the host's choices replace your own only while you are in the race; your settings come back afterwards
  const lend=()=>{held??={track:S.track,laps:S.laps,diff:S.diff};S.track=cfg.track;S.laps=cfg.laps;S.diff=cfg.diff;H.early()},give=()=>{if(held){Object.assign(S,held);held=null}};
  const M={get on(){return !!net},get race(){return R},get held(){return held},cfgEq:()=>!!cfg?.eq,get host(){return !!net?.host},now:()=>net?net.now():performance.now(),open,leave,showLobby,
    // called by the game once this computer has the track ready
    loaded(){if(!R)return;R.ready=true;if(net.host){R.wait.delete('1');check()}else net.send('1',{k:'loaded',rid:R.rid})},
    // cars: the list of cars this computer is in charge of, as [entry number, state]
    tick(cars,hits){if(!net||!R)return;const t=net.now();for(const h of hits)out({k:'hit',rid:R.rid,n:h[0],h:h.slice(1)});if(t-sent<48)return;sent=t;
      if(net.host){const L=[];for(const [n,o,rm] of cars)if(rm){if(o.q)L.push([n,Math.round(o.q.t),o.q.x,o.q.z,o.q.yaw,o.q.vx,o.q.vz,o.q.w,o.steer,o.br,Math.round(o.rpm),o.q.dist,o.dmg,o.done||0])}else L.push(pack(n,o,t));net.all({k:'snap',rid:R.rid,c:L},true)}else{const [n,o]=cars[0];net.send('1',{k:'s',rid:R.rid,c:pack(n,o,t)},true);if(t-(M.pt||0)>2500){M.pt=t;net.ping()}}},
    // someone crossed the line: sent so that it cannot get lost
    done(n,t){out({k:'done',rid:R.rid,n,t:+t.toFixed(3)});R?.fin.add(n)},
    back(){if(net?.host){net.all({k:'back',rid:R?.rid});end()}else{R=null;net.quick=false;H.stop();showLobby()}},
    // racers still on the road, other than computer cars
    left(){return R?R.grid.filter(e=>!e.ai&&!e.gone&&!R.fin.has(e.n)).length:0}};
  const out=m=>!net?0:net.host?net.all(m):net.send('1',m);
  const entry=id=>R?.grid.find(e=>e.id===id&&!e.gone);
  function check(){if(!R||R.at||!R.ready)return;if(R.wait.size&&performance.now()<R.late){M.waiting?.([...R.wait].map(i=>entry(i)?.name).filter(Boolean));return}R.at=net.now()+4600;net.all({k:'go',rid:R.rid,at:R.at,h:net.now()})}
  setInterval(()=>{if(R&&net?.host&&!R.at)check()},500);
  function end(){R=null;racing=false;net.quick=false;H.stop();share();showLobby()}
  function start(){if(!net?.host||busy)return;const P=list.filter(p=>p.on);if(P.length<2)return;const hs=P.slice(0,8);for(let i=hs.length-1;i>0;i--){const j=Math.random()*(i+1)|0;[hs[i],hs[j]]=[hs[j],hs[i]]}
    const grid=[],nA=cfg.ai?8-hs.length:0,first=Math.random()*CARS.length|0;for(let k=0;k<nA;k++)grid.push({ai:1,k,name:AIN[k],car:CARS[(first+k)%CARS.length].id});for(const p of hs)grid.push({id:p.id,name:p.name,car:p.car,spec:p.spec});grid.forEach((e,n)=>e.n=n);
    racing=true;share();const m={k:'start',rid:++rid,cfg,grid};net.all(m);go(m)}
  function go(m){R={rid:m.rid,me:net.id,host:net.host,grid:m.grid,at:0,ready:false,fin:new Set(),wait:new Set(m.grid.filter(e=>!e.ai).map(e=>e.id)),late:performance.now()+90000};net.quick=true;lend();$('#net').hidden=true;H.race(R)}
  const share=()=>{if(net?.host){net.all({k:'lobby',l:list.filter(p=>p.on).map(({id,name,car})=>({id,name,car})),cfg,racing});draw()}};
  // the first message can overtake the news that the connection is open, so either one signs a player in
  const seat=id=>{let p=list.find(p=>p.id===id);if(!p){p={id,name:'',car:'falco',on:false};list.push(p)}return p};
  function got(from,m){if(net.host){const p=m.k==='hi'?seat(from):list.find(p=>p.id===from);
      if(m.k==='hi'&&p){p.name=cleanName(m.name)||'Player '+from;let n=2;const b=p.name.slice(0,11);while(list.some(q=>q!==p&&q.on&&q.name===p.name))p.name=b+' '+n++;p.car=okCar(m.car);p.spec=cleanSpec(CARS.find(c=>c.id===p.car).def,m.spec);p.on=true;share();return}
      if(!R||m.rid!==R.rid)return;const e=entry(from);if(!e)return;
      if(m.k==='loaded'){R.wait.delete(from);if(R.at)net.send(from,{k:'go',rid:R.rid,at:R.at,h:net.now()});check()}
      else if(m.k==='s'&&Array.isArray(m.c)&&m.c[0]===e.n)M.onCar?.(m.c);
      else if(m.k==='hit'&&m.n===e.n&&Array.isArray(m.h)){M.onHit?.(e.n,m.h);net.all({k:'hit',rid:R.rid,n:e.n,h:m.h},false,from)}
      else if(m.k==='done'&&m.n===e.n&&Number.isFinite(m.t)){R.fin.add(e.n);M.onDone?.(e.n,m.t);net.all({k:'done',rid:R.rid,n:e.n,t:m.t},false,from)}
      return}
    if(m.k==='lobby'&&Array.isArray(m.l)){list=m.l.slice(0,8).map(p=>({id:String(p.id),name:cleanName(p.name),car:okCar(p.car),on:true}));cfg=okCfg(m.cfg);racing=!!m.racing;if(!R){give();lend()}draw();return}
    if(m.k==='start'&&Array.isArray(m.grid)&&m.grid.length<=8){if(R)return;cfg=okCfg(m.cfg);const g=m.grid.map((e,n)=>({n,ai:e.ai?1:0,k:(e.k|0)%7,id:e.ai?undefined:String(e.id),name:cleanName(e.name),car:okCar(e.car),spec:e.ai?null:cleanSpec(CARS.find(c=>c.id===okCar(e.car)).def,e.spec)}));if(g.some(e=>e.id===net.id)){racing=true;H.leaveGarage();go({rid:m.rid,grid:g})}return}
    if(!R||m.rid!==R.rid)return;
    if(m.k==='go'&&Number.isFinite(m.at)){net.hint(m.h);R.at=m.at;M.waiting?.(null)}else if(m.k==='snap'&&Array.isArray(m.c)){const mn=entry(net.id)?.n;for(const c of m.c.slice(0,8))if(Array.isArray(c)&&c[0]!==mn)M.onCar?.(c)}
    else if(m.k==='hit'&&Array.isArray(m.h))M.onHit?.(m.n,m.h);else if(m.k==='done'&&Number.isFinite(m.t)){R.fin.add(m.n);M.onDone?.(m.n,m.t)}
    else if(m.k==='gone'){const e=R.grid[m.n];if(e){e.gone=true;M.onGone?.(e)}}
    else if(m.k==='back'){R=null;racing=false;net.quick=false;H.stop();showLobby()}}
  const hooks={msg(f,m){try{got(f,m)}catch(e){console.error(e)}},open(id){if(net.host){seat(id);share()}else{net.send('1',{k:'hi',...me()});note='';busy=false;draw()}},
    gone(id){const e=entry(id);list=list.filter(p=>p.id!==id);if(e){e.gone=true;R.wait.delete(id);net.all({k:'gone',rid:R.rid,n:e.n});M.onGone?.(e);check()}share()},
    lost(){const was=R;net=null;racing=false;list=[];busy=false;if(was){R=null;/* the race goes on alone, still over the host's laps */M.onHostGone?.(was)}else give();note=was?'':'The host has left, so this race is closed.';if(!was){H.leaveGarage();draw();$('#net').hidden=false}}};
  async function make(){if(busy)return;busy=true;note='Opening a race';draw();const n=new Net(hooks);try{await n.make();net=n;rid=Math.random()*1e6|0;cfg=okCfg(store.get('net',{track:S.track,laps:S.laps,ai:1,diff:S.diff,eq:1}));list=[{id:'1',...me(),on:true}];lend();note=''}catch(e){note=e.message}busy=false;draw()}
  async function join(code){if(busy)return;code=String(code).toUpperCase().replace(/[^A-Z0-9]/g,'').slice(0,5);if(code.length<5){note='A race code has five letters or numbers.';draw();return}busy=true;note='Joining '+code;draw();const n=new Net(hooks);net=n;try{await n.join(code)}catch(e){net=null;busy=false;note=e.message;draw()}}
  function leave(){const n=net;net=null;R=null;racing=false;list=[];give();busy=false;note='';n?.close()}
  const link=()=>{const u=new URL(location.pathname,location.origin);u.searchParams.set('race',net.code);return u.href};
  function showLobby(){$('#net').hidden=false;draw()}
  function open(code){mine=store.get('name','');note='';$('#net').hidden=false;draw();
    // everybody has to run the same version, so a page left open since before an update is refreshed first
    if(import.meta.env.PROD&&!net)fetch('v.txt?'+Date.now(),{cache:'no-store'}).then(r=>r.ok?r.text():'').then(v=>{let seen='';try{seen=sessionStorage.veloceV}catch{}if(v&&v.length<20&&v.trim()!==__V__&&seen!==v){try{sessionStorage.veloceV=v}catch{}location.replace(location.pathname+'?u='+Date.now()+(code?'&race='+code:''))}}).catch(()=>{});
    if(code){$('#ncode').value=code;if(mine)join(code);else{note='Enter your name to join race '+code+'.';draw();$('#nname').focus()}}}
  // the lobby is rebuilt only where something changed, so an open list or a half-typed name is left alone
  const put=(q,h)=>{const e=$(q);if(e.dataset.h!==h){e.dataset.h=h;e.innerHTML=h}};
  function draw(){const inn=net&&cfg&&list.length;$('#nin').hidden=!!inn;$('#nlob').hidden=!inn;$('#nnote').textContent=note;for(const b of document.querySelectorAll('#nin button'))b.disabled=busy;if(!$('#nname').value&&mine)$('#nname').value=mine;if(!inn)return;
    $('#ncodeb').textContent=net.code;const t=TR.find(t=>t[0]===cfg.track),hs=net.host;
    put('#nlist',list.map(p=>`<li><b>${esc(p.name||'Joining')}${p.id===net.id?' (you)':''}</b><span>${esc(CARS.find(c=>c.id===p.car).name)}${p.id==='1'?', host':''}</span></li>`).join('')+(list.length<8?`<li class="free">${8-list.length} ${list.length===7?'place':'places'} free</li>`:''));
    const op=(k,n,l)=>`<label><span>${n}</span>${hs?`<select data-n="${k}">${l.map(([v,x])=>`<option value="${v}" ${cfg[k]===v?'selected':''}>${x}</option>`).join('')}</select>`:`<b>${l.find(x=>x[0]===cfg[k])?.[1]}</b>`}</label>`;
    put('#nopt',op('track','Track',TR.map(t=>[t[0],t[1]]))+(cfg.track!=='ama'?op('laps','Laps',[[1,'1'],[2,'2'],[3,'3'],[5,'5']]):'')+op('eq','Cars',[[1,'Equal speed'],[0,'Real power']])+op('ai','Computer cars',[[1,'Fill the grid'],[0,'None']])+(cfg.ai?op('diff','Computer drivers',[[0,'Easy'],[1,'Normal'],[2,'Hard']]):''));
    $('#nhero').style.backgroundImage=`linear-gradient(#07080bc4,#07080be6),url(a/ui/${cfg.track}.webp?v=${__V__})`;
    put('#ncar',CARS.map(c=>`<option value="${c.id}" ${c.id===S.car?'selected':''}>${c.name}</option>`).join(''));$('#ncar').value=S.car;
    const on=list.filter(p=>p.on!==false).length,g=$('#nstart');g.hidden=!hs;g.disabled=on<2;$('#nwait').textContent=hs?(on<2?'Send the link to a friend. You can start as soon as someone joins.':''):racing?'A race is on. You are in the next one.':'The host starts the race.'}
  const recar=()=>{if(!net)return;if(net.host){Object.assign(list.find(p=>p.id==='1'),me());share()}else net.send('1',{k:'hi',...me()})};M.recar=recar;
  const named=()=>{mine=cleanName($('#nname').value);if(!mine){note='Enter your name first.';draw();$('#nname').focus();return false}store.set('name',mine);return true};
  $('#nmake').onclick=()=>named()&&make();$('#njoin').onclick=()=>named()&&join($('#ncode').value);$('#ncode').onkeydown=$('#nname').onkeydown=e=>{if(e.key==='Enter'&&$('#ncode').value)$('#njoin').click()};
  $('#nclose').onclick=()=>{leave();$('#net').hidden=true;history.replaceState(null,'',location.pathname);H.menu()};$('#nleave').onclick=()=>{leave();history.replaceState(null,'',location.pathname);draw();H.menu()};
  $('#nstart').onclick=start;$('#npaint').onclick=()=>{$('#net').hidden=true;H.garage()};$('#ncar').onchange=e=>{S.car=okCar(e.target.value);H.save();recar();draw()};
  $('#nopt').onchange=e=>{const k=e.target.dataset.n;if(!net?.host||!k)return;const v=e.target.value;cfg=okCfg({...cfg,[k]:isNaN(+v)?v:+v});store.set('net',cfg);give();lend();share()};
  $('#ncopy').onclick=async()=>{const b=$('#ncopy'),u=link();try{await navigator.clipboard.writeText(u);b.textContent='Link copied'}catch{b.textContent='Copy it from below';$('#nlink').hidden=false;$('#nlink').value=u;$('#nlink').select()}setTimeout(()=>b.textContent='Copy link',2500)};
  addEventListener('pagehide',()=>net?.close());
  // a page in the background is not drawn, but its share of the race has to go on: this clock keeps running there
  M.pulse=f=>{try{worker=new Worker(URL.createObjectURL(new Blob(['setInterval(()=>postMessage(0),50)'],{type:'text/javascript'})));worker.onmessage=()=>{if(document.hidden&&R)f()}}catch{}};
  return M}
