# Spectators from the MakeHuman base mesh, rig and body targets (CC0): shaped, dressed, posed twice (the shader blends) and thinned out.
import numpy as np,json,struct,sys
import fast_simplification as fs
from scipy.sparse import coo_matrix,diags
D='/tmp/mh/makehuman/makehuman/data/'
V=[];F=[];G=[];g=''
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('g '):g=l.split()[1]
    elif l.startswith('f '):F.append([int(x.split('/')[0])-1 for x in l.split()[1:]]);G.append(g)
V=np.array(V);G=np.array(G);TR=[];TG=[]
for f,q in zip(F,G):
    TR.append(f[:3]);TG.append(q)
    if len(f)==4:TR.append([f[0],f[2],f[3]]);TG.append(q)
TR=np.array(TR);TG=np.array(TG)
def target(n):
    d=np.zeros_like(V)
    for l in open(D+'targets/macrodetails/'+n+'.target'):
        p=l.split()
        if len(p)==4 and p[0].isdigit():d[int(p[0])]=[float(x) for x in p[1:]]
    return d
SK=json.load(open(D+'rigs/default.mhskel'));W=json.load(open(D+'rigs/default_weights.mhw'))['weights'];BN=[b for b in SK['bones']];order=[]
def add(b):
    p=SK['bones'][b]['parent']
    if p and p not in order:add(p)
    if b not in order:order.append(b)
for b in BN:add(b)
WM=np.zeros((len(V),len(order)))
for b,l in W.items():
    for v,w in l:WM[v,order.index(b)]=w
s=WM.sum(1);WM[s==0,order.index('root')]=1;WM/=WM.sum(1,keepdims=True)
grp=lambda names:WM[:,[i for i,b in enumerate(order) if any(b.startswith(n) for n in names)]].sum(1)
wArm1=grp(['upperarm']);wArm2=grp(['lowerarm']);wHand=grp(['wrist','metacarpal','finger']);wFoot=grp(['foot','toe']);wLeg1=grp(['upperleg']);wLeg2=grp(['lowerleg']);wTor=grp(['spine','breast','clavicle','shoulder']);wPel=grp(['pelvis','root']);wNeck=grp(['neck']);wHead=1-wArm1-wArm2-wHand-wFoot-wLeg1-wLeg2-wTor-wPel-wNeck
def arc(a,b):
    a=a/np.linalg.norm(a);b=np.array(b,float);b/=np.linalg.norm(b);v=np.cross(a,b);c=a@b;K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
