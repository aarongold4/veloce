# Turns Poly Haven tree scans (CC0) into game trees: the scanned trunk with its own texture, simplified limbs, and leaf sprays photographed from the scan standing where its leaf masses are.
import json,numpy as np,sys,os,struct,base64
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter
R0='/tmp/ps/'
# name: scan, node prefix, height in the game, spray cell, spray window, cards, share of wood triangles, tint
S={'sO':dict(src='island_tree_01',node='',h=6.4,cell=.20,win=.47,trunk=2200,limb=3000,wood=(0,),br=(2,),leaf=(1,),tint=((.42,.45,.35),.42)),
   'sQ':dict(src='island_tree_02',node='',h=5.6,cell=.195,win=.46,trunk=1900,limb=2600,wood=(0,),br=(2,),leaf=(1,),tint=((.13,.17,.07),.40)),
   'sB':dict(src='searsia_burchellii',node='searsia_burchellii_large',h=3.4,cell=.17,win=.40,trunk=0,limb=3000,wood=(),br=(1,2),leaf=(0,),tint=((.17,.19,.09),.25)),
   'sL':dict(src='searsia_lucida',node='searsia_lucida_a',h=2.6,cell=.15,win=.36,trunk=0,limb=2000,wood=(),br=(0,2),leaf=(1,),tint=((.20,.24,.12),.2)),
   'sJ':dict(src='jacaranda_tree',node='',h=8.6,cell=.235,win=.50,trunk=1900,limb=3000,wood=(1,),br=(0,),leaf=(2,),tint=((.115,.215,.055),.45)),
   'sK':dict(src='tree_small_02',node='',h=6.8,cell=.17,win=.40,trunk=2000,limb=2200,wood=(2,),br=(0,),leaf=(1,),tint=((.12,.20,.06),.25))}
