# A pond for Tokyo's park: finds the clearest lawn beside the footpath, shapes the water, clears what stood there, and leads a side path over a bridge and back.
import json,math,numpy as np,sys
from PIL import Image
from scipy.spatial import cKDTree
R='/home/claude/veloce/a/city/';c=json.load(open('tyo_before_pond.json'));g=c['ground'];a=np.array(Image.open(R+'tyo_g.webp'))[:g['h']];GR=a[...,1].astype(float)
at=lambda x,z:GR[np.clip((np.asarray(z)-g['y0']).astype(int),0,g['h']-1),np.clip((np.asarray(x)-g['x0']).astype(int),0,g['w']-1)]
q=np.array(c['pts'])[:,[0,2]];n=len(q);t=np.gradient(q,axis=0);t/=np.hypot(*t.T)[:,None];T=cKDTree(q)
C=[(-6.2,.4,4.3),(0,-.2,3.3),(6.0,.5,4.9),(9.6,-.6,3.0)];K=2.2
def sdf(u,v):
    d=None
    for x,y,r in C:
        e=np.hypot(u-x,v-y)-r
        if d is None:d=e
        else:h=np.clip(.5+.5*(d-e)/K,0,1);d=d*(1-h)+e*h-K*h*(1-h)
    return d
dens=lambda p:np.vstack([np.vstack([np.linspace(p[i],p[i+1],6) for i in range(len(p)-1)]) for p in p])
P0=dens([np.array(p) for p in c['path']]);PT=cKDTree(P0);tr=np.array([v[:3] for v in c['trees']])[:,[0,2]]
fix=np.array([[b[0],b[2]] for k in('bench','lan') for b in c[k]]);U,V=np.meshgrid(np.arange(-14,16.1,1),np.arange(-9,11.1,1));best=[]
for i in range(0,n,2):
    for sd in(-1,1):
        for l in np.arange(22,46,1.):
            o=q[i]+np.array([-t[i,1],t[i,0]])*l*sd
            for fl in(1,-1):
                ex=t[i]*fl;ez=np.array([-t[i,1],t[i,0]])*sd
                W=o+U[...,None]*ex+V[...,None]*ez
                if (at(W[...,0],W[...,1])<150).mean()>.004 or T.query(o)[0]<l*.95:continue
                rel=P0-o;pu,pv=rel@ex,rel@ez;pd=sdf(pu,pv).min()
                if not 1.9<pd<5:continue
                far=((pv>0)&(np.abs(pu)<16)&(pv<11)).any()
                if far:continue
                r2=tr-o;td=sdf(r2@ex,r2@ez);cnt=(td<1.3).sum();fr=((r2@ez<-3)&(r2@ez>-l+14)&(np.abs(r2@ex)<14)).sum()
                f2=fix-o;fb=(sdf(f2@ex,f2@ez)<1.2).sum()
                best.append((cnt+.8*fr+.25*l+4*fb,i*2,sd,l,fl,int(cnt),int(fr),round(float(pd),1)))
best.sort();print(len(best),best[:6])
if len(sys.argv)<2:sys.exit()
_,s,sd,l,fl,*_=best[0];i=s//2;o=q[i]+np.array([-t[i,1],t[i,0]])*l*sd;ex=t[i]*fl;ez=np.array([-t[i,1],t[i,0]])*sd
w=lambda u,v:o+np.outer(np.atleast_1d(u),ex)+np.outer(np.atleast_1d(v),ez)
# the side path: over the bridge at the waist, round the far end, back to the main path
vs=np.arange(-9,9,.05);ins=vs[sdf(np.zeros_like(vs),vs)<0];v0,v1=ins.min(),ins.max();bl=(v0-.75,v1+.75)
loc=lambda p:((p-o)@ex,(p-o)@ez);pu,pv=loc(P0);near=lambda u:P0[np.argmin(np.abs(pu-u)+np.where((pv<0)&(pv>-12),0,99))]
A=near(0);e=near(17.5)
loop=np.array([[0,bl[1]],[0.3,bl[1]+1.2],[2.2,7.4],[6,8.0],[11,7.2],[14.6,3.6],[15.6,-1.2]]);Lp=[w(*x)[0] for x in loop]+[e]
def smooth(P):
    P=np.array(P);s=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    from scipy.interpolate import CubicSpline
    return CubicSpline(s,P)(np.linspace(0,s[-1],int(s[-1]/1.1)))
new=[np.array([A,w(0,bl[0])[0]]),smooth(Lp)];ND=cKDTree(dens(new))
print('bridge',bl,'loop',round(np.hypot(*np.diff(new[1],axis=0).T).sum()))
def keep(p,m,pm):
    p=np.asarray(p);u,v=loc(p);return (sdf(u,v)>m)&(ND.query(p)[0]>pm)
def filt(k,m,pm):
    L=c[k];ok=keep(np.array([[x[0],x[2]] for x in L]),m,pm);c[k]=[x for x,y in zip(L,ok) if y];print(k,len(L),'->',len(c[k]))
filt('trees',1.4,1.55);filt('bench',1.0,1.9);filt('lan',.8,1.5);filt('hedge',.5,1.5);filt('sit',1.0,1.9);filt('shrub',1.7,2.2)
b=np.fromfile('tyo_grass_before_pond.bin','f4').reshape(-1,3);k=keep(b[:,[0,2]],.55,1.45);b[k].tofile(R+'tyo_grass.bin');print('grass',k.mean())
for p in new:c['path'].append([[round(float(x),2),round(float(z),2)] for x,z in p])
yaw=lambda d:round(math.atan2(d[0],d[1]),3)
ad=lambda u,v,f:[*(lambda p:[round(float(p[0]),2),0,round(float(p[1]),2)])(w(u,v)[0]),yaw(f)]
c['lan']+=[ad(-1.9,bl[0]-.3,ez),ad(1.9,bl[1]+.5,-ez),ad(9.5,-5.3,ez),ad(-9.6,-3.6,ez),ad(8.6,6.4,-ez)]
c['bench']+=[ad(6.2,9.95,-ez),ad(-5.,-5.9,ez) if False else ad(12.9,7.9,-(ez+ex)/1.414)]
c['sit']+=[[*[x if j!=3 else x for j,x in enumerate(ad(6.62,9.9,-ez))],6,.37],[*ad(5.78,9.9,-ez),7,.71]]
rise=.85;top=.30+rise
c['crowd']+=[[*(lambda q_:[q_[0],round(top*.985+.03,2),q_[2]])(ad(.42,-.35,ex)),yaw(ex),6,.4141],[*(lambda q_:[q_[0],round(top*.985+.03,2),q_[2]])(ad(.42,.45,ex)),yaw(ex),1,.7713]]
c['pond']=dict(o=[round(float(x),2) for x in o],ex=[round(float(x),5) for x in ex],ez=[round(float(x),5) for x in ez],c=[list(x) for x in C],k=K,bridge=[round(float(x),2) for x in bl],rise=rise)
json.dump(c,open(R+'tyo.json','w'),separators=(',',':'),ensure_ascii=False)
