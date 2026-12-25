import {chromium} from 'playwright-core';import fs from 'fs';
export async function open(url,{w=960,h=540}={}){const b=await chromium.launch({executablePath:'/opt/pw-browsers/chromium',args:['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']}).catch(async e=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader']}));
const p=await b.newPage({viewport:{width:w,height:h}});p.on('console',m=>console.log('[c]',m.text().slice(0,400)));p.on('pageerror',e=>console.log('[e]',e.message.slice(0,600)));await p.goto(url);return {b,p}}
export const save=(f,d)=>fs.writeFileSync(f,Buffer.from(d.split(',')[1],'base64'));