def load(n,node):
    g=json.load(open(f'{R0}{n}/{n}.gltf'));B=[open(f"{R0}{n}/{b['uri']}",'rb').read() for b in g['buffers']];T={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'};K={'VEC3':3,'VEC2':2,'SCALAR':1,'VEC4':4}
    def acc(i):
        a=g['accessors'][i];v=g['bufferViews'][a['bufferView']];o=v.get('byteOffset',0)+a.get('byteOffset',0);k=K[a['type']];t=np.dtype(T[a['componentType']]);st=v.get('byteStride',0)
        if st and st!=k*t.itemsize:return np.lib.stride_tricks.as_strided(np.frombuffer(B[v['buffer']],t,offset=o,count=1),(a['count'],k),(st,t.itemsize)).copy()
        return np.frombuffer(B[v['buffer']],t,count=a['count']*k,offset=o).reshape(-1,k)
    out={}
    for nd in g['nodes']:
        if 'mesh' in nd and nd.get('name','').startswith(node):
            for p in g['meshes'][nd['mesh']]['primitives']:
                m=p['material'];out[m]=(acc(p['attributes']['POSITION']).astype(np.float64),acc(p['attributes']['TEXCOORD_0']).astype(np.float64),acc(p['indices']).reshape(-1,3).astype(np.int64))
    tex={i:g['images'][g['textures'][m['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]['uri'] for i,m in enumerate(g['materials'])}
    return out,tex
if __name__=='__main__':
    os.makedirs('/tmp/st',exist_ok=True)
    for name in (sys.argv[1:] or S):
        c=S[name];P,tex=load(c['src'],c['node']);allv=np.vstack([p[0] for p in P.values()]);sc=c['h']/(allv[:,1].max()-allv[:,1].min());r=np.random.default_rng(5)
        base=np.vstack([P[m][0] for m in (c['wood'] or c['br'][:1])]);low=base[base[:,1]<base[:,1].min()+.12*(allv[:,1].max())];ctr=np.array([np.median(low[:,0]),base[:,1].min()+(.05/sc if c['wood'] else 0),np.median(low[:,2])])
        for m in P:P[m]=((P[m][0]-ctr)*sc,P[m][1],P[m][2])
        # leaf centres
        Lv=np.concatenate([P[m][0][P[m][2]].mean(1) for m in c['leaf']]);cell=c['cell']*1.;print(name,'scale',round(sc,2),'leaf tris',len(Lv))
        k=np.floor(Lv/cell).astype(int);u,inv,cnt=np.unique(k,axis=0,return_inverse=True,return_counts=True);cen=np.zeros((len(u),3));np.add.at(cen,inv.ravel(),Lv);cen/=cnt[:,None];keep=cnt>np.median(cnt)*.16;cen,cnt2=cen[keep],cnt[keep]
        # light reaching each spot through the leaves, and which way the nearest leaf mass faces
        g=.12;lo=Lv.min(0)-.6;n=np.ceil((Lv.max(0)+.6-lo)/g).astype(int);D=np.zeros(n);np.add.at(D,tuple(((Lv-lo)/g).astype(int).T),1);D=np.clip(D/np.percentile(D[D>0],75),0,1.6);Ds=gaussian_filter(D,1.0);Dg=gaussian_filter(D,2.2);G=np.stack(np.gradient(Dg),-1)
        def tap(F,p):i=np.clip(((p-lo)/g).astype(int),0,n-1);return F[tuple(i.T)]
        def light(p):
            a=np.zeros(len(p));w=0
            for d,ww in(((0,1,0),1.4),((.7,.7,0),1),((-.7,.7,0),1),((0,.7,.7),1),((0,.7,-.7),1),((.97,.2,0),.5),((-.97,.2,0),.5),((0,.2,.97),.5),((0,.2,-.97),.5)):
                t=np.zeros(len(p))
                for s in range(1,15):t+=tap(Ds,np.clip(p+np.array(d)*g*s,lo,lo+n*g-1e-3))
                a+=ww*np.exp(-t*.42);w+=ww
            return a/w
        V=[];I=[]
        def put(pos,C,M,N,uv,tri):
            o=sum(len(v[0]) for v in V);V.append((pos,np.broadcast_to(C,(len(pos),)).copy(),np.full(len(pos),M),N,uv));I.append(tri+o)
        lm=light(cen);Cc=np.clip(.34+.95*lm**.62,.30,1.25);dn=-tap(G,cen);dn/=np.maximum(np.linalg.norm(dn,axis=1,keepdims=True),1e-6);big=c['win']*1.02
        ncard=2 if len(cen)<1900 else 1;tot=0
        for q in range(ncard):
            nn=dn*.7+r.normal(0,.55,cen.shape)+[0,.35,0];nn/=np.linalg.norm(nn,axis=1,keepdims=True);a=np.cross(nn,r.normal(0,1,cen.shape));a/=np.linalg.norm(a,axis=1,keepdims=True);b=np.cross(nn,a);s=big*.5*r.uniform(.85,1.2,len(cen))*np.clip((cnt2/np.median(cnt2))**.25,.75,1.12);c0=cen+r.normal(0,cell*.16,cen.shape);sp=r.integers(0,4,len(cen));m=len(cen)
            pos=np.concatenate([c0+(a*x+b*y)*s[:,None] for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]);uv=np.concatenate([np.c_[(sp%2+x)/2,(sp//2+y)/2] for x,y in((.01,.01),(.99,.01),(.99,.99),(.01,.99))])
            sh=dn*.85+[0,.30,0];N=np.concatenate([sh+(a*x+b*y)*.28 for x,y in((-1,-1),(1,-1),(1,1),(-1,1))]);N/=np.linalg.norm(N,axis=1,keepdims=True);i=np.arange(m);put(pos,np.tile(Cc*r.uniform(.88,1.10,m),4),1,N,uv,np.concatenate([np.c_[i,i+m,i+2*m],np.c_[i,i+2*m,i+3*m]]));tot+=m
        # wood goes to the simplifier
        W=dict(trunk=c['trunk'],limb=c['limb'],parts=[])
        for key,ms in(('trunk',c['wood']),('limb',c['br'])):
            if not ms:continue
            vv=[];uu=[];ii=[];o=0
            for m in ms:p,uv,t=P[m];vv.append(p);uu.append(uv);ii.append(t+o);o+=len(p)
            p,uv,t=np.vstack(vv),np.vstack(uu),np.vstack(ii)
            if key=='trunk' :  # leave out the slab of beach that was scanned along with the tree
                cc=p[t].mean(1);t=t[~((cc[:,1]<.10*1)&(np.hypot(cc[:,0],cc[:,2])>.62 if c['src']!='tree_small_02' else cc[:,1]<-9))]
            np.c_[p,uv].astype('<f4').tofile(f'/tmp/st/{name}_{key}.v');t.astype('<u4').tofile(f'/tmp/st/{name}_{key}.i');W['parts'].append(key)
        pos=np.vstack([v[0] for v in V]);np.savez(f'/tmp/st/{name}.npz',pos=pos,C=np.concatenate([v[1] for v in V]),M=np.concatenate([v[2] for v in V]),N=np.vstack([v[3] for v in V]),uv=np.vstack([v[4] for v in V]),I=np.vstack(I),lo=lo,g=g,Ds=Ds)
        # four sprays for the camera: leaves and twigs around busy spots on the outside of the crown
        w=c['win'];cand=np.where((lm>np.percentile(lm,55))&(cnt2>np.percentile(cnt2,70)))[0];r.shuffle(cand);pick=[];
        for j in cand:
            if all(np.linalg.norm(cen[j]-cen[q])>.7 for q in pick):pick.append(j)
            if len(pick)==4:break
        J=dict(w=w,leaf=f"{c['src']}/{tex[c['leaf'][0]]}",wood=f"{c['src']}/{tex[c['br'][0]]}",alpha=next((f"{c['src']}/textures/{f}" for f in os.listdir(R0+c['src']+'/textures') if 'lpha' in f),None),sp=[],tint=c['tint'],size=[float(np.hypot(pos[:,0],pos[:,2]).max()),float(pos[:,1].max())])
        for j in pick:
            d=dn[j]*.8+[0,.45,0];d/=np.linalg.norm(d);a=np.cross([0,1,0],d);a/=np.linalg.norm(a);b=np.cross(d,a);o={}
            for kk,ms in(('l',c['leaf']),('t',c['br'])):
                X=[];U=[]
                for m in ms:
                    p,uv,t=P[m];cc=p[t].mean(1)-cen[j];x,y,z=cc@a,cc@b,cc@d
                    # keep whole leaves: decide by a rounded neighbourhood rather than by triangle
                    rr=np.hypot(x,y);s=(rr<w*(.40 if kk=='l' else .36))&(np.abs(z)<w*.42);q=p[t[s]].reshape(-1,3)-cen[j];X.append(np.c_[q@a,q@b,q@d]);U.append(uv[t[s]].reshape(-1,2))
                o[kk]=[np.round(np.vstack(X),4).ravel().tolist(),np.round(np.vstack(U),4).ravel().tolist()]
            J['sp'].append(o)
        json.dump(J,open(f'/tmp/st/{name}.json','w'));json.dump(W,open(f'/tmp/st/{name}_w.json','w'));print('  cards',tot,'spray tris',[len(o['l'][0])//9 for o in J['sp']],'size',np.round(J['size'],2))
