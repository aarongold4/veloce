# scanned limbs too fine to simplify: follow each one with a clean tapering tube
import numpy as np,sys
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
n=sys.argv[1];K=int(sys.argv[2])
v=np.fromfile(f'/tmp/st/{n}_limb.v','<f4').reshape(-1,5);t=np.fromfile(f'/tmp/st/{n}_limb.i','<u4').reshape(-1,3).astype(int);p=v[:,:3].astype(float)
_,k=np.unique(np.round(p*2000).astype(int),axis=0,return_inverse=True);k=k.ravel();e=k[t];m=k.max()+1
_,lab=connected_components(coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,2]])),shape=(m,m)),directed=False);L=lab[k]
ar=np.linalg.norm(np.cross(p[t[:,1]]-p[t[:,0]],p[t[:,2]]-p[t[:,0]]),axis=1);A=np.bincount(L[t[:,0]],ar);top=np.argsort(-A)[:K];V=[];I=[]
o=np.argsort(L);Ls=L[o]
for c in top:
    q=p[o[np.searchsorted(Ls,c):np.searchsorted(Ls,c,'right')]];ce=q.mean(0);_,s,w=np.linalg.svd(q[::max(1,len(q)//800)]-ce,full_matrices=False);x=(q-ce)@w[0];ln=np.ptp(x)
    if ln<.25:continue
    nb=int(np.clip(ln/.35,3,9));b=np.linspace(x.min(),x.max(),nb+1);C=[];R=[]
    for i in range(nb):
        z=q[(x>=b[i])&(x<=b[i+1])]
        if len(z)<4:continue
        g=z.mean(0);C.append(g);R.append(np.median(np.linalg.norm((z-g)-np.outer((z-g)@w[0],w[0]),axis=1)))
    if len(C)<3:continue
    C=np.array(C)
    if C[:,1].max()>7.7 or np.hypot(C[:,0],C[:,2]).max()>4.7:continue
    R=np.clip(np.array(R),.006,.062);C[0]+=(C[0]-C[1])*.5;C[-1]+=(C[-1]-C[-2])*.5
    if R[0]<R[-1]:C=C[::-1];R=R[::-1]
    R=np.minimum.accumulate(R);sd=5 if R[0]>.03 else 3;o0=len(V)
    for i in range(len(C)):
        d=C[min(i+1,len(C)-1)]-C[max(i-1,0)];d/=np.linalg.norm(d)+1e-9;a=np.cross(d,[.31,.2,.93]);a/=np.linalg.norm(a);h=np.cross(a,d)
        for j in range(sd):th=j/sd*2*np.pi;V.append([*(C[i]+(a*np.cos(th)+h*np.sin(th))*R[i]),0,0])
    for i in range(len(C)-1):
        for j in range(sd):r=o0+i*sd+j;u=o0+i*sd+(j+1)%sd;I+=[[r,r+sd,u],[u,r+sd,u+sd]]
np.array(V,'<f4').tofile(f'/tmp/st/{n}_limb.v');np.array(I,'<u4').tofile(f'/tmp/st/{n}_limb.s');print(n,'limbs',len(top),'tris',len(I))

v=np.fromfile(f'/tmp/st/{n}_trunk.v','<f4').reshape(-1,5);t=np.fromfile(f'/tmp/st/{n}_trunk.i','<u4').reshape(-1,3).astype(int)
_,k=np.unique(np.round(v[:,:3]*5000).astype(int),axis=0,return_inverse=True);k=k.ravel();e=np.sort(k[t],1);ok=(e[:,0]!=e[:,1])&(e[:,1]!=e[:,2]);t=t[ok];e=e[ok];_,f=np.unique(e,axis=0,return_index=True);t=t[np.sort(f)]
_,u0,u=np.unique(np.round(np.c_[v[:,:3]*5000,v[:,3:]*4096]).astype(int),axis=0,return_index=True,return_inverse=True);v=v[u0];t=u.ravel()[t];us,inv=np.unique(t,return_inverse=True);v[us].astype('<f4').tofile(f'/tmp/st/{n}_trunk.v');inv.reshape(-1,3).astype('<u4').tofile(f'/tmp/st/{n}_trunk.i');print('trunk',len(us),'verts',len(t),'tris')
