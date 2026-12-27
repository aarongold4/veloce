# Amalfi house fronts with real depth. Runs inside bake_city.py and shares its V / MOD / GREEN lists.
from shapely.geometry import box as _sb
from shapely.ops import unary_union as _uu
AMN={};_AQ=q.copy()
def am_arch(cx,w,y0,ys,seg=8):
    r=w/2;return Polygon([(cx-r,y0),(cx+r,y0),(cx+r,ys)]+[(cx+r*math.cos(math.pi*j/seg),ys+r*math.sin(math.pi*j/seg)) for j in range(1,seg)]+[(cx-r,ys)])
class Front:
    def __init__(s,a,b,nr,base,seed):
        s.a=np.array(a,float);s.L=math.dist(a,b);s.u=(np.array(b,float)-s.a)/s.L;s.n=np.array([nr[0],nr[2]]);s.nr=nr;s.base=base;s.seed=seed
    def P(s,t,e):return s.a+s.u*t+s.n*e
    def V3(s,t,y,e,uv=None):
        p=s.P(t,e);return (float(p[0]),float(y),float(p[1]))+(uv if uv else (.02,(y-s.base)/3.3))
    def tri(s,A,B,C,N,ly):
        nx=s.u*N[0]+s.n*N[2];V.append((A,B,C,(float(nx[0]),float(N[1]),float(nx[1])),ly,s.seed))
    def q4(s,A,B,C,D,N,ly):s.tri(A,B,C,N,ly);s.tri(A,C,D,N,ly)
    # an outline drawn on the wall and pulled out from it, holes included
    def extr(s,poly,e0,e1,ly,metre=False):
        for g in(poly.geoms if hasattr(poly,'geoms') else [poly]):
            if g.is_empty or g.geom_type!='Polygon':continue
            R=[np.array(g.exterior.coords)[:-1]]+[np.array(i.coords)[:-1] for i in g.interiors];A=np.concatenate(R).astype(float)
            uv=(lambda t,y:(float(t),float(y-s.base))) if metre else (lambda t,y:None)
            for f in earcut.triangulate_float64(A,np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1,3):s.tri(*[s.V3(A[m][0],A[m][1],e1,uv(*A[m])) for m in f],(0,0,1),ly)
            for r in R:
                for p,q in zip(r,np.roll(r,-1,0)):
                    dx,dy=q-p;l=math.hypot(dx,dy)
                    if l<.01:continue
                    n=(dy/l,-dx/l);m=(p+q)/2
                    if g.contains(Point(m[0]+n[0]*.01,m[1]+n[1]*.01)):n=(-n[0],-n[1])
                    s.q4(s.V3(p[0],p[1],e0,uv(*p)),s.V3(q[0],q[1],e0,uv(*q)),s.V3(q[0],q[1],e1,uv(*q)),s.V3(p[0],p[1],e1,uv(*p)),(n[0],n[1],0),ly)
    def bx(s,t0,t1,e0,e1,y0,y1,ly=20,metre=False):s.extr(_sb(t0,y0,t1,y1),e0,e1,ly,metre)
    def bm(s,t0,t1,e0,e1,y0,y1,ly=20,m='fs'):
        # a cheaper box: only the faces that can be seen (front, sides, top, bottom)
        if 'f' in m:s.q4(s.V3(t0,y0,e1),s.V3(t1,y0,e1),s.V3(t1,y1,e1),s.V3(t0,y1,e1),(0,0,1),ly)
        if 's' in m:
            for t,n in((t0,-1),(t1,1)):s.q4(s.V3(t,y0,e0),s.V3(t,y0,e1),s.V3(t,y1,e1),s.V3(t,y1,e0),(n,0,0),ly)
        if 't' in m:s.q4(s.V3(t0,y1,e0),s.V3(t1,y1,e0),s.V3(t1,y1,e1),s.V3(t0,y1,e1),(0,1,0),ly)
        if 'b' in m:s.q4(s.V3(t0,y0,e0),s.V3(t1,y0,e0),s.V3(t1,y0,e1),s.V3(t0,y0,e1),(0,-1,0),ly)
    def corbel(s,c,w,e,y,h):
        l=math.hypot(e,h);s.q4(s.V3(c-w,y-h,0),s.V3(c+w,y-h,0),s.V3(c+w,y-.14,e),s.V3(c-w,y-.14,e),(0,-e/l,h/l),20);s.bm(c-w,c+w,e-.01,e,y-.14,y,20,'f')
        for n in(-1,1):s.q4(s.V3(c+w*n,y-h,0),s.V3(c+w*n,y-.14,e),s.V3(c+w*n,y,e),s.V3(c+w*n,y,0),(n,0,0),20)
    def slope(s,t0,t1,e0,y0,e1,y1,ly,k=.25):
        l=math.hypot(e1-e0,y1-y0);ny=(e1-e0)/l;nz=(y0-y1)/l
        s.q4(s.V3(t0,y0,e0,(t0*k,0.)),s.V3(t1,y0,e0,(t1*k,0.)),s.V3(t1,y1,e1,(t1*k,l*k)),s.V3(t0,y1,e1,(t0*k,l*k)),(0,ny,nz),ly)
    def tiles(s,t0,t1,y,dep,drop=.42):
        s.slope(t0,t1,-.05,y,dep,y-drop,21);s.slope(t0,t1,-.05,y-.10,dep-.02,y-drop-.10,20);s.bx(t0,t1,dep-.05,dep,y-drop-.12,y-drop,20)
        for a,n in((t0,-1),(t1,1)):s.tri(s.V3(a,y-.1-drop,0),s.V3(a,y,0),s.V3(a,y-drop,dep),(n,0,0),20)
    def awning(s,t0,t1,y,dep,drop=.55):
        l=math.hypot(dep,drop);s.slope(t0,t1,.04,y,dep,y-drop,108,1.)
        s.q4(s.V3(t0,y-drop,dep,(t0,l)),s.V3(t1,y-drop,dep,(t1,l)),s.V3(t1,y-drop-.2,dep,(t1,l+.2)),s.V3(t0,y-drop-.2,dep,(t0,l+.2)),(0,0,1),108)
        for a,n in((t0,-1),(t1,1)):
            s.tri(s.V3(a,y-drop,.04,(a,0.)),s.V3(a,y,.04,(a,0.)),s.V3(a,y-drop,dep,(a,0.)),(n,0,0),108);s.bx(a-.015,a+.015,.04,dep,y-drop-.02,y-drop+.01,110)
    def rail(s,t0,t1,e,y,kind,ends=True,bw=3.):
        L=t1-t0
        if kind==0: # solid rendered parapet with a coping, sometimes set with majolica
            s.bx(t0,t1,e-.16,e,y,y+.86,22);s.bx(t0-.03,t1+.03,e-.2,e+.05,y+.86,y+.95,20)
            m=max(1,int(round(L/bw)))
            if s.seed%3==0:
                for i in range(m):c=t0+(i+.5)*L/m;s.bx(c-.42,c+.42,e,e+.015,y+.2,y+.68,109,True)
        elif kind==1: # turned balusters between piers
            m=max(1,int(round(L/(bw*.75))));s.bx(t0,t1,e-.18,e,y,y+.14);s.bx(t0-.03,t1+.03,e-.21,e+.03,y+.82,y+.95)
            for i in range(m+1):c=min(t1-.14,max(t0+.14,t0+i*L/m));s.bx(c-.14,c+.14,e-.2,e+.02,y,y+.90)
            c=t0+.36
            while c<t1-.3:
                s.bm(c-.045,c+.045,e-.14,e-.05,y+.14,y+.82);s.bm(c-.07,c+.07,e-.165,e-.025,y+.26,y+.46,20,'fst');c+=.235
        else: # wrought iron
            s.bx(t0,t1,e-.05,e-.01,y+.92,y+.97,110);s.bx(t0,t1,e-.045,e-.015,y+.08,y+.11,110);c=t0
            while c<=t1:s.bm(c-.010,c+.010,e-.03,e-.03,y,y+.94,110,'f');c+=.14
        if ends:
            for c in(t0,t1-.1):s.bx(c,c+.1,0,e-.1,y,y+.88,22 if kind<2 else 110) if kind<2 else [s.bx(c+.03,c+.07,0,e,y+z,y+z+.045,110) for z in(.10,.5,.92)]
    def pergola(s,t0,t1,y,dep,rr,h=2.45,wood=True):
        m=max(1,int(round((t1-t0)/2.9)))
        for i in range(m+1):
            c=min(t1-.14,max(t0+.14,t0+i*(t1-t0)/m));s.bx(c-.13,c+.13,dep-.42,dep-.16,y,y+h,20);s.bx(c-.18,c+.18,dep-.47,dep-.11,y+h-.1,y+h,20)
        s.bx(t0-.2,t1+.2,dep-.36,dep-.22,y+h,y+h+.14,107,True);c=t0
        while c<t1+.02:s.bm(c-.035,c+.035,0,dep+.18,y+h+.14,y+h+.24,107,'sbf');c+=.52 if getattr(s,'near',True) else 1.4
        if rr.random()<.8:
            f0,f1=(0,1) if rr.random()<.45 else rr.choice([(0,.55),(.4,1),(.15,.85)]);w=t1-t0
            for z in(.27,.36,.47):s.slope(t0+w*f0-.2,t0+w*f1+.2,.05,y+h+z,dep+.3,y+h+z-.05,113,1.)
            for e in(dep+.2,dep+.29):s.q4(s.V3(t0+w*f0-.2,y+h+.42,e,(t0+e*9,0.)),s.V3(t0+w*f1+.2,y+h+.42,e,(t1+e*9,0.)),s.V3(t0+w*f1+.2,y+h-.5,e,(t1+e*9,1.)),s.V3(t0+w*f0-.2,y+h-.5,e,(t0+e*9,1.)),(0,0,1),113)
            for _ in range(int(w*(f1-f0)/1.1)):p=s.P(t0+w*rr.uniform(f0,f1),dep-rr.uniform(0,.8));GREEN.append([round(float(p[0]),2),round(y+h+.15,2),round(float(p[1]),2),12])
