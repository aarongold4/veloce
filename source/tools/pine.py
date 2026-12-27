# umbrella pines (Pinus pinea): leaning trunk, ribs that fork up into a flat crown built from needle tufts
import numpy as np,struct,cv2,math
O='/home/claude/veloce/a/'
g=np.random.default_rng(11)
# ---- needle tufts, drawn needle by needle: 2x2 sheet
S=512;SS=3;sheet=np.zeros((S*2,S*2,4),np.float32)
for k in range(4):
    r=np.random.default_rng(20+k);W=S*SS;im=np.zeros((W,W,3),np.uint8);al=np.zeros((W,W),np.uint8)
    def stroke(p,q,c,w):cv2.line(im,tuple(int(v*16) for v in p),tuple(int(v*16) for v in q),c,w,cv2.LINE_AA,4);cv2.line(al,tuple(int(v*16) for v in p),tuple(int(v*16) for v in q),255,w,cv2.LINE_AA,4)
    tw=[((W*.5,W*.99),(W*.5+r.normal(0,W*.03),W*.50))]
    for j in range(8):
        a=(-1)**j*r.uniform(.45,1.15);t=r.uniform(.12,.95);p0=np.array(tw[0][0])*(1-t)+np.array(tw[0][1])*t;L=W*r.uniform(.20,.36);tw.append((tuple(p0),(p0[0]+math.sin(a)*L,p0[1]-math.cos(a)*L)))
    for p,q in tw:stroke(p,q,(38,62,84),9)
    # each twig ends in a brush of long paired needles; older needles run back along it
    N=[]
    for p,q in tw:
        p=np.array(p);q=np.array(q);d=(q-p)/np.linalg.norm(q-p);L=np.linalg.norm(q-p);ba=math.atan2(d[1],d[0])
        for i in range(300):
            t=1-abs(r.normal(0,.30));
            if t<.15:continue
            a=ba+r.normal(0,.62)*(1.25 if t>.9 else 1.);ln=W*r.uniform(.12,.20);b=p+(q-p)*t;N.append((r.random()*.7+t*.3,b,b+ln*np.array([math.cos(a),math.sin(a)]),t))
    N.sort(key=lambda n:n[0])
    for z,b,e,t in N:
        v=.42+.70*z+r.normal(0,.07);c=np.array([46,104,84])*v if r.random()<.75 else np.array([58,122,112])*v
        m=(b+e)/2+r.normal(0,W*.006,2);stroke(b,m,tuple(float(x) for x in c),6);stroke(m,e,tuple(float(x) for x in c*1.12),5)
    a=cv2.resize(al.astype(np.float32)/255,(S,S),interpolation=cv2.INTER_AREA);c=cv2.resize(im.astype(np.float32)*(al[...,None]/255.),(S,S),interpolation=cv2.INTER_AREA)/np.maximum(a,.02)[...,None]
    o=c.copy();w=(a>.1).astype(np.float32)
    for sg in(2,8,30,90):
        bw=cv2.GaussianBlur(w,(0,0),sg);b=cv2.GaussianBlur(o*w[...,None],(0,0),sg)/np.maximum(bw,1e-5)[...,None];f=(w<.5)&(bw>1e-4);o[f]=b[f];w[f]=1
    y,x=divmod(k,2);sheet[y*S:y*S+S,x*S:x*S+S]=np.dstack([o,np.clip(a*1.5,0,1)*255])
