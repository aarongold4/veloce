# Tel Aviv's open ground beside the road: car parks with marked bays, planted gardens and small playgrounds. Run once after bake_city/crowd (it keeps its own copy of the input).
import json,math,random,os,shutil,numpy as np,cv2
from PIL import Image
from scipy.spatial import cKDTree
A='/home/claude/veloce/a/city/tlv.json';S='tlv_before_lots.json'
if not os.path.exists(S):shutil.copy(A,S)
C=json.load(open(S));rng=random.Random(41);Q=np.array(C['pts']);R=Q[:,[0,2]];n=len(R);HW=C['hw'];T=cKDTree(R);t=np.roll(R,-1,0)-np.roll(R,1,0);t/=np.hypot(*t.T)[:,None]
g=C['ground'];im=np.array(Image.open('tlv_g.webp').convert('RGB')).astype(int);H=im.shape[0]//2;top,sea=im[:H],im[H:,:,0]
def smp(a,x,y):
    i=min(a.shape[0]-1,max(0,int((y-g['y0'])/g['res'])));j=min(a.shape[1]-1,max(0,int((x-g['x0'])/g['res'])));return a[i,j]
d=np.load('tlv_b.npz');P=d['P'].reshape(-1,3,3);x0,y0=R.min(0)-120;RS=.5;w,hh=[int(v/RS) for v in(R.max(0)-R.min(0)+240)];occ=np.zeros((hh,w),np.uint8)
for q in np.round((P[:,:,[0,2]]-[x0,y0])/RS*16).astype(np.int32):cv2.fillConvexPoly(occ,q,1,shift=4);cv2.polylines(occ,[q],True,1,shift=4)
ds=cv2.distanceTransform((occ==0).astype(np.uint8),cv2.DIST_L2,5)*RS;od=lambda x,y:ds[min(hh-1,max(0,int((y-y0)/RS))),min(w-1,max(0,int((x-x0)/RS)))]
used=np.zeros((hh,w),np.uint8)
def free(c,tt,m,L,D,green):
    for a in np.arange(-L/2,L/2+.1,1.5):
        for b in np.arange(-D/2,D/2+.1,1.5):
            x,y=c+tt*a+m*b;r,gg,s=smp(top,x,y)
            if r>112 or s>70 or smp(sea,x,y)>90 or od(x,y)<1.6 or T.query([x,y])[0]<HW+7.2 or used[min(hh-1,max(0,int((y-y0)/RS))),min(w-1,max(0,int((x-x0)/RS)))]:return False
            if not green and gg>127:return False
    return True
lots=[];order=list(range(0,n,3));rng.shuffle(order)
for want,sizes in (('big',[(38,16.4),(30,16.4),(24,16.4),(20,14)]),('mid',[(18,10.8),(14,10.8),(15,9)]),('small',[(11,8),(9,6.5),(12,5)])):
    for i in order:
        for sd in(-1,1):
            m=np.array([-t[i,1],t[i,0]])*sd
            for L,D in sizes:
                hit=False
                for off in(HW+7.8,HW+12,HW+18,HW+26,HW+36):
                    c=R[i]+m*(off+D/2)
                    ty=0 if (D>=14 and rng.random()<.8) or (D==10.8 and rng.random()<.72) else 1 if rng.random()<.78 or D<8 else 2
                    if free(c,t[i],m,L,D,ty!=0):
                        lots.append([*c,*t[i],sd,L,D,ty]);k=[c+t[i]*a+m*b for a,b in((-L/2-1.5,-D/2-1.5),(L/2+1.5,-D/2-1.5),(L/2+1.5,D/2+1.5),(-L/2-1.5,D/2+1.5))];cv2.fillConvexPoly(used,np.round((np.array(k)-[x0,y0])/RS).astype(np.int32),1);hit=True;break
                if hit:break
gy=lambda x,y:float(Q[T.query([x,y])[1],1])-.05
def inside(x,y,mg=0):
    for q in lots:
        dx,dy=x-q[0],y-q[1];a=dx*q[2]+dy*q[3];b=-dx*q[3]+dy*q[2]
        if abs(a)<q[5]/2+mg and abs(b)<q[6]/2+mg:return q
    return None