def am_front(a,b,seed,nr,base,lo,top,nb,nf,d,own,up,skirt,first,last):
    """builds one house front; returns {(bay,floor):(module,offset)} for the openings it moved"""
    F=Front(a,b,nr,base,seed);L=F.L;AO={};rr=random.Random(own*977+int(a[0]*7)+int(a[1]*3));bw=L/max(nb,1)
    yr_=float(ry[int(T.query(F.P(L/2,0))[1])])
    def free(e,y=None):
        lim=HW+(.75 if (y if y is not None else lo)-yr_>4.4 else 1.55);return all(line.distance(Point(*F.P(L*t,e)))>lim and not blocked(*F.P(L*t,e+.15),own) for t in(.04,.5,.96))
    def cv(y):return all(cover(*F.P(L*t,1.),own)<y for t in(.1,.5,.9))
    hit=lambda n:AMN.__setitem__(n,AMN.get(n,0)+1)
    gl=float(np.min(TH([F.P(L*t,.8)[0] for t in(.1,.5,.9)],[F.P(L*t,.8)[1] for t in(.1,.5,.9)])));raised=base-gl
    door=int(seed)%nb if nb>=2 else -1
    if L<4.2 or nb<1 or not free(.12,base+2.5):return {(door,0):(0,0)} if door>=0 and raised>1.3 else AO
    pm=F.P(L/2,0);ds_=np.hypot(*(_AQ-pm).T);nz_=np.where(ds_<230)[0];seen=bool(len(nz_)) and bool((((_AQ[nz_]-pm)@F.n)/ds_[nz_]>.12).any());dd=float(ds_.min())
    if not seen and d<150 and dd<230:return AO
    near=seen and dd<62;F.near=near;st=rr.random();door=int(seed)%nb if nb>=2 else -1;dep=next((e for e in(1.9,1.5,1.15,.95) if free(e,base+2.9)),0);low=dep and free(dep);kind=rr.choice([0,0,1,1,2,2]) if near and dd<34 else 0
    done=False;deco=True
    if dep and nf>=2 and L>5 and cv(base+3.3*(nf-1)-.4):
        y1=base+3.3*(nf-1)
        if st<.20 and L<15 and raised<7 and low and dep>1: # a lower storey that comes forward to carry an arched loggia
            lo_=min(lo,gl-.6);p,q=F.P(0,dep),F.P(L,dep);quad(p,q,lo_,lo_,y1,y1,0,nb,(lo_-base)/3.3,(y1-base)/3.3,22 if d<95 else 25,seed,nr)
            for t,n in((0,-1),(L,1)):quad(F.P(t,0),F.P(t,dep),lo_,lo_,y1,y1,0,.02,(lo_-base)/3.3,(y1-base)/3.3,22,seed,(float(F.u[0]*n),0,float(F.u[1]*n)))
            F.bx(-.06,L+.06,0,dep+.12,y1-.14,y1+.04);m=max(2,int(round(L/2.3)));w=L/m
            wall=_sb(0,y1+.04,L,top-.12)
            for i in range(m):wall=wall.difference(am_arch((i+.5)*w,w-.42,y1+.03,y1+1.75 if w<2.6 else y1+1.5))
            F.extr(wall,dep-.24,dep,22)
            for i in range(m+1):c=min(L-.21,max(.21,i*w));F.bx(c-.25,c+.25,dep-.28,dep+.05,y1+1.62 if w<2.6 else y1+1.38,y1+(1.76 if w<2.6 else 1.52))
            for i in range(m):F.rail(i*w+.21,(i+1)*w-.21,dep-.06,y1+.04,kind,False)
            for t,n in((0,1),(L,-1)):F.bx(min(t,t+n*.2),max(t,t+n*.2),0,dep-.2,y1,top-.12,22)
            F.bx(0,L,0,dep-.2,top-.2,top-.12,20)
            F.tiles(-.3,L+.3,top+.42,dep+.42)
            for i in range(nb):
                for f in range(nf-1):AO[(i,f)]=((14 if f==0 and i==door and raised<1.5 else 0 if (i+f)%4 else 2),dep)
                AO[(i,nf-1)]=(14,0)
            out.setdefault('terr',[]).append([*[round(float(v),2) for v in(F.P(L*rr.uniform(.2,.8),dep-.6)[0],y1+.04,F.P(L*rr.uniform(.2,.8),dep-.6)[1])],math.atan2(nr[0],nr[2])]);done=True;deco=False;hit('loggia')
        elif st<.62: # a terrace the width of the house, on an arcade or on brackets
            f=1 if nf<4 or rr.random()<.7 else 2;y=base+3.3*f;F.bx(-.02,L+.02,0,dep,y-.2,y+.03);F.bx(-.05,L+.05,dep-.06,dep+.05,y-.24,y-.10)
            if f==1 and raised<3.2 and rr.random()<.62 and dep>1.2 and low:
                lo_=min(lo,gl-.6);m=max(2,int(round(L/2.9)));w=L/m;wall=_sb(0,lo_,L,y-.2);r_=min(w-.62,2.4)
                for i in range(m):wall=wall.difference(am_arch((i+.5)*w,r_,lo_-.1,y-.62-r_/2))
                F.extr(wall,dep-.42,dep,22);hit('portico')
                for i in range(m+1):c=min(L-.31,max(.31,i*w));F.bx(c-.35,c+.35,dep-.46,dep+.04,y-.74-r_/2,y-.60-r_/2)
            else:
                for i in range(nb+1):c=min(L-.14,max(.14,i*bw));F.corbel(c,.12,dep*.8,y-.2,.7)
            F.rail(0,L,dep,y+.03,kind,True,bw)
            for i in range(nb):AO[(i,f)]=(14 if (i+seed)%3 or nb<3 else 0,0)
            if f+1<=nf and rr.random()<(.62 if d<130 else .45):F.pergola(0,L,y+.03,dep,rr);hit('pergola');[AO.setdefault((i,f+1),(0,0)) for i in range(nb)]
            elif rr.random()<.55:
                for i in range(nb):F.awning((i+.5)*bw-1.05,(i+.5)*bw+1.05,y+3.05,1.0);AO.setdefault((i,f+1),(0,0))
                hit('awning')
            if near:
                for _ in range(rr.choice([2,3,4,5])):p=F.P(rr.uniform(.4,L-.4),dep-.38);GREEN.append([round(float(p[0]),2),round(y+.05,2),round(float(p[1]),2),12 if rr.random()<.4 else 11])
            p=F.P(L*rr.uniform(.15,.85),dep-.45);out.setdefault('terr',[]).append([round(float(p[0]),2),round(y+.03,2),round(float(p[1]),2),math.atan2(nr[0],nr[2])]);done=True;hit('terrace')
        elif st<.76 and nb>=2: # a bay pushed out over the street on corbels, under its own little roof
            i=rr.randrange(nb);e=min(dep,rr.choice([.8,1.0]));f0=1;t0,t1=i*bw+.12,(i+1)*bw-.12;y0=base+3.3*f0-.1;yt=top-.45
            F.bx(t0,t1,0,e,y0,yt,22);F.bx(t0-.06,t1+.06,0,e+.08,y0-.16,y0);F.tiles(t0-.25,t1+.25,yt+.42,e+.32,.40)
            for c in(t0+.2,(t0+t1)/2,t1-.2):F.corbel(c,.1,e*.85,y0-.16,.6)
            for f in range(f0,nf):
                AO[(i,f)]=(0,e);
                if f>f0:F.bx(t0,t1,e,e+.06,base+3.3*f-.08,base+3.3*f+.08)
            done=True;hit('bay')
    if d<150:
        # openings that kept their place get heads over them; corners, floors and eaves get mouldings
        orn=rr.random();y0=max(base,lo+.3)
        if orn<.42 and near and dd<40:
            for t0,t1,s_ in((0,1,1),(L,-1,-1)):
                y=y0+.02;i=0
                while y+.42<top-.35:w=.46 if i%2 else .30;c=sorted((t0,t0+s_*w));F.bm(c[0],c[1],0,.055,y,y+.40,20,'fst');y+=.44;i+=1
            hit('quoins')
        elif orn<.60 and nb>=2 and not done:
            for i in range(nb+1):c=min(L-.17,max(.17,i*bw));F.bx(c-.17,c+.17,0,.10,y0,top-.3);F.bx(c-.24,c+.24,0,.16,top-.5,top-.3)
            hit('pilasters')
        for f in range(1,nf):
            if not any(k_[1]==f and v_[1]==0 and v_[0]==14 for k_,v_ in AO.items()) and base+3.3*f>y0 and near:F.bx(0,L,0,.085,base+3.3*f-.09,base+3.3*f+.07)
        if near and dd<45 and not skirt and orn<.75 and up==0 and deco:
            m=max(2,int(L/.62))
            for i in range(m):c=(i+.5)*L/m;F.bm(c-.075,c+.075,0,.24,top-.50,top-.24,20,'fsb')
        hd=rr.random()
        if near and hd<.72:
            for i in range(nb):
                for f in range(nf):
                    y=base+3.3*f;o=AO.get((i,f),(0,0))
                    if y<lo+.6 or o[0]==14 or (i==door and f==0) or cover(*F.P((i+.5)*bw,.25),own)>y+.5 or any(k_[1]==f and v_==(14,0) for k_,v_ in AO.items()):continue
                    c=(i+.5)*bw;e=o[1];z=(i+f)%2
                    if hd<.26:F.bx(c-.82,c+.82,e,e+.24,y+2.80,y+2.89);[F.bm(q_-.06,q_+.06,e,e+.18,y+2.62,y+2.80) for q_ in(c-.66,c+.66)]
                    elif hd<.44:F.extr(Polygon([(c-.85,y+2.76),(c+.85,y+2.76),(c+.85,y+2.84),(c,y+3.14),(c-.85,y+2.84)]),e,e+.20,20)
                    elif hd<.60 and bw>2.5:F.tiles(c-1.05,c+1.05,y+3.06,e+.55,.24) if (i,f+1) not in AO else None
                    elif f>=1 and (i*3+f+seed)%3!=1 and free(e+.9,y+2.4) and (i,f+1) not in AO:F.awning(c-1.05,c+1.05,y+3.02,e+1.0)
    if raised>2.4 and d<150:
        F.bx(-.02,L+.02,0,.16,base-.30,base-.04)
        H=raised;run=H/.18*.265+1.5
        if near and run<L-.6 and H>1.6 and free(1.5) and rr.random()<.8: # stone steps climbing the terrace wall to the front door
            n_=max(3,int(round(H/.18)));dr=1 if rr.random()<.5 else -1;t0=(L-run)/2 if rr.random()<.5 else .3;X=lambda t:(t if dr>0 else L-t)
            lo_=min(lo,gl-.8);pt=[(t0,lo_),(t0,gl)]
            for j in range(n_):t=t0+j*.265;y=gl+(j+1)*H/n_;pt+=[(t,y),(t+.265,y)]
            te=t0+n_*.265+1.5;pt+=[(te,base),(te,lo_)];pg_=Polygon([(X(t),y) for t,y in pt]).buffer(0)
            F.base=base+3.3*4 if False else base;F.extr(pg_,0,1.25,22)
            F.extr(Polygon([(X(t),y) for t,y in((t0,gl-.4),(t0,gl+1.0),(t0+n_*.265,base+.95),(te,base+.95),(te,base-.1),(t0+n_*.265,base-.1))]).buffer(0),1.25,1.45,22)
            F.extr(Polygon([(X(t),y) for t,y in((t0-.04,gl+1.0),(t0-.04,gl+1.1),(t0+n_*.265,base+1.05),(te+.04,base+1.05),(te+.04,base+.95),(t0+n_*.265,base+.95))]).buffer(0),1.2,1.5,20)
            i=min(nb-1,max(0,int(X(te-.75)/bw)));
            if (i,0) not in AO:AO[(i,0)]=(14,0)
            if door>=0 and door!=i:AO.setdefault((door,0),(0,0))
            hit('stairs')
        elif near and free(1.0): # leaning buttresses between the arches
            for i in range(nb+1):
                if 0<i<nb and (i+seed)%2:continue
                c=min(L-.36,max(.36,i*bw));yb=min(lo,gl-.6);yt=base-.5;e=min(next(z for z in(1.0,.65,.3) if free(z)),.18*(yt-yb)+.2)
                F.q4(F.V3(c-.36,yb,e),F.V3(c+.36,yb,e),F.V3(c+.36,yt,.16),F.V3(c-.36,yt,.16),(0,.0,1),22)
                for t,n in((c-.36,-1),(c+.36,1)):F.q4(F.V3(t,yb,0),F.V3(t,yb,e),F.V3(t,yt,.16),F.V3(t,yt,0),(n,0,0),22)
            hit('buttress')
    # walls with no arches painted on them get something to look at: arcades, cellar doors, shrines, barred openings
    if near and raised>2.6 and dd<48 and (int(seed)*37)%101>=40 and all(line.distance(Point(*F.P(L*t,.3)))>HW+.5 for t in(.04,.5,.96)):
        yb=min(lo,gl-.6);z=rr.random();mid=gl+raised*.52
        if z<.36 and L>5: # a blind arcade in dressed stone
            m=max(2,int(round(L/3.1)));w=L/m;ys=max(gl+1.2,base-.75-(w-.7)/2);wl=_sb(0,yb,L,base-.32)
            for i in range(m):wl=wl.difference(am_arch((i+.5)*w,w-.72,yb-.1,ys))
            F.extr(wl,0,.26,22);hit('blind arcade')
            for i in range(m+1):c=min(L-.42,max(.42,i*w));F.bm(c-.40,c+.40,.26,.34,ys-.10,ys+.06,22,'ftsb')
        else:
            for y in np.arange(gl+1.5,base-.7,2.1): # courses of dressed stone, with clay pipes to drain the terrace behind
                F.bm(0,L,0,.07,y,y+.17,22,'ftb')
                for i in range(int(L/2.4)):c=(i+.5+rr.uniform(-.2,.2))*2.4;F.bm(c-.06,c+.06,0,.17,y-.42,y-.31,21,'fstb') if c<L-.2 else None
            c=rr.uniform(.3,.7)*L
            if z<.62 and dd>9.5: # cellar or boathouse door
                w=min(2.3,L*.5);yd=gl+.15;h=min(2.5,raised-.9);F.extr(am_arch(c,w+.5,yd,yd+h-w/2).difference(am_arch(c,w,yd-.1,yd+h-w/2)),0,.16,20);F.extr(am_arch(c,w,yd,yd+h-w/2),0,.05,107,True)
                for x in np.arange(c-w/2+.2,c+w/2-.05,.24):F.bm(x-.012,x+.012,.05,.062,yd,yd+h-w*.42,110,'f')
                F.bm(c-w/2,c+w/2,.05,.075,yd+.55,yd+.62,110,'f');F.bm(c-w/2,c+w/2,.05,.075,yd+1.5,yd+1.57,110,'f');hit('cellar door')
            elif z<.82: # wayside shrine under a little roof
                y=mid;F.extr(am_arch(c,1.5,y,y+1.35).difference(am_arch(c,1.1,y+.15,y+1.35)),0,.18,20);F.extr(am_arch(c,1.1,y+.15,y+1.35),0,.03,109,True);F.bm(c-.85,c+.85,0,.30,y-.12,y+.02,20,'fstb');F.tiles(c-1.05,c+1.05,y+2.45,.55,.26);hit('shrine')
                for d_ in(-.5,.5):p=F.P(c+d_,.2);GREEN.append([round(float(p[0]),2),round(y+.02,2),round(float(p[1]),2),11])
            else: # barred openings that air the cellars
                for i in range(max(1,int(L/2.9))):
                    x=(i+.5)*L/max(1,int(L/2.9));F.extr(_sb(x-.56,mid-.49,x+.56,mid+.49).difference(_sb(x-.40,mid-.33,x+.40,mid+.33)),0,.18,20);F.bm(x-.40,x+.40,0,.05,mid-.33,mid+.33,110,'f')
                    for q_ in range(5):F.bm(x-.34+q_*.17-.014,x-.34+q_*.17+.014,.10,.14,mid-.36,mid+.36,21,'fs')
                hit('barred windows')
    if near and raised>2.6 and dd<45 and rr.random()<.36: # bougainvillea hanging down the terrace wall
        for _ in range(1 if L<8 else 2):
            w=rr.uniform(1.8,min(5.5,L*.6));t0=rr.uniform(0,L-w);h=rr.uniform(.45,.95)*min(raised,6.5)
            ty_=12;y_=base-.75
            while y_>base-.3-h:
                f_=(base-y_)/h;c=t0+w*(.12*f_);
                while c<t0+w*(1-.35*f_):
                    if rr.random()<1.05-.55*f_:p=F.P(c+rr.uniform(-.2,.2),.12);GREEN.append([round(float(p[0]),2),round(y_+rr.uniform(-.2,.2),2),round(float(p[1]),2),ty_])
                    c+=.85
                y_-=.75
        hit('ivy')
    # a front door needs ground, or steps, in front of it; otherwise it becomes a balcony or a window
    if door>=0 and raised>1.3 and (door,0) not in AO:AO[(door,0)]=(1 if free(.9,base+.1) else 0,0)
    return AO
