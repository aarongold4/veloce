import {open,save} from './shot.mjs';const H={
ama:[5290,{cars:[['hyper',0,-1.1,{color:'#d4141c',finish:'candy',livery:'none',rim:'#15171a'}],['p911',13,1.6,{color:'#f4efe4'}]],cam:[-6.6,.9,1.55],at:[9,-.4,1.9],fov:50}],
tlv:[690,{cars:[['falco',0,-1.4,{livery:'none'}],['rx7',12,2.2,{}]],cam:[-6.4,.6,1.35],at:[9,.8,2.4],fov:52}],
lax:[1010,{cars:[['strale',0,-1.4,{}],['gtr',12,2.2,{}]],cam:[-6.4,.6,1.35],at:[9,.8,2.9],fov:52}],
tyo:[1120,{cars:[['gtr',0,-1.2,{}],['concept',9,2.6,{}]],cam:[-6.4,-3.6,1.15],at:[6,2.2,2.6],fov:50}]};
for(const k of process.argv.slice(2)){const {b,p}=await open('http://localhost:5200/wtest.html?k='+k,{w:1600,h:900});await p.waitForFunction('window.ready',null,{timeout:240000});save(`shots/h_${k}.jpg`,await p.evaluate(([s,o])=>hero(s,o),H[k]));await b.close()}
