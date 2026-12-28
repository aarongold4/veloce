# Tokyo's parks, second pass: who walks on which path, who sits on which bench, and clipped azaleas and taller shrubs under the trees behind.
import json,math,numpy as np,shutil,os
from PIL import Image
from scipy.spatial import cKDTree
R='/home/claude/veloce/a/city/';c=json.load(open(R+'tyo.json'));g=c['ground'];a=np.array(Image.open(R+'tyo_g.webp'))[:g['h']];GR=a[...,1].astype(float)
at=lambda x,z:GR[np.clip((np.asarray(z)-g['y0']).astype(int),0,g['h']-1),np.clip((np.asarray(x)-g['x0']).astype(int),0,g['w']-1)]
rng=np.random.default_rng(11);q=np.array(c['pts'])[:,[0,2]];n=len(q);t=np.gradient(q,axis=0);t/=np.hypot(*t.T)[:,None];T=cKDTree(q)
paths=[np.array(p) for p in c['path']];ln=[np.hypot(*np.diff(p,axis=0).T).sum() for p in paths]
walk=[]
for i,l in enumerate(ln):
    if l<30:continue
    for k in range(max(1,round(l/27))):
        s=rng.random()*2*l;v=int(rng.integers(0,5));walk.append([v,i,round(float(s),1),round(float(rng.random()),4),.0])
        if rng.random()<.42:walk.append([(v+1+int(rng.integers(0,3)))%5,i,round(float(s+.12),1),round(float(rng.random()),4),1])
sit=[]
for b in c['bench']:
    r=rng.random()
    if r<.42:continue
    f=np.array([math.sin(b[3]),math.cos(b[3])]);s=np.array([f[1],-f[0]]);w=[(5+int(rng.integers(0,4)),.42*(1 if rng.random()<.5 else -1)+rng.uniform(-.05,.05))] if r<.72 else [(7 if r<.8 else 5,-.40),(6,.36)]
    for v,o in w:p=np.array([b[0],b[2]])+s*o-f*.09;sit.append([round(float(p[0]),2),0,round(float(p[1]),2),round(b[3]+float(rng.uniform(-.06,.06))+(.0 if len(w)<2 else (-.18 if o>0 else .18)),3),v,round(float(rng.random()),4)])
# shrubs: groups of clipped domes, a taller loose one behind some of them
PP=cKDTree(np.vstack([np.vstack([np.linspace(p[i],p[i+1],4) for i in range(len(p)-1)]) for p in paths]));tr=cKDTree(np.array([v[:3] for v in c['trees']])[:,[0,2]]);BB=cKDTree(np.array([[b[0],b[2]] for k in('bench','lan','hedge') for b in c[k]]+[[v[0],v[2]] for k in('crowd','prop','vend','board','park') for v in c.get(k,[])]))
az=[];ta=[];pts=[]
def ok(p,r):
    if min(at(p[0]+r*math.cos(u),p[1]+r*math.sin(u)) for u in np.arange(0,6.3,.8))<150:return False
    return PP.query(p)[0]>1.25+r and tr.query(p)[0]>.35+r*.75 and BB.query(p)[0]>r+.75 and T.query(p)[0]>13.5 and all(math.hypot(p[0]-x,p[1]-z)>(r+e)*.80 for x,z,e in pts)
for i in range(0,n,2):
    for sd in(-1,1):
        for _ in range(3):
            l=sd*rng.uniform(15,48);p=q[i]+np.array([-t[i,1],t[i,0]])*l+rng.uniform(-1,1,2)
            if at(*p)<150 or T.query(p)[0]<abs(l)*.9 or PP.query(p)[0]>26 or rng.random()>.40:continue
            m=int(rng.integers(2,7));an=rng.random()*6.3;x=p.copy()
            for j in range(m):
                r=rng.uniform(.55,1.05)
                if ok(x,r):pts.append((x[0],x[1],r));az.append([round(float(x[0]),2),0,round(float(x[1]),2),round(float(rng.random()*6.3),2),round(float(r),2),round(float(rng.uniform(.62,.85)),2)])
                an+=rng.uniform(-.7,.7);x=x+np.array([math.cos(an),math.sin(an)])*rng.uniform(1.1,1.7)
            if rng.random()<.5:
                y=p+rng.uniform(-2.2,2.2,2);r=rng.uniform(.8,1.15)
                if ok(y,r):pts.append((y[0],y[1],r));ta.append([round(float(y[0]),2),0,round(float(y[1]),2),round(float(rng.random()*6.3),2),round(float(r),2),round(float(rng.uniform(1.5,2.2)),2)])
c['walk']=walk;c['sit']=sit;c['shrub']=az+ta
json.dump(c,open(R+'tyo.json','w'),separators=(',',':'),ensure_ascii=False);print(len(walk),'walkers',len(sit),'seated',len(az),'domes',len(ta),'tall',[round(l) for l in ln if l>30])
