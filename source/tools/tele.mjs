// tele.mjs track  s,yawDeg,pitchDeg,fov ... (yaw relative to the road, + = left)
import {open} from './shot.mjs';import fs from 'fs';import {execSync} from 'child_process';const [,,k,...L]=process.argv;const {b,p}=await open('http://localhost:5200/index.html',{w:960,h:540});p.setDefaultTimeout(280000);
await p.evaluate(k=>{window.__noblur=1;__v.S.q=1;__v.S.track=k;__v.S.line=0;__v.R.warm=async()=>{};return __v.race()},k);await p.waitForFunction("__v.mode==='race'");
for(const [i,a] of L.entries()){const u=await p.evaluate(([s,y,pt,f,up])=>{const v=__v,c=v.R.cam;/* a negative place means the n-th braking zone */if(s<=-100){const t=v.W.track,z=[];let r=0;for(let i=0;i<t.n;i++){if(Math.abs(t.line[i])>t.hw-1.9)r++;else{if(r>5)z.push([r,i*2-r]);r=0}}z.sort((a,b)=>b[0]-a[0]);const q=z[Math.min(z.length-1,-s-100)][1];y=-Math.sign(t.line[q/2|0])*Math.abs(y);s=q-12}else if(s<0){const t=v.W.track,z=[];let r=0;for(let i=0;i<t.n-1;i++){if(t.v[i+1]<t.v[i]-.12)r++;else{if(r>8)z.push([r,i*2]);r=0}}z.sort((a,b)=>b[0]-a[0]);s=z[Math.min(z.length-1,-s-1)][1]-38}v.setGo();v.cam=0;v.P.reset(s,0);v.step(1/120);for(let j=0;j<30;j++){v.sync(1/60);v.camera(.05)}const P=v.P;const a=P.yaw+y*Math.PI/180;c.position.set(P.x,P.y+(up||2.2),P.z);c.fov=f;c.updateProjectionMatrix();c.lookAt(P.x+Math.sin(a)*100,P.y+(up||2.2)+Math.tan(pt*Math.PI/180)*100,P.z+Math.cos(a)*100);c.updateMatrixWorld();v.R.frame(v.W.cars[0].group.position,0,2);return v.R.r.domElement.toDataURL('image/jpeg',.92)},a.split(',').map(Number));fs.writeFileSync(`shots/t${i}.jpg`,Buffer.from(u.split(',')[1],'base64'))}await b.close();
execSync(`python3 -c "
from PIL import Image,ImageDraw
S='${L.join(' ')}'.split();n=len(S);W=Image.new('RGB',(1920,540*((n+1)//2)))
for i in range(n):
  im=Image.open(f'shots/t{i}.jpg').convert('RGB').resize((960,540));ImageDraw.Draw(im).text((8,8),S[i]);W.paste(im,(i%2*960,i//2*540))
W.save('shots/tele.jpg',quality=90)"`)
