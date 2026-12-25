# Tokyo street fronts: restyles the low and mid-rise PLATEAU walls bay by bay, builds infill on bare lots, hangs balconies, stairs, plant and signs on real walls only.
import json,math,random,numpy as np,cv2
from PIL import Image
from scipy.spatial import cKDTree
rng=random.Random(23);d=np.load('tyo_b0.npz');P=d['P'].reshape(-1,3,3).astype(float);N=d['N'][::3].astype(float);S=d['S'][::3].astype(int);L=d['L'][::3].astype(int).copy();U=d['U'].reshape(-1,3,2).astype(float).copy()
C=json.load(open('tyo_city0.json'));R=np.array(C['pts'])[:,[0,2]];n=len(R);HW=C['hw'];T=cKDTree(R);tan=np.roll(R,-1,0)-np.roll(R,1,0);tan/=np.hypot(*tan.T)[:,None]
g=C['ground'];G=np.asarray(Image.open('tyo_g.webp').convert('RGB')).astype(int);road=G[:g['h'],:,0];green=G[:g['h'],:,1]
samp=lambda m,x,y:m[np.clip(((np.asarray(y)-g['y0'])/g['res']).astype(int),0,g['h']-1),np.clip(((np.asarray(x)-g['x0'])/g['res']).astype(int),0,g['w']-1)]
bid=np.cumsum(np.r_[0,(np.diff(S)!=0)|(np.abs(np.diff(P[:,0,0]))>400)]);nb_=bid[-1]+1
st=np.searchsorted(bid,np.arange(nb_+1))
RS=.5;ox,oy=g['x0'],g['y0'];OW,OH=int(g['w']*g['res']/RS),int(g['h']*g['res']/RS);occ=np.zeros((OH,OW),np.uint8)
hz=np.abs(N[:,1])>.3;q=np.round((P[hz][:,:,[0,2]]-[ox,oy])/RS*16).astype(np.int32)
for t in q:cv2.fillConvexPoly(occ,t,1,shift=4)
om=lambda x,y:occ[np.clip(((np.asarray(y)-oy)/RS).astype(int),0,OH-1),np.clip(((np.asarray(x)-ox)/RS).astype(int),0,OW-1)]
MOD=[];SIDE=106;FL=3.2;G0=4.9;stat={}
def modules(a,tx,W,nb,ny_,ang,y1,seed,style,front,dist,bal):
    """a: wall start (x,z); tx: unit along; ny_: outward unit"""
    if dist>80:return
    nf=int((y1-G0-.4)/FL);bw=W/max(nb,1);put=lambda u,y,t,off=0.:MOD.append((a[0]+tx[0]*u+ny_[0]*off,y,a[1]+tx[1]*u+ny_[1]*off,ang,t,seed))
    free=lambda u,o:om(a[0]+tx[0]*u+ny_[0]*o,a[1]+tx[1]*u+ny_[1]*o)==0 and T.query([a[0]+tx[0]*u+ny_[0]*o,a[1]+tx[1]*u+ny_[1]*o])[0]>HW+1.5
    if nf<1:return
    if style==SIDE:
        if W>4.5 and free(W*.5,1.9):
            r=rng.random()
            if r<.34 and nf<=10:
                u=W*rng.uniform(.3,.7)
                for f in range(-1,nf):put(u,G0+f*FL if f>=0 else G0-FL,23)
            elif r<.62:
                u=W*rng.uniform(.2,.8)
                for f in range(-1,nf):put(u,G0+f*FL,27)
            for f in range(nf):
                if rng.random()<.45:put(W*rng.uniform(.15,.85),G0+f*FL,24)
        elif W>2.5 and free(W*.5,.6):
            for f in range(nf):
                if rng.random()<.35:put(W*.5,G0+f*FL,24)
        return
    if bal and 2.5<bw<4.2:
        for i in range(nb):
            if not free((i+.5)*bw,1.5):continue
            for f in range(nf):put((i+.5)*bw,G0+f*FL,bal)
    elif style in(102,105,104) and bw>2.4:
        for i in range(nb):
            if not free((i+.5)*bw,.8):continue
            for f in range(nf):
                r=rng.random()
                if style==104 and r<.16:put((i+.5)*bw,G0+f*FL,24,.0)
                elif style!=104 and r<.5:put((i+.5)*bw,G0+f*FL,28)
    if front:
        for i in range(max(1,int(W/6.4))):
            r=rng.random();u=(i+.5)*W/max(1,int(W/6.4))
            if free(u,1.8) and r<.55:put(u,0,31 if r<.28 else 29)
