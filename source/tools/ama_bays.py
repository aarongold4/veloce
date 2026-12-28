# Amalfi: parking bays on the level shelf outside the sea parapet, where the road is fairly straight and nothing is built, planted or standing there.
import json,sys,random,math,numpy as np
from scipy.spatial import cKDTree
F=sys.argv[1];c=json.load(open(F));p=np.array(c['pts']);q=p[:,[0,2]];n=len(q);sd=np.array(c['side'],float);t=np.gradient(q,axis=0);t/=np.hypot(*t.T)[:,None]
th=np.unwrap(np.arctan2(t[:,1],t[:,0]));k=np.abs(np.gradient(np.convolve(np.pad(th,4,'edge'),np.ones(9)/9,'valid')))/2
T=cKDTree(q);bad=np.zeros(n,int)
def mark(x,y,h,r0,r1,ylo,yhi):
    d,i=T.query(np.c_[x,h]);lat=((x-q[i,0])*-t[i,1]+(h-q[i,1])*t[i,0])*sd[i];dy=y-p[i,1];m=(lat>r0)&(lat<r1)&(dy>ylo)&(dy<yhi);np.add.at(bad,i[m],1)
z=np.load('/home/claude/work/data/ama_b.npz');P=z['P'];mark(P[:,0],P[:,1],P[:,2],5.6,10.2,-1.5,9)
r=np.load('/home/claude/work/data/ama_rock.npz',allow_pickle=True)
for key in('trees','crowd'):
    a=np.array([v[:3] for v in c[key]],float);mark(a[:,0],a[:,1],a[:,2],6,9.8 if key=='crowd' else 10.4,-3,6)
ok=(bad==0)&(k<.018)&(np.arange(n)>8)&(np.arange(n)<n-8)
rng=random.Random(11);bays=[];i=0
while i<n:
    if not ok[i]:i+=1;continue
    e=i
    while e<n-1 and ok[e] and sd[e]==sd[i]:e+=1
    a=i
    while (e-a)*2>=14:
        L=min((e-a),rng.randint(9,30));bays.append([a+1,a+L-1]);a+=L+rng.randint(3,16)
    i=e+1
park=[];o=0
for a,b in bays:
    s=a*2+3.;e=b*2-1.5
    while s<e-1.5:
        L=rng.choice([4.4,4.8,5.2,5.6]);
        if s+L>e:break
        if rng.random()<.92:
            f=(s+L/2)/2;j=int(f);u=f-j;x=q[j]*(1-u)+q[j+1]*u;y=p[j,1]*(1-u)+p[j+1,1]*u;tt=t[j];l=7.78*sd[j]+rng.uniform(-.06,.06);d=1 if rng.random()<.5+.35*sd[j] else -1
            park.append([round(float(x[0]-tt[1]*l),2),round(float(y)+.03,2),round(float(x[1]+tt[0]*l),2),round(math.atan2(tt[0]*d,tt[1]*d)+rng.uniform(-.02,.02),3),0,rng.randrange(6)])
        s+=L
c['bay']=bays;c['park']=park;json.dump(c,open(F,'w'),separators=(',',':'));print(len(bays),'bays',sum(b-a for a,b in bays)*2,'m',len(park),'cars; free',int(ok.sum())*2,'m')
