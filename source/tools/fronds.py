# jacaranda sprays: the scanned fronds (Poly Haven CC0) fanned out from a twig, 2x2 sheet
import cv2,numpy as np
D='/tmp/ps/jacaranda_tree/textures/jacaranda_tree_leaves_';a=cv2.imread(D+'diff_2k.jpg').astype(np.float32);m=cv2.imread(D+'alpha_2k.png',0).astype(np.float32)/255;k=2048/900
F=[]
for (x0,y0,x1,y1),st,fl in(((140,10,895,430),(148,202),0),((0,285,392,632),(2,443),0),((215,525,900,898),(899,721),1)):
    s=[int(v*k) for v in(x0,y0,x1,y1)];im=np.dstack([a,m*255])[s[1]:s[3],s[0]:s[2]].copy();p=np.array([st[0]*k-s[0],st[1]*k-s[1]])
    n_,lb,stt,_=cv2.connectedComponentsWithStats(cv2.dilate((im[...,3]>60).astype(np.uint8),np.ones((9,9),np.uint8)));im[...,3]*=(lb==1+stt[1:,4].argmax())
    if fl:im=im[:,::-1].copy();p[0]=im.shape[1]-1-p[0]
    F.append((im,p,im.shape[1]))
N=1024;H=512;sh=np.zeros((N,N,4),np.float32);r=np.random.default_rng(3)
for c in range(4):
    SS=2;W=H*SS;C=np.zeros((W,W,3),np.float32);A=np.zeros((W,W),np.float32);n=7;o=r.uniform(0,6.28);O=np.array([W*.5,W*.5])
    for i in range(n):
        im,p,L=F[int(r.integers(3))];th=np.degrees(o+i/n*6.283+r.normal(0,.22));ln=W*r.uniform(.40,.49);s=ln/L;M=cv2.getRotationMatrix2D((float(p[0]),float(p[1])),float(th),s);b=O+r.normal(0,W*.03,2);M[:,2]+=b-p
        if r.random()<.5:
            pass
        w=cv2.warpAffine(im*np.dstack([im[...,3:]/255]*3+[np.ones(im.shape[:2]+(1,))]),M,(W,W),flags=cv2.INTER_AREA);al=w[...,3]/255;sd=.62+.38*i/(n-1)+r.normal(0,.03)
        C*=(1-.35*cv2.GaussianBlur(al,(0,0),9))[...,None];C=C*(1-al)[...,None]+w[...,:3]*sd;A=np.maximum(A,al)
    al=cv2.resize(A,(H,H),interpolation=cv2.INTER_AREA);col=cv2.resize(C*(A>.02)[...,None],(H,H),interpolation=cv2.INTER_AREA)/np.maximum(al,.02)[...,None];w=(al>.12).astype(np.float32);acc=col*w[...,None];wt=w.copy()
    for q in(3,9,25,75,201):
        bw=cv2.blur(w,(q,q));b=cv2.blur(col*w[...,None],(q,q));f=(wt<.5)&(bw>1e-3);acc[f]=b[f]/bw[f,None];wt[f]=1
    lin=acc*np.array([.80,.98,.92]);y,x=(c//2)*H,(c%2)*H;sh[y:y+H,x:x+H]=np.dstack([lin,np.clip(al*1.3,0,1)*255])
cv2.imwrite('/home/claude/veloce/a/t/sJ_s.webp',sh.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]);print('ok')
