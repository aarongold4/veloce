# Spectators, second generation: MakeHuman bodies with African, Asian and European faces, the system pack's fitted hair, clothes, shoes, eyes, brows and lashes (CC0), real expressions and relaxed hands. Two poses each, blended by the shader.
import sys,json,struct,numpy as np,glob
src=open('people.py').read();exec(src[:src.index("body=TR[TG=='body']")])
M='/tmp/mha/FUH/';LAY=json.load(open('ppl_layers.json')) if __import__('os').path.exists('ppl_layers.json') else [];from collections import defaultdict
WORLD=sys.argv[1] if len(sys.argv)>1 else 'mix'
# base mesh with texture coordinates
VT=[];FV=[];FT=[];g='';FG=[]
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('vt '):VT.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '):g=l.split()[1]
    elif l.startswith('f '):
        c=[p.split('/') for p in l.split()[1:]];a=[int(p[0])-1 for p in c];b=[int(p[1])-1 for p in c]
        for t in((0,1,2),(0,2,3))[:len(c)-2]:FV.append([a[q] for q in t]);FT.append([b[q] for q in t]);FG.append(g)
VT=np.array(VT);FV=np.array(FV);FT=np.array(FT);FG=np.array(FG);bod=FG=='body'
def tgt(path):
    d=np.zeros_like(V)
    for l in open(path):
        p=l.split()
        if len(p)==4 and p[0].isdigit():d[int(p[0])]=[float(x) for x in p[1:]]
    return d
FU='/tmp/fu/anny/data/faceunits01/targets/faceunits/';UN={}
def unit(n):
    if n not in UN:UN[n]=tgt(FU+n+'.target')
    return UN[n]
def both(n,w):return w*(unit(n+'Left')+unit(n+'Right'))
def face(k,r):
    if k=='smile':return both('mouthSmile',.55+.3*r)+both('cheekSquint',.4)+both('eyeSquint',.25)
    if k=='grin':return both('mouthSmile',.85)+both('mouthUpperUp',.35)+.22*unit('jawOpen')+both('cheekSquint',.6)+both('eyeSquint',.35)
    if k=='yell':return .75*unit('jawOpen')+both('mouthSmile',.55)+both('browOuterUp',.5)+unit('browInnerUp')*.4+both('mouthStretch',.3)
    if k=='wow':return .30*unit('jawOpen')+both('browOuterUp',.8)+unit('browInnerUp')*.8+both('eyeWide',.3)
    if k=='talk':return .22*unit('jawOpen')+both('mouthSmile',.25)+unit('browInnerUp')*.35
    return both('mouthSmile',.16)+both('browDown',.18*r)
class Asset:
    C={}
    def __init__(s,path):
        s.ref=[];s.w=[];s.d=[];s.sc=[None]*3;s.dele=[];md=''
        for l in open(path,encoding='utf8',errors='ignore'):
            p=l.split()
            if not p or p[0][0]=='#':continue
            if p[0]=='obj_file':obj=p[1]
            elif p[0] in('x_scale','y_scale','z_scale'):s.sc['xyz'.index(p[0][0])]=(int(p[1]),int(p[2]),float(p[3]))
            elif p[0]=='verts':md='v'
            elif p[0]=='delete_verts':md='d'
            elif md=='v' and p[0].lstrip('-').isdigit():
                if len(p)==1:s.ref.append([int(p[0])]*3);s.w.append([1,0,0]);s.d.append([0,0,0])
                else:s.ref.append([int(x) for x in p[:3]]);s.w.append([float(x) for x in p[3:6]]);s.d.append([float(x) for x in p[6:9]] if len(p)>8 else [0,0,0])
            elif md=='d':
                q=[x for x in p];i=0
                while i<len(q):
                    if i+2<len(q) and q[i+1]=='-':s.dele+=range(int(q[i]),int(q[i+2])+1);i+=3
                    else:s.dele.append(int(q[i])) if q[i].isdigit() else None;i+=1
            elif md=='d' and not p[0].isdigit():md='v'
        s.ref=np.array(s.ref);s.w=np.array(s.w,float);s.d=np.array(s.d,float);vt=[];fv=[];ft=[];nv=0
        for l in open(path.rsplit('/',1)[0]+'/'+obj):
            if l.startswith('vt '):vt.append([float(x) for x in l.split()[1:3]])
            elif l.startswith('v '):nv+=1
            elif l.startswith('f '):
                c=[p.split('/') for p in l.split()[1:]]
                for t in range(1,len(c)-1):fv.append([int(c[q][0])-1 for q in(0,t,t+1)]);ft.append([int(c[q][1])-1 for q in(0,t,t+1)])
        s.vt=np.array(vt);s.fv=np.array(fv);s.ft=np.array(ft);assert nv==len(s.ref),(path,nv,len(s.ref))
    def fit(s,X):
        sc=np.array([abs(X[a,i]-X[b,i])/c if q else 1. for i,q in enumerate(s.sc) for a,b,c in([q] if q else [(0,0,1)])])
        return (X[s.ref]*s.w[...,None]).sum(1)+s.d*sc
    def wts(s,W_):
        w=np.maximum(s.w,0);w/=np.maximum(w.sum(1,keepdims=True),1e-9);return (W_[s.ref]*w[...,None]).sum(1)
