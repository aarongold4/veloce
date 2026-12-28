# Packs the eight views of each full 3D tree into the far-tree sheets, with the hollows between leaf clumps shaded in.
import cv2,numpy as np,json
Z=json.load(open('/tmp/ti/s.json'));O='/home/claude/veloce/a/t/'
for n in Z:
    S=512 if n in('tZ','tG','tI','tV','tF','tE','sO','sQ','sK','sJ','pA','pB','pC') else 384;fa=[];fn=[]
    for v in range(8):
        a,nn,d=[cv2.imread(f'/tmp/ti/{n}_{v}{m}.png',-1).astype(np.float32)/255 for m in range(3)]
        w=(a[...,3]>.5).astype(np.float32);z=d[...,0]*w;ao=np.ones_like(w)
        for sg,k in((14,.55),(42,.75),(110,.45)): # deeper than what surrounds it: in shade
            bw=cv2.GaussianBlur(w,(0,0),sg);bz=cv2.GaussianBlur(z,(0,0),sg)/np.maximum(bw,1e-3);ao*=np.clip(1-k*np.clip((z-bz)*20/(1.1 if sg<20 else 2.2),-.35,1),.35,1.18)
        lin=(a[...,:3]**2.2)*ao[...,None]*w[...,None]
        def dn(x):return cv2.resize(x,(S,S),interpolation=cv2.INTER_AREA)
        W=dn(w);c=dn(lin)/np.maximum(W,1e-3)[...,None];q=dn(nn[...,:3]*w[...,None])/np.maximum(W,1e-3)[...,None]
        al=np.clip(W*(1. if n[0] in 'ps' or n in('tF','tE','tH','tG','tZ','tI','tV') else 1.25),0,1);sol=(W>.2).astype(np.float32)
        def bleed(x):
            acc=x*sol[...,None];ww=sol.copy();o=acc.copy()
            for sg in(2,6,20,70):
                b=cv2.GaussianBlur(o,(0,0),sg);bw=cv2.GaussianBlur(sol,(0,0),sg);f=(ww<.5)&(bw>1e-4);acc[f]=(b/np.maximum(bw,1e-5)[...,None])[f];ww[f]=1
            return acc
        c=np.clip(bleed(c),0,1);sr=np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055);fa.append(np.dstack([sr,al]));fn.append(bleed(q))
    for f,t in((fa,'_a'),(fn,'_n')):cv2.imwrite(O+n+t+'.webp',(np.vstack([np.hstack(f[:4]),np.hstack(f[4:])])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86 if t=='_a' else 80])

    # the cut-out level that keeps the tree the same size at every reduction of the picture
    A=np.vstack([np.hstack([x[...,3] for x in fa[:4]]),np.hstack([x[...,3] for x in fa[4:]])]).astype(np.float32);cov=A.mean();T_=[]
    for m in range(7):T_.append(round(float(np.quantile(A,1-cov)),3));A=cv2.resize(A,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
    print(n,'size',Z[n],'cut',T_)
