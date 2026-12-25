import json,math,struct,os,io,numpy as np,urllib.request,concurrent.futures as cf
from geo import *
P=proj('tyo');R=np.array(json.load(open('route_tyo.json')))
BASE='https://assets.cms.plateau.reearth.io/assets/'
SETS={'m':'b5/b5f79e-0c6c-4fc7-adde-6522014243a2/13103_minato-ku_pref_2025_citygml_1_op_bldg_3dtiles_13103_minato-ku_lod2','c':'28/07d0a1-b6be-46ef-bd87-4f0683b5ef6e/13101_chiyoda-ku_pref_2025_citygml_1_op_bldg_3dtiles_13101_chiyoda-ku_lod2'}
jobs=[]
for s,u in SETS.items():
    d=json.loads(urllib.request.urlopen(BASE+u+'/tileset.json').read())
    def w(t):
        ch=t.get('children',[])
        r=t.get('content',t).get('boundingVolume',t['boundingVolume'])['region'];x0,y1=P(math.degrees(r[1]),math.degrees(r[0]));x1,y0=P(math.degrees(r[3]),math.degrees(r[2]))
        dx=np.maximum(np.maximum(x0-R[:,0],R[:,0]-x1),0);dy=np.maximum(np.maximum(y0-R[:,1],R[:,1]-y1),0);dist=np.hypot(dx,dy).min()
        if not ch and dist<330:jobs.append((s,u,t['content'].get('uri') or t['content']['url'],round(float(dist)),[x0,x1,y0,y1]))
        for c in ch:w(c)
    w(d['root'])
print(len(jobs))
def g(j):
    f=f"pl/{j[0]}_{os.path.basename(j[2])}"
    if not os.path.exists(f):
        for _ in range(3):
            try:open(f,'wb').write(urllib.request.urlopen(BASE+j[1]+'/'+j[2],timeout=60).read());break
            except Exception as e:print(e)
    return os.path.getsize(f)
with cf.ThreadPoolExecutor(12) as x:s=list(x.map(g,jobs))
print(sum(s)/1e6,'MB');json.dump(jobs,open('pljobs.json','w'))
