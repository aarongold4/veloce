const lum=c=>c[0]*.3+c[1]*.59+c[2]*.11,sat=c=>Math.max(...c)-Math.min(...c);
const wh=c=>lum(c)<.22?'rubber':'rim';
const M=(...a)=>{const m={};for(const s of a)for(const [k,v] of Object.entries(s))for(const i of v)m[i]=k;return m};
export const C={
 malibu:{src:'55aa8011',pillar:.66,len:4.93,map:M({paint:[0],chrome:[1],trim:[2,5,8],red:[3,7],rim:[4,10],amber:[6],glass:[9],rubber:[11]})},
 tesla:{src:'3a602469',len:4.69,map:M({paint:[0],trim:[1,12],glass:[2,3],amber:[4],mirror:[5],chrome:[6,13],lamp:[7,8],red:[9],rubber:[10],rim:[11],skip:[14,15,16,17,18,19,20,21,22]})},
 cx5:{src:'0ca0354c',len:4.55,map:M({red:[0],trim:[1,5],lens:[2],paint:[3],rim:[4],glass:[6],rubber:[7]})},
 tiguan:{src:'0a11d748',len:4.49,map:{...M({chrome:[3],trim:[1,2,0,8],paint:[4],red:[5],glass:[6],lamp:[7]}),9:wh}},
 eclass:{src:'119c5e10',bud:[24000,8000,1900],back:1,len:4.88,map:M({trim:[0,1,3,14],glass:[2],chrome:[4],lamp:[5],skip:[6,7,8,15],paint:[9],red:[10],lens:[11],rim:[12],rubber:[13]})},
 golf:{src:'8171332b',len:4.15,map:M({paint:[0,21,18],trim:[1,3,6,8,32,30,27,25],plate:[],chrome:[4,9,26],mirror:[7],red:[10,12,13,14],amber:[11,15,17],glass:[16,29],rubber:[19,20],lens:[22],rim:[23,24],skip:[2,5,28,31]})},
 micra:{src:'7b23a6f6',bud:[17000,13500,3000],len:3.70,map:M({trim:[0,6,10,14,15],rim:[1],rubber:[2,3],paint:[4],glass:[5],lens:[7],red:[8],chrome:[9,11],amber:[12],skip:[13]})},
 mazda3:{src:'4a169a5d',len:4.47,map:M({trim:[13,20,22,24,3,4,9,8,23,16,17,18],rubber:[1,5],rim:[0,7,2,6],chrome:[15,14,21,25,29],paint:[19],lens:[27],red:[28],glass:[32],skip:[10,11,12,26,30,31]})},
 damas:{src:'70f8556e',len:3.49,seats:[0,-.95,-1.8],seat:1.15,map:M({rubber:[0],mirror:[1],red:[2,12],paint:[3],trim:[4,7,10,14,6],glass:[5],lamp:[13],gloss:[8],amber:[9],lens:[11],rim:[15]})},
 f500:{src:'c6d45b66',by:.80,len:2.97,seat:1.05,seats:[0,-.6],map:M({chrome:[0],rim:[1,10],rubber:[2],trim:[3,6],glass:[4],paint:[5],skip:[7],red:[8],amber:[9]})},
 uno:{src:'cf685e42',tyre:.68,len:3.64,map:{0:(c)=>lum(c)>.62&&sat(c)<.2?'paint':sat(c)>.3?'red':'trim',1:(c)=>c[0]>.4&&c[1]<.35?'red':c[0]>.5&&c[2]<.35?'amber':'lamp',2:'glass',3:wh}},
 panda:{src:'ba4c6c17',pick:g=>g[2]<0,len:3.41,map:M({paint:[0],trim:[1,2,3,15],lamp:[4],amber:[5],mirror:[6],glass:[7,11],lens:[],red:[9,8],rim:[10],rubber:[12],skip:[13,14,16,17,18]})},
 vespa:{src:'87077495',back:1,len:1.68,moto:1,plate:null,bud:[9000,2200,500],map:{0:'paint',1:'rim',2:c=>c[0]>.35&&c[1]<.3?'red':'lamp',3:'rubber',4:'trim',5:'chrome'}},
 vino:{src:'2205f4e6',len:1.68,moto:1,plate:null,bud:[10000,2400,500],map:{0:c=>c[2]>c[0]+.12?'paint':'gloss',1:c=>'gloss',2:c=>c[0]>.4&&c[1]<.35?'red':'lamp',3:'lens',4:wh,5:'skip'}},
 sylphy:{src:'26b14a10',len:4.63,map:M({paint:[0],red:[1],trim:[2,9,12,13,3],lamp:[4],rubber:[5],skip:[14,8],glass:[7],chrome:[15,10,11,16,17,18,19,20,21,24,6],rim:[22,23]})},
 smart:{src:'69cf2fe2',len:2.50,seats:[0],seat:1.0,map:{0:'rim',1:'trim',2:'glass',3:(c,L)=>'red',4:'paint',5:'trim',6:'gloss',7:'gloss'}},
 pickup:{src:'501c2fa5',len:5.30,map:M({paint:[0],trim:[1,8,10,12,14,16,17],rim:[2],red:[3],amber:[4],lens:[5,13],lamp:[6],mirror:[7],glass:[9],rubber:[11],skip:[15,18,19]})},
 juke:{src:'d0649b08',pick:g=>g[0]<2.8,len:4.135,map:M({paint:[0],trim:[1,5,12],lens:[2,9],chrome:[3],lamp:[4],glass:[6],amber:[8],red:[10,11],mirror:[13],rubber:[14],rim:[15],skip:[7]})},
 vitara:{src:'6c2f647e',belt:.69,len:4.175,map:{0:(c)=>c[0]>c[1]+.25?'paint':lum(c)>.45?'chrome':'gloss',1:c=>c[0]>.35&&c[1]<.3?'red':'lamp',2:wh,3:'trim',4:'glass'}},
 sentra:{src:'4e261bd2',len:4.62,map:M({chrome:[0,1],paint:[2],trim:[3],rubber:[4],rim:[5],red:[6],glass:[7]})},
 mini:{src:'1d4b375d',back:1,len:3.70,map:M({trim:[0,7,8,9,6],lens:[1],rim:[2],rubber:[3],paint:[4],glass:[5]})}};
