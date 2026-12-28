# Tokyo's street trees: golden ginkgo, russet zelkova and evergreen camphor. Branches grown by space colonisation, each twig a painted branchlet laid along it.
import numpy as np,math,sys,cv2,cairocffi as cairo
from scipy.spatial import cKDTree
sm=lambda t,a,b:np.clip((t-a)/(b-a),0,1)
O='/home/claude/veloce/a/'
def grow(k,seed):
    r=np.random.default_rng(seed);H,W,cb=k['H'],k['W'],k['cb'];A=[]
    ph=r.random(6)*6.28
    while len(A)<k['n']:
        t=r.random();y=cb+(H-cb)*t;R=W/2*k['prof'](t);a=r.random()*6.283;q=math.sqrt(r.random());lob=1+.20*math.sin(a*2+ph[0]+y*.8)+.16*math.sin(a*3+ph[1]-y*1.3)+.10*math.sin(a*5+ph[2]+y*2.1);p=(math.cos(a)*R*q*lob,y,math.sin(a)*R*q*lob)
        # foliage in tiers and masses with air between them
        if math.sin(p[0]*k['fq']+ph[3])*math.sin(p[1]*k['fq']*1.25+ph[4])*math.sin(p[2]*k['fq']+ph[5])<k['gap']:A.append(p)
    A=np.array(A);bend=r.normal(0,.028,2);tk=k['tk']
    N=[np.array([bend[0]*y+.05*math.sin(y*.9+ph[0]),y,bend[1]*y+.05*math.cos(y*.7+ph[1])]) for y in np.arange(0,tk,.25)];par=[i-1 for i in range(len(N))];n0=len(N)
    st=.22
    for it in range(230):
        T=cKDTree(np.array(N));d,i=T.query(A);ok=d<(k['di'] if it>14 else 9);kp=d>k['dk'];acc={}
        for q in np.where(ok&kp)[0]:
            if N[i[q]][1]<cb*.82:continue
            v=A[q]-N[i[q]];acc.setdefault(i[q],[]).append(v/np.linalg.norm(v))
        A=A[kp]
        if not acc or len(A)<6:break
        for q,v in acc.items():
            pd=N[q]-N[par[q]] if par[q]>=0 else np.array([0,1,0]);pd=pd/(np.linalg.norm(pd)+1e-6);m=np.sum(v,0)/len(v);ax=np.array([N[q][0],0,N[q][2]]);ax/=np.linalg.norm(ax)+.4
            m=m+(pd*k['stiff'] if q>=n0 else 0)+np.array([0,k['up'],0])+ax*k['out']+r.normal(0,.10,3);m/=np.linalg.norm(m)+1e-6;n=N[q]+m*st
            if T.query(n)[0]<.09:continue
            N.append(n);par.append(q)
    N=np.array(N);par=np.array(par);n=len(N);ar=np.zeros(n);ch=np.zeros(n,int)
    for q in range(n-1,0,-1):
        if ch[q]==0:ar[q]=1
        ar[par[q]]+=ar[q];ch[par[q]]+=1
    # settle branches a little under their own weight
    rad=np.maximum(k['tr']*np.maximum(ar/ar[0],1e-6)**.47,.010);return N,par,rad,ar,ch
