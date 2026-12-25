import numpy as np,cv2,glob,os;from PIL import Image
O='/home/clau../veloce/a/t/';os.makedirs(O,exist_ok=True)
rd=lambda f:cv2.imread(f,cv2.IMREAD_COLOR)
def wr(n,im,q=82):cv2.imwrite(O+n+'.webp',im,[cv2.IMWRITE_WEBP_QUALITY,q])
for n in os.listdir('tex/ph'):
    b=n[:-4];im=rd('tex/ph/'+n)
    if b.endswith('_rough'):continue
    wr(b,im,88 if 'nor' in b else 82)
# facade sheets -> layers 1024x1024 rgb + gloss/height derived maps
def tiles(f,rows,cols):
    im=rd(f);H,W=im.shape[:2];return [[im[H*r//3+3:H*(r+1)//3-3,W*c//3+3:W*(c+1)//3-3] for c in range(3)] for r in range(3)]
A=tiles('/tmp/assets/2.jpeg',3,3);B=tiles('/tmp/assets/5.jpeg',3,3)
L=A[0]+A[1]+B[0]+B[1]
import urllib.request,zipfile,io
def acg(n):
    p=f'tex/acg/{n}.zip';os.makedirs('tex/acg',exist_ok=True)
    if not os.path.exists(p):open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://ambientcg.com/get?file={n}_1K-JPG.zip',headers={'User-Agent':'Mozilla/5.0'})).read())
    z=zipfile.ZipFile(p);g=lambda s:next((cv2.imdecode(np.frombuffer(z.read(x),np.uint8),1) for x in z.namelist() if s in x),None);return g('_Color'),g('NormalGL'),g('Roughness'),g('Emission')
pb=[acg(n) for n in('Facade018A','Facade021A','Facade023A')]
S=512;al=[];mp=[]
for t in L:
    a=cv2.resize(t,(S,S),interpolation=cv2.INTER_LANCZOS4);hsv=cv2.cvtColor(a,cv2.COLOR_BGR2HSV).astype(np.float32);lum=cv2.GaussianBlur(cv2.cvtColor(a,cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),1.2)
    ht=lum-cv2.GaussianBlur(lum,(0,0),24);gx=cv2.Sobel(ht,cv2.CV_32F,1,0,ksize=3)*.012;gy=cv2.Sobel(ht,cv2.CV_32F,0,1,ksize=3)*.012;nz=1/np.sqrt(gx*gx+gy*gy+1)
    glass=np.clip((95-lum)/45,0,1);glass=cv2.GaussianBlur(cv2.morphologyEx(glass,cv2.MORPH_OPEN,np.ones((7,7))),(0,0),1.5)
    mp.append(np.dstack([glass*255,(gy*nz*.5+.5)*255,(-gx*nz*.5+.5)*255]).clip(0,255).astype(np.uint8));al.append(a) # B=gloss,G=ny,R=nx
for c,n,r,e in pb:
    al.append(cv2.resize(c,(S,S),interpolation=cv2.INTER_AREA));n=cv2.resize(n,(S,S),interpolation=cv2.INTER_AREA);r=cv2.resize(r,(S,S),interpolation=cv2.INTER_AREA);mp.append(np.dstack([255-r[...,0],n[...,1],n[...,2]]))
wr('fac_a',np.vstack(al),86);wr('fac_m',np.vstack(mp),86);print(len(al))
# shops
im=rd('/tmp/assets/3.jpeg');h=im.shape[0]//2;wr('shops',cv2.resize(np.hstack([im[y*h+6:(y+1)*h-6,x*h+6:(x+1)*h-6] for y in(0,1) for x in(0,1)]),(2048,512),interpolation=cv2.INTER_AREA),84)
# stone wall
im=rd('/tmp/assets/4.jpeg');h=im.shape[0]//2;wr('stone',cv2.resize(im[h+4:-4,4:h-4],(512,512)),86)
# vegetation cards: key out black
im=rd('/tmp/assets/1.jpeg');h=im.shape[0]//2;veg=[]
for y in(0,1):
    for x in(0,1):
        c=im[y*h:(y+1)*h,x*h:(x+1)*h][3:-3,3:-3].astype(np.float32);m=c.max(2);a=np.clip((m-14)/26,0,1);a=(a*255).astype(np.uint8);a=cv2.morphologyEx(a,cv2.MORPH_CLOSE,np.ones((3,3)));ys,xs=np.where(a>120);x0,x1,y0,y1=xs.min(),xs.max(),ys.min(),ys.max();c=c[y0:y1,x0:x1];a=a[y0:y1,x0:x1]
        print('veg aspect',(x1-x0)/(y1-y0))
        k=cv2.inpaint(c.astype(np.uint8),(a<60).astype(np.uint8),3,cv2.INPAINT_TELEA) if 0 else np.where(a[...,None]>60,c,cv2.blur(c,(9,9))/np.maximum(cv2.blur((a>60).astype(np.float32),(9,9)),.05)[...,None]).clip(0,255).astype(np.uint8)
        veg.append(cv2.resize(np.dstack([k,a]),(512,512),interpolation=cv2.INTER_AREA))
Image.fromarray(cv2.cvtColor(np.hstack(veg),cv2.COLOR_BGRA2RGBA)).save(O+'veg.webp',quality=88,exact=True)
for n,o in(('tree_small_02','tA'),('island_tree_01','tB'),('island_tree_02','tC')):
    a=[np.asarray(Image.open(f'imp/{n}_{i}a.png')) for i in range(8)];m=[np.asarray(Image.open(f'imp/{n}_{i}n.png')) for i in range(8)]
    def dil(c):
        r=c[...,:3].astype(np.float32);w=(c[...,3]>128).astype(np.float32);acc=r*w[...,None]
        for s in(3,9,27):b=cv2.blur(r*w[...,None],(s,s));q=cv2.blur(w,(s,s));f=(w<.5)&(q>.01)&(acc.sum(2)==0);acc[f]=(b/np.maximum(q,.01)[...,None])[f]
        return np.dstack([acc.clip(0,255).astype(np.uint8),c[...,3]])
    g=lambda l:np.vstack([np.hstack([dil(c) for c in l[:4]]),np.hstack([dil(c) for c in l[4:]])])
    Image.fromarray(g(a)).save(O+o+'_a.webp',quality=86,exact=True);Image.fromarray(g(m)[...,:3]).save(O+o+'_n.webp',quality=86)
for i in range(5):
    im=Image.open(f'data/tyo_atlas{i}.png');im.save(O+f'tyo{i}.webp',quality=74)
def hdr(n,o,M):
    a=cv2.imread(f'tex/hdr/{n}_4k.hdr',cv2.IMREAD_UNCHANGED);h=a.shape[0];a=a[:int(h*.53)];i=np.unravel_index(cv2.GaussianBlur(a.sum(2),(0,0),3).argmax(),a.shape[:2]);print(n,a.max(),np.percentile(a,99),np.median(a),'sun u',i[1]/a.shape[1],'elev',90-i[0]/h*180);wr(o,((a/M).clip(0,1)**(1/2.6)*255).astype(np.uint8),88)
hdr('kloofendal_48d_partly_cloudy_puresky','sky_ama',4);hdr('belfast_sunset_puresky','sky_tlv',6);hdr('qwantani_moonrise_puresky','sky_tyo',3)
import shutil
for n,o in(('kloofendal_48d_partly_cloudy_puresky','ama'),('belfast_sunset_puresky','tlv'),('qwantani_moonrise_puresky','tyo')):shutil.copy(f'tex/hdr/{n}_1k.hdr',O+f'env_{o}.hdr')
