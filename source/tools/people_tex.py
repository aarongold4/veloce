# Texture layers for the spectators, from the MakeHuman system assets (all CC0): photographed skins, hair, clothes, shoes and eyes.
import numpy as np,cv2,json,sys,glob
_v=sys.argv;sys.argv=['x'];PB={'__name__':'lib'};exec(open('people2.py').read(),PB);sys.argv=_v
M='/tmp/mha/FUH/';S=512;L=[];A=[];names=[]
rd=lambda p:cv2.imread(M+p,cv2.IMREAD_UNCHANGED)
def bgra(a):return a if a.shape[2]==4 else np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
def add(n,rgb,al):names.append(n);L.append(np.clip(rgb,0,255).astype(np.uint8));A.append(np.clip(al,0,255).astype(np.uint8))
def bleed(rgb,al,it=40):
    # carry colour outwards past the edge of every island so small mip levels do not pick up background
    m=(al>40).astype(np.float32);c=rgb.astype(np.float32)*m[...,None];r=c.copy();w=m.copy()
    for k in(3,7,15,31,63):
        b=cv2.blur(c,(k,k));bw=cv2.blur(m,(k,k));u=(w<.5)&(bw>1e-3);r[u]=b[u]/bw[u,None];w[u]=1
    r[w<.5]=c[m>0].mean(0) if (m>0).any() else 0;return r
import glob,os
def skin(n,d,gain=1.):
    f=[p for p in glob.glob(M+f'skins/{d}/*.png')][0];a=cv2.imread(f)[:,:,:3];h,w=a.shape[:2];out=np.zeros((S,S,3),np.uint8)
    hd=a[int(.18*h):int(.83*h),int(.63*w):int(.985*w)];out[:,:280]=cv2.resize(hd,(280,S),interpolation=cv2.INTER_AREA);out[:,280:]=cv2.resize(a,(S-280,S),interpolation=cv2.INTER_AREA)
    add('skin_'+n,out.astype(np.float32)*gain,np.full((S,S),255))
SK=[('lf1','young_caucasian_female'),('lf2','young_caucasian_female2'),('lf3','middleage_caucasian_female'),('lf4','old_caucasian_female'),('lm1','young_caucasian_male'),('lm2','young_caucasian_male2'),('lm3','middleage_caucasian_male'),('lm4','old_caucasian_male'),
    ('af1','young_asian_female'),('af2','middleage_asian_female'),('am1','young_asian_male'),('am2','middleage_asian_male'),('df1','young_african_female'),('dm1','young_african_male'),('dm2','middleage_african_male')]
for n,d in SK:skin(n,d)
def shells(d):
    sys.argv=['x'];import scipy.sparse as sp
    from scipy.sparse.csgraph import connected_components as cc
    A=PB['Asset'](glob.glob(M+f'clothes/{d}/*.mhclo')[0]);X=PB['V']+PB['target']('universal-'+('female' if d[0]=='f' else 'male')+'-young-averagemuscle-averageweight');P=A.fit(X);f=A.fv;n=len(P);e=np.r_[f[:,[0,1]],f[:,[1,2]]];_,c=cc(sp.coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),directed=False)
    hip=X[PB['SK']['joints'][PB['SK']['bones']['upperleg01.L']['head']]].mean(0)[1];m=np.zeros((1024,1024),np.uint8);uv=np.c_[A.vt[:,0],1-A.vt[:,1]]*1024
    for k in range(c.max()+1):
        v=c==k;y=P[v][:,1]
        low=y.mean()<hip+.9 and y.min()<hip-.3
        for t in A.ft[c[f[:,0]]==k]:cv2.fillConvexPoly(m,np.round(uv[t]*16).astype(np.int32),2 if low else 1,shift=4)
    # grow both outwards so the seams never touch the other colour
    for _ in range(14):
        g=cv2.dilate(m,np.ones((3,3),np.uint8));m=np.where(m==0,g,m)
    return m
