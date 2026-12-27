# Los Angeles: street furniture along the sidewalks. Run after the city bake and the crowd (keeps its own copy of the input).
import json,math,random,os,shutil,numpy as np
from PIL import Image
from scipy.spatial import cKDTree
A='/home/claude/veloce/a/city/lax.json';S='/home/claude/work/data/lax_before_kit.json'
if not os.path.exists(S):shutil.copy(A,S)
C=json.load(open(S));rng=random.Random(12);Q=np.array(C['pts']);R=Q[:,[0,2]];n=len(R);HW=C['hw'];T=cKDTree(R);t=np.roll(R,-1,0)-np.roll(R,1,0);t/=np.hypot(*t.T)[:,None]
g=C['ground'];im=np.array(Image.open('/home/claude/work/data/lax_g.webp').convert('RGB')).astype(int)
smp=lambda x,y:im[min(im.shape[0]//2-1,max(0,int((y-g['y0'])/g['res']))),min(im.shape[1]-1,max(0,int((x-g['x0'])/g['res'])))]
import cv2
P=np.load('/home/claude/work/data/lax_b.npz')['P'].reshape(-1,3,3);x0,y0=R.min(0)-120;RS=.5;w,hh=[int(v/RS) for v in(R.max(0)-R.min(0)+240)];occ=np.zeros((hh,w),np.uint8)
for q in np.round((P[:,:,[0,2]]-[x0,y0])/RS*16).astype(np.int32):cv2.fillConvexPoly(occ,q,1,shift=4);cv2.polylines(occ,[q],True,1,shift=4)
ds=cv2.distanceTransform((occ==0).astype(np.uint8),cv2.DIST_L2,5)*RS;od=lambda x,y:ds[min(hh-1,max(0,int((y-y0)/RS))),min(w-1,max(0,int((x-x0)/RS)))]
# half length along the street, half depth, spacing, how far from the track's edge
K={0:(1.0,.35,90,(4.5,5.1)),1:(.3,.3,95,(4.0,)),2:(.15,.15,13,(3.85,)),3:(1.3,.3,130,(4.3,4.9)),4:(.35,.35,210,(4.2,4.7)),5:(1.1,.75,190,(5.0,5.8)),6:(1.0,.55,85,(4.6,5.3)),7:(2.7,1.0,85,(6.0,6.6,7.2)),8:(1.0,.35,105,(4.1,))}
oc=[(e[0],e[2],.55) for e in C['trees']]+[(e[0],e[2],.7) for e in C['prop']]+[(e[0],e[2],.5) for e in C['crowd']]+[(e[0],e[2],1.3) for e in C['bill']];OT=cKDTree([o[:2] for o in oc]);kit=[];last={};KP=[]
for i in range(n):
    for sd in(-1,1):
        m=np.array([-t[i,1],t[i,0]])*sd;ks=[7,5,0,8,3,4,6,1,2]
        if rng.random()<.5:ks=[0,8,6,3,7,5,1,4,2]
        for ty in ks:
            a,b,gap,offs=K[ty]
            if i*2-last.get((ty,sd),-999)<gap*rng.uniform(.8,1.3):continue
            ok=False
            for off in offs:
                c=R[i]+m*(HW+off)
                if T.query(c)[0]<HW+off-.35 or od(*c)<b+.25:continue
                pts=[c+t[i]*u*a+m*v*b for u in(-1,0,1) for v in(-1,1)]
                if ty==7 and od(*c)>4.5:continue # patios belong to a building
                if any(smp(*q)[0]>(114 if ty in(1,2,8) else 108) for q in pts):continue
                r=max(a,b)
                def hit(x,y,rr,A=a,B=b):
                    d=np.array([x,y])-c;u=max(0,abs(d@t[i])-A);v=max(0,abs(d@m)-B);return math.hypot(u,v)<rr
                if any(hit(*oc[j]) for j in OT.query_ball_point(c,r+1.6)):continue
                if any(abs((np.array(e[:2])-c)@t[i])<a+e[2]+.35 and abs((np.array(e[:2])-c)@m)<b+e[3]+.15 for e in KP[-24:]):continue
                f=-m;kit.append([round(float(c[0]),2),round(float(Q[T.query(c)[1],1]),2),round(float(c[1]),2),round(math.atan2(f[0],f[1]),3),ty]);KP.append((*c,a,b));last[(ty,sd)]=i*2;ok=True;break
            if ok:break
C['kit']=kit;json.dump(C,open(A,'w'),separators=(',',':'));print('kit',len(kit),{k:sum(e[4]==k for e in kit) for k in K})
