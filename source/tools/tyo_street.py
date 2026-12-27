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
FR=[];MOD=[];SIDE=106;FL=3.2;G0=4.9;stat={}
def modules(a,tx,W,nb,ny_,ang,y1,seed,style,front,dist,bal):
    """a: wall start (x,z); tx: unit along; ny_: outward unit"""
    if dist>80:return
    nf=int((y1-G0-.4)/FL);bw=W/max(nb,1);put=lambda u,y,t,off=0.:MOD.append((a[0]+tx[0]*u+ny_[0]*off,y,a[1]+tx[1]*u+ny_[1]*off,ang,t,seed))
    free=lambda u,o:om(a[0]+tx[0]*u+ny_[0]*o,a[1]+tx[1]*u+ny_[1]*o)==0 and T.query([a[0]+tx[0]*u+ny_[0]*o,a[1]+tx[1]*u+ny_[1]*o])[0]>HW+1.5
    if nf<1:return
    if style==SIDE:
        if W>4.5 and free(W*.5,1.9):
            r=rng.random()
            if r<.46 and nf<=13:
                u=W*rng.uniform(.3,.7)
                for f in range(-1,nf):put(u,G0+f*FL if f>=0 else G0-FL,23)
            elif r<.70:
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
    done+=1;style=rng.choice(styles if y1<46 else [100,100,101,103,103,102]);seed=S[s];bal=(rng.choice([21,21,22]) if style in(100,105) and y1<50 and rng.random()<.42 else 0)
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
            if ar>.8*W*(ytop-max(ybot,0)):modules(start,tx,W,nbay,o,math.atan2(o[0],o[1]),ytop,seed,ls,front,md,bal);md<62 and ls!=SIDE and float(o@tor)>.2 and FR.append((start,tx,np.array(o),W,nbay,ytop,ls,seed,md,bal,front))
    # rooftop kit on flat roofs
    if dist<75:
        rf=np.where(N[s:e,1]>.9)[0]
        if len(rf):
            ar=.5*np.linalg.norm(np.cross(p[rf][:,1]-p[rf][:,0],p[rf][:,2]-p[rf][:,0]),axis=1)
            for i in rf[np.argsort(-ar)[:6]]:
                if ar[list(rf).index(i)]<14:continue
                w=p[i].mean(0);MOD.append((w[0],w[1],w[2],math.atan2(*tan[T.query(w[[0,2]])[1]][::1])+math.pi/2,rng.choice([25,25,30,30,26 if y1<40 else 30]),seed))
print('fronts',len(FR));print('restyled',done,'modules',len(MOD))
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
inf=[];SW=[]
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
        fl=rng.choice([2,3,4,4,5,5,6,6,7,8,9,10,11]);fl=min(fl,int(W*1.5));y1=G0+fl*FL+rng.uniform(.9,1.6);sty=rng.choice([100,100,101,102,103,104,104,105]);seed=rng.randrange(251);bal=rng.choice([21,22]) if sty in(100,105) and rng.random()<.38 else 0
        box(o,t,m,W,Dp,-.2,y1,[sty,SIDE,SIDE if rng.random()<.5 else sty,SIDE],seed);cv2.fillConvexPoly(occ,np.round((np.array([o,o+t*W,o+t*W+m*Dp,o+m*Dp])-[ox,oy])/RS*16).astype(np.int32),1,shift=4);inf.append((o,t,m,W,Dp,y1))
        nb=max(1,int(round(W/(3.1 if sty in(100,105,102) else 3.4))));modules(o,t,W,nb,-m,math.atan2(-m[0],-m[1]),y1,seed,sty,True,f,bal);FR.append((o,t,-m,W,nb,y1,sty,seed,f,bal,True))
        for (a,tt,no) in((o+t*W,m,t),(o,m,-t)):SW.append((a,tt,no,Dp,y1,seed,f))
        for (a,tt,no) in((o+t*W,m,t),(o,m,-t)):modules(a,tt,Dp,0,no,math.atan2(no[0],no[1]),y1,seed,SIDE,False,f,0)
        if fl>3:
            w2,d2=min(W*.55,4.2),3.4;box(o+t*(W-w2-.5)+m*(Dp-d2-1),t,m,w2,d2,y1-.9,y1+2.3,[SIDE]*4,seed);c_=o+t*W*.35+m*Dp*.3;MOD.append((c_[0],y1-.9,c_[1],math.atan2(-m[0],-m[1]),rng.choice([25,30,26 if W>6 else 30]),seed));c_=o+t*W*.22+m*Dp*.66;MOD.append((c_[0],y1-.9,c_[1],math.atan2(-m[0],-m[1])+1.57,rng.choice([25,30]),seed))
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