P={
 'walk':dict(uL=(.13,-1,-.30),lL=(.05,-1,.10),uR=(-.13,-1,.24),lR=(-.02,-1,.52),lgL=((.02,-1,.42),(.0,-1,.10),(.12,.14,1)),lgR=((-.02,-1,-.20),(0,-1,-.60),(-.12,-.55,.85)),sp=(0,1,.05),hd=(0,1,.02)),
 'walk2':dict(uL=(.13,-1,.24),lL=(.02,-1,.52),uR=(-.13,-1,-.30),lR=(-.05,-1,.10),lgL=((.02,-1,-.20),(0,-1,-.60),(.12,-.55,.85)),lgR=((-.02,-1,.42),(0,-1,.10),(-.12,.14,1)),sp=(0,1,.05),hd=(0,1,.02)),
 'sitphone':dict(uL=(.20,-.86,.46),lL=(-.42,.30,.80),uR=(-.20,-.86,.46),lR=(.42,.30,.80),lgL=((.14,-.03,1),(.02,-1,.06),(.2,0,1)),lgR=((-.14,-.03,1),(-.02,-1,-.02),(-.2,0,1)),sp=(0,1,.05),hd=(0,1,.30)),
 'sitphone2':dict(uL=(.22,-.84,.48),lL=(-.42,.36,.78),uR=(-.22,-.84,.48),lR=(.42,.36,.78),lgL=((.14,-.03,1),(.02,-1,.06),(.2,0,1)),lgR=((-.14,-.03,1),(-.02,-1,-.02),(-.2,0,1)),sp=(.02,1,.03),hd=(.05,1,.22)),
 'sittalk':dict(uL=(.22,-1,.24),lL=(-.10,-.22,1),uR=(-.24,-1,.20),lR=(.10,.20,1),lgL=((.05,-.03,1),(-.08,-1,.12),(.1,0,1)),lgR=((-.05,-.03,1),(-.06,-1,.10),(-.1,0,1)),sp=(.02,1,-.02),hd=(.05,1,.04)),
 'sittalk2':dict(uL=(.22,-1,.24),lL=(-.10,-.22,1),uR=(-.34,-1,.30),lR=(-.25,.34,1),lgL=((.05,-.03,1),(-.08,-1,.12),(.1,0,1)),lgR=((-.05,-.03,1),(-.06,-1,.10),(-.1,0,1)),sp=(-.02,1,.03),hd=(-.06,1,.08)),
 'sitrest':dict(uL=(.24,-1,.16),lL=(-.12,-.26,1),uR=(-.24,-1,.16),lR=(.12,-.26,1),lgL=((.22,-.03,1),(.06,-1,.16),(.3,0,1)),lgR=((-.22,-.03,1),(-.06,-1,.0),(-.3,0,1)),sp=(0,1,-.08),hd=(.04,1,.0)),
 'sitrest2':dict(uL=(.24,-1,.16),lL=(-.12,-.26,1),uR=(-.24,-1,.16),lR=(.12,-.26,1),lgL=((.22,-.03,1),(.06,-1,.16),(.3,0,1)),lgR=((-.22,-.03,1),(-.06,-1,.0),(-.3,0,1)),sp=(-.02,1,-.10),hd=(-.12,1,.05)),
 'stand':dict(uL=(.20,-1,.03),lL=(.10,-1,.22),uR=(-.2,-1,0),lR=(-.08,-1,.28)),
 'stand2':dict(uL=(.24,-1,.06),lL=(.06,-1,.32),uR=(-.24,-1,.05),lR=(-.04,-1,.36),hd=(.10,1,.02)),
 'phone':dict(uL=(.22,-.72,.62),lL=(-.42,.72,.62),uR=(-.22,-.72,.62),lR=(.42,.72,.62)),
 'phone2':dict(uL=(.24,-.70,.60),lL=(-.44,.76,.58),uR=(-.24,-.70,.60),lR=(.44,.76,.58)),
 'hips':dict(uL=(.62,-.78,-.28),lL=(-.72,-.52,.42),uR=(-.62,-.78,-.28),lR=(.72,-.52,.42)),
 'hips2':dict(uL=(.60,-.80,-.25),lL=(-.70,-.55,.42),uR=(-.60,-.80,-.25),lR=(.70,-.55,.42),hd=(-.08,1,.05)),
 'cheer':dict(uL=(.42,.88,.12),lL=(.08,1,.12),uR=(-.42,.88,.12),lR=(-.06,1,.10)),
 'cheer2':dict(uL=(.72,.52,.22),lL=(.10,.95,.35),uR=(-.72,.52,.22),lR=(-.08,.95,.35)),
 'clap':dict(uL=(.16,-.85,.38),lL=(-.62,.42,.72),uR=(-.16,-.85,.38),lR=(.62,.42,.72)),
 'clap2':dict(uL=(.26,-.85,.34),lL=(-.10,.40,.90),uR=(-.26,-.85,.34),lR=(.10,.40,.90)),
 'cross':dict(uL=(.22,-.95,.26),lL=(-.90,.02,.42),uR=(-.22,-.95,.30),lR=(.90,.14,.46)),
 'cross2':dict(uL=(.22,-.95,.26),lL=(-.90,.04,.42),uR=(-.22,-.95,.30),lR=(.90,.16,.46),hd=(.07,1,.03)),
 'point':dict(uL=(.20,-1,.03),lL=(.10,-1,.22),uR=(-.35,-.12,.93),lR=(-.22,.10,.97)),
 'point2':dict(uL=(.20,-1,.03),lL=(.10,-1,.24),uR=(-.55,-.12,.83),lR=(-.42,.12,.90)),
 'wave':dict(uL=(.20,-1,.03),lL=(.10,-1,.22),uR=(-.62,.72,.10),lR=(.05,1,.10)),
 'wave2':dict(uL=(.20,-1,.03),lL=(.10,-1,.22),uR=(-.62,.72,.10),lR=(-.65,.78,.10)),
 'lean':dict(uL=(.34,-.78,.60),lL=(-.22,-.80,.62),uR=(-.34,-.78,.60),lR=(.22,-.80,.62),sp=(.03,1,.34),hd=(.02,1,.02),ct=.8),
 'lean2':dict(uL=(.36,-.80,.55),lL=(-.22,-.78,.66),uR=(-.34,-.78,.60),lR=(.22,-.80,.62),sp=(-.05,1,.30),hd=(.12,1,.00),ct=.8),
 'pocket':dict(uL=(.36,-1,-.20),lL=(-.20,-1,.30),uR=(-.36,-1,-.20),lR=(.20,-1,.30),sp=(.04,1,-.03),hd=(-.05,1,.04),ct=1),
 'pocket2':dict(uL=(.40,-1,-.16),lL=(-.22,-1,.32),uR=(-.34,-1,-.22),lR=(.20,-1,.30),sp=(-.03,1,-.01),hd=(.09,1,.05),ct=1),
 'talk':dict(uL=(.26,-1,.16),lL=(-.18,.18,1),uR=(-.20,-1,.02),lR=(-.06,-1,.26),sp=(.03,1,.02),hd=(.08,1,.06),ct=-.9),
 'talk2':dict(uL=(.34,-1,.30),lL=(.42,.22,.9),uR=(-.24,-1,.08),lR=(-.02,-1,.42),sp=(-.02,1,.05),hd=(-.06,1,.10),ct=-.9),
 'drink':dict(uL=(.20,-1,-.04),lL=(.04,-1,.26),uR=(-.22,-1,.14),lR=(.24,.30,.95),sp=(-.03,1,0),hd=(.06,1,.02),ct=.9),
 'drink2':dict(uL=(.22,-1,.02),lL=(.02,-1,.32),uR=(-.26,-.92,.34),lR=(.36,.80,.55),sp=(-.01,1,-.02),hd=(-.05,1,-.05),ct=.9),
 'flag':dict(uL=(.30,-1,.05),lL=(-.10,-.8,.5),uR=(-.40,.74,.34),lR=(-.26,1,.20),sp=(.05,1,.02),hd=(-.06,1,-.02),ct=.7),
 'flag2':dict(uL=(.34,-1,.02),lL=(-.10,-.7,.6),uR=(-.40,.74,.34),lR=(.42,.92,.20),sp=(-.05,1,.02),hd=(.06,1,-.02),ct=.7),
 'fist':dict(uL=(.34,-.85,.30),lL=(-.18,.80,.50),uR=(-.44,.78,.22),lR=(.10,1,.12),sp=(.04,1,.04),hd=(0,1,-.06),ct=-.6),
 'fist2':dict(uL=(.40,-.90,.12),lL=(-.18,.55,.75),uR=(-.62,.40,.36),lR=(.20,1,.25),sp=(-.03,1,.08),hd=(0,1,0),ct=-.6),
}
# nobody stands to attention: weight on one leg, the other knee loose, shoulders tipped the other way
for k_,c_ in dict(stand=.9,phone=-.7,hips=1.,cross=-.9,clap=.5,point=.8,wave=-.8,cheer=.35).items():
    for q_ in(k_,k_+'2'):P[q_].setdefault('ct',c_);P[q_].setdefault('sp',(-.03*np.sign(c_),1,.0))
