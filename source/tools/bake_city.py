import sys,io,pickle,urllib.request,random,cv2;from geo import *;from PIL import Image
from scipy.ndimage import gaussian_filter1d,gaussian_filter,map_coordinates,distance_transform_edt as edt
from scipy.spatial import cKDTree;import mapbox_earcut as earcut;from shapely.geometry import Polygon,LineString,Point;from shapely.ops import polygonize,unary_union
k=sys.argv[1];P=proj(k);els=load(k);rng=random.Random(7);loop=k!='ama'
# ---- route
r=[tuple(p) for p in json.load(open(f'route_{k}.json'))];o=[r[0]]
for p in r[1:]:
    if math.dist(p,o[-1])>.5:o.append(p)
r=np.array(o)
def resample(r,st,closed=False):
    if closed:r=np.vstack([r,r[:1]])
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(r,axis=0).T))];n=max(2,int(round(d[-1]/st)));s=np.linspace(0,d[-1],n+1)
    q=np.stack([np.interp(s,d,r[:,0]),np.interp(s,d,r[:,1])],1);return q[:-1] if closed else q
q=resample(r,2,False)
# cut local detours: path that returns within 22 m after 40-420 m
i=0
while i<len(q):
    j=min(len(q)-1,i+210)
    c=[t for t in range(i+20,j) if np.hypot(*(q[t]-q[i]))<(24 if k!='ama' else 3) and (t-i)*2>np.hypot(*(q[t]-q[i]))*2.2]
    if c and k!='ama':q=np.vstack([q[:i+1],q[c[-1]:]])
    i+=1
q=resample(q,2,loop);md='wrap' if loop else 'nearest';sg={'tyo':6.5,'tlv':7.5,'ama':3.4}[k]
q=gaussian_filter1d(q,sg,axis=0,mode=md);q=resample(q,2,loop);q=gaussian_filter1d(q,2,axis=0,mode=md);q=resample(q,2,loop)
q=q[::-1].copy() if k=='tyo' else q
if k=='tyo':q=np.roll(q,-595,axis=0)
n=len(q);HW={'tyo':7.6,'tlv':6.6,'ama':5.2}[k]
tan=np.roll(q,-1,0)-np.roll(q,1,0)
if not loop:tan[0]=q[1]-q[0];tan[-1]=q[-1]-q[-2]
tan/=np.hypot(*tan.T)[:,None];ang=np.unwrap(np.arctan2(tan[:,1],tan[:,0]));cur=np.gradient(ang)/2;print(k,'len',n*2,'min radius',1/np.abs(cur).max())
T=cKDTree(q);line=LineString(np.vstack([q,q[:1]]) if loop else q);cor=line.buffer(HW+2.2)
# ---- DEM
z=14
def tilexy(la,lo):
    N=2**z;return (lo+180)/360*N,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N
