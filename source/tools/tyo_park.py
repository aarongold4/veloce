# Tokyo's parks: a footpath that threads between the trees, links to the pavement, benches and lanterns beside it, a clipped hedge along the road side.
import json,sys,math,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
R='/home/claude/veloce/a/city/';c=json.load(open(R+'tyo.json'));g=c['ground'];a=np.array(Image.open(R+'tyo_g.webp'))[:g['h']];GR=a[...,1].astype(float);RD=a[...,0].astype(float)
at=lambda m,x,z:m[np.clip((np.asarray(z)-g['y0']).astype(int),0,g['h']-1),np.clip((np.asarray(x)-g['x0']).astype(int),0,g['w']-1)]
q=np.array(c['pts'])[:,[0,2]];n=len(q);t=np.gradient(q,axis=0);t/=np.hypot(*t.T)[:,None];hw=c['hw'];T=cKDTree(q)
tr=np.array([v[:3] for v in c['trees']])[:,[0,2]];TT=cKDTree(tr);obs=np.array([[v[0],v[2]] for k in('crowd','prop','vend','board') for v in c.get(k,[])]);OT=cKDTree(obs);cars=cKDTree(np.array(c['park'])[:,[0,2]])
P=lambda i,l:q[i]+np.array([-t[i,1],t[i,0]])*l
rng=np.random.default_rng(5);paths=[];bench=[];lan=[];hedge=[]
L=np.arange(15,31,.5)
for sd in(-1,1):
    X=np.array([[P(i,l*sd) for l in L] for i in range(n)]);G=at(GR,X[...,0],X[...,1])>150;own=T.query(X.reshape(-1,2))[0].reshape(G.shape)>L*.93
    ok=G&own;on=ok.sum(1)>=16;d=np.flatnonzero(np.diff(np.r_[0,on.astype(int),0]))
    for a0,b0 in zip(d[::2],d[1::2]):
        if b0-a0<22:continue
        a1,b1=a0+1,b0-1;m=b1-a1;dt=TT.query(X[a1:b1].reshape(-1,2))[0].reshape(m,-1);co=np.clip(2.6-dt,0,3)**2*9+(~ok[a1:b1])*400+.012*(L-20)**2+OT.query(X[a1:b1].reshape(-1,2))[0].reshape(m,-1).__lt__(1.6)*20
        C=co.copy();B=np.zeros(C.shape,int)
        for i in range(1,m):
            for j in range(len(L)):
                lo,hi=max(0,j-1),min(len(L),j+2);k=lo+np.argmin(C[i-1,lo:hi]+1.6*np.abs(np.arange(lo,hi)-j));C[i,j]+=C[i-1,k]+1.6*abs(k-j);B[i,j]=k
        j=int(np.argmin(C[-1]));J=[j]
        for i in range(m-1,0,-1):j=B[i,j];J.append(j)
        lat=np.convolve(np.pad(L[J[::-1]],5,'edge'),np.ones(11)/11,'valid');pl=np.array([P(a1+i,lat[i]*sd) for i in range(m)]);paths.append(pl)
        gate=[]
        for i in range(8,m-6,int(rng.integers(26,36))):
            best=min(range(max(4,i-6),min(m-4,i+7)),key=lambda u:-min(TT.query(P(a1+u,l*sd))[0] for l in np.arange(12,lat[u],1)))
            gate.append(best);paths.append(np.array([P(a1+best,l*sd) for l in np.arange(hw+3.2,lat[best]+.3,.8)]))
        for i in range(5,m-4,7):# seats face the path from its far side, lanterns stand between them
            for (kind,off,lst) in(('b',2.05,bench),('l',1.75,lan)):
                u=i if kind=='b' else i+3
                if u>=m or any(abs(u-x)<3 for x in gate):continue
                o=lat[u]+(off if kind=='b' or (i//7)%2 else -off);p=P(a1+u,o*sd)
                if TT.query(p)[0]<(1.3 if kind=='b' else .9) or at(GR,*p)<150 or rng.random()<(.3 if kind=='b' else 0):continue
                f=-sd*np.array([-t[a1+u,1],t[a1+u,0]]);lst.append([round(float(p[0]),2),0,round(float(p[1]),2),round(math.atan2(f[0],f[1]),3)])
        for s in np.arange(a1,b1-1,.7):# hedge, 1.4 m at a time
            i=int(s);f=s-i;pt=lambda l:P(i,l*sd)*(1-f)+P(i+1,l*sd)*f;ls=np.arange(11.9,16,.2);e=[l for l in ls if at(GR,*pt(l))>150]
            if not e or any(abs(i-a1-x)<2 for x in gate):continue
            l=e[0]+.55;p=pt(l)
            if TT.query(p)[0]<.75 or OT.query(p)[0]<.9 or cars.query(p)[0]<1.6 and l<12:continue
            hedge.append([round(float(p[0]),2),0,round(float(p[1]),2),round(math.atan2(t[i,0],t[i,1]),3)])
c['path']=[[[round(float(x),2),round(float(z),2)] for x,z in p] for p in paths];c['bench']=bench;c['lan']=lan;c['hedge']=hedge
json.dump(c,open(R+'tyo.json','w'),separators=(',',':'),ensure_ascii=False)
b=np.fromfile(R+'tyo_grass.bin','f4').reshape(-1,3);K=cKDTree(np.vstack([np.vstack([np.linspace(p[i],p[i+1],4) for i in range(len(p)-1)]) for p in paths]));kp=K.query(b[:,[0,2]])[0]>1.45;b[kp].tofile(R+'tyo_grass.bin')
print(len(paths),'paths',round(sum(np.hypot(*np.diff(p,axis=0).T).sum() for p in paths)),'m',len(bench),'benches',len(lan),'lanterns',len(hedge),'hedge',kp.mean())