def cloth(n,d,rule,logo=()):
    a=cv2.imread(M+f'clothes/{d}/{d}_diffuse.png',cv2.IMREAD_UNCHANGED);al=bgra(a)[...,3];a=cv2.resize(a[:,:,:3],(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)
    for(x,y,r)in logo: # the project's own emblem comes off: refill with cloth from beside it
        x,y,r=int(x*1024),int(y*1024),int(r*1024);m=np.zeros((1024,1024),np.uint8);cv2.circle(m,(x,y),r,255,-1);rg=np.zeros_like(m);cv2.circle(rg,(x,y),int(r*1.35),255,-1);px=a[(rg>0)&(m==0)];base=np.median(px,0)+np.random.default_rng(1).normal(0,2.5,(1024,1024,1));g=cv2.GaussianBlur((cv2.dilate(m,np.ones((9,9)))).astype(np.float32)/255,(0,0),4)[...,None];a=a*(1-g)+base*g
    hsv=cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2HSV);yy,xx=np.mgrid[0:1024,0:1024]/1024.;m_=shells(d);top,bot=rule(xx,yy,hsv);
    if top is not None:top,bot=(m_!=2)&(top if d.endswith('suit05') else True),m_==2
    try:
        nm=cv2.resize(cv2.imread(M+f'clothes/{d}/{d}_normal.png')[:,:,:3],(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/127.5-1;sh=1+.55*nm[...,1]-.25*(np.abs(nm[...,2]))
    except Exception:sh=np.ones((1024,1024),np.float32)
    try:ao=cv2.resize(cv2.imread(M+f'clothes/{d}/{d}_ao.png',0),(1024,1024),interpolation=cv2.INTER_AREA).astype(np.float32)/255;sh=sh*(.45+.55*ao)
    except Exception:pass
    lum=a@np.array([.114,.587,.299],np.float32);out=a*sh[...,None]
    for m,p in((top,70),(bot,70)):
        if m is None or not m.any():continue
        # judge the cloth's own tone away from the empty background
        v=lum[m&(lum>8)];ref=max(30,np.percentile(v,p));q=np.clip(lum/ref,0,1.35);g=(q**.8 if m is top else .42+.55*q)*200*sh;out[m]=np.repeat(g[m][:,None],3,1)
    mk=np.zeros((1024,1024),np.float32)
    if bot is not None:mk[bot]=128
    if top is not None:mk[top]=255
    add('cl_'+n,cv2.resize(out,(S,S),interpolation=cv2.INTER_AREA),cv2.resize(mk,(S,S),interpolation=cv2.INTER_AREA))
blue=lambda h:(h[...,0]>90)&(h[...,0]<125)&(h[...,1]>40)
def closed(m,k=15):return cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((k,k),np.uint8))>0
rect=lambda x0,y0,x1,y1:(lambda x,y,h:((~((x>x0)&(x<x1)&(y>y0)&(y<y1))),(x>x0)&(x<x1)&(y>y0)&(y<y1)))
cloth('f1','female_casualsuit01',rect(0,.41,.72,1),[(.848,.235,.155)]);cloth('f2','female_casualsuit02',rect(0,.40,.74,1),[(.848,.235,.155)])
cloth('f3','female_elegantsuit01',lambda x,y,h:(~((y<.42)&(x<.78)),(y<.42)&(x<.78)))
cloth('m1','male_casualsuit01',lambda x,y,h:(~((x>.34)&(x<.73)),(x>.34)&(x<.73)&(y>0)))
cloth('m2','male_casualsuit02',rect(0,.40,.80,1),[(.565,.165,.10)])
cloth('m3','male_casualsuit03',lambda x,y,h:(~closed((x>.04)&(x<.92)&(y<.60)&blue(h)),closed((x>.04)&(x<.92)&(y<.60)&blue(h))))
cloth('m4','male_casualsuit04',rect(0,.40,.72,1),[(.565,.20,.115)])
cloth('m5','male_casualsuit05',lambda x,y,h:((h[...,0]>25)&(h[...,0]<89)&~((y>.55)&(x<.6)),(y>.55)&(x<.6)))
cloth('m6','male_casualsuit06',lambda x,y,h:(~((y>.42)&(x<.80)),(y>.42)&(x<.80)),[(.25,.14,.08),(.56,.16,.13)])
cloth('m7','male_elegantsuit01',lambda x,y,h:(None,None))
def hair(n,d,f):
    a=cv2.imread(M+f'hair/{d}/{f}_diffuse.png',cv2.IMREAD_UNCHANGED);a=bgra(a);al=a[...,3].astype(np.float32);l=(a[...,:3].astype(np.float32)@np.array([.114,.587,.299],np.float32));v=l[al>128];l=np.clip((l-np.percentile(v,2))/(np.percentile(v,97)-np.percentile(v,2)+1),0,1.2);g=45+185*l**.85
    g=np.repeat(g[...,None],3,2);r=bleed(cv2.resize(g,(S,S),interpolation=cv2.INTER_AREA),cv2.resize(al,(S,S),interpolation=cv2.INTER_AREA));add('hr_'+n,r,cv2.resize(al,(S,S),interpolation=cv2.INTER_AREA))
for n,f in(('afro01','afro'),('bob01','bob01'),('bob02','bob02'),('long01','long01'),('ponytail01','ponytail01'),('short01','short01'),('short02','short02'),('short03','short03'),('short04','short04')):hair(n,n,f)
def quad(n,items):
    c=np.zeros((S,S,3),np.float32);m=np.zeros((S,S),np.float32);H=S//2
    for i,(p,mode) in enumerate(items):
        a=bgra(cv2.imread(M+p,cv2.IMREAD_UNCHANGED));al=cv2.resize(a[...,3],(H,H),interpolation=cv2.INTER_AREA).astype(np.float32);r=cv2.resize(a[...,:3],(H,H),interpolation=cv2.INTER_AREA).astype(np.float32)
        if mode=='tint':
            r=bleed(np.full((H,H,3),120,np.float32),al)
        y,x=i//2*H,i%2*H;c[y:y+H,x:x+H]=r;m[y:y+H,x:x+H]=al if mode=='tint' else 255
    add(n,c,m)
quad('shoes',[(f'clothes/{s}/{s}_diffuse.png','c') for s in('shoes01','shoes04','shoes05','shoes06')])
quad('eyes',[(f'eyes/materials/{e}_eye.png','c') for e in('brown','brownlight','blue','green')])
br=[sorted(glob.glob(M+f'eyebrows/{e}/*.png'),key=os.path.getsize)[-1][len(M):] for e in('eyebrow001','eyebrow004')];ls=[sorted(glob.glob(M+f'eyelashes/{e}/*.png'),key=os.path.getsize)[-1][len(M):] for e in('eyelashes01','eyelashes04')]
quad('brow',[(br[0],'tint'),(br[1],'tint'),(ls[0],'tint'),(ls[1],'tint')])
print(len(L),names);n=len(L);H=(n+1)//2
json.dump(names,open('ppl_layers.json','w'))
# two columns, so the sheet stays inside the WebP size limit
C=np.zeros((H*S,2*S,3),np.uint8);K=np.zeros((H*S,2*S),np.uint8)
for i in range(n):y,x=i//2*S,i%2*S;C[y:y+S,x:x+S]=L[i];K[y:y+S,x:x+S]=A[i]
from PIL import Image
T='/home/claude/veloce/a/t/';Image.fromarray(C[:,:,::-1]).save(T+'ppl_c.webp',quality=86,method=6);Image.fromarray(K).save(T+'ppl_a.webp',quality=80,method=6)
print([os.path.getsize(T+f)//1024 for f in('ppl_c.webp','ppl_a.webp')],'KB');Image.fromarray(C[:,:,::-1]).resize((1024*2//3,H*S*2//3)).save('../shots/ppl_c.jpg');Image.fromarray(K).resize((512,H*S//2)).save('../shots/ppl_a.jpg')
