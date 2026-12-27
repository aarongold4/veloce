# Tel Aviv side streets: lane lines, stop lines, crosswalks, arrows and parking bays from the real street map. Run last.
import json,math,sys,numpy as np
sys.path.insert(0,'/home/claude/work/data')
from geo import proj,load
from PIL import Image
from scipy.spatial import cKDTree
A='/home/claude/veloce/a/city/tlv.json';C=json.load(open(A));P=proj('tlv');Q=np.array(C['pts']);R=Q[:,[0,2]];HW=C['hw'];T=cKDTree(R);g=C['ground']
im=np.array(Image.open('/home/claude/work/data/tlv_g.webp').convert('RGB')).astype(int);H=im.shape[0]//2;top=im[:H]
def road(x,y):
    i,j=int((y-g['y0'])/g['res']),int((x-g['x0'])/g['res']);return 0<=i<H and 0<=j<top.shape[1] and top[i,j,0]>136
RW={'trunk':16,'primary':14,'secondary':11,'tertiary':9,'unclassified':7,'residential':6.5,'living_street':5,'tertiary_link':6,'secondary_link':7,'primary_link':7}
W=[];ends={}
for e in load('tlv'):
    t=e.get('tags',{});h=t.get('highway')
    if e['type']!='way' or h not in RW or t.get('tunnel')=='yes':continue
    ln=int(t['lanes']) if t.get('lanes','').isdigit() else 0;w=max(RW[h],ln*3.2);q=[P(p['lat'],p['lon']) for p in e['geometry']];W.append(dict(n=e['nodes'],q=q,w=w,ln=ln,one=t.get('oneway')=='yes',h=h))
    for i,nd in enumerate(e['nodes']):ends.setdefault(nd,[]).append((len(W)-1,i))
def junction(nd):
    # how many arms leave here
    return sum((1 if i in(0,len(W[k]['q'])-1) else 2) for k,i in ends[nd])>=3
# join the pieces between junctions into whole blocks
segs=[]
for k,w in enumerate(W):
    s=0
    for i in range(1,len(w['q'])):
        if junction(w['n'][i]) or i==len(w['q'])-1:segs.append([k,list(range(s,i+1))]);s=i
S=[dict(n=[W[k]['n'][i] for i in I],q=[W[k]['q'][i] for i in I],w=W[k]['w'],ln=W[k]['ln'],one=W[k]['one'],h=W[k]['h']) for k,I in segs]
chg=True
while chg:
    chg=False;by={}
    for i,s in enumerate(S):
        for e in(0,-1):by.setdefault(s['n'][e],[]).append((i,e))
    for nd,L in by.items():
        if len(L)==2 and L[0][0]!=L[1][0] and not junction(nd):
            a,b=S[L[0][0]],S[L[1][0]]
            if a['one']!=b['one'] or abs(a['w']-b['w'])>1:continue
            if a['one']:
                if L[0][1]==0:a,b=b,a
                if a['n'][-1]!=nd or b['n'][0]!=nd:continue
            else:
                if a['n'][-1]!=nd:a['n'].reverse();a['q'].reverse()
                if b['n'][0]!=nd:b['n'].reverse();b['q'].reverse()
            a['n']+=b['n'][1:];a['q']+=b['q'][1:];a['ln']=max(a['ln'],b['ln']);S.remove(b);chg=True;break
arm={}
for s in S:
    for e in(0,-1):arm.setdefault(s['n'][e],[]).append((id(s),s['w'],np.subtract(s['q'][1 if e==0 else -2],s['q'][e])))
M=[];cnt={}
lots=[(q[0],q[1],q[2],q[3],q[5]/2+.4,q[6]/2+.4) for q in C['lots']];parked=cKDTree([(e[0],e[2]) for e in C['park']])
def ok(c,d,L,w):
    m=(-d[1],d[0])
    for a in(-.5,0,.5):
        for b in(-.5,.5):
            x,y=c[0]+d[0]*a*L+m[0]*b*w,c[1]+d[1]*a*L+m[1]*b*w
            if not road(x,y):return False
            dd=T.query([x,y])[0]
            if dd<HW+2.2 or dd>150:return False
            for q in lots:
                u,v=x-q[0],y-q[1]
                if abs(u*q[2]+v*q[3])<q[4] and abs(-u*q[3]+v*q[2])<q[5]:return False
    return True