def pose(X,name,st):
    J={k:X[v].mean(0) for k,v in SK['joints'].items()};p=P[name];R={};T={};h=lambda b:J[SK['bones'][b]['head']];tdir=lambda b,c:h(c)-h(b)
    spec={}
    for s_ in 'LR':
        sg=1 if s_=='L' else -1;spec['upperarm01.'+s_]=arc(tdir('upperarm01.'+s_,'lowerarm01.'+s_),p['u'+s_]);spec['lowerarm01.'+s_]=arc(tdir('lowerarm01.'+s_,'wrist.'+s_),p['l'+s_])
        ct=p.get('ct',0);loose=ct*sg>0;am=abs(ct);out=sg*(.02+.05*st)
        ul=(out+sg*.07*am,-1,.24*am+.05*sg*st) if loose else (out-sg*.055*am,-1,.03*sg*st);ll=(sg*.05*am+sg*.03*st,-1,-.26*am-.03) if loose else (sg*.03*st-sg*.045*am,-1,-.03)
        spec['upperleg01.'+s_]=arc(tdir('upperleg01.'+s_,'lowerleg01.'+s_),ul);spec['lowerleg01.'+s_]=arc(tdir('lowerleg01.'+s_,'foot.'+s_),ll);spec['foot.'+s_]=arc(np.array([0,0,1.]),(sg*(.28+(.35*am if loose else 0)),0,1))
        if 'lg'+s_ in p:
            for b_,d_ in zip(('upperleg01.','lowerleg01.'),p['lg'+s_]):spec[b_+s_]=arc(tdir(b_+s_,'lowerleg01.'+s_ if b_[0]=='u' else 'foot.'+s_),d_)
            spec['foot.'+s_]=arc(np.array([0,0,1.]),p['lg'+s_][2])
    if 'sp' in p:
        for b_ in('spine05','spine03'):spec[b_]=arc(np.array([0,1.,0]),tuple(np.array(p['sp'])*([.55,1,.55] if b_=='spine05' else [1,1,1])))
        spec['neck01']=arc(np.array([0,1.,0]),(p['sp'][0]*.4,1,p['sp'][2]*.5))
        if 'hd' not in p:spec['head']=np.eye(3)
    if 'hd' in p:spec['head']=arc(np.array([0,1.,0]),p['hd'])
    Y=np.zeros_like(X)
    for i,b in enumerate(order):
        q=SK['bones'][b]['parent'];R[b]=spec.get(b,R[q] if q else np.eye(3));hb=h(b);T[b]=(R[q]@(hb-h(q))+T[q]) if q else hb
        w=WM[:,i];m=w>0;Y[m]+=w[m,None]*((X[m]-hb)@R[b].T+T[b])
    return Y