def am_roof(pg,base,top,seed,own,d,area):
    """flat roofs along this coast: lime-washed vaults and domes, vine terraces, washing"""
    rr=random.Random(own*41+9);in_=pg.buffer(-.9)
    if in_.is_empty:return
    if in_.geom_type!='Polygon':in_=max(in_.geoms,key=lambda g:g.area)
    mr=in_.minimum_rotated_rectangle
    if mr.geom_type!='Polygon':return
    mc=np.array(mr.exterior.coords)[:4]
    if math.dist(mc[0],mc[1])<math.dist(mc[1],mc[2]):mc=np.roll(mc,-1,0)
    l1,l2=math.dist(mc[0],mc[1]),math.dist(mc[1],mc[2]);c=mc.mean(0);x=(mc[1]-mc[0])/l1;z=(mc[2]-mc[1])/l2;W=lambda u,v:c+x*u+z*v;rt=top-.7 if top-base>6 else top;fill=in_.area/max(1e-3,l1*l2);z_=rr.random()
    def surf(fn,nu,nv,ly=20):
        G=[[fn(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)]
        for i in range(nu):
            for j in range(nv):
                for T3 in((G[i][j],G[i+1][j],G[i+1][j+1]),(G[i][j],G[i+1][j+1],G[i][j+1])):
                    A=[np.array(p) for p in T3];n=np.cross(A[1]-A[0],A[2]-A[0]);q=np.linalg.norm(n)
                    if q<1e-6:continue
                    n/=q;n=n if n[1]>=0 else -n;V.append(tuple((float(p[0]),float(p[1]),float(p[2]),.02,.6) for p in T3)+(tuple(float(v) for v in n),ly,seed))
    if fill>.8 and l2>2.6 and l1<26 and z_<.50: # side-by-side barrel vaults
        m=max(1,int(round(l1/3.4)));w=l1/m
        for i in range(m):
            u0=-l1/2+i*w+.06;ww=w-.12;hh=ww*.30
            surf(lambda a,b:(lambda p:(p[0],rt+.15+hh*math.sin(math.pi*a),p[1]))(W(u0+ww*(.5-.5*math.cos(math.pi*a)),-l2/2+l2*b)),8,1)
            for s_ in(-1,1):
                P_=[W(u0+ww*(.5-.5*math.cos(math.pi*a/8)),s_*l2/2) for a in range(9)];Y_=[rt+.15+hh*math.sin(math.pi*a/8) for a in range(9)]
                for a in range(8):V.append(((P_[0][0],rt,P_[0][1],.02,.5),(P_[a][0],Y_[a],P_[a][1],.02,.5),(P_[a+1][0],Y_[a+1],P_[a+1][1],.02,.5),(float(z[0]*s_),0,float(z[1]*s_)),20,seed))
        AMN['vaults']=AMN.get('vaults',0)+1
    elif z_<.68 and l2>3.6: # a shallow dome on a low drum
        r=min(l2*.42,3.);y=rt+.55;surf(lambda a,b:(lambda q,t:(c[0]+r*math.sin(t)*math.cos(q),y+r*.52*math.cos(t),c[1]+r*math.sin(t)*math.sin(q)))(6.28318*a,1.5708*b),16,5)
        for a in range(16):
            q0,q1=6.28318*a/16,6.28318*(a+1)/16;quad((c[0]+r*1.05*math.cos(q0),c[1]+r*1.05*math.sin(q0)),(c[0]+r*1.05*math.cos(q1),c[1]+r*1.05*math.sin(q1)),rt,rt,y+.06,y+.06,.02,.02,.5,.7,20,seed,(math.cos((q0+q1)/2),0,math.sin((q0+q1)/2)))
        AMN['domes']=AMN.get('domes',0)+1
    elif l2>3.4 and l1>4.4: # a vine terrace on the roof
        lw=min(l1*.8,7.);nr=(float(z[0]),0,float(z[1]));F=Front(W(-lw/2,-min(l2,3.4)/2),W(lw/2,-min(l2,3.4)/2),nr,rt,seed);dp=min(l2,3.2);F.pergola(0,lw,rt,dp,rr,2.35)
        for t in(.14,lw-.14):F.bx(t-.13,t+.13,.0,.26,rt,rt+2.35)
        F.bx(-.2,lw+.2,.06,.2,rt+2.35,rt+2.49,107,True);AMN['roof pergola']=AMN.get('roof pergola',0)+1