def pack(name,k,G):
    N,par,rad,ar,ch=G;H,W,cb=k['H'],k['W'],k['cb'];rg=np.random.default_rng(3);P=[];Q=[];UV=[];C=[];M=[];I=[];n=len(N);ln=np.zeros(n)
    for i in range(1,n):ln[i]=ln[par[i]]+np.linalg.norm(N[i]-N[par[i]])
    fl=lambda y,r:r*(1+.75*max(0,1-y/.7)**2.2)
    # straight runs of thin wood are drawn as one piece
    lim=k['wood'];keep=[i for i in range(1,n) if rad[i]>=lim];ks=set(keep);end={}
    for i in keep:
        a=par[i]
        if rad[i]<.06 and (ln[i]/.22).round()%2==0 and ch[i]==1 and any(par[j]==i for j in (i+1,)) :pass
        p0,p1=N[a],N[i];d=p1-p0;l=np.linalg.norm(d);d/=l;sd=9 if rad[i]>.1 else 6 if rad[i]>.05 else 3;u=np.cross(d,[.31,.2,.93]);u/=np.linalg.norm(u);w=np.cross(d,u);o=len(P);r0=rad[a] if ch[a]==1 else min(rad[a],rad[i]*1.25)
        for p,r_,v in((p0-d*.02,fl(p0[1],r0),ln[a]),(p1,fl(p1[1],rad[i]),ln[i])):
            for j in range(sd+1):
                t=j/sd*6.283;q=u*math.cos(t)+w*math.sin(t);P.append(p+q*r_);Q.append(q);UV.append((j/sd*max(1,round(rad[i]*2*3.14/.55)),v/.9));C.append(1 if p[1]<cb else .5+.5*min(1,math.hypot(p[0],p[2])/(W*.35)));M.append(0)
        for j in range(sd):I+=[o+j,o+sd+1+j,o+j+1,o+j+1,o+sd+1+j,o+sd+2+j]
    # branchlets
    tw=np.where((ar<=k['leafar'])&(N[:,1]>cb*.9)&(np.arange(n)>1))[0];cell=k['cell'];seen={}
    for i in rg.permutation(tw):
        q=tuple((N[i]//cell).astype(int))
        if q not in seen:seen[q]=i
    ids=list(seen.values());ctr=N[ids];T=cKDTree(ctr);ax=N[:,[0,2]];occ=[]
    for p in ctr:
        nb=ctr[T.query_ball_point(p,2.6)]-p;out=np.array([p[0],1.1+.25*math.hypot(p[0],p[2]),p[2]]);out/=np.linalg.norm(out);dd=np.linalg.norm(nb,axis=1)+1e-6;occ.append(((nb@out/dd)>.55).sum())
    occ=np.array(occ,float);occ=np.clip(occ/np.percentile(occ,92),0,1)
    for q,i in enumerate(ids):
        p=N[i];d=p-N[par[i]];d/=np.linalg.norm(d)+1e-6;out=np.array([p[0],.55*math.hypot(p[0],p[2]),p[2]]);out/=np.linalg.norm(out)+1e-6;sh=1.08-.72*occ[q]
        for c in range(k['cards']):
            up=d*.55+out*.5+np.array([0,k['hang'],0])+rg.normal(0,.38,3);up/=np.linalg.norm(up);f=out*.5+np.array([0,.6,0])+rg.normal(0,.55,3);wd=np.cross(up,f);wd/=np.linalg.norm(wd)+1e-6;nn=np.cross(wd,up);nn=nn if nn@out>0 else -nn
            s=k['card']*rg.uniform(.78,1.2);tl=rg.integers(4);fx=-1 if rg.random()<.5 else 1;o=len(P);b0=p-d*rg.uniform(0,.12)
            for a,b in((-1,0),(1,0),(1,1),(-1,1)):
                P.append(b0+(wd*a*.5+up*b)*s-np.array([0,.10*b*b*s,0]));m=out*.75+nn*.55+np.array([0,.25,0])+wd*a*.25;Q.append(m/np.linalg.norm(m));UV.append(((tl%2+.5+.5*a*fx)/2,(tl//2+1-b)/2));C.append(float(np.clip(sh*rg.uniform(.94,1.06)*(.90+.14*b),.2,1.25)));M.append(1)
            I+=[o,o+1,o+2,o,o+2,o+3]
    P,Q,UV=np.array(P,'f4'),np.array(Q,'f4'),np.array(UV,'f4');m=len(P);assert m<65536;b=np.zeros(m,dtype=[('p','<i2',3),('c','u1'),('m','u1'),('n','i1',4),('uv','<i2',2)]);b['p']=np.round(P*1000);b['c']=np.clip(np.array(C)*170,0,255);b['m']=M;b['n'][:,:3]=np.round(Q*127);b['uv']=np.round(UV*512)
    open(O+f'm/tree_{name}.bin','wb').write(np.array([m,len(I)],'<u4').tobytes()+b.tobytes()+np.array(I,'<u2').tobytes());print(name,m,'verts',len(I)//3,'tris',len(ids)*k['cards'],'branchlets; wood',len(keep),'top',P[:,1].max().round(2),flush=True)
# ---- painted branchlets, four to a sheet
def leaf(x,kind,px,py,a,l,col,r,tilt):
    x.save();x.translate(px,py);x.rotate(a);x.scale(1,tilt);c=np.clip(col,0,1);g=cairo.LinearGradient(0,0,l,0);g.add_color_stop_rgb(0,*(c*.72));g.add_color_stop_rgb(.55,*c);g.add_color_stop_rgb(1,*np.clip(c*1.12,0,1));x.set_source(g)
    if kind=='ginkgo':# stalk, then a fan with a notch and a wavy edge
        x.save();x.set_source_rgb(*(c*.8));x.set_line_width(l*.045);x.move_to(-l*.55,0);x.line_to(l*.05,0);x.stroke();x.restore();x.set_source(g);n=15;x.move_to(0,0)
        for i in range(n+1):
            t=i/n*2-1;R=l*(1-.30*math.exp(-(t/.10)**2)+.035*math.sin(i*2.3+px)-.10*t*t);x.line_to(math.cos(t*1.02)*R,math.sin(t*1.02)*R)
        x.close_path();x.fill();x.set_line_width(l*.014);x.set_source_rgba(*(c*.70),.55)
        for t in np.linspace(-.9,.9,9):x.move_to(l*.10,0);x.line_to(math.cos(t)*l*.88,math.sin(t)*l*.88)
        x.stroke()
    else:
        w=l*(.24 if kind=='zelkova' else .27);x.move_to(0,0);x.curve_to(l*.22,-w*1.25,l*.62,-w*1.05,l,0);x.curve_to(l*.62,w*1.05,l*.22,w*1.25,0,0);x.fill();x.set_source_rgba(0,0,0,.13);x.move_to(0,0);x.curve_to(l*.22,w*1.25,l*.62,w*1.05,l,0);x.close_path();x.fill();x.set_line_width(l*.022);x.set_source_rgba(*np.clip(c*1.35+.03,0,1),.7);x.move_to(0,0);x.line_to(l*.95,0);x.stroke();x.set_line_width(l*.012)
        for t in(.2,.36,.52,.68):
            for s in(-1,1):x.move_to(l*t,0);x.line_to(l*(t+.13),s*w*.74*math.sin(math.pi*min(1,t+.12)))
        x.stroke()
    x.restore()
def sheet(name,k):
    S=2048;sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S);x=cairo.Context(sf);x.set_line_cap(1);r=np.random.default_rng(k.get('ss',7));cols=np.array(k['col']);u=S/2/k['card'] # pixels per metre
    for tl in range(4):
        cx,cy=(tl%2+.5)*S/2,(tl//2+1)*S/2;x.save();x.rectangle((tl%2)*S/2+6,(tl//2)*S/2+6,S/2-12,S/2-12);x.clip();L=[]
        def twig(px,py,a,ln_,w,dep):
            st=.045*u;m=max(2,int(ln_*u/st));pts=[(px,py)]
            for i in range(m):
                a+=r.normal(0,.10);px+=math.cos(a)*st;py+=math.sin(a)*st;pts.append((px,py));f=i/m
                if dep and i>0 and i%k['fork']==0:
                    
                    for s in ((1,-1) if dep==2 else ((1 if (i//k['fork'])%2 else -1),)):twig(px,py,a+s*r.uniform(.5,1.05),ln_*(1-f*.72)*r.uniform(.40,.60),w*.6,dep-1)
                L.append((px,py,a,i,f,dep))
            x.set_source_rgb(*k['bark']);x.set_line_width(w);x.move_to(*pts[0]);[x.line_to(*q) for q in pts[1:]];x.stroke()
        twig(cx+r.normal(0,8),cy-8,-math.pi/2+r.normal(0,.06),k['card']*.80,.011*u,2)
        r.shuffle(L);todo=[]
        for (px,py,a,i,f,dep) in L:
            if dep==2 and f<.04:continue
            for q in range(r.poisson(k['lpn'])):
                s=1 if (i+q)%2 else -1
                if k['leaf']=='ginkgo':aa=r.uniform(0,6.283);off=.055*u*k['ls']/.075*.6
                else:aa=a+s*r.uniform(.5,1.15);off=0
                l=k['ls']*u*r.uniform(.72,1.2);todo.append((r.random(),px+math.cos(aa)*off,py+math.sin(aa)*off,aa,l))
        todo.sort()
        for z,px,py,aa,l in todo:# lower leaves first and darker
            c=cols[r.choice(len(cols),p=k['cw'])]*r.uniform(.86,1.12)*(.52+.55*z);leaf(x,k['leaf'],px,py,aa,l,c,r,r.uniform(.45,1.))
        x.restore()
    a=np.frombuffer(sf.get_data(),np.uint8).reshape(S,S,4).astype(np.float32)/255;a=cv2.resize(a,(1024,1024),interpolation=cv2.INTER_AREA);al=a[...,3];rgb=a[...,:3]/np.maximum(al,1e-3)[...,None];w=(al>.3).astype(np.float32);acc=rgb*w[...,None];ww=w.copy()
    for sg in(2,6,20,60):
        b=cv2.GaussianBlur(rgb*w[...,None],(0,0),sg);bw=cv2.GaussianBlur(w,(0,0),sg);f=(ww<.5)&(bw>1e-3);acc[f]=(b/np.maximum(bw,1e-4)[...,None])[f];ww[f]=1
    cv2.imwrite(O+f't/{name}_s.webp',(np.dstack([acc,al])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,86]);print(name,'cover',float((al>.4).mean()).__round__(3))
GK=dict(H=13.6,W=5.6,cb=2.9,tk=10.6,n=2300,di=2.6,dk=.40,up=.30,out=.25,stiff=.5,fq=1.5,gap=.18,tr=.21,wood=.014,leafar=6,cell=.40,cards=2,card=.86,hang=.10,leaf='ginkgo',ls=.072,lpn=1.5,fork=3,prof=lambda t:(.45+.55*min(1,t*4))*(1-t)**.72+.07,col=[(.98,.78,.14),(.95,.70,.09),(.90,.80,.22),(.74,.72,.20),(.84,.58,.08)],cw=[.36,.24,.20,.10,.10],bark=(.36,.31,.25))
ZK=dict(H=12.6,W=10.4,cb=3.1,tk=3.6,n=3400,di=3.2,dk=.44,up=.42,out=.10,stiff=.7,fq=1.25,gap=.14,tr=.24,wood=.013,leafar=6,cell=.46,cards=2,card=.98,hang=-.06,leaf='zelkova',ls=.066,lpn=2.1,fork=2,prof=lambda t:(.18+1.05*t**.70)*math.sqrt(max(0,1-max(0,(t-.62)/.40)**2)),col=[(.55,.33,.12),(.62,.42,.14),(.42,.40,.15),(.34,.38,.13),(.66,.28,.10)],cw=[.24,.20,.24,.20,.12],bark=(.34,.30,.26))
CK=dict(H=9.8,W=10.2,cb=2.7,tk=3.4,n=3300,di=2.8,dk=.44,up=.14,out=.12,stiff=.5,fq=1.55,gap=.16,tr=.28,wood=.015,leafar=6,cell=.47,cards=2,card=.94,hang=.06,leaf='camphor',ls=.080,lpn=2.0,fork=2,prof=lambda t:math.sqrt(max(0,1-(t*1.28-.36)**2)) if t*1.28-.36<1 else 0,col=[(.24,.36,.12),(.30,.42,.15),(.19,.30,.10),(.38,.46,.18),(.50,.30,.12)],cw=[.32,.28,.24,.13,.03],bark=(.34,.30,.24))
S={'tG':(GK,5,1),'tI':(dict(GK,H=12.2,W=6.6,tk=8.8,gap=.12),23,0),'tZ':(ZK,8,1),'tV':(dict(ZK,H=11.4,W=9.6,gap=.10,cb=2.8),31,0),'tF':(CK,12,1)}
if __name__=='__main__':
    for nm in(sys.argv[1:] or S):
        k,sd,sh=S[nm];pack(nm,k,grow(k,sd))
        if sh:sheet(nm,k)
