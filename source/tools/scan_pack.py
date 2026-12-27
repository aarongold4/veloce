# joins trunk, limbs and leaf sprays of each scan into the game's tree format and writes its texture sheets
import numpy as np,json,sys,cv2,struct,os
sys.path.insert(0,'.');from scan_trees import S,load,R0
O='/home/claude/veloce/a/'
for n in sys.argv[1:]:
    c=S[n];Z=np.load(f'/tmp/st/{n}.npz');lo,g,Ds=Z['lo'],float(Z['g']),Z['Ds'];V=[(Z['pos'],Z['C'],Z['M'],Z['N'],Z['uv'])];I=[Z['I']];o=len(Z['pos']);W=json.load(open(f'/tmp/st/{n}_w.json'))
    def light(p):
        a=np.zeros(len(p));w=0
        for d,ww in(((0,1,0),1.2),((.8,.5,0),1),((-.8,.5,0),1),((0,.5,.8),1),((0,.5,-.8),1)):
            t=np.zeros(len(p))
            for s in range(1,16):q=np.clip(((p+np.array(d)*g*s-lo)/g).astype(int),0,np.array(Ds.shape)-1);t+=Ds[tuple(q.T)]
            a+=ww*np.exp(-t*.34);w+=ww
        return a/w
    for k in W['parts']:
        v=np.fromfile(f'/tmp/st/{n}_{k}.v','<f4').reshape(-1,5);i=np.fromfile(f'/tmp/st/{n}_{k}.s','<u4').reshape(-1,3);u,inv=np.unique(i,return_inverse=True);i=inv.reshape(-1,3);p=v[u,:3].astype(float);uv=v[u,3:].astype(float);fn=np.cross(p[i[:,1]]-p[i[:,0]],p[i[:,2]]-p[i[:,0]]);key=np.round(p*500).astype(np.int64);_,kv=np.unique(key,axis=0,return_inverse=True);kv=kv.ravel();N=np.zeros((kv.max()+1,3))
        for j in range(3):np.add.at(N,kv[i[:,j]],fn)
        N=N[kv];N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);C=np.clip(.30+.85*light(p)**.6,.28,1.1)
        if k=='trunk':uv=np.clip(uv,0,1)*8;M=2
        else:uv=np.c_[(p[:,0]+p[:,2])*2.2,p[:,1]*1.6];M=0
        V.append((p,C,np.full(len(p),M),N,uv));I.append(i+o);o+=len(p)
    pos=np.vstack([a[0] for a in V]);C=np.concatenate([a[1] for a in V]);M=np.concatenate([a[2] for a in V]);N=np.vstack([a[3] for a in V]);uv=np.vstack([a[4] for a in V]);I=np.vstack(I);assert len(pos)<65536
    q=np.zeros(len(pos),np.dtype([('p','<i2',3),('c','u1'),('m','u1'),('n','i1',4),('u','<i2',2)]));q['p']=np.round(pos*1000);q['c']=np.round(np.clip(C*170,0,255));q['m']=M;q['n'][:,:3]=np.round(N*127);q['u']=np.round(uv*512)
    open(O+f'm/tree_{n}.bin','wb').write(struct.pack('<II',len(pos),I.size)+q.tobytes()+I.astype('<u2').tobytes())
    # spray sheet, colour carried past the leaf edges
    sh=np.zeros((512,512,4),np.float32)
    for i in range(4):
        a=cv2.imread(f'/tmp/st/{n}_sp{i}.png',-1).astype(np.float32);w=a[...,3:]/255;rgb=cv2.resize(a[...,:3]*w,(256,256),interpolation=cv2.INTER_AREA);al=cv2.resize(w,(256,256),interpolation=cv2.INTER_AREA);col=rgb/np.maximum(al,1e-3)[...,None];s=(al>.1).astype(np.float32);acc=col*s[...,None];wt=s.copy()
        for k in(3,7,15,41,101):
            b=cv2.blur(col*s[...,None],(k,k));bw=cv2.blur(s,(k,k));f=(wt<.5)&(bw>1e-3);acc[f]=b[f]/bw[f,None];wt[f]=1
        y,x=(1-i//2)*256,i%2*256;sh[y:y+256,x:x+256,:3]=acc;sh[y:y+256,x:x+256,3]=np.clip(al*1.25,0,1)*255 # rows run upwards in the game
    cv2.imwrite(O+f't/{n}_s.webp',sh.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
    if c['wood']:
        _,tex=load(c['src'],c['node']);t=cv2.imread(f"{R0}{c['src']}/{tex[c['wood'][0]]}");cv2.imwrite(O+f't/{n}_b.webp',cv2.resize(t,(1024,1024))[::-1],[cv2.IMWRITE_WEBP_QUALITY,82])
    print(n,'verts',len(pos),'tris',len(I),'KB',[os.path.getsize(O+f)//1024 for f in(f'm/tree_{n}.bin',f't/{n}_s.webp')+((f't/{n}_b.webp',) if c['wood'] else ())])