cv2.imwrite(O+'t/pN_s.webp',sheet.clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,88])
def build(name,seed,H,Rx,Rz,fork,lean,ribs,nt):
    g=np.random.default_rng(seed);V=[];Nn=[];U=[];C=[];M=[];F=[]
    def tube(P,R,m,c0):
        P=np.array(P,float);n=len(P);o=len(V);s=0
        for i in range(n):
            d=P[min(i+1,n-1)]-P[max(i-1,0)];d/=np.linalg.norm(d);x=np.cross(d,[.3,.1,1.]);x/=np.linalg.norm(x);z=np.cross(x,d);s+=np.linalg.norm(P[i]-P[max(i-1,0)])
            for j in range(m+1):a=j/m*2*math.pi;v=x*math.cos(a)+z*math.sin(a);V.append(P[i]+v*R[i]);Nn.append(v);U.append((j/m*max(1,round(R[0]*6.28/1.1)),s/1.3));C.append(c0);M.append(0)
        for i in range(n-1):
            for j in range(m):a=o+i*(m+1)+j;F.extend([(a,a+m+1,a+1),(a+1,a+m+1,a+m+2)])
    hf=H*fork;ph=g.uniform(0,6.28);ax=lambda y:np.array([lean*(y/H)**1.4*H+.22*math.sin(y*.55+ph),y,.18*math.sin(y*.47+ph*2)])
    ys=np.linspace(-.3,hf,9);tube([ax(max(y,0))+[0,min(y,0),0] for y in ys],[(.34+.22*math.exp(-max(y,0)*2.2)-.012*max(y,0)) for y in ys],10,170/170*.95)
    cen=ax(hf);cx,cz=cen[0]+lean*H*.22,cen[2]
    per=[g.uniform(.80,1.12) for _ in range(9)];edge=lambda a:np.interp((a%6.2832)/6.2832*9,range(10),per+per[:1])
    dome=lambda r:H-.35-(H*.17)*r**2.3
    tips=[]
    for b in range(ribs):
        a=b/ribs*6.283+g.normal(0,.22);e=edge(a);r1=g.uniform(.42,.62) if b%3 else .16
        q=np.array([cx+math.cos(a)*Rx*e*r1,dome(r1)-1.15,cz+math.sin(a)*Rz*e*r1]);st=ax(hf*g.uniform(.86,1.0));m1=st*.5+q*.5+[0,-.35-.5*r1,0]
        pts=[(1-t)**2*st+2*t*(1-t)*m1+t*t*q for t in np.linspace(0,1,6)];rr=.17*g.uniform(.8,1.1);tube(pts,np.linspace(rr,rr*.45,6),6,.8)
        for c in range(5):
            aa=a+(c-2)*6.283/ribs*.42+g.normal(0,.12);r2=g.uniform(.55,.97) if b%3 else g.uniform(.1,.5);e2=edge(aa);w=np.array([cx+math.cos(aa)*Rx*e2*r2,dome(r2)-.35,cz+math.sin(aa)*Rz*e2*r2]);s0=pts[int(g.integers(2,6))]
            tube([s0,(s0+w)/2+[0,-.18,0],w],[rr*.42,rr*.30,rr*.14],4,.66)
    # tufts: even over the crown, gathered into a few heads with gaps of sky between them
    P=[];hd=[(math.sqrt(g.random())*.93,g.uniform(0,6.283)) for _ in range(13)];hd=[(cx+math.cos(a)*Rx*edge(a)*r,cz+math.sin(a)*Rz*edge(a)*r,g.uniform(1.1,1.7)*Rx/4.6,g.uniform(-.25,.45)) for r,a in hd]
    tries=0
    while len(P)<nt and tries<60000:
        tries+=1;r=math.sqrt(g.random());a=g.uniform(0,6.283);x=cx+math.cos(a)*Rx*edge(a)*r;z=cz+math.sin(a)*Rz*edge(a)*r
        lift=max((up*max(0,1-((x-hx)**2+(z-hz)**2)/(hr*hr)) for hx,hz,hr,up in hd),default=0);inh=any((x-hx)**2+(z-hz)**2<hr*hr for hx,hz,hr,_ in hd)
        if not inh and g.random()<.80:continue
        y=dome(r)+lift+g.normal(0,.08);p=np.array([x,y,z])
        if g.random()<.30:p[1]-=g.uniform(.4,1.0)*(1-.5*r)
        if any(((p-q[0])**2).sum()<.17*(Rx/4.6)**2 for q in P):continue
        P.append((p,r,a))
    ymax=max(p[1] for p,_,_ in P)
    for p,r,a in P:
        out=np.array([math.cos(a)*r*.9,1.0,math.sin(a)*r*.9]);out/=np.linalg.norm(out);depth=np.clip((dome(r)+.25-p[1])/1.2,0,1);sz=g.uniform(.95,1.35)*(Rx/4.6)**.5
        for c in range(7):
            th=c/7*6.283+g.uniform(0,.8);sp=g.uniform(.35,1.15) if c else .05
            x=np.cross(out,[.2,.1,1.]);x/=np.linalg.norm(x);z=np.cross(x,out);d=out*math.cos(sp)+(x*math.cos(th)+z*math.sin(th))*math.sin(sp);s=np.cross(d,g.normal(0,1,3));s/=np.linalg.norm(s)
            L=sz*g.uniform(.8,1.1);w=L*.52;b0=p-d*L*.25;k=int(g.integers(4));u0,v0=(k%2)*.5+.012,(1-k//2)*.5+.006
            o=len(V)
            for (i,j) in((-1,0),(1,0),(1,1),(-1,1)):
                v=b0+s*w*i+d*L*j;V.append(v);nn=out*.75+(v-(p-out*.45))*.9;nn/=np.linalg.norm(nn);Nn.append(nn);U.append((u0+.476*(i*.5+.5),v0+.488*j));C.append(np.clip((.60+.42*j+.10*nn[1])*(1-.50*depth)*g.uniform(.92,1.08),.2,1.45));M.append(1)
            F.extend([(o,o+1,o+2),(o,o+2,o+3)])
    V=np.array(V);n=len(V);q=np.zeros(n,np.dtype([('p','<i2',3),('c','u1'),('m','u1'),('n','i1',4),('u','<i2',2)]));q['p']=np.round(V*1000);q['c']=np.round(np.clip(np.array(C)*170,0,255));q['m']=M;q['n'][:,:3]=np.round(np.array(Nn)*127);q['u']=np.round(np.array(U)*512)
    F=np.array(F);open(O+f'm/tree_{name}.bin','wb').write(struct.pack('<II',n,F.size)+q.tobytes()+F.astype('<u2').tobytes());print(name,n,'verts',len(F),'tris',V.min(0).round(1),V.max(0).round(1),'tufts',len(P))
build('pA',5,12.6,5.4,4.9,.56,.05,9,190)
build('pB',9,10.4,4.5,5.6,.50,-.12,8,165)
build('pC',21,14.2,4.6,4.3,.63,.02,8,160)