def asset(p):
    if p not in Asset.C:Asset.C[p]=Asset(glob.glob(M+p+'/*.mhclo')[0])
    return Asset.C[p]
def facenorm(X,t):return normals(X,t)
CURL=dict(stand=.36,phone=.85,hips=.30,cheer=.16,clap=.12,cross=.40,point=.30,wave=.10,lean=.55,pocket=.45,talk=.28,drink=.95,flag=1.15,fist=1.35,walk=.42,sitphone=.85,sittalk=.30,sitrest=.22)
def fingers(X):
    """axes for bending every finger towards its palm, in the rest pose"""
    J={k:X[v].mean(0) for k,v in SK['joints'].items()};h=lambda b:J[SK['bones'][b]['head']];o={}
    for s_ in 'LR':
        k=h('finger2-1.'+s_)-h('finger5-1.'+s_);k/=np.linalg.norm(k);f=J[SK['bones']['finger3-3.'+s_]['tail']]-h('finger3-1.'+s_);f/=np.linalg.norm(f);pn=np.cross(k,f);th=J[SK['bones']['finger1-3.'+s_]['tail']]-(h('finger2-1.'+s_)+h('finger5-1.'+s_))/2
        if pn@th<0:pn=-pn
        ax=np.cross(f,pn);o[s_]=ax/np.linalg.norm(ax);pn=pn/np.linalg.norm(pn);o[s_+'n']=pn
        for n in range(1,6):
            v=J[SK['bones'][f'finger{n}-3.'+s_]['tail']]-h(f'finger{n}-1.'+s_);v=v-pn*(v@pn);v/=np.linalg.norm(v);o[s_+str(n)]=np.arctan2(np.cross(v,f)@pn,v@f)
    return o
def rotax(a,t):K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
_src=src[src.index("def pose(X,name,st):"):src.index("def lap(")].replace("R[b]=spec.get(b,R[q] if q else np.eye(3))","R[b]=bend(b,spec.get(b,R[q] if q else np.eye(3)))");FX={};CU=[.3,.3,0]
def bend(b,R0):
    if not b.startswith('finger'):return R0
    s_=b[-1];n,j=int(b[6]),int(b[8]);c=CU[0] if s_=='L' else CU[1]
    if j==1:R0=R0@rotax(FX[s_+'n'],FX[s_+str(n)]*(.62 if n==1 else .80 if c<1 else .95))
    if n==1:return R0@rotax(FX[s_],(.45 if j==1 else .35)*min(c,.8))
    if CU[2] and s_=='R':c=.02 if n==2 else 1.5
    return R0@rotax(FX[s_],c*(.75+.12*n)*(1.0 if j<3 else .7))