# ---- real walls
styles=[100,100,101,102,103,104,104,105];done=0
for b in range(nb_):
    s,e=st[b],st[b+1];p=P[s:e];v=np.abs(N[s:e,1])<.15;y1=p[:,:,1].max()
    if not v.any() or y1>80 or y1<5:continue
    c=p.reshape(-1,3)[:,[0,2]];dist=T.query(c[::3])[0].min()
    if dist>110:continue
    rng.seed(b*7+1)
    if y1>46 and rng.random()<.45:continue
    if rng.random()<.14:continue
    done+=1;style=rng.choice(styles if y1<46 else [100,100,101,103,103,102]);seed=S[s];bal=(rng.choice([21,21,22]) if style in(100,105) and y1<50 and rng.random()<.85 else 0)
    ang=np.arctan2(N[s:e,0],N[s:e,2]);idx=np.where(v)[0];off=(p[:,0,0]*np.sin(ang)+p[:,0,2]*np.cos(ang))
    gr={}
    for i in idx:gr.setdefault((round(ang[i]/.06),round(off[i]/.35)),[]).append(i)
    big=[]
    for key,l in gr.items():
        l=np.array(l);a_=ang[l[0]];nx,nz=math.sin(a_),math.cos(a_);tx=np.array([nz,-nx]);al=p[l][:,:,0]*tx[0]+p[l][:,:,2]*tx[1];u0,u1=al.min(),al.max();W=u1-u0;ytop=p[l][:,:,1].max();ybot=p[l][:,:,1].min();mid=np.array([p[l][:,:,0].mean(),p[l][:,:,2].mean()])
        cc=np.array([nx,nz])*off[l[0]]+tx*(u0+W/2);o=np.array([nx,nz]);
        if om(*(cc+o*.9))>om(*(cc-o*.9)):o=-o
        md,mi=T.query(cc);tor=(R[mi]-cc)/max(md,1e-3);front=float(o@tor)>.55 and md<HW+34
        nbay=max(1,int(round(W/(3.1 if style in(100,105,102) else 3.4)))) if W>2.2 else 0;ls=style if W>2.2 else SIDE
        if not front and W>2.2 and float(o@tor)<.3 and rng.random()<.45:ls=SIDE
        L[s+l]=ls;U[s+l,:,0]=((al-u0)/W*nbay if nbay else 0);U[s+l,:,1]=(p[l][:,:,1]-G0)/FL
        if W>2.2 and ybot<4 and md<80 and ytop>7:
            start=np.array([nx,nz])*off[l[0]]+tx*u0;ar=np.linalg.norm(np.cross(p[l][:,1]-p[l][:,0],p[l][:,2]-p[l][:,0]),axis=1).sum()/2
            if ar>.8*W*(ytop-max(ybot,0)):modules(start,tx,W,nbay,o,math.atan2(o[0],o[1]),ytop,seed,ls,front,md,bal)
    # rooftop kit on flat roofs
    if dist<75:
        rf=np.where(N[s:e,1]>.9)[0]
        if len(rf):
            ar=.5*np.linalg.norm(np.cross(p[rf][:,1]-p[rf][:,0],p[rf][:,2]-p[rf][:,0]),axis=1)
            for i in rf[np.argsort(-ar)[:3]]:
                if ar[list(rf).index(i)]<14:continue
                w=p[i].mean(0);MOD.append((w[0],w[1],w[2],math.atan2(*tan[T.query(w[[0,2]])[1]][::1])+math.pi/2,rng.choice([25,30,30,26 if y1<40 else 30]),seed))