# ---- relief: everything that stands out from a wall is built for real, after the signs have claimed their places
RP,RN,RU,RL_,RS_=[],[],[],[],[];deep=[];board=[];cnt={};skw=np.array([(v[0],v[1],v[2]) for v in scr]) if scr else np.zeros((0,3));sg2=[]
def rb(a,tx,o,u0,u1,e0,e1,y0,y1,l,sd,cap=3):
    p=lambda u,e:(a[0]+tx[0]*u+o[0]*e,a[1]+tx[1]*u+o[1]*e);A,B,C_,D_=p(u0,e1),p(u1,e1),p(u1,e0),p(u0,e0)
    def qd(q0,q1,q2,q3,nr,uv=((0,0),(1,0),(1,1),(0,1))):
        v=[np.array(q,float) for q in(q0,q1,q2,q3)];w=list(uv)
        if np.dot(np.cross(v[1]-v[0],v[2]-v[0]),nr)<0:v=v[::-1];w=w[::-1]
        for t3 in((0,1,2),(0,2,3)):RP.append([v[k] for k in t3]);RN.append(nr);RU.append([w[k] for k in t3]);RL_.append(l);RS_.append(sd)
    up=lambda q,y:(q[0],y,q[1])
    qd(up(A,y0),up(B,y0),up(B,y1),up(A,y1),(o[0],0,o[1]))
    for q0,q1,sgn in((D_,A,-1),(B,C_,1)):qd(up(q0,y0),up(q1,y0),up(q1,y1),up(q0,y1),(tx[0]*sgn,0,tx[1]*sgn))
    if cap&1:qd(up(A,y1),up(B,y1),up(C_,y1),up(D_,y1),(0,1,0))
    if cap&2:qd(up(A,y0),up(B,y0),up(C_,y0),up(D_,y0),(0,-1,0))