def lap(X,tris,it,lam=.6,fix=None):
    e=np.concatenate([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]);e=np.concatenate([e,e[:,::-1]]);n=len(X);A=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)).tocsr();A.data[:]=1;d=np.asarray(A.sum(1)).ravel();d[d==0]=1;A=diags(1/d)@A;X=X.copy();u=np.unique(tris)
    for _ in range(it):
        Z=A@X;X[u]=X[u]*(1-lam)+Z[u]*lam
    return X
def normals(X,t):
    n=np.cross(X[t[:,1]]-X[t[:,0]],X[t[:,2]]-X[t[:,0]]);N=np.zeros_like(X)
    for i in range(3):np.add.at(N,t[:,i],n)
    return N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
body=TR[TG=='body']
def make(name,sex,age,wt,pz,sleeve,leg,hair,st):
    X=V+target(f'caucasian-{sex}-{age}')+target(f'universal-{sex}-{age}-averagemuscle-{wt}weight')
    parts=[]
    J=lambda k:X[SK['joints'][k]].mean(0)
    shoulder=J('upperarm01.L____head') if 'upperarm01.L____head' in SK['joints'] else None
    head=J(SK['bones']['head']['head']);el=J('eye.L____head') if 'eye.L____head' in SK['joints'] else X[np.unique(TR[TG=='helper-l-eye'])].mean(0);ey,ez=el[1],el[2]
    hipy=J(SK['bones']['upperleg01.L']['head'])[1];waist=hipy+1.15;hem=hipy-.75 if sex=='male' else hipy+.35 if leg=='skirt' else hipy-.35
    # elbows/knees fractions
    el_=np.zeros(len(V))
    top=(wTor+wPel+wArm1+wLeg1+(wArm2 if sleeve else 0)*1>.5)&(X[:,1]>hem)&(wHand<.35);
    if not sleeve:
        a0,a1=J(SK['bones']['upperarm01.L']['head']),J(SK['bones']['lowerarm01.L']['head']);
        t=np.maximum(((X-a0)@(a1-a0))/((a1-a0)@(a1-a0)),((X*[-1,1,1]-a0)@(a1-a0))/((a1-a0)@(a1-a0)));top&=~((wArm1+wArm2>.5)&(t>.62))
    neck=J(SK['bones']['neck01']['head']);top&=X[:,1]<neck[1]+.28-.0*X[:,2]
    kn=J(SK['bones']['lowerleg01.L']['head'])[1];an=J(SK['bones']['foot.L']['head'])[1]
    bot=(wLeg1+wLeg2+wPel+wTor+wFoot>.5)&(X[:,1]<waist)&(X[:,1]>(an+.02 if leg=='long' else kn-.1 if leg=='short' else hipy-1.2))&(wHand+wArm2+wArm1<.3)
    foot=(X[:,1]<an+.35)&(wFoot+wLeg2>.5)
    fsel=lambda m:body[m[body].all(1)]
    def cloth(m,mt,it,off,n,flare=None):
        t=fsel(m);Y=lap(X,t,it);N=normals(Y,t);Y=Y+N*off
        if flare is not None:Y=Y+flare(Y,N)
        parts.append((Y,t,mt,n))
    skin=~(top|foot) if leg!='x' else ~top
    if leg in('long',):skin&=~bot
    else:skin&=~bot
    
    skin|=(X[:,1]>neck[1]-.55)&(np.abs(X[:,0])<.95)&(X[:,1]<neck[1]+1)
    for _ in range(2):skin[np.unique(body[skin[body].any(1)])]=True
    sk=body[skin[body].any(1)];sk=sk[(X[sk][:,:,1].mean(1)>an)]
    parts.append((X,sk[wHead[sk].mean(1)>.5],0,1000));parts.append((X,sk[(wHead[sk].mean(1)<=.5)],0,620))
    cloth(bot,2,14,.10 if leg!='tight' else .04,430,(lambda Y,N:N*(.16*np.clip((kn+1-Y[:,1])/3,0,1))[:,None]) if leg=='long' else (lambda Y,N:N*(.22*np.clip((hipy-Y[:,1])/3,0,1))[:,None]))
    if leg=='skirt':
        t=TR[TG=='helper-skirt'];t=t[X[t][:,:,1].min(1)>kn+.2];parts.append((X+normals(X,t)*.06,t,2,260))
    cloth(top,1,12,.16,620,lambda Y,N:N*(.10*np.clip((waist-.2-Y[:,1])/1.5,0,1))[:,None])
    ft=fsel(foot);Y=lap(X,ft,34)+0;Y=Y+normals(Y,ft)*.16;gy=X[ft][:,:,1].min();Y[:,1]=np.maximum(Y[:,1],gy-.12);parts.append((Y,ft,3,200))
    hN=normals(X,body);r=np.sin(X[:,0]*9)*np.sin(X[:,2]*8+X[:,1]*7)
    ax_=np.abs(X[:,0]);back=ez-X[:,2]
    # hairline: across the forehead, down past the temples to a sideburn, round behind the ear to the nape
    hl=(wHead>.5)&((X[:,1]>ey+.60-.25*np.clip(ax_-.35,0,1))|((back>.70)&(ax_>.42)&(ax_<.735)&(X[:,1]>ey+.16))|((back>1.5)&(ax_<.70)&(X[:,1]>ey-.62)));ht=fsel(hl);thick=.17 if hair=='short' else .22
    if hair!='bald':Y=lap(X,ht,3,.5)+hN*(thick+.05*r)[:,None];parts.append((Y,ht,4,300))
    if hair=='long':
        t=TR[TG=='helper-hair'];m_=X[t].mean(1);t=t[(X[t][:,:,1].min(1)>neck[1]-1.1)&~((m_[:,2]>ez-.75)&(m_[:,1]<ey+.75))];parts.append((X,t,4,420))
    if hair=='cap':
        Y=X+hN*.26;t=ht;parts[-1]=(Y,t,7,300);a=np.linspace(-1.1,1.1,9);c=np.array([0,ey+.72,ez-.55]);idx=len(X)
        ring=[c+np.array([np.sin(q)*.78,0,np.cos(q)*.78]) for q in a]+[c+np.array([np.sin(q)*.9,-.12,np.cos(q)*1.45+.0]) for q in a]
        XX=np.vstack([X,ring]);tt=[]
        for i in range(8):tt+=[[idx+i,idx+9+i,idx+i+1],[idx+i+1,idx+9+i,idx+10+i]]
        parts.append((XX,np.array(tt),7,99,'head'))
    for q in('helper-l-eye','helper-r-eye'):
        t=TR[TG==q];c=X[np.unique(t)].mean(0);d=np.linalg.norm(X[t].mean(1)[:,:2]-c[:2],axis=1);fr=X[t].mean(1)[:,2]>c[2];ir=(d<.075)&fr;t0=t[fr&~ir];parts.append((X,t0,6,40));parts.append((X,t[ir],5,20))
    # eyebrows and lips as thin coloured patches on the face
    def patchf(sel,mt,off,n):
        m_=X[body].mean(1);t=body[(wHead[body].mean(1)>.5)&sel(np.abs(m_[:,0]),m_[:,1],m_[:,2])]
        if len(t)>4:parts.append((X+hN*off,t,mt,n))
    ex=abs(X[np.unique(TR[TG=='helper-l-eye'])].mean(0)[0])
    mo=[J(SK['bones'][b]['tail'])for b in SK['bones'] if b.startswith('oris')];my=np.mean([m[1] for m in mo]);mz=max(m[2] for m in mo)
    HC=np.c_[X[:,0],np.where(X[:,1]<ey,(X[:,1]-ey)/(ey-my),X[:,1]-ey)/1.4,(ez-X[:,2])/2.3,(wHead>.35)*(.8 if hair=='bald' else 1.)]
    OUT=[[],[],[],[]];off=0
    A,B=pz
    global WM;W0=WM
    bases=[]
    for prt in parts:
        Y,t,mt,n=prt[:4];u,inv=np.unique(t,return_inverse=True);t2=inv.reshape(-1,3);Yv=Y[u].astype(np.float32)
        ww=W0[u] if len(prt)<5 else np.eye(len(order))[[order.index('head')]*len(u)]
        if len(t2)>n:
            pv,pt=Yv,t2.astype(np.int32)
            for _ in range(5):
                if len(pt)>n*1.1:pv,pt=fs.simplify(pv,pt,target_count=n,agg=8)
        else:pv,pt=Yv,t2
        from scipy.spatial import cKDTree
        ii=cKDTree(Yv).query(pv)[1];bases.append((pv.astype(float),pt,mt,ww[ii],(HC[u][ii] if u.max()<len(HC) else np.zeros((len(pv),4)))))
    pv=np.vstack([b[0] for b in bases]);wv=np.vstack([b[3] for b in bases]);tris=[];mts=[];o=0
    for b in bases:tris.append(b[1]+o);mts.append(np.full(len(b[0]),b[2]));o+=len(b[0])
    tris=np.vstack(tris);mts=np.concatenate(mts);hv_=np.vstack([b[4] for b in bases]);WM=wv
    # pose with the joints of the full body: pass the full array first
    def dop(nm):
        global WM
        full=np.vstack([X,pv]);WM=np.vstack([W0,wv]);r_=pose(full,nm,st)[len(X):];return r_
    a=dop(A);b=dop(B)
    if A.startswith('phone'):
        for arr in(a,b):pass
        hv=wv[:,[i for i,q in enumerate(order) if q.startswith('finger') or q.startswith('metac')]].sum(1)>.6;ca,cb=a[hv].mean(0),b[hv].mean(0);bx=np.array([[x,y,z] for x in(-.72,.72) for y in(-.35,.35) for z in(-.04,.04)]);bt=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]);o=len(a);a=np.vstack([a,bx+ca+[0,.25,.2]]);b=np.vstack([b,bx+cb+[0,.25,.2]]);tris=np.vstack([tris,bt+o]);mts=np.r_[mts,np.full(8,5)];hv_=np.vstack([hv_,np.zeros((8,4))])
    if A in('drink','flag'):
        ri=[i for i,q in enumerate(order) if (q.startswith('finger') or q.startswith('metac')) and q.endswith('.R')];hv=wv[:,ri].sum(1)>.6
        def tube(p0,p1,r0,r1,m=7):
            p0,p1=np.array(p0,float),np.array(p1,float);d_=(p1-p0)/np.linalg.norm(p1-p0);u=np.cross(d_,[.3,.1,1.]);u/=np.linalg.norm(u);v_=np.cross(d_,u);R_=[u*np.cos(q)+v_*np.sin(q) for q in np.arange(m)/m*2*np.pi];return np.vstack([p0+np.array(R_)*r0,p1+np.array(R_)*r1,[p1]]),np.array([[i,(i+1)%m,m+i] for i in range(m)]+[[(i+1)%m,m+(i+1)%m,m+i] for i in range(m)]+[[m+i,m+(i+1)%m,2*m] for i in range(m)])
        got=[]
        for arr,fl in((a,0),(b,1)):
            c_=arr[hv].mean(0)
            if A=='drink':P1,t1=tube(c_+[.0,-.45,.12],c_+[.0,.62,.12],.27,.36);got.append((P1,t1,np.full(len(P1),6)))
            else:
                lean=-.45 if not fl else .55;d_=np.array([lean,1,.1]);d_/=np.linalg.norm(d_);P1,t1=tube(c_-d_*.6,c_+d_*8.2,.07,.05,5);w_=np.array([-d_[1],d_[0],0])*(1 if not fl else 1);G_=[];n_=7
                for i in range(n_):
                    for j_ in range(4):x_=i/(n_-1)*5.4;G_.append(c_+d_*(8.0-j_*1.15)+np.array([-1 if not fl else -1,0,0])*x_+np.array([0,-.10*x_*x_*.3,.0])+np.array([0,0,1])*np.sin(x_*1.5+fl*2+j_*.3)*.42*min(1,x_))
                tq=[]
                for i in range(n_-1):
                    for j_ in range(3):q0=i*4+j_;tq+=[[q0,q0+1,q0+4],[q0+1,q0+5,q0+4]]
                got.append((np.vstack([P1,G_]),np.vstack([t1,np.array(tq)+len(P1)]),np.r_[np.full(len(P1),6),np.full(len(G_),8)]))
        o=len(a);a=np.vstack([a,got[0][0]]);b=np.vstack([b,got[1][0]]);tris=np.vstack([tris,got[0][1]+o]);mts=np.r_[mts,got[0][2]];hv_=np.vstack([hv_,np.zeros((len(got[0][0]),4))])
        if A=='flag':hh_=np.zeros((28,4));hh_[:,0]=np.repeat(np.arange(7)/6,4);hh_[:,1]=np.tile(np.arange(4)/3,7);hv_[-28:]=hh_
    WM=W0;gy=a[:,1].min();a[:,1]-=gy;b[:,1]-=b[:,1].min();n=normals(a,tris)
    return name,a/10,b/10,n,mts,tris,hv_