def put(ty,c,d,L,w):
    if ok(c,d,L,w):M.append([ty,round(float(c[0]),2),round(float(c[1]),2),round(float(d[0]),4),round(float(d[1]),4),round(L,2),round(w,2)]);cnt[ty]=cnt.get(ty,0)+1;return True
for s in S:
    q=np.array(s['q']);sl=np.hypot(*np.diff(q,axis=0).T);cum=np.r_[0,np.cumsum(sl)];Ln=cum[-1]
    if Ln<14 or T.query(q)[0].min()>150:continue
    def at(u,off=0):
        i=min(len(sl)-1,max(0,int(np.searchsorted(cum,u)-1)));d=(q[i+1]-q[i])/max(1e-6,sl[i]);p=q[i]+d*(u-cum[i]);return p+np.array([-d[1],d[0]])*off,d
    us=np.arange(0,Ln,1.);dt=T.query([at(u)[0] for u in us])[0];w=s['w']
    def trim(e):
        nd=s['n'][e];o=[a for a in arm[nd] if a[0]!=id(s)];d0=np.array(q[1]-q[0] if e==0 else q[-2]-q[-1]);r=0
        for _,ow,od in o:
            cr=abs(d0[0]*od[1]-d0[1]*od[0])/(np.hypot(*d0)*np.hypot(*od)+1e-6);r=max(r,ow/2/max(.55,cr) if cr>.35 else 0)
        return r,len(arm[nd])>=3 or r>0
    a,ja=trim(0);b,jb=trim(-1);b=Ln-b
    # the race circuit is a junction of its own
    near=dt<HW+3.0
    if near.any():
        if near.mean()>.6:continue
        k=np.where(near)[0]
        if k[0]<len(us)/2 and k[-1]<len(us)*.6:a=max(a,us[k[-1]]+1);ja=True
        elif k[0]>len(us)*.4:b=min(b,us[k[0]]-1);jb=True
    if b-a<9:continue
    lanes=s['ln'] or(2 if w>=8.5 else 1 if s['one'] else 2);one=s['one'];major=w>=6;A0,B0=a,b
    for e,j in((0,ja),(1,jb)):
        if not j or not major or b-a<20:continue
        sg=1 if e==0 else -1;u0=a if e==0 else b
        n=int((w-.8)/1.0);
        for i in range(n):
            p,d=at(u0+sg*2.6,(i-(n-1)/2)*1.0);put(0,p,d,3.0,.5)
        come=(e==1) or not one # traffic arrives at this end
        if come:
            off=0 if one else (-1 if e==1 else 1)*-w/4
            p,d=at(u0+sg*5.1,off);put(0,p,d,.4,(w-.7) if one else w/2-.4)
        if e==0:A0=a+(5.6 if come else 4.6)
        else:B0=b-(5.6 if come else 4.6)
    # lane lines: solid for the last stretch before a junction, dashed elsewhere
    for k in range(1,lanes):
        off=-w/2+w*k/lanes;mid=not one and k==lanes//2;u=A0
        for e,j in((0,ja),(1,jb)):
            if j and B0-A0>34 and (e==1 or not one):
                for z in range(4):p,d=at((A0+1.25+z*2.5) if e==0 else (B0-1.25-z*2.5),off);put(0,p,d,2.5,.12)
        s0=A0+(10 if ja and B0-A0>34 and not one else 0);s1=B0-(10 if jb and B0-A0>34 else 0);per=6. if mid else 9.;u=s0+2
        while u+3<s1:p,d=at(u+1.5,off);put(0,p,d,3.,.12);u+=per
    if one and B0-A0>18:
        for k in range(lanes):
            off=-w/2+w*(k+.5)/lanes;p,d=at(B0-7,off);put(1 if lanes==1 or 0<k<lanes-1 else 2 if k==0 else 3,p,d,4.2,1.0)
            if B0-A0>70:p,d=at(A0+9,off);put(1,p,d,4.2,1.0)
C['mk']=M;json.dump(C,open(A,'w'),separators=(',',':'));print('blocks',len(S),'marks',len(M),cnt)