for fi,(a,tx,o,W,nb,y1,sty,sd,md,bal,front) in enumerate(FR):
    if W<3.6 or y1<8.5 or nb<1:continue
    r=random.Random(fi*131+7);nf=int((y1-G0-.4)/FL);bw=W/nb;near=md<40
    if nf<1 or nb*nf>420:continue
    X=lambda u,e:(a[0]+tx[0]*u+o[0]*e,a[1]+tx[1]*u+o[1]*e)
    us=np.linspace(.25,W-.25,max(3,int(W/1.6)))
    room_=lambda e:all(om(*X(u,e))==0 and T.query(X(u,e))[0]>HW+1.45 for u in us)
    c=X(W/2,.3);scrn=len(skw) and np.any((np.hypot(skw[:,0]-c[0],skw[:,2]-c[1])<W/2+3.5)&(skw[:,1]>G0)&(np.abs((skw[:,0]-a[0])*o[0]+(skw[:,2]-a[1])*o[1])<2.2))
    r9=room_(.9);r17=room_(1.75);kind='plain'
    if not room_(.45):continue
    # coping, corner piers and the band over the shops
    rb(a,tx,o,-.06,W+.06,-.05,.20,y1-.42,y1+.05,107,sd)
    if front:
        rb(a,tx,o,0,W,0,.34,G0+.30,G0+.62,107,sd)
        if r9 and r.random()<.5:
            rb(a,tx,o,.05,W-.05,.1,.95,G0+.24,G0+.36,107,sd)
            if r.random()<.6:rb(a,tx,o,.12,W-.12,.955,.985,G0+.27,G0+.33,109,sd,0)
    if sty in(100,105) and not bal and r17 and not scrn:
        kind='flats';D=r.choice([1.15,1.3,1.45]);par=r.choice([107,107,108,108,110]);h=1.05;sp=0 if W<7 or r.random()<.6 else r.choice([1,nb-2]) if nb>=3 else 0
        for f in range(nf):
            y=G0+f*FL
            if y+2.2>y1-.3 or f==0 and front:
                if y+2.2>y1-.3:continue
            rb(a,tx,o,.08,W-.08,0,D,y-.20,y+.03,107,sd);rb(a,tx,o,.08,W-.08,D-(.12 if par==107 else .05),D,y+.03,y+h,par,sd,1)
            if par!=107:rb(a,tx,o,.08,W-.08,D-.075,D+.015,y+h,y+h+.05,107,sd)
            for u in(.08,W-.08-.10):rb(a,tx,o,u,u+.10,0,D-.1,y+.03,y+h,par,sd,1)
            for i in range(1,nb):
                if near:rb(a,tx,o,i*bw-.025,i*bw+.025,.02,D-.16,y+.03,y+(2.0 if (i+sd)%2 else 2.9),111,sd,0)
            for i in range(nb):
                z=r.random();u=(i+.5)*bw
                if z<.34:rb(a,tx,o,u-.11,u+.11,.05,.24,y+2.62,y+2.78,109,(sd//4)*4+1,2)
                if near and z>.80:rb(a,tx,o,u-.55,u+.25,.06,.42,y+.05,y+.68,111,sd,1)
                elif near and z>.64:rb(a,tx,o,u-.95,u+.95,D-.46,D-.42,y+1.86,y+1.90,110,sd,0);[rb(a,tx,o,u-.85+q*.42,u-.85+q*.42+r.uniform(.24,.36),D-.45,D-.43,y+1.86-r.uniform(.5,.95),y+1.86,112,r.randrange(251),0) for q in range(4) if r.random()<.8]
        deep.append((a,tx,o,W,G0-.4,y1,D))
        if W>8 and r.random()<.6:
            i=r.randrange(1,nb);rb(a,tx,o,i*bw-.16,i*bw+.16,0,D+.06,G0-.2,y1-.1,107,sd)
    elif sty==101:
        z=r.random()
        if z<.5:
            kind='shade'
            for f in range(nf):
                y=G0+f*FL
                for yy,e in((.80*FL+.02,.55 if r9 else .30),(.28*FL-.10,.22)):rb(a,tx,o,0,W,0,e,y+yy,y+yy+.09,107,sd)
        else:
            kind='fins';k=2 if bw>2.4 else 1
            for i in range(nb*k+1):u=min(W-.05,max(.05,i*bw/k));rb(a,tx,o,u-.045,u+.045,0,.46,G0+.62,y1-.42,107,sd,0)
        if r.random()<.35:rb(a,tx,o,0,W,.2,.235,y1-.30,y1-.22,109,sd,0)
    elif sty==103:
        z=r.random()
        if z<.42 and W>5:
            kind='frame';e=.62 if r9 else .35
            for u in(0,W-.42):rb(a,tx,o,u,u+.42,0,e,G0+.62,y1+.35,107,sd)
            rb(a,tx,o,0,W,0,e,y1-.25,y1+.40,107,sd);led=r.random()<.55
            if led:
                for u in(.42,W-.46):rb(a,tx,o,u,u+.04,e-.10,e-.02,G0+.7,y1-.25,109,sd,0)
                rb(a,tx,o,.42,W-.42,e-.10,e-.02,y1-.30,y1-.255,109,sd,0)
        else:
            kind='mull'
            for i in range(nb+1):u=min(W-.04,max(.04,i*bw));rb(a,tx,o,u-.035,u+.035,0,.26,G0+.62,y1-.42,107,sd,0)
            for f in range(1,nf):rb(a,tx,o,0,W,0,.14,G0+f*FL-.05,G0+f*FL+.03,107,sd)
    elif sty==102:
        kind='hood'
        for f in range(nf):
            y=G0+f*FL
            for i in range(nb):
                u=(i+.5)*bw;w=.31*bw+.05
                if near:
                    for q in(-1,1):rb(a,tx,o,u+q*w-.05,u+q*w+.05,0,.34,y+.22*FL,y+.80*FL,107,sd,0)
                rb(a,tx,o,u-w-.05,u+w+.05,0,.44,y+.80*FL,y+.80*FL+.10,107,sd)
                if near:rb(a,tx,o,u-w-.05,u+w+.05,0,.30,y+.22*FL-.07,y+.22*FL,107,sd)
    else:
        kind='mixed'
        for i in range(nb+1):u=min(W-.12,max(.12,i*bw));rb(a,tx,o,u-.12,u+.12,0,.20,G0+.62,y1-.42,107,sd,0)
        for f in range(1,nf):rb(a,tx,o,0,W,0,.12,G0+f*FL-.16,G0+f*FL+.10,107,sd)
        if r.random()<.4 and r9 and near and not scrn:
            for f in range(1,nf):
                if r.random()<.7:
                    for i in range(nb):
                        if r.random()<.8:rb(a,tx,o,i*bw+.2,(i+1)*bw-.2,.0,.40,G0+f*FL+.10,G0+f*FL+.16,110,sd);rb(a,tx,o,i*bw+.2,(i+1)*bw-.2,.37,.40,G0+f*FL+.16,G0+f*FL+.62,110,sd,0)
    cnt[kind]=cnt.get(kind,0)+1
    # an open stair up one end of a narrow block
    if front and kind in('mixed','hood','shade') and W>7.2 and nf<=11 and r17 and not scrn and r.random()<.34:
        u=1.55 if r.random()<.5 else W-1.55;w=X(u,.16)
        for f in range(-1,nf):MOD.append((w[0],G0+f*FL,w[1],math.atan2(o[0],o[1]),23,sd))
        rb(a,tx,o,u-1.42,u-1.34,.1,1.55,.0,y1-.5,110,sd,0);deep.append((X(u-1.5,0),tx,o,3.0,.5,y1,1.6));cnt['stair']=cnt.get('stair',0)+1
    # tenants' signs stacked up the corner
    if front and md<HW+22 and kind!='flats' and nf>=2 and r.random()<(.80 if sty==104 else .55):
        sc=r.uniform(.82,1.12);u=r.choice([.14,W-.14]);e=.475*sc+.24;m_=min(nf,r.choice([2,3,4,5,6]))
        q=X(u,e)
        if om(*X(u,1.3))==0 and T.query(X(u,1.15))[0]>HW+1.35:
            y=G0+.75+1.55*sc
            for j in range(m_):
                if y+1.6*sc>y1-.2:break
                sg2.append([round(q[0],2),round(y,2),round(q[1],2),round(math.atan2(tx[0],tx[1]),3),r.randrange(16),round(sc,2),0]);y+=3.1*sc+.10
            rb(a,tx,o,u-.05,u+.05,.05,.16,G0+.6,y-1.5*sc,110,sd,0);cnt['column']=cnt.get('column',0)+1
    # rooftops: rails, and here and there a lit board on a frame
    if front and near and r.random()<.42:
        m_=max(2,int(W/1.7))
        for i in range(m_+1):u=.1+i*(W-.2)/m_;rb(a,tx,o,u-.025,u+.025,-.30,-.25,y1,y1+1.05,110,sd,0)
        for y in(.55,1.03):rb(a,tx,o,.1,W-.1,-.295,-.255,y1+y,y1+y+.045,110,sd,0)
    if front and W>=5.5 and 9<y1<34 and md<HW+20 and r.random()<.75:
        w=min(W*.95,r.uniform(6.5,10));q=X(W/2,-w*.36-.3);tq=tan[T.query(c)[1]];fd=np.array(o)*.62-tq*.78;fd/=np.linalg.norm(fd) # turned to meet the traffic
        if om(*q) and all(math.dist((q[0],q[1]),(v[0],v[2]))>48 for v in board):board.append([round(q[0],2),round(y1+.1,2),round(q[1],2),round(math.atan2(fd[0],fd[1]),3),round(w,2),(len(board)*3+r.randrange(2))%8])
# party walls that show from the road: the ducts, pipes, racks, stairs and big wall signs a real one collects
def seen(p,no):
    d=np.hypot(R[:,0]-p[0],R[:,1]-p[1]);k_=np.where(d<70)[0];return len(k_)>0 and bool((((R[k_]-p)@np.array(no))/d[k_]>.22).any())
sw_=0
for wi,(a,tx,o,W,y1,sd,md) in enumerate(SW+[(f_[0],f_[1],f_[2],f_[3],f_[5],f_[7],f_[8]) for f_ in FR if f_[6]==SIDE]):
    r=random.Random(wi*77+13);tx=np.array(tx,float);o=np.array(o,float);a=np.array(a,float);X=lambda u,e:(a[0]+tx[0]*u+o[0]*e,a[1]+tx[1]*u+o[1]*e);nf=int((y1-G0-.4)/FL)
    if md>44 or y1<7:continue
    fr=[u for u in np.arange(.5,W-.4,.5) if om(*X(u,1.25))==0 and om(*X(u,.5))==0 and T.query(X(u,.8))[0]>HW+1.5]
    if len(fr)<3 or not seen(np.array(X(np.mean(fr),0)),o):continue
    u0,u1=min(fr)-.3,min(W-.1,max(fr)+.3)
    if (u1-u0)/.5>len(fr)+3:u1=u0+.5*len(fr)
    w=u1-u0
    if w<1.6:continue
    sw_+=1;base_=.0
    if r.random()<.55 and w>4: # the frame of the building showing through
        m_=max(1,int(round(w/4.6)))
        for i in range(m_+1):u=min(u1-.26,max(u0+.26,u0+i*w/m_));rb(a,tx,o,u-.24,u+.24,0,.13,base_,y1-.1,107,sd,0)
        for f in range(1,nf+1):rb(a,tx,o,u0,u1,0,.10,G0+f*FL-.22,G0+f*FL+.12,107,sd)
    rb(a,tx,o,u0,u1,-.04,.10,y1-.16,y1+.06,107,sd)
    slot=[u0+(i+.5)*w/max(1,int(w/2.2)) for i in range(max(1,int(w/2.2)))];r.shuffle(slot);todo=['sign','duct','racks','pipes','glass','pipes','racks','stair','sign'];
    if r.random()<.4:todo[0],todo[1]=todo[1],todo[0]
    for u in slot:
        if not todo:break
        q=todo.pop(0)
        if q=='sign':
            sc=min(2.5,r.uniform(1.35,2.4),(y1-G0-1)/3.4)
            if sc<.9 or sc*.95>w*.8:continue
            u=min(u1-sc*.5-.1,max(u0+sc*.5+.1,u));y=min(y1-1.7*sc-.3,G0+1.0+1.55*sc+r.uniform(0,max(0,y1-G0-3.6*sc)));p=X(u,.16+.12*sc);sg2.append([round(p[0],2),round(y,2),round(p[1],2),round(math.atan2(o[0],o[1]),3),r.randrange(16),round(sc,2),0])
            for d_ in(-1,1):rb(a,tx,o,u-.3*sc,u+.3*sc,0,.18,y+d_*1.1*sc-.04,y+d_*1.1*sc+.04,110,sd,0)
        elif q=='duct':
            s_=r.uniform(.24,.38);yb=r.choice([2.7,3.4,4.6]);rb(a,tx,o,u-s_,u+s_,.10,.10+s_*1.5,yb,y1+1.1,111,sd);rb(a,tx,o,u-s_*1.5,u+s_*1.5,0,.12+s_*1.7,yb-.35,yb+.15,111,sd);y=yb+2
            while y<y1:rb(a,tx,o,u-s_-.035,u+s_+.035,.05,.135+s_*1.5,y-.035,y+.035,110,sd);y+=2.1
        elif q=='racks':
            for f in range(1,nf):
                if r.random()<.8:
                    y=G0+f*FL+.5;rb(a,tx,o,u-.42,u+.42,.10,.44,y,y+.62,111,sd);rb(a,tx,o,u-.46,u+.46,0,.46,y-.07,y-.02,110,sd);rb(a,tx,o,u-.30,u+.12,.44,.452,y+.10,y+.52,110,sd,0)
            rb(a,tx,o,u+.56,u+.64,0,.09,2.4,G0+(nf-1)*FL+1.1,111,sd,0)
        elif q=='pipes':
            for d_ in((-.22,.10),(.06,.07),(.30,.055)):
                if r.random()<.8:
                    rb(a,tx,o,u+d_[0]-d_[1],u+d_[0]+d_[1],.05,.05+d_[1]*2,.1,y1-r.choice([.3,.3,3.4]),107 if d_[1]>.08 else 111,sd,1);y=1.8
                    while y<y1-1:rb(a,tx,o,u+d_[0]-d_[1]-.03,u+d_[0]+d_[1]+.03,0,.07+d_[1]*2,y,y+.05,110,sd,0);y+=2.6
        elif q=='glass' and nf>=3:
            rb(a,tx,o,u-.80,u+.80,0,.10,G0+.5,y1-.7,107,sd);rb(a,tx,o,u-.66,u+.66,.10,.13,G0+.65,y1-.85,108,sd,0)
            for f in range(1,nf+1):
                y=G0+f*FL-.4
                if y<y1-1:rb(a,tx,o,u-.72,u+.72,.10,.19,y-.06,y+.06,107,sd,0);rb(a,tx,o,u-.5,u+.5,.13,.15,y-.20,y-.13,109,(sd//4)*4+1,0)
        elif q=='stair' and w>6 and nf<=11 and all(om(*X(u+k_,1.8))==0 for k_ in(-1.4,0,1.4)) and T.query(X(u,1.9))[0]>HW+1.6:
            u=min(u1-1.6,max(u0+1.6,u));p=X(u,.12)
            for f in range(-1,nf):MOD.append((p[0],G0+f*FL,p[1],math.atan2(o[0],o[1]),23,sd))
            cnt['side stair']=cnt.get('side stair',0)+1
    if r.random()<.7:u=r.uniform(u0+.4,u1-.4);rb(a,tx,o,u-.16,u+.16,.02,.22,3.0,3.2,109,(sd//4)*4+1,2)
cnt['side walls']=sw_
# signs give way to deep balconies and stairs
def clear(v):
    for a,tx,o,W,y0,y1,D in deep:
        dx,dz=v[0]-a[0],v[2]-a[1];e=dx*o[0]+dz*o[1]
        if -.5<e<D+.45 and -.35<dx*tx[0]+dz*tx[1]<W+.35 and y0-1.2<v[1]<y1+1:return False
    return True
b0=len(sg);sg=[v for v in sg if clear(v)];b1=len(sg);sg2=[v for v in sg2 if clear(v)];sg=[v for v in sg if all(math.dist(v[:3],w[:3])>1.9 for w in sg2)]+sg2;print('signs',b0,'->',b1,'with stacks',len(sg),'boards',len(board),'relief tris',len(RP),cnt)
z=np.load('tyo_b.npz');np.savez('tyo_b.npz',P=np.r_[z['P'],np.array(RP,'f4').reshape(-1,3)],N=np.r_[z['N'],np.repeat(np.array(RN,'f4'),3,0)],U=np.r_[z['U'],np.array(RU,'f4').reshape(-1,2)],L=np.r_[z['L'],np.repeat(np.array(RL_,'u1'),3)],S=np.r_[z['S'],np.repeat(np.array(RS_,int)%251,3).astype('u1')])
C['board']=board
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
# street trees stand further apart where there are shopfronts to see; parks and shrine groves stay thick
fw=cKDTree(np.array([(a[0]+tx[0]*u,a[1]+tx[1]*u) for a,tx,o,W,*_ in FR for u in np.arange(1,W,2.5)]));keep=[];lastk={}
for t in C['trees']:
    dr_,i_=T.query((t[0],t[2]))
    if dr_<HW+10 and fw.query((t[0],t[2]))[0]<17:
        sd_=1 if (t[0]-R[i_][0])*-tan[i_][1]+(t[2]-R[i_][1])*tan[i_][0]>0 else 0
        if any(min(abs(i_-q_),n-abs(i_-q_))<11 for q_ in lastk.get(sd_,[])):continue
        lastk.setdefault(sd_,[]).append(i_)
    keep.append(t)
print('street trees thinned',len(C['trees']),'->',len(keep));C['trees']=keep
np.array([m[:4] for m in MOD],'f4').tofile('tyo_mod_f.bin');np.array([(m[4],m[5]) for m in MOD],'u1').tofile('tyo_mod_b.bin')
json.dump(C,open('tyo_city.json','w'));print('signs',len(sg),'vend',len(vm),'screens',len(scr),'modules',len(MOD),{t:sum(m[4]==t for m in MOD) for t in range(21,32)})