tr=[e for e in C['trees'] if not ((q:=inside(e[0],e[2],.4)) and (q[7]!=1 or e[3]==12))];n0=len(tr);pk=[e for e in C['park'] if not inside(e[0],e[2],2)];pr=[e for e in C['prop'] if not inside(e[0],e[2],.5)];cr=[e for e in C['crowd'] if not ((q:=inside(e[0],e[2],.3)) and q[7]==0)]
grass=[];seat=[]
for q in lots:
    c=np.array(q[:2]);tt=np.array(q[2:4]);m=np.array([-tt[1],tt[0]]);L,D,ty=q[5:];at=lambda a,b:c+tt*a+m*b
    if ty==0:
        nb=int((L-1)/2.55);two=D>12
        for r_ in((-1,1) if two else (q[4],)):
            for j in range(nb):
                if rng.random()<.27:continue
                x,y=at((j-(nb-1)/2)*2.55+rng.uniform(-.12,.12),r_*(D/2-2.65)+rng.uniform(-.15,.15));f=m*r_*(1 if rng.random()<.7 else -1);pk.append([round(float(x),2),round(gy(x,y)+.05,2),round(float(y),2),round(math.atan2(f[0],f[1])+rng.uniform(-.025,.025),3),rng.choice([0,1,2,3,5,0,1,4]),rng.randrange(6)])
        for a in(-L/2-.8,L/2+.8):
            x,y=at(a,rng.uniform(-D/4,D/4))
            if T.query([x,y])[0]>HW+6 and od(x,y)>2.5:tr.append([round(float(x),1),round(gy(x,y),1),round(float(y),1),rng.choice([0,2,1])])
    else:
        # low hedge round the edge, broken for the way in
        for e in(-1,1):
            for a in np.arange(-L/2+.8,L/2-.5,1.45):
                if ty==1 and rng.random()<.9:x,y=at(a,e*(D/2-.65));tr.append([round(float(x),2),round(gy(x,y)+.02,2),round(float(y),2),12])
        for e in(-1,1):
            for b in np.arange(-D/2+1.8,D/2-1.5,1.45):
                if ty==1 and abs(b)>1.3:x,y=at(e*(L/2-.65),b);tr.append([round(float(x),2),round(gy(x,y)+.02,2),round(float(y),2),12])
        have=[e for e in tr[:n0] if inside(e[0],e[2]) is q]
        for _ in range(max(0,int(L*D/62)-len(have)) if ty==1 else 1):
            for _ in range(20):
                x,y=at(rng.uniform(-L/2+2.2,L/2-2.2),rng.choice([-1,1])*rng.uniform(1.6,max(1.7,D/2-2)))
                if od(x,y)>3 and all(math.dist((x,y),(e[0],e[2]))>4.5 for e in tr[-60:] if e[3]!=12):tr.append([round(float(x),1),round(gy(x,y),1),round(float(y),1),rng.choice([0,2,2,1,0])]);break
        if ty==1:
            for _ in range(int(L*D*5.5)):
                a,b=rng.uniform(-L/2+.4,L/2-.4),rng.uniform(-D/2+.4,D/2-.4)
                if abs(b)<1.05:continue
                x,y=at(a,b);grass.append([x,gy(x,y)-.03,y])
        for a in np.arange(-L/2+3,L/2-2.5,6.5):
            b=rng.choice([-1,1])*1.25 if ty==1 else (D/2-1.);x,y=at(a,b);f=-m*np.sign(b);seat.append([round(float(x),2),round(gy(x,y)+.03,2),round(float(y),2),round(math.atan2(f[0],f[1]),3)])
# street furniture on the pavements, facing the road
kit=[];rad={0:2.6,1:3.0,2:2.9,3:2.7,4:2.1,5:3.4,6:1.5};oc=[(e[0],e[2],1.0) for e in tr if e[3]!=12]+[(e[0],e[2],2.6) for e in pk]+[(e[0],e[2],1.0) for e in pr]+[(e[0],e[2],.7) for e in cr]+[(e[0],e[2],1.2) for e in seat];OT=cKDTree([o[:2] for o in oc]);or_=np.array([o[2] for o in oc]);last={}
for i in range(0,n,2):
    for sd in(-1,1):
        m=np.array([-t[i,1],t[i,0]])*sd;ks=[6,5,4,3,1,2,0,6];rng.shuffle(ks)
        for ty in ks:
            gap={0:170,1:120,2:220,3:34,4:70,5:40,6:22}[ty]
            if i*2-last.get((ty,sd),-999)<gap:continue
            done=False
            for off in ([HW+3.6,HW+5,HW+6.5,HW+8.5,HW+11,HW+15] if ty not in(2,5) else [HW+3.4,HW+4.4]):
                x,y=R[i]+m*off;r_=rad[ty]
                if T.query([x,y])[0]<HW+(2.4 if ty in(5,6) else 3.0) or od(x,y)<(r_*.62) or inside(x,y,1.2) or smp(sea,x,y)>90:continue
                pts=[(x+t[i,0]*a*r_*.8+m[0]*b*.8,y+t[i,1]*a*r_*.8+m[1]*b*.8) for a in(-1,0,1) for b in(-1,0,1)]
                if any(smp(top,*q)[0]>108 or smp(top,*q)[1]>120 or smp(top,*q)[2]>60 for q in pts):continue
                if any(math.dist((x,y),oc[j][:2])<or_[j]+r_*.72 for j in OT.query_ball_point([x,y],6.5)) or any(math.dist((x,y),(e[0],e[2]))<r_+rad[e[4]]+.3 for e in kit[-30:]):continue
                f=-m;kit.append([round(float(x),2),round(gy(x,y),2),round(float(y),2),round(math.atan2(f[0],f[1]),3),ty]);last[(ty,sd)]=i*2;done=True;break
            if done:break
print('kit',len(kit),{k:sum(e[4]==k for e in kit) for k in range(7)})
C.update(kit=kit,trees=tr,park=pk,prop=pr,crowd=cr,lots=[[round(float(v),3) for v in q] for q in lots],seat=seat);json.dump(C,open(A,'w'),separators=(',',':'));np.array(grass,'f4').tofile('/home/claude/veloce/a/city/tlv_grass.bin')
print('lots',len(lots),{k:sum(q[7]==k for q in lots) for k in(0,1,2)},'cars',len(pk),'trees',len(tr),'grass',len(grass),'seats',len(seat),os.path.getsize(A))