exec(_src)
import trimesh
rngA=np.random.default_rng(3)
def occl(P,N,mesh,far=6.):
    k=40;i=np.arange(k)+.5;ph=np.arccos(1-i/k);th=np.pi*(1+5**.5)*i;H=np.c_[np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)]
    a=np.where(np.abs(N[:,[0]])<.8,[[1.,0,0]],[[0,1.,0]]);t=np.cross(N,a);t/=np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9);b=np.cross(N,t);acc=np.zeros(len(P));wt=0
    for h in H:
        d=t*h[0]+b*h[1]+N*h[2];o=P+N*.07;w=h[2];loc=mesh.ray.intersects_first(o,d);hit=loc>=0;dist=np.full(len(P),1e9)
        if hit.any():c=mesh.triangles_center[loc[hit]];dist[hit]=np.linalg.norm(c-o[hit],axis=1)
        acc+=w*np.where(hit,np.clip(dist/far,0,1)**.7,1);wt+=w
    return acc/wt
def make(nm,race,sex,age,wt,pz,cl,sh,hr,brow,ex,st,skins,cap=0):
    global FX,CU
    r=rngA.random();X=V+tgt(D+f'targets/macrodetails/{race}-{sex}-{age}.target')+target(f'universal-{sex}-{age}-averagemuscle-{wt}weight')
    # nobody has the average face: nudge the proportions of the head a little
    hw=WM[:,[order.index('head')]] if 'head' in order else 0;hc_=X[SK['joints'][SK['bones']['head']['head']]].mean(0);jt=rngA.uniform(-1,1,3)*np.array([.035,.03,.03]);X=X+hw*(X-hc_)*jt+face(ex,r)
    parts=[];dele=set()
    lay=lambda n:LAY.index(n)
    def add(P,W_,fv,uv,kind,layer,near,mid,N=None,flat=0):parts.append(dict(P=P,W=W_,f=fv,uv=uv,kind=kind,layer=layer,near=near,mid=mid,N=N))
    for p in cl+[sh]:dele|=set(asset('clothes/'+p[0] if isinstance(p,tuple) else 'clothes/'+p).dele)
    gone=np.zeros(len(V),bool);gone[[i for i in dele if i<len(V)]]=True
    # skin: head, neck, hands and whatever the clothes leave bare; the head gets most of the texture
    f=FV[bod];t=FT[bod];wh=WM[:,[i for i,b in enumerate(order) if b.startswith(('head','neck','jaw','tongue','levator','oris','orbicularis','oculi','risorius','temporalis','special','eye'))]].sum(1)
    if cl[0]==J3:
        Pk=asset('clothes/'+J3).fit(X);hem=Pk[:,1].min();gone|=(X[:,1]>hem+.22)&(X[:,1]<hem+4.5)&(WM[:,[i for i,b in enumerate(order) if b.startswith(('upperleg','lowerleg','pelvis','root'))]].sum(1)>.5)
    keep=~gone[f].any(1) if cl[0]==J3 else ~gone[f].all(1);c=X[f].mean(1);f,t=f[keep],t[keep];im=np.c_[VT[:,0],1-VT[:,1]];q=im[t];isH=((q[...,0]>.63)&(q[...,0]<.99)&(q[...,1]>.18)&(q[...,1]<.835)).all(1)
    uv=np.where(isH[:,None,None],np.stack([(q[...,0]-.63)/.355*280/512,(q[...,1]-.18)/.65],-1),np.stack([280/512+q[...,0]*232/512,q[...,1]],-1));uv[isH]=np.clip(uv[isH],[.002,.002],[279/512,.998])
    BN_=normals(X,FV[bod])
    hh=isH;add(X,WM,f[hh],uv[hh],0,0,4200,760,BN_);add(X,WM,f[~hh],uv[~hh],0,0,2600,420,BN_)
    ank=X[SK['joints'][SK['bones']['foot.L']['head']]].mean(0)[1]
    def ass(p,kind,layer,near,mid,uvf=lambda u:u):
        a=asset(p);P=a.fit(X);k_=P[a.fv][:,:,1].min(1)<(ank+.12 if kind==3 and cl[0] not in(J2,J3) else 1e9);add(P,a.wts(WM),a.fv[k_],uvf(np.c_[a.vt[:,0],1-a.vt[:,1]][a.ft[k_]]),kind,layer,near,mid);return P
    for p in cl:ass('clothes/'+p,1,lay('cl_'+{'female_casualsuit01':'f1','female_casualsuit02':'f2','female_elegantsuit01':'f3','male_casualsuit01':'m1','male_casualsuit02':'m2','male_casualsuit03':'m3','male_casualsuit04':'m4','male_casualsuit05':'m5','male_casualsuit06':'m6','male_elegantsuit01':'m7'}[p]),3800,850)
    si={'shoes01':0,'shoes04':1,'shoes05':2,'shoes06':3}[sh];qd=lambda i:(lambda u:(np.clip(u%1.0001,.004,.996)+[i%2,i//2])/2)
    ass('clothes/'+sh,3,lay('shoes'),900,150,qd(si))
    ass('eyes/low-poly',4,lay('eyes'),172,60,qd(0));ass('eyebrows/'+brow,5,lay('brow'),192,40,qd(0 if brow=='eyebrow001' else 1));ass('eyelashes/'+('eyelashes01' if sex=='female' else 'eyelashes04'),5,lay('brow'),300,0,qd(2 if sex=='female' else 3))
    head=X[SK['joints'][SK['bones']['head']['head']]].mean(0);eye=asset('eyes/low-poly').fit(X);ey=eye[:,1].mean();ez=eye[:,2].max();exx=np.abs(eye[:,0]).mean();HB=X[(wh>.6)&(X[:,1]>ey+.1)&np.isin(np.arange(len(V)),np.unique(FV[bod]))];hid=order.index('head');Wh=lambda n:np.eye(len(order))[[hid]*n]
    top=HB[:,1].max();hx=np.abs(HB[:,0]).max();z0,z1=HB[:,2].min(),HB[:,2].max();cz=(z0+z1)/2;hz=(z1-z0)/2;rim=ey+.56
    if hr:
        a=asset('hair/'+hr);P=a.fit(X);fv,ft=a.fv,a.ft
        if cap:  # what shows below the cap
            k_=P[fv][:,:,1].max(1)<rim+.12;fv,ft=fv[k_],ft[k_]
        # hair follows the head; long hair gives way to the shoulders
        W_=a.wts(WM);dn=np.clip((head[1]+.2-P[:,1])/1.5,0,1)[:,None];W_=Wh(len(P))*(1-dn*.6)+W_*dn*.6
        uvh=np.c_[a.vt[:,0],1-a.vt[:,1]][ft];big={'afro01':1500,'bob01':2600,'bob02':1700,'long01':2300,'ponytail01':2600,'short01':2600,'short02':2600,'short03':1500,'short04':900}[hr];add(P,W_,fv,uvh,2,lay('hr_'+hr),big,700)
    if cap:
        n_=22;R=[];rings=[(.985,0.),(.99,.20),(.955,.45),(.84,.70),(.60,.89),(.30,.975)];ht=top+.20-rim
        for s_,y_ in rings:R+=[[np.sin(a)*(hx+.12)*s_,rim+ht*y_,cz-.02+np.cos(a)*(hz+.12)*s_] for a in np.arange(n_)/n_*2*np.pi]
        R.append([0,top+.21,cz]);R=np.array(R);tt=[];
        for j in range(len(rings)-1):
            for i in range(n_):a_,b_=j*n_+i,j*n_+(i+1)%n_;tt+=[[a_,b_,b_+n_],[a_,b_+n_,a_+n_]]
        o=(len(rings)-1)*n_;tt+=[[o+i,o+(i+1)%n_,len(R)-1] for i in range(n_)]
        back=cap==2;m=13;A_=np.linspace(-1.02,1.02,m);sgn=-1 if back else 1;br=[];T0=len(R)
        for k_,(gr,dy) in enumerate(((0,.05),(.45,.05),(.90,.0),(1.22,-.07))):
            for a in A_:
                sx=np.sin(a)*(hx+.14);sz=np.cos(a)*(hz+.14);br.append([sx*(1-.06*k_*k_/3),rim+dy-.13*(np.sin(a)**2)*gr,cz-.02+sgn*(sz+gr*np.cos(a)**.6 if np.cos(a)>0 else sz)])
        br=np.array(br);tb=[]
        for k_ in range(3):
            for i in range(m-1):a_=T0+k_*m+i;tb+=[[a_,a_+1,a_+m+1],[a_,a_+m+1,a_+m]]
        Pc=np.vstack([R,br]);fc=np.array(tt+tb);u=np.c_[np.arctan2(Pc[:,0],Pc[:,2]-cz)/6.2832+.5,(Pc[:,1]-rim)/ht];add(Pc,Wh(len(Pc)),fc,u[fc],6,0,400,170)
    # sunglasses, worn by some
    G_=[];gt=[]
    for s_ in(-1,1):
        o=len(G_);cc=np.array([s_*(exx+.02),ey+.0,ez+.20]);k_=14
        for i in range(k_):a=i/k_*2*np.pi;sx=np.sign(np.cos(a))*abs(np.cos(a))**.75;sy=np.sign(np.sin(a))*abs(np.sin(a))**.8;G_.append(cc+[sx*.27,sy*.20-.02,-.10*(sx*s_>0)*abs(sx)-.02*abs(sy)])
        G_.append(cc+[0,-.02,.03]);gt+=[[o+i,o+(i+1)%k_,o+k_] for i in range(k_)]
        o=len(G_);G_+=[[s_*(exx+.27),ey+.07,ez+.12],[s_*(exx+.27),ey+.01,ez+.12],[s_*(hx-.02),ey+.09,ez-1.15],[s_*(hx-.02),ey+.03,ez-1.15]];gt+=[[o,o+1,o+3],[o,o+3,o+2]]
    o=len(G_);G_+=[[-exx+.24,ey+.05,ez+.22],[exx-.24,ey+.05,ez+.22],[exx-.24,ey+.0,ez+.22],[-exx+.24,ey+.0,ez+.22]];gt+=[[o,o+1,o+2],[o,o+2,o+3]];G_=np.array(G_);gt=np.array(gt);add(G_,Wh(len(G_)),gt,np.zeros((len(gt),3,2)),7,0,400,40)
    # pose everything together, twice
    A,B=pz;FX=fingers(X);c_=CURL[A.rstrip('2')];CU=[c_,c_,A=='point'];
    if A=='drink':CU=[.35,.95,0]
    if A=='flag':CU=[.4,1.15,0]
    if A in('talk','wave','point'):CU[0]=.36
    global WM_;big=np.vstack([X]+[p['P'] for p in parts]);WB=np.vstack([WM]+[p['W'] for p in parts])
    def dop(n):
        global WM
        keepW=WM;WM=WB;o=pose(big,n,st);WM=keepW;return o
    pa,pb=dop(A),dop(B);o=len(X);solid=[];oo=0;Pa=[]
    for p in parts:
        n=len(p['P']);p['a'],p['b']=pa[o:o+n],pb[o:o+n];o+=n;N=normals(p['a'],p['f'])
        if p['kind']==0:N=normals(pa[:len(X)],FV[bod])
        if p['kind'] in(2,):  # strands take the light like the head they sit on
            hc2=pa[:len(X)][SK['joints'][SK['bones']['head']['head']]].mean(0)+[0,.55,.25];R_=p['a']-hc2;R_/=np.linalg.norm(R_,axis=1,keepdims=True);N=N*np.sign((N*R_).sum(1,keepdims=True)+1e-6)*.45+R_*.75;N/=np.linalg.norm(N,axis=1,keepdims=True)
        if p['kind']==5:N=np.tile([0,.3,.95],(n,1))
        if p['kind']==7:N=np.tile([0,.15,.99],(n,1))
        p['N']=N
        if p['kind'] in(0,1,2,3,6):solid.append((p['a'],p['f']+oo));oo+=n
    mesh=trimesh.Trimesh(np.vstack([s[0] for s in solid]),np.vstack([s[1] for s in solid]),process=False)
    for p in parts:p['ao']=occl(p['a'],p['N'],mesh) if p['kind'] in(0,1,2,3,6) else np.ones(len(p['a']))
    # things in the hand
    fin=lambda s_:WM[:,[i for i,q in enumerate(order) if (q.startswith('finger') or q.startswith('metac')) and (not s_ or q.endswith('.'+s_))]].sum(1)>.6
    def prop(pa_,pb_,f_,uv_,kind):
        n=len(pa_);parts.append(dict(a=np.array(pa_,float),b=np.array(pb_,float),N=normals(np.array(pa_,float),np.array(f_)),f=np.array(f_),uv=np.array(uv_,float),kind=kind,layer=0,near=999,mid=300,ao=np.ones(n),W=np.zeros((n,len(order)))))
    if A in('phone','sitphone'):
        hv=fin('');bx_=np.array([[x,y,z] for x in(-.72,.72) for y in(-.36,.36) for z in(-.045,.045)]);bt=np.array([[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]);bt=np.array([t for t in bt]);P_=[];Q_=[];F_=[];U_=[]
        for t in bt:P_+=[bx_[i] for i in t];F_.append([len(P_)-3,len(P_)-2,len(P_)-1]);back=(bx_[t][:,2]<0).all();U_.append([[.9 if back else .1,.5]]*3)
        prop(np.array(P_)+pa[:len(X)][hv].mean(0)+[0,.28,.12],np.array(P_)+pb[:len(X)][hv].mean(0)+[0,.28,.12],F_,U_,8)
    if A in('drink','flag'):
        hv=fin('R')
        def tube(p0,p1,r0,r1,m=12):
            p0,p1=np.array(p0,float),np.array(p1,float);d_=(p1-p0)/np.linalg.norm(p1-p0);u=np.cross(d_,[.3,.1,1.]);u/=np.linalg.norm(u);v_=np.cross(d_,u);R_=np.array([u*np.cos(q)+v_*np.sin(q) for q in np.arange(m)/m*2*np.pi]);return np.vstack([p0+R_*r0,p1+R_*r1,[p1]]),[[i,(i+1)%m,m+i] for i in range(m)]+[[(i+1)%m,m+(i+1)%m,m+i] for i in range(m)]+[[m+i,m+(i+1)%m,2*m] for i in range(m)]
        ca,cb=pa[:len(X)][hv].mean(0),pb[:len(X)][hv].mean(0)
        if A=='drink':
            a1,t1=tube(ca+[0,-.45,.10],ca+[0,.62,.10],.26,.35);b1,_=tube(cb+[0,-.45,.10],cb+[0,.62,.10],.26,.35);prop(a1,b1,t1,[[[0,(0 if i<12 else 1 if i<24 else 2)] for i in t] for t in t1],9)
        else:
            R_=[]
            for c0,fl in((ca,0),(cb,1)):
                lean=-.45 if not fl else .55;d_=np.array([lean,1,.1]);d_/=np.linalg.norm(d_);p1,t1=tube(c0-d_*.6,c0+d_*8.2,.07,.05,6);nx,ny=13,7;Q=np.array([c0+d_*(8.0-j_/(ny-1)*3.45)+np.array([-1,0,0])*(i/(nx-1)*5.4)+np.array([0,-.03*(i/(nx-1)*5.4)**2,0])+np.array([0,0,1])*np.sin(i/(nx-1)*7.6+fl*2+j_*.12)*.40*min(1,i/3) for i in range(nx) for j_ in range(ny)]);R_.append((p1,Q))
            prop(R_[0][0],R_[1][0],t1,[[[0,1]]*3 for _ in t1],9);tq=[];uq=[]
            for i in range(nx-1):
                for j_ in range(ny-1):
                    q0=i*ny+j_;
                    for t in((q0,q0+1,q0+ny),(q0+1,q0+ny+1,q0+ny)):tq.append(t);uq.append([[(k//ny)/(nx-1),(k%ny)/(ny-1)] for k in t])
            prop(R_[0][1],R_[1][1],tq,uq,10)
    g0=min(p['a'][:,1].min() for p in parts if p['kind']==3);g1=min(p['b'][:,1].min() for p in parts if p['kind']==3)
    out=[]
    for p in parts:
        # one vertex per position and texture corner
        k=np.c_[p['f'].reshape(-1,1).astype(np.int64),np.round(p['uv'].reshape(-1,2)*65535).astype(np.int64)];u,inv=np.unique(k,axis=0,return_inverse=True);i=u[:,0];hw_=WM[0:0]
        hd_=p['W'][:,hid] if p['W'].shape[0] else np.zeros(len(p['a']));out.append(dict(a=(p['a'][i]-[0,g0,0])/10,b=(p['b'][i]-[0,g1,0])/10,n=p['N'][i],uv=u[:,1:]/65535,ao=p['ao'][i],hd=np.clip((p['W'][:,[order.index(q) for q in order if q=='head' or q.startswith(('jaw','eye','oris','tongue','levator','orbic','oculi','risor','tempor','special'))]].sum(1))[i],0,1),f=inv.reshape(-1,3),kind=p['kind'],layer=p['layer'],near=p['near'],mid=p['mid']))
    hy=(pa[:len(X)][SK['joints'][SK['bones']['neck01']['head']]].mean(0)-[0,g0,0])/10
    return dict(n=nm,parts=out,hd=[float(v) for v in hy],top=float(max(p['a'][:,1].max() for p in out if p['kind'] in(0,2,6))),skins=[lay('skin_'+s_) for s_ in skins])
J1,J2,J3='female_casualsuit01','female_casualsuit02','female_elegantsuit01';C=lambda i:f'male_casualsuit0{i}';MS='male_elegantsuit01'
LF,LM=['lf1','lf2'],['lm1','lm2'];LFO,LMO=['lf4','lf3'],['lm4','lm3'];AF,AM,DF,DM=['af1','af2'],['am1','am2'],['df1'],['dm1','dm2'];ca,af,asn='caucasian','african','asian'
# name, face, sex, age, weight, poses, clothes, shoes, hair, brows, expression, stance, skins, cap (1 forward, 2 backward)
S=[('m1',ca,'male','young','average','stand',C(4),'shoes05','short02','eyebrow004','calm',.6,LM),('m2',asn,'male','young','average','phone',C(2),'shoes06','short04','eyebrow004','smile',.4,AM,1),
 ('m3',ca,'male','old','max','cross',C(6),'shoes01',None,'eyebrow001','calm',.8,LMO),('m4',af,'male','young','min','cheer',C(4),'shoes06','afro01','eyebrow004','yell',.9,DM),
 ('m5',ca,'male','old','average','hips',C(3),'shoes04','short04','eyebrow001','smile',.8,LMO),('m6',ca,'male','young','average','point',C(2),'shoes05','short02','eyebrow004','wow',.5,LM,2),
 ('f1',ca,'female','young','average','stand',J3,'shoes04','long01','eyebrow001','smile',.2,LF),('f2',asn,'female','young','min','phone',J1,'shoes05','bob01','eyebrow001','smile',.3,AF),
 ('f3',ca,'female','young','average','cheer',J2,'shoes06','ponytail01','eyebrow001','yell',.6,LF),('f4',ca,'female','old','average','clap',J3,'shoes01','bob02','eyebrow001','grin',.4,LFO),
 ('f5',af,'female','young','average','wave',J1,'shoes05','afro01','eyebrow001','grin',.4,DF),('f6',ca,'female','young','min','hips',J1,'shoes06','bob02','eyebrow001','smile',.6,LF),
 ('m7',ca,'male','young','average','lean',C(3),'shoes01','short01','eyebrow004','smile',.5,LM),('f7',af,'female','young','average','lean',J1,'shoes05','ponytail01','eyebrow001','smile',.4,DF),
 ('m8',ca,'male','old','average','pocket',C(5),'shoes01','short04','eyebrow001','calm',.5,LMO,1),('f8',asn,'female','young','average','cross',J3,'shoes04','long01','eyebrow001','calm',.3,AF),
 ('m9',af,'male','young','average','talk',C(1),'shoes04',None,'eyebrow004','talk',.5,DM),('f9',ca,'female','old','average','talk',J3,'shoes01','short03','eyebrow001','talk',.3,LFO),
 ('m10',ca,'male','young','average','flag',C(6),'shoes06','short02','eyebrow004','yell',.7,LM,1),('f10',ca,'female','young','average','drink',J2,'shoes05','long01','eyebrow001','smile',.4,LF),
 ('m11',asn,'male','young','max','drink',C(4),'shoes06','short01','eyebrow004','smile',.6,AM),('m12',ca,'male','young','average','fist',C(1),'shoes05','short03','eyebrow004','yell',.8,LM),
 ('c1',ca,'male','child','average','cheer',C(4),'shoes06','short02','eyebrow004','grin',.5,LM),('c2',ca,'female','child','average','wave',J1,'shoes05','ponytail01','eyebrow001','grin',.4,LF)]
if WORLD=='tyo':
    alt={'short02':'short01','afro01':'short01','bob02':'bob01','ponytail01':'bob01'}
    S=[s_[:8]+('short04',)+s_[9:] if s_[0]=='m9' else s_ for s_ in S]
    S=[(s_[0],s_[1] if s_[0] in('m1','f3') else asn)+s_[2:8]+(alt.get(s_[8],s_[8]) if s_[0] not in('m1','f3') else s_[8],)+s_[9:12]+((s_[12] if s_[0] in('m1','f3') else (AF if s_[2]=='female' else AM)),)+s_[13:] for s_ in S]
if WORLD=='park':# out for a stroll: walkers first, then the ones on the benches
    S=[('w1',asn,'male','young','average','walk',C(3),'shoes05','short01','eyebrow004','calm',.2,AM),('w2',asn,'female','young','average','walk',J1,'shoes05','bob01','eyebrow001','smile',.2,AF),
     ('w3',asn,'male','old','average','walk',C(5),'shoes01','short04','eyebrow001','calm',.2,AM,1),('w4',asn,'female','young','min','walk',J2,'shoes06','long01','eyebrow001','calm',.2,AF),('w5',asn,'male','young','average','walk',MS,'shoes01','short01','eyebrow004','calm',.2,AM),
     ('s1',asn,'male','young','average','sitphone',C(4),'shoes06','short01','eyebrow004','calm',.3,AM),('s2',asn,'female','young','average','sittalk',J1,'shoes05','long01','eyebrow001','talk',.3,AF),('s3',asn,'male','old','average','sitrest',C(3),'shoes01','short04','eyebrow001','smile',.3,AM),('s4',asn,'female','young','min','sitphone',J2,'shoes06','bob01','eyebrow001','smile',.3,AF)]
only=sys.argv[2].split(',') if len(sys.argv)>2 else None
if __name__=='__main__':
    import os;O=f'/tmp/ppl_{WORLD}';os.system(f'rm -rf {O};mkdir -p {O}');idx=[]
    for s_ in S:
        if only and s_[0] not in only:continue
        s2=list(s_);s2[5]=(s_[5],s_[5]+'2');s2[6]=[s_[6]];r=make(*s2);ps=[]
        for j,p in enumerate(r['parts']):
            if not len(p['f']):continue
            fl=np.c_[p['a'],p['b'],p['n'],p['uv'],p['ao'],p['hd']].astype('<f4');fl.tofile(f"{O}/{r['n']}_{j}.v");p['f'].astype('<u4').tofile(f"{O}/{r['n']}_{j}.i");ps.append(dict(j=j,kind=p['kind'],layer=p['layer'],near=p['near'],mid=p['mid'],v=len(fl),t=len(p['f'])))
        ft=[p for p in r['parts'] if p['kind']==3][0];print('foot z',[round(float(ft[q][ft[q][:,0]*w_>0][:,2].mean()),3) for q in 'ab' for w_ in(1,-1)],'hip/low',[round(float(p['a'][(p['a'][:,2]<.05)][:,1].min()),3) for p in r['parts'] if p['kind']==1])
        idx.append(dict(n=r['n'],hd=r['hd'],top=r['top'],skins=r['skins'],parts=ps));print(r['n'],round(r['top'],2),'tris',sum(p['t'] for p in ps),flush=True)
    json.dump(idx,open(O+'/idx.json','w'))