S=[('m1','male','young','average',('stand','stand2'),0,'long','short',.6),('m2','male','young','average',('phone','phone2'),1,'long','cap',.4),('m3','male','old','max',('cross','cross2'),0,'short','bald',.8),('m4','male','young','min',('cheer','cheer2'),0,'long','short',.9),('m5','male','old','average',('hips','hips2'),1,'long','short',.8),('m6','male','young','average',('point','point2'),1,'short','cap',.5),
 ('f1','female','young','average',('stand','stand2'),0,'skirt','long',.2),('f2','female','young','min',('phone','phone2'),0,'long','long',.3),('f3','female','young','average',('cheer','cheer2'),0,'short','long',.6),('f4','female','old','average',('clap','clap2'),1,'long','short',.4),('f5','female','young','average',('wave','wave2'),1,'skirt','long',.4),('f6','female','young','min',('hips','hips2'),1,'long','long',.6),
 ('m7','male','young','average',('lean','lean2'),1,'long','short',.5),('f7','female','young','average',('lean','lean2'),0,'long','long',.4),('m8','male','old','average',('pocket','pocket2'),1,'long','cap',.5),('f8','female','young','average',('cross','cross2'),1,'long','long',.3),
 ('m9','male','young','average',('talk','talk2'),1,'long','short',.5),('f9','female','old','average',('talk','talk2'),0,'skirt','short',.3),('m10','male','young','average',('flag','flag2'),0,'short','cap',.7),('f10','female','young','average',('drink','drink2'),0,'short','long',.4),
 ('m11','male','young','max',('drink','drink2'),0,'long','short',.6),('m12','male','young','average',('fist','fist2'),0,'short','short',.8),('c1','male','child','average',('cheer','cheer2'),0,'short','short',.5),('c2','female','child','average',('wave','wave2'),0,'skirt','long',.4)]
hd=[];buf=b''
for s_ in S:
    nm,a,b,n,m,t,hc=make(*s_);print(nm,'h',round(a[:,1].max(),2),'verts',len(a),'tris',len(t))
    q=np.zeros(len(a),np.dtype([('a','<i2',3),('b','<i2',3),('n','i1',3),('m','u1'),('h','i1',4)]));q['a']=np.round(a*8000);q['b']=np.round(b*8000);q['n']=np.round(n*127);q['m']=m;q['h']=np.round(np.clip(hc,-1,1)*127);i=t.astype('<u2').tobytes();x=q.tobytes();hd.append(dict(n=nm,v=len(a),i=t.size,o=len(buf),io=len(buf)+len(x)));buf+=x+i+b'\0'*((4-(len(x)+len(i))%4)%4)
h=json.dumps(hd).encode();h+=b' '*((4-len(h)%4)%4);open('/home/claude/veloce/a/m/people.bin','wb').write(struct.pack('<I',len(h))+h+buf);print(len(buf)/1e6,'MB')