print('restyled',done,'modules',len(MOD))
# ---- infill
NP,NN,NU,NL,NS=[],[],[],[],[]
def tri(a,b,c,nr,ua,ub,uc,l,s):
    A=[np.array(v,float) for v in(a,b,c)];u=[ua,ub,uc]
    if np.dot(np.cross(A[1]-A[0],A[2]-A[0]),nr)<0:A=[A[0],A[2],A[1]];u=[ua,uc,ub]
    NP.append(A);NN.append(nr);NU.append(u);NL.append(l);NS.append(s)
def box(o,t,m,W,D,y0,y1,sty,seed,frontmods=None):
    """o: front-left corner; t: along; m: inward"""
    K=[o,o+t*W,o+t*W+m*D,o+m*D];nrm=[-m,t,m,-t]
    for i in range(4):
        a,b=K[i],K[(i+1)%4];w=math.dist(a,b);l=sty[i];nb=max(1,int(round(w/(3.1 if l in(100,105,102) else 3.4)))) if l!=SIDE and w>2.2 else 0;v0,v1=(y0-G0)/FL,(y1-G0)/FL;nr=(nrm[i][0],0,nrm[i][1])
        A,B,C_,D_=(a[0],y0,a[1]),(b[0],y0,b[1]),(b[0],y1,b[1]),(a[0],y1,a[1]);tri(A,B,C_,nr,(0,v0),(nb,v0),(nb,v1),l,seed);tri(A,C_,D_,nr,(0,v0),(nb,v1),(0,v1),l,seed)
    rt=y1-(.9 if y1-y0>5 else 0);A,B,C_,D_=[(k[0],rt,k[1]) for k in K];tri(A,B,C_,(0,1,0),(0,0),(0,0),(0,0),255,seed);tri(A,C_,D_,(0,1,0),(0,0),(0,0),(0,0),255,seed)
    if rt<y1: # inner parapet
        q=[k+(o+t*W/2+m*D/2-k)*.0 for k in K];I=[K[0]+(t+m)*.22,K[1]+(-t+m)*.22,K[2]+(-t-m)*.22,K[3]+(t-m)*.22]
        for i in range(4):
            a,b,c,e=K[i],K[(i+1)%4],I[(i+1)%4],I[i];A,B,C_,D_=[(k[0],y1,k[1]) for k in(a,b,c,e)];tri(A,B,C_,(0,1,0),(0,0),(0,0),(0,0),255,seed);tri(A,C_,D_,(0,1,0),(0,0),(0,0),(0,0),255,seed)
            nr=nrm[i];A,B,C_,D_=(e[0],rt,e[1]),(c[0],rt,c[1]),(c[0],y1,c[1]),(e[0],y1,e[1]);nv=(-nr[0],0,-nr[1]);tri(A,B,C_,nv,(0,9),(0,9),(0,9),SIDE,seed);tri(A,C_,D_,nv,(0,9),(0,9),(0,9),SIDE,seed)
