import pickle,numpy as np,cv2,math,json
from PIL import Image
G=pickle.load(open('tyo.pkl','rb'));isl=[];rec=[]
skip=0;cache={}
def arr(im):
    k=id(im)
    if k not in cache:
        if len(cache)>40:cache.pop(next(iter(cache)))
        cache[k]=np.asarray(im)
    return cache[k]
sizes=set()
for bi,(k,ps) in enumerate(G.items()):
    P0=np.concatenate([p['P'].reshape(-1,3) for p in ps]);lo=P0[:,1].min();h=P0[:,1].max()-lo;d=min(p['d'] for p in ps)
    if h>325 and abs(P0[:,0].mean()+231)<20: continue
    if d<9.2: skip+=1;continue
    if h<2.6 and d>40:continue
    if d>230 and h<28:continue
    base=max(lo,lo)
    for p in ps:
        F=p['P'].copy();F[:,:,1]-=base;n=len(F)
        Nn=np.cross(F[:,1]-F[:,0],F[:,2]-F[:,0]);ar=np.linalg.norm(Nn,axis=1);ok=ar>1e-4;F=F[ok];Nn=Nn[ok]/ar[ok][:,None]
        if not len(F):continue
        U=p['U'][ok] if p['U'] is not None else None
        r=dict(P=F,N=Nn,seed=bi%251,h=h,d=d,U=None,isl=None);rec.append(r)
        if U is None:continue
        sizes.add(p['img'].size)
        # islands via shared uv verts
        key=np.round(U.reshape(-1,2)*20000).astype(int);_,inv=np.unique(key,axis=0,return_inverse=True);inv=inv.reshape(-1,3)
        par=list(range(inv.max()+1))
        def fd(x):
            while par[x]!=x:par[x]=par[par[x]];x=par[x]
            return x
        for t in inv:
            a_=fd(t[0]);par[fd(t[1])]=a_;par[fd(t[2])]=a_
        g=np.array([fd(t[0]) for t in inv]);r['U']=U;r['isl']=np.full(len(F),-1)
        W,H=p['img'].size
        for q in np.unique(g):
            m=g==q;u=U[m].reshape(-1,2);u0,u1=u.min(0),u.max(0);px=(u1-u0)*[W,H]
            e3=np.linalg.norm(F[m][:,1]-F[m][:,0],axis=1);e2=np.linalg.norm((U[m][:,1]-U[m][:,0])*[W,H],axis=1);dens=np.median(e2/np.maximum(e3,1e-3)) # px/m
            roof=abs(Nn[m][:,1]).mean()>.7
            tgt=(9 if d<25 else 5.5 if d<70 else 2.6 if d<160 else 1.4)*(.35 if roof else 1);s=min(1,tgt/max(dens,1e-3))
            w,hh=max(2,math.ceil(px[0]*s)),max(2,math.ceil(px[1]*s));w=min(w,1400);hh=min(hh,1400)
            r['isl'][m]=len(isl);isl.append(dict(img=p['img'],u0=u0,u1=u1,w=w,h=hh))
print('skip corridor',skip,'islands',len(isl),'area Mpx',sum(i['w']*i['h'] for i in isl)/1e6,list(sizes)[:5])
A=4096;at=[];order=sorted(range(len(isl)),key=lambda i:-isl[i]['h']);x=y=rowh=0;cur=0
for i in order:
    q=isl[i];w,h=q['w']+4,q['h']+4
    if x+w>A:x=0;y+=rowh;rowh=0
    if y+h>A:cur+=1;x=y=rowh=0
    q['a']=cur;q['x']=x+2;q['y']=y+2;x+=w;rowh=max(rowh,h)
print('atlases',cur+1,y)
at=[np.full((A,A,3),90,np.uint8) for _ in range(cur+1)]
by={}
for i,q in enumerate(isl):by.setdefault(id(q['img']),[]).append(i)
for k,l in by.items():
    im=np.asarray(isl[l[0]]['img']);H,W=im.shape[:2]
    for i in l:
        q=isl[i];x0=int(np.floor(q['u0'][0]*W));x1=int(np.ceil(q['u1'][0]*W));y0=int(np.floor(q['u0'][1]*H));y1=int(np.ceil(q['u1'][1]*H))
        x0,y0=max(0,min(W-1,x0)),max(0,min(H-1,y0));x1,y1=min(W,max(x1,x0+1)),min(H,max(y1,y0+1))
        c=cv2.resize(im[y0:y1,x0:x1],(q['w'],q['h']),interpolation=cv2.INTER_AREA);c=cv2.copyMakeBorder(c,2,2,2,2,cv2.BORDER_REPLICATE)
        at[q['a']][q['y']-2:q['y']+q['h']+2,q['x']-2:q['x']+q['w']+2]=c
for i,a in enumerate(at):Image.fromarray(a).save(f'tyo_atlas{i}.png');Image.fromarray(a).save(f'tyo_atlas{i}.webp',quality=72)
P,N,U,L,S=[],[],[],[],[]
for r in rec:
    n=len(r['P']);P.append(r['P'].reshape(-1,3));N.append(np.repeat(r['N'],3,0));S.append(np.full(n*3,r['seed']))
    if r['U'] is None:U.append(np.zeros((n*3,2)));L.append(np.full(n*3,255));continue
    u=np.zeros((n,3,2));l=np.zeros(n,int)
    for t in range(n):
        q=isl[r['isl'][t]];d=np.maximum(q['u1']-q['u0'],1e-9);w=(r['U'][t]-q['u0'])/d;u[t]=(w*[q['w'],q['h']]+[q['x'],q['y']])/A;l[t]=q['a']
    U.append(u.reshape(-1,2));L.append(np.repeat(l,3))
P,N,U,L,S=map(np.concatenate,(P,N,U,L,S));print('verts',len(P))
np.savez('tyo_b.npz',P=P.astype('f4'),N=N.astype('f4'),U=U.astype('f4'),L=L.astype('u1'),S=S.astype('u1'))
