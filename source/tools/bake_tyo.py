import json,math,struct,io,os,numpy as np,DracoPy;from PIL import Image
from geo import *
Image.MAX_IMAGE_PIXELS=None
P=proj('tyo');R=np.array(json.load(open('route_tyo.json')));la0,lo0=CFG['tyo']['o']
a=6378137.;f=1/298.257222101;e2=f*(2-f)
def ecef(la,lo,h):
    la,lo=math.radians(la),math.radians(lo);N=a/math.sqrt(1-e2*math.sin(la)**2);return np.array([(N+h)*math.cos(la)*math.cos(lo),(N+h)*math.cos(la)*math.sin(lo),(N*(1-e2)+h)*math.sin(la)])
O=ecef(la0,lo0,0);sl,cl,so,co=math.sin(math.radians(la0)),math.cos(math.radians(la0)),math.sin(math.radians(lo0)),math.cos(math.radians(lo0))
M=np.array([[-so,co,0],[cl*co,cl*so,sl],[sl*co,sl*so,-cl]]) # east, up, south
from scipy.spatial import cKDTree
S=[]
for p,q in zip(R,R[1:]):
    n=max(1,int(math.dist(p,q)/4));S+=[p+(q-p)*i/n for i in range(n)]
T=cKDTree(np.array(S))
blds=[]
for s,u,uri,dist,bb in json.load(open('pljobs.json')):
    fn=f"pl/{s}_{os.path.basename(uri)}";b=open(fn,'rb').read();m,v,l,fj,fb,bj,bbn=struct.unpack('<4sIIIIII',b[:28]);g=b[28+fj+fb+bj+bbn:]
    n=struct.unpack('<I',g[12:16])[0];j=json.loads(g[20:20+n]);bo=20+n+8;c=np.array(j['extensions']['CESIUM_RTC']['center'])
    bt=json.loads(b[28+fj+fb:28+fj+fb+bj])
    view=lambda i:g[bo+j['bufferViews'][i].get('byteOffset',0):bo+j['bufferViews'][i].get('byteOffset',0)+j['bufferViews'][i]['byteLength']]
    imgs=[Image.open(io.BytesIO(view(i['bufferView']))).convert('RGB') for i in j.get('images',[])]
    for p in j['meshes'][0]['primitives']:
        x=p['extensions']['KHR_draco_mesh_compression'];d=DracoPy.decode(view(x['bufferView']));at={q['unique_id']:q['data'] for q in d.attributes}
        X=x['attributes'];pos=np.asarray(at[X['POSITION']],float);nor=np.asarray(at[X['NORMAL']],float) if 'NORMAL' in X else None
        sw=lambda q:np.stack([q[:,0],-q[:,2],q[:,1]],1)
        E=(sw(pos)+c-O)@M.T;Nn=sw(nor)@M.T if nor is not None else None
        uv=np.asarray(at[X['TEXCOORD_0']],float) if 'TEXCOORD_0' in X else None;bid=np.asarray(at[X['_BATCHID']]).reshape(-1).astype(int);F=np.asarray(d.faces).reshape(-1,3)
        mt=j['materials'][p['material']].get('pbrMetallicRoughness',{});tex=mt.get('baseColorTexture');img=imgs[j['textures'][tex['index']]['source'] if 'source' in j['textures'][tex['index']] else list(j['textures'][tex['index']]['extensions'].values())[0]['source']] if tex else None
        fb_=bid[F[:,0]]
        for q in np.unique(fb_):
            fs=F[fb_==q];us=np.unique(fs);cc=E[us];dd,_=T.query(cc[:,[0,2]]);dm=dd.min()
            blds.append(dict(id=bt['gml_id'][q],P=E[fs],N=Nn[fs] if Nn is not None else None,U=uv[fs] if uv is not None and img is not None else None,img=img,d=dm))
print(len(blds),'parts')
G={}
for b in blds:G.setdefault(b['id'],[]).append(b)
print(len(G),'buildings');import pickle
out=[]
for k,ps in G.items():
    P0=np.concatenate([p['P'].reshape(-1,3) for p in ps]);lo=P0[:,1].min();c=P0.mean(0);h=P0[:,1].max()-lo;out.append((k,c[0],c[2],lo,h,min(p['d'] for p in ps),sum(len(p['P']) for p in ps)))
d=np.array([o[5] for o in out]);print('near<9',(d<9).sum(),'<60',(d<60).sum(),'<150',(d<150).sum(),'tris',sum(o[6] for o in out),'tris<200',sum(o[6] for o in out if o[5]<200))
la,lo_=35.65858,139.74543;tx=P(la,lo_);print('tower',tx,[ (round(o[1]-tx[0]),round(o[2]-tx[1]),round(o[4]),round(o[5])) for o in sorted(out,key=lambda o:math.dist(o[1:3],tx))[:4]])
print('tall',[(round(o[1]),round(o[2]),round(o[4]),round(o[5])) for o in sorted(out,key=lambda o:-o[4])[:8]])
pickle.dump(G,open('tyo.pkl','wb'))