inf=[]
for side in(-1,1):
    rng.seed(99+side);i=0
    while i<n:
        j=int(i);nrm=np.array([-tan[j,1],tan[j,0]])*side;W=rng.choice([5.2,5.8,6.4,7,7.6,8.4,9.5,11,13]);Dp=rng.uniform(11,17);ok=False
        jm=int(i+W/4)%n;t=tan[jm];m=np.array([-t[1],t[0]])*side;f0=HW+5.9+rng.choice([0,0,.3,.7])
        for back in(0,4,8,13):
            f=f0+back;o=R[jm]-t*W/2+m*f;uu,vv=np.meshgrid(np.linspace(-.3,W+.3,12),np.linspace(-.2,Dp,18));X=o[0]+t[0]*uu+m[0]*vv;Y=o[1]+t[1]*uu+m[1]*vv
            if back and om(R[jm][0]+m[0]*(f0+1),R[jm][1]+m[1]*(f0+1)):break
            if om(X,Y).any() or (samp(road,X,Y)>118).any() or (samp(green,X,Y)>150).mean()>.02 or T.query(np.c_[X.ravel(),Y.ravel()])[0].min()<HW+4.6:
                if back==0 and Dp>12:
                    Dp=9.;
                continue
            ok=True;break
        # never wall off a junction: the carriageway of a side street is open ground beyond the kerb
        if not ok:i+=1.5;continue
        fl=rng.choice([2,3,4,4,5,5,6,6,7,8,9,10,11]);fl=min(fl,int(W*1.5));y1=G0+fl*FL+rng.uniform(.9,1.6);sty=rng.choice([100,100,101,102,103,104,104,105]);seed=rng.randrange(251);bal=rng.choice([21,22]) if sty in(100,105) and rng.random()<.8 else 0
        box(o,t,m,W,Dp,-.2,y1,[sty,SIDE,SIDE if rng.random()<.5 else sty,SIDE],seed);cv2.fillConvexPoly(occ,np.round((np.array([o,o+t*W,o+t*W+m*Dp,o+m*Dp])-[ox,oy])/RS*16).astype(np.int32),1,shift=4);inf.append((o,t,m,W,Dp,y1))
        nb=max(1,int(round(W/(3.1 if sty in(100,105,102) else 3.4))));modules(o,t,W,nb,-m,math.atan2(-m[0],-m[1]),y1,seed,sty,True,f,bal)
        for (a,tt,no) in((o+t*W,m,t),(o,m,-t)):modules(a,tt,Dp,0,no,math.atan2(no[0],no[1]),y1,seed,SIDE,False,f,0)
        if fl>3:
            w2,d2=min(W*.55,4.2),3.4;box(o+t*(W-w2-.5)+m*(Dp-d2-1),t,m,w2,d2,y1-.9,y1+2.3,[SIDE]*4,seed);c_=o+t*W*.35+m*Dp*.3;MOD.append((c_[0],y1-.9,c_[1],math.atan2(-m[0],-m[1]),rng.choice([25,30,26 if W>6 else 30]),seed))
        i+=(W+rng.choice([.3,.4,.5,.6,.9]))/2+(rng.uniform(3,7) if rng.random()<.08 else 0)
print('infill',len(inf),'modules',len(MOD))
P=np.concatenate([P,np.array(NP)]);N=np.concatenate([N,np.array(NN,float)]);U=np.concatenate([U,np.array(NU,float)]);L=np.r_[L,NL];S=np.r_[S,NS]
U[(L<100)|(L>106)]=0
np.savez('tyo_b.npz',P=P.reshape(-1,3).astype('f4'),N=np.repeat(N,3,0).astype('f4'),U=np.clip(U.reshape(-1,2),-31,31).astype('f4'),L=np.repeat(L,3).astype('u1'),S=np.repeat(S,3).astype('u1'))
# ---- rays against the final walls
cen=P.mean(1);nd=T.query(cen[:,[0,2]])[0];V=(np.abs(N[:,1])<.3)&(nd<60);W3=P[V]
def cut(y):
    a=W3;s=a[:,:,1]-y;pts=[]
    m=(s.min(1)<0)&(s.max(1)>0);a=a[m];s=s[m];seg=np.zeros((len(a),2,2));cnt=np.zeros(len(a),int)
    for e in range(3):
        f=(e+1)%3;x=(s[:,e]<0)!=(s[:,f]<0);t=s[x,e]/(s[x,e]-s[x,f]);w=np.where(x)[0];pt=a[x,e][:,[0,2]]+(a[x,f]-a[x,e])[:,[0,2]]*t[:,None];ok=cnt[w]<2;seg[w[ok],cnt[w[ok]]]=pt[ok];cnt[w]+=1
    return seg
_c={}
def ray(o,dr,y,mx=26):
    y=round(y*2)/2
    if y not in _c:s=cut(y);_c[y]=(s,cKDTree(s.mean(1)),np.linalg.norm(s[:,1]-s[:,0],axis=1).max()/2)
    s,tr,_=_c[y];q=s;a=q[:,0]-o;e=q[:,1]-q[:,0];den=dr[0]*e[:,1]-dr[1]*e[:,0];den=np.where(np.abs(den)<1e-9,1e-9,den);t=(a[:,0]*e[:,1]-a[:,1]*e[:,0])/den;u=(a[:,0]*dr[1]-a[:,1]*dr[0])/den;ok=(t>0)&(t<mx)&(u>=0)&(u<=1)
    if not ok.any():return None
    i=np.where(ok)[0][np.argmin(t[ok])];nn=np.array([e[i,1],-e[i,0]]);nn/=np.linalg.norm(nn)+1e-9
    if nn@dr>0:nn=-nn
    return t[i],nn