inv=lambda x,y:(CFG[k]['o'][0]-y/110950,CFG[k]['o'][1]+x/(111320*math.cos(math.radians(CFG[k]['o'][0]))*1.0009))
pad=2600 if k=='ama' else 500
x0,y0=q.min(0)-pad;x1,y1=q.max(0)+pad
def dem():
    a=tilexy(*inv(x0,y0));b=tilexy(*inv(x1,y1));tx0,ty0,tx1,ty1=int(a[0]),int(a[1]),int(b[0]),int(b[1]);I=np.zeros(((ty1-ty0+1)*256,(tx1-tx0+1)*256))
    for X in range(tx0,tx1+1):
        for Y in range(ty0,ty1+1):
            im=np.asarray(Image.open(io.BytesIO(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{X}/{Y}.png').read())).convert('RGB')).astype(float)
            I[(Y-ty0)*256:(Y-ty0+1)*256,(X-tx0)*256:(X-tx0+1)*256]=im[...,0]*256+im[...,1]+im[...,2]/256-32768
    def f(x,y):
        x,y=np.asarray(x,float),np.asarray(y,float);la=CFG[k]['o'][0]-y/110950;lo=CFG[k]['o'][1]+x/(111320*math.cos(math.radians(CFG[k]['o'][0]))*1.0009)
        N=2**z;px=((lo+180)/360*N-tx0)*256-.5;py=((1-np.arcsinh(np.tan(np.radians(la)))/math.pi)/2*N-ty0)*256-.5
        return map_coordinates(I,[py,px],order=1,mode='nearest')
    return f
D=dem() if k=='ama' else None
if k=='ama':
    ry=D(q[:,0],q[:,1]);print('route elev',ry.min(),ry.max());ry=np.maximum(gaussian_filter1d(ry,38,mode='nearest'),7)
else:ry=np.zeros(n)
if k=='tlv':ry=1.6*np.sin(np.arange(n)/n*2*np.pi*3)+.9*np.sin(np.arange(n)/n*2*np.pi*7+1);ry-=ry.min()
out=dict(k=k,loop=loop,step=2,hw=HW,pts=[[round(a,2),round(h,2),round(b,2)] for (a,b),h in zip(q,ry)])
# ---- polygons
def geom(e):
    if e['type']=='way' and 'geometry' in e:
        g=[P(p['lat'],p['lon']) for p in e['geometry']];return [g] if len(g)>3 else []
    if e['type']=='relation':
        L=[LineString([P(p['lat'],p['lon']) for p in m['geometry']]) for m in e['members'] if m.get('role')=='outer' and 'geometry' in m and len(m['geometry'])>1];return [list(a.exterior.coords) for a in polygonize(L)]
    return []
B=[]
for e in els:
    t=e.get('tags',{})
    if 'building' not in t or t['building'] in('roof','no') :continue
    for g in geom(e):
        pg=Polygon(g).buffer(0)
        if pg.is_empty or pg.geom_type!='Polygon' or pg.area<14:continue
        B.append((pg,t))
print('buildings',len(B))
# ---- ground class SDF map (1 m/px)
gx0,gy0=np.floor(q.min(0)-420);gx1,gy1=np.ceil(q.max(0)+420);res=1.
if k=='ama':gx0,gy0,gx1,gy1=np.floor(x0),np.floor(y0),np.ceil(x1),np.ceil(y1);res=2.5
W,H=int((gx1-gx0)/res),int((gy1-gy0)/res);print('map',W,H);px=lambda g:np.round((np.asarray(g)[:,:2]-[gx0,gy0])/res*8).astype(np.int32)
def fill(polys):
    m=np.zeros((H,W),np.uint8)
    for g in polys:cv2.fillPoly(m,[px(g)],255,lineType=cv2.LINE_8,shift=3)
    return m
RW={'motorway':18,'trunk':16,'primary':14,'secondary':11,'tertiary':9,'unclassified':7,'residential':6.5,'living_street':5,'service':4,'trunk_link':7,'primary_link':7,'secondary_link':7,'tertiary_link':6,'pedestrian':0}
road=np.zeros((H,W),np.uint8)
for e in els:
    t=e.get('tags',{});w=RW.get(t.get('highway'),0)
    if e['type']=='way' and w and t.get('tunnel')!='yes' and not (k=='tyo' and t.get('highway')=='motorway'):
        ln=t.get('lanes');w=max(w,int(ln)*3.2 if ln and ln.isdigit() else 0);cv2.polylines(road,[px([P(p['lat'],p['lon']) for p in e['geometry']])],False,255,max(1,int(round(w/res))),shift=3)
cv2.polylines(road,[px(q)],loop,255,int(round((HW*2+1)/res)),shift=3)
gr=[];sand=[]
for e in els:
    t=e.get('tags',{})
    if t.get('leisure') in('park','garden','pitch','golf_course') or t.get('landuse') in('grass','forest','cemetery','recreation_ground') or t.get('natural') in('wood','scrub','grassland'):gr+=geom(e)
    if t.get('natural') in('beach','sand'):sand+=geom(e)
gm=fill(gr);sm=fill(sand)
# sea: land/sea by coastline (land on left of way direction)
sea=np.zeros((H,W),np.uint8);cl=[[P(p['lat'],p['lon']) for p in e['geometry']] for e in els if e['type']=='way' and e.get('tags',{}).get('natural')=='coastline']
if cl:
    big=[];pts=[];nr=[]
    for c in cl:
        c=np.array(c);s=resample(c,3)if len(c)>1 else c;tg=np.gradient(s,axis=0);pts.append(s);nr.append(np.stack([tg[:,1],-tg[:,0]],1)) # left normal in (x,south) frame: east->north(-y)
    pts=np.vstack(pts);nr=np.vstack(nr);CT=cKDTree(pts);yy,xx=np.mgrid[0:H:4,0:W:4];g=np.stack([xx.ravel()*res+gx0,yy.ravel()*res+gy0],1);d,ii=CT.query(g);side=((g-pts[ii])*nr[ii]).sum(1);s4=np.where(side<0,d,-d).reshape(yy.shape);seaD=cv2.resize(s4.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR);sea=(seaD>0).astype(np.uint8)*255
    print('sea frac',sea.mean()/255,'route on sea?',seaD[((q[:,1]-gy0)/res).astype(int),((q[:,0]-gx0)/res).astype(int)].max())
def sdf(m,R=8.):
    a=m>127
    if not a.any():return np.zeros((H,W),np.uint8)
    d=(edt(a)-edt(~a))*res;return np.clip(127.5+d/R*127.5,0,255).astype(np.uint8)
gm[road>0]=0;sm[sea>0]=0
G4=np.dstack([sdf(road),sdf(gm),sdf(sm,24.),sdf(sea,24.)])
Image.fromarray(G4[...,:3]).save(f'{k}_ground.png');Image.fromarray(G4[...,3]).save(f'{k}_sea.png')
Image.fromarray(np.vstack([G4[...,:3],np.dstack([G4[...,3]]*3)])).save(f'{k}_g.webp',quality=90)
out['ground']=dict(x0=float(gx0),y0=float(gy0),w=W,h=H,res=res)
sample=lambda m,x,y:m[np.clip(((np.asarray(y)-gy0)/res).astype(int),0,H-1),np.clip(((np.asarray(x)-gx0)/res).astype(int),0,W-1)]
# ---- terrain (Amalfi)
if k=='ama':
    from numpy.random import default_rng
    ss=np.zeros(n)
    for i in range(n):
        pr=lambda o:float(sample(seaD,q[i,0]-tan[i,1]*o,q[i,1]+tan[i,0]*o))
        ss[i]=sum(pr(o)-pr(-o) for o in(15,40,80,140))
    ss=np.where(ss>=0,1.,-1.)
    from scipy.ndimage import uniform_filter1d
    for _ in range(3):ss=np.where(uniform_filter1d(ss,51,mode='nearest')>=0,1.,-1.)
    ssm=gaussian_filter1d(ss,6,mode='nearest');out['side']=[int(v) for v in ss]
    def noise(X,Y):
        return (np.sin(X*.061+Y*.043)*np.sin(Y*.071-X*.029)+.6*np.sin(X*.17+1.3+.8*np.sin(Y*.05))*np.sin(Y*.19)+.4*np.abs(np.sin(X*.33+Y*.1))*np.abs(np.sin(Y*.29-X*.12))+.22*np.sin(X*.83)*np.sin(Y*.71+X*.31))
    def carve(X,Y):
        X=np.asarray(X,float);Y=np.asarray(Y,float);h=D(X,Y);sd=sample(seaD,X,Y)
        h=np.where(sd>0,-np.minimum(sd*.5,14),np.maximum(h,np.minimum(-sd*1.6,9)))
        d,i=T.query(np.stack([X,Y],-1).reshape(-1,2));d=d.reshape(X.shape);i=i.reshape(X.shape)
        e=6.;sl=np.hypot(D(X+e,Y)-D(X-e,Y),D(X,Y+e)-D(X,Y-e))/(2*e);R=ry[i]
        lat=(X-q[i,0])*-tan[i,1]+(Y-q[i,1])*tan[i,0];seaw=lat*ss[i]>0
        e0=HW+3.9;x=np.maximum(d-e0,0);N=noise(X,Y)
        h=h+N*np.clip(sl-.28,0,1)*9*np.clip((d-HW-2)/16,0,1)*(sd<-3)
        # mountain side: a rock cut that leans back in steps; sea side: falls away so the view stays open
        x5=np.maximum(x-3.6,0);cut=R+.9+x*.12+x5*2.7+N*np.clip(x5/5,0,1)*2.2;h_m=np.minimum(np.maximum(h,R+.7+x*.3),cut)
        h_s=np.where(x<70,np.minimum(h,R-.9-x*.55+N*np.clip(x/6,0,1)*1.6),np.minimum(h,R+2+(x-70)*.6));h_s=np.maximum(h_s,np.where(sd>0,-14,R-1.2-x*3.4))
        h2=np.where(seaw,h_s,h_m);bl=np.clip((d-e0)/1.4,0,1);h2=np.where(sd>0,np.minimum(h2,h),h2)
        return np.where(d<e0,R-.14,R-.14+(h2-R+.14)*np.where(bl>0,.35+.65*bl,0)),d
    chunks=[]
    def node(cx,cy,cs):
        dx=max(cx-q[:,0].max(),0);c=[cx+cs/2,cy+cs/2];dd=T.query(c)[0]
        if dd-cs*.71>2500:return
        if cs>64 and dd<cs*1.05:
            for a_ in(0,cs/2):
                for b_ in(0,cs/2):node(cx+a_,cy+b_,cs/2)
            return
        g_=np.linspace(0,cs,5);A_,B_=np.meshgrid(cx+g_,cy+g_)
        if sample(seaD,A_,B_).min()>34:return
        m=33;X,Y=np.meshgrid(cx+np.linspace(0,cs,m),cy+np.linspace(0,cs,m));h,d=carve(X,Y);chunks.append((cx,cy,cs/32,m,h.astype(np.float32)))
    for cx in np.arange(math.floor(x0/1024)*1024,x1,1024):
        for cy in np.arange(math.floor(y0/1024)*1024,y1,1024):node(cx,cy,1024)
    print('terrain chunks',len(chunks),'verts',sum(c[3]**2 for c in chunks));pickle.dump(chunks,open('ama_terr.pkl','wb'))
    out['terrain']=1
    TH=lambda x,y:carve(x,y)[0]
else:TH=lambda x,y:np.zeros_like(np.asarray(x,float))
if k=='tlv':
    def TH(x,y):
        d,i=T.query(np.stack([np.asarray(x,float),np.asarray(y,float)],-1).reshape(-1,2));return ry[i].reshape(np.shape(x))
# ---- extruded buildings
if k!='tyo':
    V=[];MOD=[];bm0=fill([list(b[0].exterior.coords) for b in B]);cnt=0;TH_={0:10.5,1:9.9,2:10.0,3:17.5,4:14.,5:14.,6:14.} # tile height per family; layers = family*3+variant, families 4+ single PBR
    WD={0:10.5,1:10.5,2:14.,3:26.,4:14.,5:14.,6:14.}
    def quad(a,b,ya0,yb0,y1a,y1b,u0,u1,v0,v1,layer,seed,nrm):V.append(((a[0],ya0,a[1],u0,v0),(b[0],yb0,b[1],u1,v0),(b[0],y1b,b[1],u1,v1),(a[0],ya0,a[1],u0,v0),(b[0],y1b,b[1],u1,v1),(a[0],y1a,a[1],u0,v1),nrm,layer,seed))
    dropped=0;lm=[]
    from shapely.strtree import STRtree
    PG=[b[0].buffer(0) for b in B];TR=STRtree(PG);gone=set()
    for i_ in sorted(range(len(PG)),key=lambda q:PG[q].area):
        for j_ in TR.query(PG[i_]):
            if j_!=i_ and j_ not in gone and PG[i_].intersection(PG[j_]).area>.35*PG[i_].area:gone.add(i_);break
    print('overlapping footprints removed',len(gone),'of',len(B));keepB=[b for q,b in enumerate(B) if q not in gone]
    PG=[b[0].buffer(0) for b in keepB];TR=STRtree(PG)
    def blocked(x,y,own):
        p=Point(x,y);return any(j!=own and PG[j].contains(p) for j in TR.query(p))
    for own_,(pg,t) in enumerate(keepB):
        c=pg.centroid;d=pg.exterior.distance(line) if not pg.intersects(line) else 0
        if d>(560 if k=='tlv' else 900):continue
        if pg.intersects(cor):
            pg=pg.difference(cor)
            if pg.is_empty:dropped+=1;continue
            if pg.geom_type!='Polygon':pg=max(pg.geoms,key=lambda g:g.area)
            if pg.area<30 or pg.minimum_rotated_rectangle.buffer(-1.8).is_empty:dropped+=1;continue
        pg=pg.simplify(.35);seed=rng.randrange(1,251);area=pg.area
        try:h=float(str(t.get('height','')).replace('m','').strip())
        except:h=None
        try:lv=float(t.get('building:levels',''))
        except:lv=None
        nm=t.get('name:en',t.get('name',''))
        if h is None:h=lv*3.3 if lv else ({'tlv':rng.choice([3,4,4,4,5,5,6]),'ama':rng.choice([2,2,3,3,4])}[k]*3.3 if area>45 else 3.4)
        if k=='tlv':fam=1 if h<21 else (3 if h<46 or rng.random()<.35 else rng.choice([4,5,6]))
        else:fam=rng.choice([0,0,2]);
        if t.get('building') in('mosque','church'):fam=7
        var=rng.randrange(3);layer=fam*3+var if fam<4 else 12+fam-4
        h={'Opera Tower':82,'Dan Tel Aviv Hotel':39,'Campanile del Duomo':42,'Duomo di Amalfi':24}.get(nm,h);fam=3 if h>38 and fam==1 else fam
        fh=3.3;h=max(1,round(h/fh))*fh if h>5 else h
        ex=np.array(pg.exterior.coords)[:-1]
        if Polygon(ex).exterior.is_ccw:ex=ex[::-1] # want outward normals consistent (x east,y south)
        th=TH(ex[:,0],ex[:,1]);base=float(th.max() if k=='ama' else th.mean());lo=float(th.min())-1.2
        if k=='ama':base=float(min(th.max()-.8,th.min()+8.5));h=max(h,4)
        top=base+h
        if nm:lm.append((nm,round(c.x),round(c.y),round(h),round(d)))
        stucco=(k=='ama' and fam in(0,2)) or (k=='tlv' and fam==1 and d<75);shop=k=='tlv' and rng.random()<.62;bstyle=rng.random();nf=int(round(h/3.3))
        for a,b in zip(ex,np.roll(ex,-1,0)):
            L=math.dist(a,b)
            if L<.25:continue
            nr_=(-(b[1]-a[1])/L*-1,0,-(b[0]-a[0])/L) ;nr_=((b[1]-a[1])/L,0,-(b[0]-a[0])/L)
            pc=Point((a[0]+b[0])/2+nr_[0]*.3,(a[1]+b[1])/2+nr_[2]*.3)
            if pg.contains(pc):nr_=(-nr_[0],0,-nr_[2])
            if stucco and L>1.6:
                nb=max(1,int(round(L/(3.1 if k=='ama' else 3.7))));lay=22 if k=='ama' else (23 if shop else 24)
                if L<2.3:nb=0
                quad(a,b,lo,lo,top,top,0,nb if nb else .02,(lo-base)/3.3,(top-base)/3.3,lay,seed,nr_)
                if nb and d<(95 if k=='ama' else 70):
                    ang=math.atan2(nr_[0],nr_[2]);bal=bstyle<.72 and L>6
                    for i_ in range(nb):
                        t_=(i_+.5)/nb;mx,my=a[0]+(b[0]-a[0])*t_,a[1]+(b[1]-a[1])*t_
                        if sample(bm0,mx+nr_[0]*1.7,my+nr_[2]*1.7)>0 or blocked(mx+nr_[0]*.25,my+nr_[2]*.25,own_) or blocked(mx+nr_[0]*1.2,my+nr_[2]*1.2,own_):continue
                        for f_ in range(nf):
                            if k=='tlv' and f_==0:
                                if shop:MOD.append((mx,base,my,ang,7,seed)) if rng.random()<.5 else None
                                elif rng.random()<.7:MOD.append((mx,base,my,ang,4,seed))
                                continue
                            y_=base+f_*3.3
                            if y_<lo+.6 or rng.random()<.05:continue
                            if k=='ama':ty=1 if f_>0 and ((i_+int(seed))%3==0 or bstyle<.25) else (2 if rng.random()<.22 else 0)
                            else:
                                ty=(3 if bstyle<.45 else 6) if bal and (i_%2==0 or bstyle<.2) else 4
                                if ty==4 and rng.random()<.4:MOD.append((mx+(b[0]-a[0])/L*1.25,y_,my+(b[1]-a[1])/L*1.25,ang,5,seed))
                            MOD.append((mx,y_,my,ang,ty,seed))
                continue
            w=WD[fam] if fam<7 else 10;hh=TH_[fam] if fam<7 else 10;reps=max(.25,round(L/w*4)/4) if L<w*2.2 else round(L/w);uo=rng.randrange(4)/4 if reps<1 else 0
            quad(a,b,lo,lo,top,top,uo,uo+reps,(lo-base)/hh,(top-base)/hh,layer if L>1.6 else 20,seed,nr_)
        # parapet + roof
        ri=np.array(pg.exterior.coords)[:-1].astype(float);vv=ri;ix=earcut.triangulate_float64(vv,np.array([len(vv)],np.uint32)).reshape(-1,3);rt=top-.7 if h>6 else top
        for f in ix:
            A_,B_,C_=vv[f[0]],vv[f[1]],vv[f[2]];V.append(((A_[0],rt,A_[1],A_[0]/4,A_[1]/4),(B_[0],rt,B_[1],B_[0]/4,B_[1]/4),(C_[0],rt,C_[1],C_[0]/4,C_[1]/4),(0,1,0),21,seed))
    np.array([(x,y,z,a_) for x,y,z,a_,_,_ in MOD],'f4').tofile(f'{k}_mod_f.bin');np.array([(t_,sd) for *_,t_,sd in MOD],'u1').tofile(f'{k}_mod_b.bin');print('modules',len(MOD))
    print('dropped',dropped,'polys',len(V));json.dump(lm,open(f'{k}_lm.json','w'))
    PP,NN,UU,LL,SS=[],[],[],[],[]
    for v in V:
        ps=v[:-3];
        for i in range(0,len(ps),3):
            tri=[np.array(p) for p in ps[i:i+3]];g=np.cross(tri[1][:3]-tri[0][:3],tri[2][:3]-tri[0][:3])
            if np.dot(g,v[-3])<0:tri=[tri[0],tri[2],tri[1]]
            for p in tri:PP.append(p[:3]);UU.append(p[3:]);NN.append(v[-3]);LL.append(v[-2]);SS.append(v[-1])
    np.savez(f'{k}_b.npz',P=np.array(PP,'f4'),N=np.array(NN,'f4'),U=np.array(UU,'f4'),L=np.array(LL,'u1'),S=np.array(SS,'u1'));print('verts',len(PP))
# ---- trees
bt=unary_union([b[0] for b in B if b[0].distance(line)<60]) if k!='tyo' else None
bm=fill([list(b[0].exterior.coords) for b in B]);bd=edt(bm==0)*res
tr=[];rd=G4[...,0]
if k in('tyo','tlv'):
    for side in(-1,1):
        for i in range(0,n,5 if k=='tyo' else 6):
            nx,ny=-tan[i,1],tan[i,0];off=HW+3.4;x,y=q[i,0]+nx*off*side,q[i,1]+ny*off*side
            if T.query([x,y])[0]<HW+2.6 or sample(bd,x,y)<2.2 or sample(sea,x,y)>0:continue
            tr.append((x,y,0 if k=='tyo' else 1))
    ys,xs=np.where((gm>0)&(bd>4))
    for j in rng.sample(range(len(ys)),min(len(ys),4500 if k=='tyo' else 900)):
        x,y=xs[j]*res+gx0,ys[j]*res+gy0;d=T.query([x,y])[0]
        if d<HW+5 or d>300 or sample(sea,x,y)>0:continue
        if any(abs(x-a)+abs(y-b)<7 for a,b,_ in tr[-1200:]):continue
        tr.append((x,y,(0 if rng.random()<.8 else 2) if k=='tyo' else (1 if rng.random()<.55 else 2)))
    for e in els:
        if e['type']=='node' and e.get('tags',{}).get('natural')=='tree':
            x,y=P(e['lat'],e['lon']);d=T.query([x,y])[0]
            if HW+3<d<120 and sample(bd,x,y)>1.5:tr.append((x,y,(0 if k=='tyo' else 1)))
else:
    c=0;clus=lambda x,y:.5+.5*(math.sin(x*.031+1.7*math.sin(y*.017))*math.sin(y*.037+1.3*math.sin(x*.021)))+.25*math.sin(x*.11+y*.07)*math.sin(y*.13-x*.05)
    while len(tr)<13000 and c<260000:
        c+=1;i=rng.randrange(n);o=rng.choice([-1,1])*(HW+3.2+rng.random()**2.4*260);x,y=q[i,0]-tan[i,1]*o,q[i,1]+tan[i,0]*o
        d=T.query([x,y])[0];sea_=o*ss[i]>0
        if d<HW+2.7 or sample(seaD,x,y)>-4:continue
        bd_=float(sample(bd,x,y))
        if bd_<2 or rng.random()>max(0,clus(x,y)*1.7-.45):continue
        e=3;sl=math.hypot(float(TH([x+e],[y])[0]-TH([x-e],[y])[0]),float(TH([x],[y+e])[0]-TH([x],[y-e])[0]))/(2*e)
        if sl>2.0 or (sl>1.2 and rng.random()<.7):continue
        u=rng.random();ty=7 if u<.46 else 8 if u<.86 else 6 if u<.95 else 3
        if bd_<16 and rng.random()<.5:ty=rng.choice([4,4,4,5,3])
        if sea_ and d<60:ty=8
        if sea_ and d<HW+7 and rng.random()<.7:continue
        if ty==3 and (d<HW+8 or sea_):ty=7
        tr.append((x,y,ty))
    # photoscanned cliff pieces against the mountain side: (name index, x, y, z, yaw, sx, sy)
    PC=[('coastal_cliff_02',41,9.8,4.15),('mountainside',10.2,10.3,1.57),('namaqualand_cliff_02',20,7,2.19)];cl=[];i=6
    while i<n-8:
        sd=-ss[i];p=lambda j,o:(q[j,0]-tan[j,1]*o*sd,q[j,1]+tan[j,0]*o*sd)
        X,Y=p(i,HW+11);hh=float(TH([X],[Y])[0])-ry[i];near=float(sample(bd,*p(i,HW+6)))
        if hh<4.5 or near<6:i+=4;continue
        kk=float(np.abs(cur[max(0,i-8):i+9]).max());r_=rng.random()
        if kk<.02 and r_<.62:t_,sc=0,rng.uniform(.62,.85)
        elif r_<.8:t_,sc=1,rng.uniform(.85,1.25)
        else:t_,sc=2,rng.uniform(.7,.95)
        L_=PC[t_][1]*sc;j=min(n-1,int(i+L_/4));sd=-ss[j];sy=sc*rng.uniform(1.05,1.45)
        for row in range(4):
            if row and hh<4+row*5.5:break
            off=HW+1.9+PC[t_][3]*sc+row*2.5;X,Y=q[j,0]-tan[j,1]*off*sd,q[j,1]+tan[j,0]*off*sd
            nx,ny=tan[j,1]*sd,-tan[j,0]*sd;cl.append([t_,round(float(X),2),round(float(ry[j]-.7+row*PC[t_][2]*sy*.72),2),round(float(Y),2),round(math.atan2(nx,ny)+rng.uniform(-.09,.09),3),round(sc*(1+.12*row),3),round(sy,3)])
        i+=max(3,int(L_/2*.74))
    out['cliffs']=dict(names=[c_[0] for c_ in PC],p=cl);print('cliff pieces',len(cl))
xs=np.array([t[0] for t in tr]);ys=np.array([t[1] for t in tr]);hs=TH(xs,ys)
if k=='ama':
    s_=np.hypot(TH(xs+2,ys)-TH(xs-2,ys),TH(xs,ys+2)-TH(xs,ys-2))/4;hs=hs-np.clip(s_*.75,0,1.5)
out['trees']=[[round(x,1),round(float(h),1),round(y,1),t] for (x,y,t),h in zip(tr,hs)];print('trees',len(tr))
if k=='tyo':
    sg_=[];vm_=[]
    for side in(-1,1):
        i=0
        while i<n:
            i+=rng.randrange(2,6)
            if i>=n:break
            for o in np.arange(HW+2.5,HW+24,.5):
                x,y=q[i,0]-tan[i,1]*o*side,q[i,1]+tan[i,0]*o*side
                if sample(bm,x,y)>0:
                    if T.query([x,y])[0]<HW+2:break
                    a_=math.atan2(tan[i,0],tan[i,1]);x-=-tan[i,1]*side*.5;y-=tan[i,0]*side*.5
                    if rng.random()<.8:sg_.append([round(float(x),2),round(rng.uniform(4.6,11),1),round(float(y),2),round(a_,3),rng.randrange(16),round(rng.uniform(.8,1.5),2),side])
                    if rng.random()<.3:vm_.append([round(float(x-(-tan[i,1])*side*.55),2),round(float(y-tan[i,0]*side*.55),2),round(math.atan2(tan[i,1]*side,-tan[i,0]*side),3),rng.randrange(4)])
                    break
    out['signs']=sg_;out['vend']=vm_;print('signs',len(sg_),len(vm_))
json.dump(out,open(f'{k}_city.json','w'));print('ok')
