# agave (the crown of a scanned quiver aloe, Poly Haven CC0) and a modelled prickly pear, in the game's tree format
import numpy as np,struct,cv2,json,subprocess,sys,os
sys.path.insert(0,'.');from scan_trees import load,R0;O='/home/claude/veloce/a/'
def write(n,pos,C,N,uv,I):
    q=np.zeros(len(pos),np.dtype([('p','<i2',3),('c','u1'),('m','u1'),('n','i1',4),('u','<i2',2)]));q['p']=np.round(pos*1000);q['c']=np.round(np.clip(C*170,0,255));q['m']=2;q['n'][:,:3]=np.round(N*127);q['u']=np.round(uv*8*512);open(O+f'm/tree_{n}.bin','wb').write(struct.pack('<II',len(pos),I.size)+q.tobytes()+I.astype('<u2').tobytes());print(n,len(pos),len(I))
def nrm(p,i):
    f=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]);_,k=np.unique(np.round(p*2000).astype(int),axis=0,return_inverse=True);k=k.ravel();N=np.zeros((k.max()+1,3))
    for j in range(3):np.add.at(N,k[i[:,j]],f)
    N=N[k];return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
P,tex=load('quiver_tree_02','');p,uv,t=P[0];c=p[t].mean(1);top=p[:,1].max();print('top',top)
ax=np.median(p[p[:,1]>top-.35][:,[0,2]],0);r=np.hypot(c[:,0]-ax[0],c[:,2]-ax[1]);y0=top-.52;keep=(c[:,1]>y0+.10-.0*r)&~((r<.10)&(c[:,1]<y0+.2));t=t[keep]
np.c_[p,uv].astype('<f4').tofile('/tmp/st/sA.v');t.astype('<u4').tofile('/tmp/st/sA.i')
open('/tmp/st/a.mjs','w').write("""import {MeshoptSimplifier as S} from '/home/claude/work/node_modules/meshoptimizer/index.js';import fs from 'fs';await S.ready;const R=f=>{const q=fs.readFileSync(f);return q.buffer.slice(q.byteOffset,q.byteOffset+q.length)};const v=new Float32Array(R('/tmp/st/sA.v')),i=new Uint32Array(R('/tmp/st/sA.i')),n=v.length/5,P=new Float32Array(n*3),U=new Float32Array(n*2);for(let k=0;k<n;k++){P.set(v.subarray(k*5,k*5+3),k*3);U.set(v.subarray(k*5+3,k*5+5),k*2)}const [q]=S.simplifyWithAttributes(i,P,3,U,2,[.4,.4],null,2600*3,1,['Prune']);fs.writeFileSync('/tmp/st/sA.s',Buffer.from(q.buffer,q.byteOffset,q.byteLength))""")
subprocess.run(['node','/tmp/st/a.mjs'],check=True);i=np.fromfile('/tmp/st/sA.s','<u4').reshape(-1,3);u,inv=np.unique(i,return_inverse=True);i=inv.reshape(-1,3);q=p[u]-[ax[0],y0+.12,ax[1]];q=q*1.75;rr=np.hypot(q[:,0],q[:,2]);q[:,1]=np.maximum(q[:,1]+rr*.34,-.05);C=np.clip(.38+.75*np.clip(rr/.75,0,1)*.8+.35*np.clip(q[:,1]/.8,0,1),.3,1.15);write('sA',q,C,nrm(q,i),np.clip(uv[u],0,1),i)
a=cv2.imread(f"{R0}quiver_tree_02/{tex[0]}").astype(np.float32);l=a.mean(2,keepdims=True);a=a*.55+np.array([.92,1.05,.90])*l*.60;cv2.imwrite(O+'t/sA_b.webp',cv2.resize(a,(512,512)).clip(0,255).astype(np.uint8)[::-1],[cv2.IMWRITE_WEBP_QUALITY,85])
# prickly pear
g=np.random.default_rng(4);V=[];F=[];U=[];K=[];o=0
def pad(c,up,nn,w,h,th,uvr,shade,m=10,k=4):
    global o
    up=up/np.linalg.norm(up);nn=nn-up*(nn@up);nn/=np.linalg.norm(nn);s=np.cross(up,nn);ps=[];uu=[]
    for a in range(k+1):
        ph=a/k*np.pi
        for b in range(m):
            th_=b/m*2*np.pi;x=np.sin(ph)*np.cos(th_);z=np.sin(ph)*np.sin(th_);y=-np.cos(ph);ww=w*(1+.18*y);ps.append(c+up*h*(y+1)+s*ww*x+nn*th*z);uu.append((uvr[0]+uvr[2]*(x*.5+.5),uvr[1]+uvr[3]*(y*.5+.5)))
    for a in range(k):
        for b in range(m):q0,q1=a*m+b,a*m+(b+1)%m;F.extend([(o+q0,o+q1,o+q1+m),(o+q0,o+q1+m,o+q0+m)])
    V.extend(ps);U.extend(uu);K.extend([shade]*len(ps));o+=len(ps);return c+up*h*2,up,nn,s
q=[]
for b in range(7):
    a=b/7*6.283+g.normal(0,.3);q.append((np.array([np.cos(a)*.28,-.05,np.sin(a)*.28]),np.array([np.cos(a)*.35,1,np.sin(a)*.35]),np.array([-np.sin(a)+g.normal(0,.5),0,np.cos(a)+g.normal(0,.5)]),0))
n=0
while q and n<48:
    c,up,nn,l=q.pop(0);w=.135*g.uniform(.8,1.15);h=.185*g.uniform(.85,1.15);e,u_,n_,s=pad(c,up,nn,w,h,.022,(.02,.02,.76,.96),min(1.1,.52+.17*l));n+=1
    if l<4:
        for j in range(g.choice([1,2,2,3])):
            t=g.uniform(-.95,.95);q.append((e-u_*h*(1-np.cos(t))*.9+s*w*np.sin(t),u_+s*np.sin(t)*1.1+np.array([0,.25,0]),n_+g.normal(0,.55,3),l+1))
    if l>=2 and g.random()<.55:
        for j in range(g.integers(2,5)):t=g.uniform(-.8,.8);pad(e-u_*h*(1-np.cos(t))*.95+s*w*np.sin(t)-u_*.01,u_+s*np.sin(t),n_,.021,.030,.021,(.86,.1,.08,.8),1.,5,3)
V=np.array(V);F=np.array(F);write('sP',V,np.array(K),nrm(V,F),np.array(U),F)
T=np.zeros((512,512,3),np.float32);yy,xx=np.mgrid[0:512,0:512];no=cv2.GaussianBlur(g.normal(0,1,(512,512)).astype(np.float32),(0,0),14)*14+cv2.GaussianBlur(g.normal(0,1,(512,512)).astype(np.float32),(0,0),3)*2;T[:]=np.array([70,138,132]);T*=1+.10*no[...,None]
gx,gy=(xx/34+.5*(np.floor(yy/30)%2)),yy/30;d=np.hypot(gx%1-.5,(gy%1-.5));T=np.where((d<.10)[...,None],np.array([150,190,200]),np.where((d<.2)[...,None],T*.8,T));T[:,430:]=np.array([42,48,168])*(1+.15*no[:,430:,None]);cv2.imwrite(O+'t/sP_b.webp',T.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,85])