sg=[];vm=[];scr=[]
for side in(-1,1):
    rng.seed(5+side);i=0;last=-99
    while i<n:
        i+=rng.randrange(1,5)
        if i>=n:break
        o=R[i];dr=np.array([-tan[i,1],tan[i,0]])*side
        for _ in range(2):
            sc=rng.uniform(.8,1.5);y=rng.choice([5.4,6.2,7.4,8.6,10.2,12.4])+1.6*(sc-1);h=[ray(o,dr,y+k*1.55*sc) for k in(-1,0,1)]
            if any(v is None for v in h) or max(v[0] for v in h)-min(v[0] for v in h)>.3 or h[1][1]@dr>-.75:continue
            w=.475*sc+.1;p=o+dr*(h[1][0]-w)
            if h[1][0]-2*w<HW+1.2:continue
            if any(abs(p[0]-a[0])+abs(p[1]-a[2])<1.2 and abs(a[1]-y)<3.6 for a in sg[-14:]):continue
            sg.append([round(float(p[0]),2),round(float(y),2),round(float(p[1]),2),round(math.atan2(tan[i,0],tan[i,1]),3),rng.randrange(16),round(sc,2),side]);break
        h=ray(o,dr,1)
        if h and rng.random()<.22 and h[0]>HW+3 and h[1]@dr<-.7:
            p=o+dr*(h[0]-.45);vm.append([round(float(p[0]),2),round(float(p[1]),2),round(math.atan2(h[1][0],h[1][1]),3),rng.randrange(4)])
        if i-last>30:
            for y in(16,12.5,20):
                hs=[ray(o+tan[i]*a,dr,y+b,34) for a in(-3.6,0,3.6) for b in(-2.5,2.5)]
                if any(v is None for v in hs):continue
                nn=hs[0][1]
                if any(v[1]@nn<.98 for v in hs) or nn@dr>-.8:continue
                hc=ray(o,dr,y,34)
                if hc is None:continue
                off=[ (v[0]-hc[0]) for v in hs]
                if max(map(abs,off))>1.6 or (hc[1]@nn)<.98:continue
                p=o+dr*hc[0]+hc[1]*.35;scr.append([round(float(p[0]),2),y,round(float(p[1]),2),round(math.atan2(hc[1][0],hc[1][1]),3)]);last=i;break
C['signs']=sg;C['vend']=vm;C['scr']=scr
# signs already claim some wall: drop balconies and stairs behind them
ks=cKDTree(np.array([(s[0],s[1],s[2]) for s in sg]));M=[]
for m in MOD:
    if m[4] in(21,22,23,24,27,28) and ks.query((m[0],m[1]+1.5,m[2]))[0]<1.5:continue
    M.append(m)
sk=np.array([(s[0],s[1],s[2]) for s in scr]);MOD=[m for m in M if not(m[4] in(21,22,23,24,27,28) and len(sk) and np.min(np.linalg.norm((sk-[m[0],m[1]+1.5,m[2]])/[4.6,4,4.6],axis=1))<1)]
occ2=cv2.distanceTransform((occ==0).astype(np.uint8),cv2.DIST_L2,5)*RS;od=lambda x,y:occ2[int((y-oy)/RS),int((x-ox)/RS)] if 0<=int((y-oy)/RS)<OH and 0<=int((x-ox)/RS)<OW else 9
for k,r in(('trees',.9),('prop',.7)):
    b=len(C[k]);C[k]=[t for t in C[k] if od(t[0],t[2])>r];print(k,b,'->',len(C[k]))
np.array([m[:4] for m in MOD],'f4').tofile('tyo_mod_f.bin');np.array([(m[4],m[5]) for m in MOD],'u1').tofile('tyo_mod_b.bin')
json.dump(C,open('tyo_city.json','w'));print('signs',len(sg),'vend',len(vm),'screens',len(scr),'modules',len(MOD),{t:sum(m[4]==t for m in MOD) for t in range(21,32)})
