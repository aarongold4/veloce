# Road edges measured straight from the street map instead of from a one-metre raster: kerbs come out as clean lines. python3 roadedge.py tlv lax
import sys,json,math,os,shutil,numpy as np,cv2
sys.path.insert(0,'/home/claude/work/data')
from geo import proj,load
from PIL import Image
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt as edt
RW={'motorway':18,'trunk':16,'primary':14,'secondary':11,'tertiary':9,'unclassified':7,'residential':6.5,'living_street':5,'service':4,'trunk_link':7,'primary_link':7,'secondary_link':7,'tertiary_link':6}
for k in sys.argv[1:]:
    C=json.load(open(f'/home/claude/veloce/a/city/{k}.json'));P=proj(k);g=C['ground'];x0,y0,W,H,res=g['x0'],g['y0'],g['w'],g['h'],g['res'];HW=C['hw']
    D=np.full((H,W),99.,np.float32)
    def seg(a,b,r):
        m=r+9;i0=max(0,int((min(a[0],b[0])-m-x0)/res));i1=min(W,int((max(a[0],b[0])+m-x0)/res)+2);j0=max(0,int((min(a[1],b[1])-m-y0)/res));j1=min(H,int((max(a[1],b[1])+m-y0)/res)+2)
        if i1<=i0 or j1<=j0:return
        X=x0+(np.arange(i0,i1)+.5)*res;Y=(y0+(np.arange(j0,j1)+.5)*res)[:,None];dx,dy=b[0]-a[0],b[1]-a[1];L=dx*dx+dy*dy
        u=np.clip(((X-a[0])*dx+(Y-a[1])*dy)/L,0,1) if L>1e-9 else 0
        d=np.hypot(X-a[0]-u*dx,Y-a[1]-u*dy)-r;np.minimum(D[j0:j1,i0:i1],d,out=D[j0:j1,i0:i1])
    els=load(k);pk=np.zeros((H,W),np.uint8)
    for e in els:
        t=e.get('tags',{});w=RW.get(t.get('highway'),0)
        if e['type']=='way' and w and t.get('tunnel')!='yes':
            ln=t.get('lanes');w=max(w,int(ln)*3.2 if ln and ln.isdigit() else 0);q=[P(p['lat'],p['lon']) for p in e['geometry']]
            for a,b in zip(q,q[1:]):seg(a,b,w/2)
        if k=='lax' and t.get('amenity')=='parking' and e['type']=='way':
            q=np.array([P(p['lat'],p['lon']) for p in e['geometry']]);cv2.fillPoly(pk,[np.round((q-[x0,y0])/res*8-4).astype(np.int32)],255,shift=3)
    if pk.any():a=pk>127;D=np.minimum(D,cv2.GaussianBlur(((edt(~a)-edt(a))*res).astype(np.float32),(0,0),1.))
    R=np.array(C['pts'])[:,[0,2]];n=len(R);tg=np.roll(R,-1,0)-np.roll(R,1,0);tg/=np.hypot(*tg.T)[:,None];nm=np.stack([-tg[:,1],tg[:,0]],1);last=n if C['loop'] else n-1
    car=np.array([(e[0],e[2]) for e in C['park']]);TR=cKDTree(R);d,i=TR.query(car);car=car[d<12];CT=cKDTree(car);print(k,'parked beside',len(car),'at',np.percentile(d[d<12],[5,50,95]).round(2))
    for i in range(last):
        a,b=R[i],R[(i+1)%n];seg(a,b,HW+1.75)
        for s in(-1,1):
            if CT.query(a+nm[i]*s*9.15)[0]<4.2:seg(a+nm[i]*s*7.4,b+nm[(i+1)%n]*s*7.4,2.75)
    im=np.array(Image.open(f'{k}_ground.png').convert('RGB'));im[...,0]=np.clip(np.round(127.5-D/8*127.5),0,255).astype(np.uint8);sea=np.array(Image.open(f'{k}_sea.png').convert('L'))
    o=np.vstack([im,np.dstack([sea]*3)])
    if not os.path.exists(f'{k}_g_old.webp'):shutil.copy(f'{k}_g.webp',f'{k}_g_old.webp')
    Image.fromarray(o).save(f'/home/claude/veloce/a/city/{k}_g.webp',lossless=True,quality=80,method=5);print(os.path.getsize(f'/home/claude/veloce/a/city/{k}_g.webp'))
