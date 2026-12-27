# Where spectators stand: behind the barriers in clusters (thickest at corners and the start), against shopfronts, and out on balconies.
import json,sys,math,random,numpy as np,cv2
from scipy.spatial import cKDTree
for k in sys.argv[1:]:
    rng=random.Random(77);C=json.load(open(f'{k}_city.json'));Q=np.array(C['pts']);R=Q[:,[0,2]];n=len(R);HW=C['hw'];T=cKDTree(R);t=np.roll(R,-1,0)-np.roll(R,1,0);t/=np.hypot(*t.T)[:,None];cur=np.abs(np.convolve(np.r_[0,np.abs(np.diff(np.unwrap(np.arctan2(t[:,1],t[:,0]))))],np.ones(9)/9,'same'))
    d=np.load(f'{k}_b.npz');P=d['P'].reshape(-1,3,3);N=d['N'][::3];h=(np.abs(N[:,1])>.3);x0,y0=R.min(0)-120;RS=.25;w,hh=[int(v/RS) for v in(R.max(0)-R.min(0)+240)];occ=np.zeros((hh,w),np.uint8)
    for q in np.round((P[h][:,:,[0,2]]-[x0,y0])/RS*16).astype(np.int32):cv2.fillConvexPoly(occ,q,1,shift=4)
    ds=cv2.distanceTransform((occ==0).astype(np.uint8),cv2.DIST_L2,5)*RS;od=lambda x,y:ds[min(hh-1,max(0,int((y-y0)/RS))),min(w-1,max(0,int((x-x0)/RS)))]
    bl=[(a[0],a[2],2.9) for a in C.get('park',[])]+[(a[0],a[2],.75) for a in C['trees']]+[(a[0],a[2],1.3) for a in C.get('prop',[])]+[(a[0],a[1],1.2) for a in C.get('vend',[])];B=cKDTree([b[:2] for b in bl]);br=np.array([b[2] for b in bl]);L=[]
    def ok(x,y):
        i=B.query_ball_point([x,y],3);return all(math.dist((x,y),bl[j][:2])>br[j] for j in i)
    st=[]
    if k!='ama':
        for side in(-1,1):
            i=0.
            while i<n:
                j=int(i);dens=.10+.75*min(1,cur[j]*18)+(.8 if min(j,n-j)<45 else 0)+.45*max(0,math.sin(j*.021+side)*math.sin(j*.0077+2));m=np.array([-t[j,1],t[j,0]])*side
                def put(o,al,yaw,vs):
                    p=R[j]+m*(HW+o)+t[j]*al;dd,q=T.query(p)
                    if dd>HW+1.1 and od(*p)>.45 and ok(*p) and all(math.dist(p,s[:2])>.50 for s in st[-18:]):
                        near={s[2] for s in st[-18:] if math.dist(p,s[:2])<7};w_=[v for v in vs if v not in near] or vs;v=rng.choice(w_);st.append((p[0],p[1],v));L.append([round(float(p[0]),2),round(float(Q[q,1])+(0 if k=='tyo' else -.04),2),round(float(p[1]),2),round(yaw,2),v,round(rng.random()*97,2)]);return True
                if rng.random()<dens:
                    face=math.atan2(-m[0],-m[1]);z=rng.random()
                    if z<.30: # friends and families, half turned to each other
                        c0=rng.uniform(1.9,2.7) if rng.random()<.75 else rng.uniform(4.3,5.4);n_=rng.choice([2,2,3,3,4]);kid=rng.random()<.35;sw=rng.uniform(-.2,.2)
                        for g_ in range(n_):
                            al=(g_-(n_-1)/2)*rng.uniform(.62,.85);bow=.30*abs(g_-(n_-1)/2);turn=(g_-(n_-1)/2)*.42*(1 if side>0 else -1)
                            put(c0-bow+rng.uniform(-.12,.12),al,face+turn+sw+rng.uniform(-.2,.2),[22,23] if kid and g_==n_//2 else ([16,17,19,20,13,14,15,2,10] if rng.random()<.6 else [0,1,3,5,7,8,9,11,18,21]))
                    elif z<.52:put(2.08,rng.uniform(-.4,.4),face+rng.uniform(-.3,.3),[12,13]) # arms on the barrier
                    else:
                        row=0 if rng.random()<.72 else 1;put(rng.uniform(1.7,2.5) if row==0 else rng.uniform(4.2,5.6),rng.uniform(-.4,.4),face+rng.uniform(-.6,.6),[0,1,1,2,3,4,5,6,7,7,8,9,10,11,14,15,18,18,19,20,21,21] if row==0 else [0,2,4,6,11,1,7,14,15,19,20])
                i+=rng.choice([.3,.35,.45,.6,1.2]) if rng.random()<.8 else 2.5
    s0=len(L);F=np.fromfile(f'{k}_mod_f.bin','f4').reshape(-1,4);U=np.fromfile(f'{k}_mod_b.bin','u1').reshape(-1,2);Z={1:(.52,.06),3:(.72,.02),6:(.68,.0),13:(.8,.0),17:(.45,.06),21:(.78,.0),22:(.78,.02)}
    if C.get('terr'):TR_=np.array(C['terr'],'f4');F=np.r_[F,TR_];U=np.r_[U,np.full((len(TR_),2),201,'u1')];Z[201]=(.0,.0)
    dq=T.query(F[:,[0,2]])[0]
    for f,u,q in zip(F,U,dq):
        if u[0] in Z and q<45 and f[1]<24+Q[T.query([f[0],f[2]])[1],1]:
            j=T.query([f[0],f[2]])[1];to=R[j]-[f[0],f[2]];to/=np.linalg.norm(to)+1e-6
            if to@[math.sin(f[3]),math.cos(f[3])]<.25 or rng.random()>(.30 if k=='ama' else .16):continue
            z,y=Z[u[0]]
            os_=[]
            for c in range(rng.choice([1,1,2])):
                o=rng.uniform(-.75,.75) if u[0] in(1,17) else rng.uniform(-1.1,.9)
                if any(abs(o-z_)<.66 for z_ in os_):continue
                os_.append(o)
                sn,cs=math.sin(f[3]),math.cos(f[3]);L.append([round(float(f[0]+sn*z+cs*o),2),round(float(f[1])+y,2),round(float(f[2]+cs*z-sn*o),2),round(float(f[3])+rng.uniform(-.5,.5),2),rng.choice([0,1,2,4,7,8,9,11,6,3,14,15,19,20,18,21]),round(rng.random()*97,2)])
    C['crowd']=L;json.dump(C,open(f'{k}_city.json','w'));print(k,'street',s0,'balcony',len(L)-s0)
