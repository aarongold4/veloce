import sys,io,pickle,urllib.request,random,cv2;from geo import *;from PIL import Image
from scipy.ndimage import gaussian_filter1d,gaussian_filter,map_coordinates,distance_transform_edt as edt
from scipy.spatial import cKDTree;import mapbox_earcut as earcut;from shapely.geometry import Polygon,LineString,Point;from shapely.ops import polygonize,unary_union
k=sys.argv[1];P=proj(k);els=load(k);rng=random.Random(7);loop=k!='ama';kk='tlv' if k=='lax' else k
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
    c=[t for t in range(i+20,j) if np.hypot(*(q[t]-q[i]))<(24 if k in('tyo','tlv') else 3) and (t-i)*2>np.hypot(*(q[t]-q[i]))*2.2]
    if c and k in('tyo','tlv'):q=np.vstack([q[:i+1],q[c[-1]:]])
    i+=1
q=resample(q,2,loop);md='wrap' if loop else 'nearest';sg={'tyo':6.5,'tlv':7.5,'ama':3.4,'lax':3.6}[k]
q=gaussian_filter1d(q,sg,axis=0,mode=md);q=resample(q,2,loop);q=gaussian_filter1d(q,2,axis=0,mode=md);q=resample(q,2,loop)
q=q[::-1].copy() if k=='tyo' else q
if k=='tyo':q=np.roll(q,-595,axis=0)
if k=='lax':# open up the hairpins until a car can take them
    for it in range(400):
        tg=np.roll(q,-1,0)-np.roll(q,1,0);an=np.unwrap(np.arctan2(tg[:,1],tg[:,0]));cu=np.abs(np.gradient(an))/2;cu[:2]=cu[2];cu[-2:]=cu[-3];w_=gaussian_filter1d((cu>1/16.).astype(float),5,mode='wrap')
        if cu.max()<1/14.:break
        w_=np.clip(w_*3,0,1)[:,None];q=q*(1-w_)+gaussian_filter1d(q,4,axis=0,mode='wrap')*w_;q=resample(q,2,True)
    print('relaxed',it)
n=len(q);HW={'tyo':7.6,'tlv':6.6,'ama':5.2,'lax':6.6}[k]
tan=np.roll(q,-1,0)-np.roll(q,1,0)
if not loop:tan[0]=q[1]-q[0];tan[-1]=q[-1]-q[-2]
tan/=np.hypot(*tan.T)[:,None];ang=np.unwrap(np.arctan2(tan[:,1],tan[:,0]));cur=np.gradient(ang)/2;print(k,'len',n*2,'min radius',1/np.abs(cur).max())
T=cKDTree(q);line=LineString(np.vstack([q,q[:1]]) if loop else q);cor=line.buffer(HW+2.2)
# ---- DEM
z=14
def tilexy(la,lo):
    N=2**z;return (lo+180)/360*N,(1-math.asinh(math.tan(math.radians(la)))/math.pi)/2*N
inv=lambda x,y:(CFG[k]['o'][0]-y/110950,CFG[k]['o'][1]+x/(111320*math.cos(math.radians(CFG[k]['o'][0]))*1.0009))
pad=2600 if k in('ama','lax') else 500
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
D=dem() if k in('ama','lax') else None
if k=='ama':
    ry=D(q[:,0],q[:,1]);print('route elev',ry.min(),ry.max());ry=np.maximum(gaussian_filter1d(ry,30,mode='nearest'),7)
    # the real coast road never climbs harder than about 8 %: spikes in the elevation data are not hills
    G_=.075*2;lo,hi=ry.copy(),ry.copy()
    for a_,b_ in((range(1,n),-1),(range(n-2,-1,-1),1)):
        for i in a_:lo[i]=min(lo[i],lo[i+b_]+G_);hi[i]=max(hi[i],hi[i+b_]-G_)
    ry=np.maximum(gaussian_filter1d((lo+hi)/2,14,mode='nearest'),7);print('steepest',np.abs(np.diff(ry)).max()/2)
else:ry=np.zeros(n)
if k=='tlv':ry=1.6*np.sin(np.arange(n)/n*2*np.pi*3)+.9*np.sin(np.arange(n)/n*2*np.pi*7+1);ry-=ry.min()
if k=='lax':
    gX,gY=np.meshgrid(np.arange(x0,x1,10),np.arange(y0,y1,10));DG=gaussian_filter(D(gX,gY),2.2);Dm=lambda x,y:map_coordinates(DG,[(np.asarray(y,float)-y0)/10,(np.asarray(x,float)-x0)/10],order=1,mode='nearest')
    ry=Dm(q[:,0],q[:,1]);print('elev',ry.min(),ry.max());ry=gaussian_filter1d(ry,16,mode='wrap');G_=.10*2;lo,hi=np.tile(ry,3),np.tile(ry,3);N_=len(lo)
    for a_,b_ in((range(1,N_),-1),(range(N_-2,-1,-1),1)):
        for i in a_:lo[i]=min(lo[i],lo[i+b_]+G_);hi[i]=max(hi[i],hi[i+b_]-G_)
    ry=gaussian_filter1d((lo+hi)[n:2*n]/2,10,mode='wrap');Z0=float(ry.min())-1;ry-=Z0;print('steepest',np.abs(np.diff(ry)).max()/2,'climb',ry.max())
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
if k=='lax':
    for e in els:
        if e.get('tags',{}).get('amenity')=='parking':
            for g_ in geom(e):cv2.fillPoly(road,[px(g_)],255,lineType=cv2.LINE_8,shift=3)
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
    if k=='ama':
        # the mapped coastline stops at both ends of the bay; past it the elevation data says what is water
        yy,xx=np.mgrid[0:H,0:W];X_=xx*res+gx0;Y_=yy*res+gy0;out_=(X_<pts[:,0].min()+40)|(X_>pts[:,0].max()-40);wt=D(X_,Y_)<=.8;w2=cv2.morphologyEx(wt.astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8))>0
        m_=np.where(out_,w2,seaD>0);sg_=((edt(m_)-edt(~m_))*res).astype(np.float32);near_=np.clip((np.abs(X_-np.clip(X_,pts[:,0].min()+400,pts[:,0].max()-400)))/200,0,1).astype(np.float32);seaD=seaD*(1-near_)+sg_*near_;sea=(seaD>0).astype(np.uint8)*255;del yy,xx,X_,Y_
    print('sea frac',sea.mean()/255,'route on sea?',seaD[((q[:,1]-gy0)/res).astype(int),((q[:,0]-gx0)/res).astype(int)].max())
if not cl:seaD=np.full((H,W),-500.,np.float32)
def sdf(m,R=8.):
    a=m>127
    if not a.any():return np.zeros((H,W),np.uint8)
    d=(edt(a)-edt(~a))*res;return np.clip(127.5+d/R*127.5,0,255).astype(np.uint8)
gm[road>0]=0;sm[sea>0]=0
G4=np.dstack([sdf(road),sdf(gm),sdf(sm,24.),sdf(sea,24.)])
if k=='lax':# paved ground around shops, hotels and offices
    pv_=fill([list(max([h_:=b[0].buffer(9)],key=lambda g:g.area).exterior.coords) for b in B if b[1].get('building') in('retail','commercial','hotel','office','yes','church','industrial') and b[0].area>120]);pv_[gm>0]=0;G4[...,2]=sdf(pv_,8.)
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
        # headlands away from the road come down to the sea as broken slopes, not as a curtain
        far=np.clip((d-70)/90,0,1);inl=np.maximum(-sd,0);lim=3+inl*(1.15+.45*np.sin(X*.021+Y*.013)+.25*np.sin(X*.057-Y*.049))+N*np.clip(inl/14,0,1)*5+np.maximum(inl-55,0)*3
        h=np.where((sd<=0)&(far>0),h+(np.minimum(h,lim)-h)*far,h)
        # mountain side: a rock cut that leans back in steps; sea side: falls away so the view stays open
        x5=np.maximum(x-3.6,0);cut=R+.9+x*.12+x5*2.7+N*np.clip(x5/5,0,1)*2.2;h_m=np.minimum(np.maximum(h,R+.7+x*.3-np.maximum(x-34,0)*1.1),cut)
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
        g_=np.linspace(0,cs,9);A_,B_=np.meshgrid(cx+g_,cy+g_);c_=sample(seaD,A_,B_)
        if cs>128 and dd<1900 and c_.min()<20 and c_.max()>-60:
            for a_ in(0,cs/2):
                for b_ in(0,cs/2):node(cx+a_,cy+b_,cs/2)
            return
        g_=np.linspace(0,cs,5);A_,B_=np.meshgrid(cx+g_,cy+g_)
        if sample(seaD,A_,B_).min()>34:return
        m=33;X,Y=np.meshgrid(cx+np.linspace(0,cs,m),cy+np.linspace(0,cs,m));h,d=carve(X,Y);chunks.append((cx,cy,cs/32,m,h.astype(np.float32)))
    for cx in np.arange(math.floor(x0/1024)*1024,x1,1024):
        for cy in np.arange(math.floor(y0/1024)*1024,y1,1024):node(cx,cy,1024)
    # the ground is only sampled every couple of metres, so between samples it can rise through the road: press those cells down
    ln=[];
    for i in range(n-1):
        for t_ in(0,.5):
            for l_ in np.arange(-HW-.9,HW+.95,.6):
                tx_,ty_=tan[i]*(1-t_)+tan[i+1]*t_;px_,py_=q[i]*(1-t_)+q[i+1]*t_;ln.append((px_-ty_*l_,py_+tx_*l_,ry[i]*(1-t_)+ry[i+1]*t_))
    ln=np.array(ln);fixed=0
    for it in range(4):
        for (cx,cy,s_,m_,h_) in chunks:
            u=(ln[:,0]-cx)/s_;v=(ln[:,1]-cy)/s_;I=(u>=0)&(v>=0)&(u<m_-1)&(v<m_-1)
            if not I.any():continue
            u,v,Y=u[I],v[I],ln[I,2];a_,b_=u.astype(int),v.astype(int);fu,fv=u-a_,v-b_;H4=(h_[b_,a_],h_[b_,a_+1],h_[b_+1,a_],h_[b_+1,a_+1])
            T_=np.where(fu+fv<1,H4[0]+(H4[1]-H4[0])*fu+(H4[2]-H4[0])*fv,H4[3]+(H4[2]-H4[3])*(1-fu)+(H4[1]-H4[3])*(1-fv));ex=T_-(Y-.13);B_=ex>0;fixed+=int(B_.sum())
            for aa,bb,e in zip(a_[B_],b_[B_],ex[B_]):
                for p_,r_ in((0,0),(1,0),(0,1),(1,1)):h_[bb+r_,aa+p_]-=e*.5+.02
    print('road samples pressed',fixed)
    print('terrain chunks',len(chunks),'verts',sum(c[3]**2 for c in chunks));pickle.dump(chunks,open('ama_terr.pkl','wb'))
    out['terrain']=1
    TH=lambda x,y:carve(x,y)[0]
else:TH=lambda x,y:np.zeros_like(np.asarray(x,float))
if k=='tlv':
    def TH(x,y):
        d,i=T.query(np.stack([np.asarray(x,float),np.asarray(y,float)],-1).reshape(-1,2));return ry[i].reshape(np.shape(x))
if k=='lax':
    def TH(x,y):
        x,y=np.asarray(x,float),np.asarray(y,float);d,i=T.query(np.stack([x,y],-1).reshape(-1,2));d=d.reshape(x.shape);t=np.clip((d-HW-5)/34,0,1);t=t*t*(3-2*t);return ry[i].reshape(x.shape)*(1-t)+(Dm(x,y)-Z0)*t
    hx=np.arange(gx0,gx1+10,10);hy=np.arange(gy0,gy1+10,10);A_,B_=np.meshgrid(hx,hy);out['hg']=dict(w=len(hx),h=len(hy),d=[int(v) for v in np.round((Dm(A_,B_)-Z0)*20).ravel()])
    # the hills behind the city and the plain in front of it, coarse
    fx=np.arange(-6400,6401,80.);fy=np.arange(-5200,3001,80.);
    def far():
        global z;z0_=z;z=12;ox0,oy0,ox1,oy1=x0,y0,x1,y1;g=globals();g['x0'],g['y0'],g['x1'],g['y1']=-6500,-5300,6500,3100;f=dem();g['x0'],g['y0'],g['x1'],g['y1']=ox0,oy0,ox1,oy1;A,B=np.meshgrid(fx,fy);h=f(A,B)-Z0;z=z0_;return h
    FH=far();out['far']=dict(x0=-6400,y0=-5200,s=80,w=len(fx),h=len(fy),d=[int(v) for v in np.round(FH).ravel()]);print('far hills',FH.min(),FH.max())
# ---- infill lots (Tel Aviv): small apartment houses where the map leaves bare ground beside the road
if k=='tlv':
    from shapely.strtree import STRtree as _ST
    r2=random.Random(41);BU=[b[0].buffer(2.2) for b in B];TB=_ST(BU);NW=[];sd2=edt(sm==0)*res;nn_=0
    for side in(-1,1):
        i=0.
        while i<n:
            j=int(i)%n;W_=r2.choice([12,13.5,15,17,19,22]);D_=r2.uniform(11,16);t_=tan[j];m_=np.array([-t_[1],t_[0]])*side;hit=False
            for f_ in(HW+6.6+r2.choice([0,0,1.5,3]),HW+16,HW+26):
                o_=q[j]-t_*W_/2+m_*f_;pg_=Polygon([o_,o_+t_*W_,o_+t_*W_+m_*D_,o_+m_*D_]);uu,vv=np.meshgrid(np.linspace(-1,W_+1,10),np.linspace(-1,D_,10));X=o_[0]+t_[0]*uu+m_[0]*vv;Y=o_[1]+t_[1]*uu+m_[1]*vv
                if any(BU[z_].intersects(pg_) for z_ in TB.query(pg_)) or any(p_.distance(pg_)<2.4 for p_ in NW[-40:]) or (sample(G4[...,0],X,Y)>112).any() or (sample(gm,X,Y)>0).mean()>.12 or sample(sea,X,Y).max()>0 or sample(sd2,X,Y).min()<45 or T.query(np.c_[X.ravel(),Y.ravel()])[0].min()<HW+5.2:continue
                hit=True;NW.append(pg_);B.append((pg_,{'building':'yes','building:levels':str(r2.choice([3,3,4,4,5,5,6]))}));nn_+=1;break
            i+=(W_+r2.uniform(3,8))/2 if hit else 2
    print('infill lots',nn_)
# ---- extruded buildings
if k!='tyo':
    if k=='ama':exec(open('ama_relief.py').read())
    V=[];MOD=[];GREEN=[];bm0=fill([list(b[0].exterior.coords) for b in B]);cnt=0;TH_={0:10.5,1:9.9,2:10.0,3:17.5,4:14.,5:14.,6:14.} # tile height per family; layers = family*3+variant, families 4+ single PBR
    WD={0:10.5,1:10.5,2:14.,3:26.,4:14.,5:14.,6:14.}
    def quad(a,b,ya0,yb0,y1a,y1b,u0,u1,v0,v1,layer,seed,nrm):V.append(((a[0],ya0,a[1],u0,v0),(b[0],yb0,b[1],u1,v0),(b[0],y1b,b[1],u1,v1),(a[0],ya0,a[1],u0,v0),(b[0],y1b,b[1],u1,v1),(a[0],y1a,a[1],u0,v1),nrm,layer,seed))
    dropped=0;lm=[]
    from shapely.strtree import STRtree
    PG=[b[0].buffer(0) for b in B];TR=STRtree(PG);gone=set()
    for i_ in sorted(range(len(PG)),key=lambda q:PG[q].area):
        for j_ in TR.query(PG[i_]):
            if j_!=i_ and j_ not in gone and PG[i_].intersection(PG[j_]).area>.35*PG[i_].area:gone.add(i_);break
    print('overlapping footprints removed',len(gone),'of',len(B));keepB=[b for q,b in enumerate(B) if q not in gone]
    if k=='lax':keepB=[b for b in keepB if b[1].get('name:en',b[1].get('name','')) not in('TCL Chinese Theatre','El Capitan Theatre','El Capitan Entertainment Centre','First National Bank of Hollywood','Capitol Records Building')]
    PG=[b[0].difference(cor).buffer(0) if b[0].intersects(cor) else b[0].buffer(0) for b in keepB];TR=STRtree(PG)
    def blocked(x,y,own):
        p=Point(x,y);return any(j!=own and PG[j].contains(p) for j in TR.query(p))
    # how high every house stands, so a wall only loses the windows that a neighbour really covers
    def levels(o_,area,t,d):
        r_=random.Random(o_*7919+13)
        try:h=float(str(t.get('height','')).replace('m','').strip())
        except:h=None
        try:lv=float(t.get('building:levels',''))
        except:lv=None
        if h is None:h=lv*3.3 if lv else ({'lax':r_.choice([1,1,2,2]),'tlv':r_.choice([3,4,4,4,5,5,6]),'ama':r_.choice([2,2,3,3,4])}[k]*3.3 if area>45 else 3.4)
        if k=='ama' and t.get('name:en',t.get('name','')) not in('Campanile del Duomo','Duomo di Amalfi') and t.get('building') not in('mosque','church'):h=min(h,3.3*r_.choice([2,3,3,4] if d<120 else [1,2,2,2,3]))
        return h
    TOP=[]
    for o_,(g_,t) in enumerate(zip(PG,[b[1] for b in keepB])):
        if g_.is_empty:TOP.append(-1e9);continue
        g2=g_ if g_.geom_type=='Polygon' else max(g_.geoms,key=lambda g:g.area);e_=np.array(g2.exterior.coords)[:-1];th=TH(e_[:,0],e_[:,1]);h=levels(o_,keepB[o_][0].area,t,g_.distance(line));h=max(1,round(h/3.3))*3.3 if h>5 else h
        TOP.append((float(min(th.max()-.8,th.min()+(8.5 if g_.distance(line)<120 else 4.2)))+max(h,4)) if k=='ama' else float(th.mean())+h)
    def cover(x,y,own):
        p=Point(x,y);return max([TOP[j] for j in TR.query(p) if j!=own and PG[j].contains(p)],default=-1e9)
    sub_=0
    if k=='lax': # the boulevard's two set pieces, standing where la.js hangs their signs and crowns
        def LM(at,lat,vols,kind,fk0,fk1):
            i_=int(at/2)%n;p_=q[i_];tt_=q[(i_+1)%n]-q[i_-1];tt_=tt_/np.linalg.norm(tt_);sd_=1 if lat>0 else -1;c0_=p_+np.array([-tt_[1],tt_[0]])*lat;fr=np.array([tt_[1]*sd_,-tt_[0]*sd_]);rt_=np.array([fr[1],-fr[0]]);y_=float(ry[i_])-.05
            sd0=next(v_ for v_ in range(3,250) if v_%5 and fk0<(math.sin(v_*1.93+3.)*43758.5453)%1<fk1)
            for (x0_,x1_,z0_,z1_,b_,h_) in vols:keepB.append((Polygon([c0_+rt_*x_+fr*z_ for x_,z_ in((x0_,z0_),(x1_,z0_),(x1_,z1_),(x0_,z1_))]),{'building':'yes','_by':y_+b_,'_h':h_,'_la':kind,'_sd':sd0}))
        LM(5898,-15.5,[(-32,32,-52,0,0,23.1)],'grand',.02,.115);LM(5792,53,[(-18,18,-18,18,0,29.7),(-11,11,-11,11,29.7,16.5),(-7.5,7.5,-7.5,7.5,46.2,9.9)],'bank',.14,.20)
    for own_,(pg,t) in enumerate(keepB):
        c=pg.centroid;d=pg.exterior.distance(line) if not pg.intersects(line) else 0
        if d>(560 if kk=='tlv' else 900):continue
        if pg.intersects(cor):
            pg=pg.difference(cor)
            if pg.is_empty:dropped+=1;continue
            if pg.geom_type!='Polygon':pg=max(pg.geoms,key=lambda g:g.area)
            if pg.area<30 or pg.minimum_rotated_rectangle.buffer(-1.8).is_empty:dropped+=1;continue
        pg=pg.simplify(.35);seed=rng.randrange(1,251);area=pg.area
        h=t['_h'] if '_h' in t else 4. if '_base' in t else levels(own_,keepB[own_][0].area,t,d);r_=random.Random(own_*31+5)
        nm=t.get('name:en',t.get('name',''))
        if k=='tlv' and float(sample(sm,c.x,c.y))>0:continue
        if k=='lax' and nm in('TCL Chinese Theatre','El Capitan Theatre','El Capitan Entertainment Centre','First National Bank of Hollywood','Capitol Records Building'):continue
        if kk=='tlv':fam=1 if h<(21 if k!='lax' else 19) else (3 if h<46 or rng.random()<.35 else rng.choice([4,5,6]))
        else:fam=rng.choice([0,0,2]);
        if '_la' in t:fam=1
        if t.get('building') in('mosque','church'):fam=7
        var=rng.randrange(3);layer=fam*3+var if fam<4 else 12+fam-4
        h={'Opera Tower':82,'Dan Tel Aviv Hotel':39,'Campanile del Duomo':42,'Duomo di Amalfi':24}.get(nm,h);fam=3 if h>38 and fam==1 else fam
        fh=3.3;h=max(1,round(h/fh))*fh if h>5 else h
        ex=np.array(pg.exterior.coords)[:-1]
        if Polygon(ex).exterior.is_ccw:ex=ex[::-1] # want outward normals consistent (x east,y south)
        if k=='lax' and t.get('building') in('house','residential','detached','bungalow') and h<13:h=3.3 if h<8 else 6.6
        th=TH(ex[:,0],ex[:,1]);base=float(th.max() if k=='ama' else th.mean());lo=float(th.min())-1.2
        if k=='ama':base=float(min(th.max()-.8,th.min()+(8.5 if d<120 else 4.2)));h=max(h,4)
        if '_base' in t:base=lo=t['_base']
        if '_by' in t:base=t['_by'];lo=base-(1.2 if t['_by']<200 and t['_h']>17 else 0)
        top=base+h;step_dn=False
        if k=='lax' and float(th.max()-th.min())>1.2 and h<40 and '_by' not in t:
            if h<18 and t.get('building') in('house','residential','detached','yes','garages','garage','semidetached_house'):top=float(th.max())+(3.4 if (h<9 or own_%3==0) else 6.7)
            nd=max(1,math.ceil((top-float(th.min())-.4)/3.3));base=top-nd*3.3;h=nd*3.3;step_dn=True
        if nm:lm.append((nm,round(c.x),round(c.y),round(h),round(d)))
        stucco=(k=='ama' and fam in(0,2)) or (kk=='tlv' and fam==1 and d<(240 if k!='lax' else 460));shop=kk=='tlv' and (rng.random()<.62 if k!='lax' else (t.get('building') in('retail','commercial','yes','hotel') and rng.random()<.9 and h<60));bstyle=rng.random();nf=int(round(h/3.3));shop=shop and not step_dn
        skirt=k=='ama' and stucco and h<15 and area>(20 if '_base' in t else 60) and rng.random()<(.62 if d<120 and '_base' not in t else .8);hip=False
        house=k=='lax' and stucco and not shop and (h<13 or step_dn) and area<420 and t.get('building') in('house','residential','detached','semidetached_house','yes','bungalow')
        if house or (k=='lax' and stucco and h<11 and area<620 and r_.random()<.45):skirt=not shop or r_.random()<.3
        if skirt:
            mr0=pg.minimum_rotated_rectangle;hip=mr0.geom_type=='Polygon' and area/mr0.area>.8 and area<460 and rng.random()<(.6 if d<120 else .8)
        # flat roofs often carry a smaller top storey set back behind a terrace
        if k=='ama' and stucco and not skirt and area>80 and '_base' not in t and r_.random()<.7:
            in_=pg.buffer(-r_.uniform(1.6,2.8),join_style=2)
            if in_.geom_type!='Polygon' and not in_.is_empty:in_=max(in_.geoms,key=lambda g:g.area)
            if not in_.is_empty and in_.area>24:
                mr_=in_.minimum_rotated_rectangle;cc=np.array(mr_.exterior.coords)[:4];ax=(cc[1]-cc[0]) if math.dist(cc[1],cc[0])>math.dist(cc[2],cc[1]) else (cc[2]-cc[1]);from shapely.affinity import translate as _tr
                cut_=in_.intersection(_tr(in_,*(ax*r_.choice([-.42,-.3,.3,.42]))))
                if cut_.geom_type=='Polygon' and cut_.area>20:keepB.append((cut_,{'building':'yes','_base':top-(.72 if h>6 else .02)}));sub_+=1
        # the White City: smooth pale render, and balconies that run on round the corners
        bh=k=='tlv' and stucco and 9<h<24 and 100<area<1000 and d<170 and '_base' not in t and r_.random()<.62;bzone=None
        if k=='tlv':seed=(seed//5)*5 if bh else (seed if seed%5 else seed+1);seed=max(5,seed) if bh else seed
        if bh:
            if '_BT' not in globals():
                from shapely.strtree import STRtree as _S2
                _BT=_S2([b_[0] for b_ in B]);_BP=[b_[0] for b_ in B]
            np_=q[int(T.query([c.x,c.y])[1])];fd=np.array([np_[0]-c.x,np_[1]-c.y]);fd/=np.linalg.norm(fd);ec=np.array(pg.exterior.coords);pr_=ec@fd;dep=min(r_.choice([2.2,4.5,6.5,9]),(pr_.max()-pr_.min())*.6);rg_b=pg.buffer(r_.choice([1.15,1.35,1.5]),quad_segs=5);w2=np.array([-fd[1],fd[0]]);o2=fd*(pr_.max()-dep);half=Polygon([o2-w2*200,o2+w2*200,o2+w2*200+fd*30,o2-w2*200+fd*30]);bz=rg_b.intersection(half).difference(pg)
            if bz.geom_type!='Polygon' and not bz.is_empty:bz=max(bz.geoms,key=lambda g:g.area)
            if not bz.is_empty and bz.area>5 and line.distance(bz)>HW+3.2 and not any(_BP[z_].intersects(bz) and _BP[z_].intersection(bz).area>.3 and _BP[z_].centroid.distance(c)>.5 for z_ in _BT.query(bz)):
                bzone=bz.buffer(.15);bc=np.array(bz.exterior.coords);sty=r_.random();bn=0
                for f_ in range(1,int(round(h/3.3))):
                    y_=base+f_*3.3
                    if f_==1 and sty>.8:continue
                    for a,b in zip(bc[:-1],bc[1:]):
                        L=math.dist(a,b)
                        if L<.04:continue
                        mx_,my_=(a[0]+b[0])/2,(a[1]+b[1])/2
                        if pg.distance(Point(mx_,my_))<.04:continue
                        nn=((b[1]-a[1])/L,0,-(b[0]-a[0])/L)
                        if bz.contains(Point(mx_+nn[0]*.03,my_+nn[2]*.03)):nn=(-nn[0],0,-nn[2])
                        def strip(lo_,hi_):
                            quad(a,b,lo_,lo_,hi_,hi_,0,.02,.4,.4+(hi_-lo_)/3.3,20,seed,nn)
                            a2=(a[0]-nn[0]*.14,a[1]-nn[2]*.14);b2=(b[0]-nn[0]*.14,b[1]-nn[2]*.14);quad(a2,b2,lo_,lo_,hi_,hi_,0,.02,.4,.4+(hi_-lo_)/3.3,20,seed,(-nn[0],0,-nn[2]))
                            V.append(((a[0],hi_,a[1],0,0),(b[0],hi_,b[1],1,0),(b2[0],hi_,b2[1],1,.1),(a[0],hi_,a[1],0,0),(b2[0],hi_,b2[1],1,.1),(a2[0],hi_,a2[1],0,.1),(0,1,0),20,seed))
                        if sty<.45:strip(y_-.22,y_+.56);strip(y_+.74,y_+.90)
                        elif sty<.7:strip(y_-.22,y_+.92)
                        else:strip(y_-.22,y_+.30);strip(y_+.52,y_+.62);strip(y_+.84,y_+.94)
                        bn+=1
                    A2=np.array(bz.exterior.coords)[:-1];T_=earcut.triangulate_float64(A2.astype(float),np.array([len(A2)],np.uint32)).reshape(-1,3)
                    for tr3 in T_:
                        p_=[A2[m] for m in tr3]
                        for yy_,up__ in((y_-.22,-1),(y_-.02,1)):V.append(((p_[0][0],yy_,p_[0][1],0,0),(p_[1][0],yy_,p_[1][1],1,0),(p_[2][0],yy_,p_[2][1],1,.1),(p_[0][0],yy_,p_[0][1],0,0),(p_[2][0],yy_,p_[2][1],1,.1),(p_[2][0],yy_,p_[2][1],0,.1),(0,up__,0),20,seed))
                BHN=globals().get('BHN',0)+1
        # the beach towers: real balconies, frames, setbacks and rooftops hung on the walls, one design each
        twr=-1;MAIN=None
        is_tw=(k=='tlv' and h>=27 and d<130 or k=='lax' and h>=24 and d<90) and fam>=3 and '_base' not in t
        if '_la' in t:seed=t['_sd'];shop=t['_h']>17;house=skirt=False
        is_la=k=='lax' and stucco and not house and d<75 and area>90 and '_base' not in t;la_='';rot_=0
        if k=='lax' and seed%5==0:seed+=1
        if is_tw or is_la:
            if '_BT' not in globals():
                from shapely.strtree import STRtree as _S2
                _BT=_S2([b_[0] for b_ in B]);_BP=[b_[0] for b_ in B]
            near_=[_BP[z_].buffer(.35) for z_ in _BT.query(pg.buffer(4)) if _BP[z_].centroid.distance(c)>.8 and _BP[z_].intersection(pg).area<.3*pg.area]
            np_=q[int(T.query([c.x,c.y])[1])];sea_=np.array([np_[0]-c.x,np_[1]-c.y]);sea_/=np.linalg.norm(sea_)
            def big_(g):
                g=g.buffer(0);return g if g.geom_type=='Polygon' else max(g.geoms,key=lambda v_:v_.area) if not g.is_empty else None
            def free_(g):
                for n_ in near_:g=g.difference(n_)
                if line.distance(g)<HW+2.6:g=g.difference(line.buffer(HW+2.6))
                return big_(g)
            def side(poly,y0_,y1_,lay_,off_=0.,skip=None,uv=False):
                if poly is None or poly.is_empty:return
                if poly.geom_type!='Polygon':
                    for g_ in getattr(poly,'geoms',[]):
                        if g_.geom_type=='Polygon':side(g_,y0_,y1_,lay_,off_,skip,uv)
                    return
                E_=np.array(poly.exterior.coords)
                if Polygon(E_).exterior.is_ccw:E_=E_[::-1]
                for a,b in zip(E_[:-1],E_[1:]):
                    L=math.dist(a,b)
                    if L<.03:continue
                    n2=((b[1]-a[1])/L,0,-(b[0]-a[0])/L)
                    if poly.contains(Point((a[0]+b[0])/2+n2[0]*.02,(a[1]+b[1])/2+n2[2]*.02)):n2=(-n2[0],0,-n2[2])
                    if skip is not None and skip.distance(Point((a[0]+b[0])/2,(a[1]+b[1])/2))<.06:continue
                    for sg_ in((1,-1) if off_ else (1,)):
                        a2=(a[0],a[1]) if sg_>0 else (a[0]-n2[0]*off_,a[1]-n2[2]*off_);b2=(b[0],b[1]) if sg_>0 else (b[0]-n2[0]*off_,b[1]-n2[2]*off_);m2=(n2[0]*sg_,0,n2[2]*sg_)
                        if uv:quad(a2,b2,y0_,y0_,y1_,y1_,0,max(1,round(L/3.5))/4,(y0_-base)/14,(y1_-base)/14,lay_,seed,m2)
                        else:quad(a2,b2,y0_,y0_,y1_,y1_,0,.02,.4,.4+(y1_-y0_)/3.3,lay_,seed,m2)
                    if off_:
                        a2=(a[0]-n2[0]*off_,a[1]-n2[2]*off_);b2=(b[0]-n2[0]*off_,b[1]-n2[2]*off_);V.append(((a[0],y1_,a[1],0,0),(b[0],y1_,b[1],1,0),(b2[0],y1_,b2[1],1,.1),(a[0],y1_,a[1],0,0),(b2[0],y1_,b2[1],1,.1),(a2[0],y1_,a2[1],0,.1),(0,1,0),20,seed))
            def flat(poly,ys,lay_=20):
                P_=[np.array(poly.exterior.coords)[:-1]]+[np.array(i__.coords)[:-1] for i__ in poly.interiors];A2=np.concatenate(P_).astype(float);T_=earcut.triangulate_float64(A2,np.cumsum([len(q_) for q_ in P_]).astype(np.uint32)).reshape(-1,3)
                for tr3 in T_:
                    p_=[A2[m] for m in tr3]
                    for yy_,up__ in ys:
                        if lay_==21:V.append(tuple((p_[j][0],yy_,p_[j][1],(p_[j][0]-c.x)/4,(p_[j][1]-c.y)/4) for j in range(3))+((0,1,0),21,seed))
                        else:V.append(((p_[0][0],yy_,p_[0][1],0,0),(p_[1][0],yy_,p_[1][1],1,0),(p_[2][0],yy_,p_[2][1],1,.1),(p_[0][0],yy_,p_[0][1],0,0),(p_[2][0],yy_,p_[2][1],1,.1),(p_[2][0],yy_,p_[2][1],0,.1),(0,up__,0),20,seed))
            def box_(cx_,cy_,ax_,hu,hv,y0_,y1_,lay_=20):
                ay_=np.array([-ax_[1],ax_[0]]);o_=np.array([cx_,cy_]);pp_=Polygon([o_-ax_*hu-ay_*hv,o_+ax_*hu-ay_*hv,o_+ax_*hu+ay_*hv,o_-ax_*hu+ay_*hv]);side(pp_,y0_,y1_,lay_);flat(pp_,((y1_,1),))
            def outline(poly,fn,step=1.3):
                R_=poly.exterior;m_=max(12,int(R_.length/step));P_=[]
                for j in range(m_):
                    s_=j/m_*R_.length;p0=R_.interpolate(s_);p1=R_.interpolate((s_+.25)%R_.length);tt=np.array([p1.x-p0.x,p1.y-p0.y]);tt/=np.linalg.norm(tt)+1e-9;nn=np.array([tt[1],-tt[0]])
                    if poly.contains(Point(p0.x+nn[0]*.05,p0.y+nn[1]*.05)):nn=-nn
                    e_=fn(j/m_);P_.append((p0.x+nn[0]*e_,p0.y+nn[1]*e_))
                return big_(Polygon(P_))
            def level(bz,y_,glass,wall_):
                # one storey of balcony: slab edge, floor, soffit, balustrade and handrail
                if bz is None:return
                side(bz,y_-.26,y_+.06,20,0.,wall_);dk=bz.difference(wall_)
                for g_ in(dk.geoms if hasattr(dk,'geoms') else [dk]):
                    if g_.geom_type=='Polygon' and g_.area>.6:flat(g_,((y_+.04,1),(y_-.26,-1)))
                if glass==1:side(bz.buffer(-.07),y_+.06,y_+1.02,19,.05,wall_.buffer(.1));side(bz.buffer(-.05),y_+1.02,y_+1.08,20,.07,wall_.buffer(.1))
                elif glass==0:side(bz.buffer(-.0),y_+.06,y_+.98,20,.14,wall_.buffer(.05))
                else:side(bz,y_+.06,y_+.42,20,.14,wall_.buffer(.05));side(bz.buffer(-.04),y_+.42,y_+1.04,19,.05,wall_.buffer(.1))
        if is_tw:
            TWN=globals().get('TWN',-1)+1
            twr={'Opera Tower':4,'Sheraton Tel Aviv':2,'David Kempinski Hotel Tel Aviv':0,'Dan Tel Aviv Hotel':2,'Sea Pearl Tower':1}.get(nm,[0,1,3,2,1,0,3][TWN%7]);seed=((seed//5)*5 or 5) if k=='tlv' else (seed if seed%5 else seed+1)
            if twr==2:seed+=1+TWN%3
            tk={0:17,1:17,2:16,3:15,4:16}[twr];FH=3.2;nfl=int((h-4-.6)//FH);
            VOL=[(pg,base,top)];MAIN=top
            if twr==4: # Opera Tower: a wide block that climbs in steps
                MAIN=base+4+FH*6;VOL=[(pg,base,MAIN)];ax4=np.array([-sea_[1],sea_[0]]);y0_=MAIN;cur_=big_(pg.buffer(-3.2,join_style=2))
                for st_ in (5,5,4,3):
                    if cur_ is None or cur_.area<220 or y0_>=top-2:break
                    y1_=min(top,y0_+st_*FH);VOL.append((cur_,y0_,y1_));y0_=y1_;ez=np.array(cur_.exterior.coords)@ax4;mid=(ez.max()+ez.min())/2;hw4=(ez.max()-ez.min())*.5*.74;o4=ax4*mid
                    # keep the middle, so both shoulders step down
                    o4=o4+sea_*float(np.array([c.x,c.y])@sea_);cur_=big_(cur_.intersection(Polygon([o4-ax4*hw4-sea_*200,o4+ax4*hw4-sea_*200,o4+ax4*hw4+sea_*200,o4-ax4*hw4+sea_*200])).buffer(-.6,join_style=2))
                top=y0_
            elif nfl>=11 and twr in(0,3) and area>300:
                cut_=base+4+FH*(nfl-2-TWN%2);inn=big_(pg.buffer(-2.6,join_style=2))
                if inn is not None and inn.area>120:VOL=[(pg,base,cut_),(inn,cut_,top)];MAIN=cut_
            for vi,(vp,v0,v1) in enumerate(VOL):
                if vi:side(vp,v0,v1,tk,0.,None,True)
                nf0=int(round((v0-base-4)/FH)) if vi else 0;nf1=int(round((v1-base-4)/FH-.2));f0=0 if vi==0 else nf0+1
                if vi==0:cn=big_(vp.buffer(1.5,quad_segs=3));cn=free_(cn) if cn is not None else None;(side(cn,base+3.62,base+4.0,20),flat(cn,((base+4.0,1),(base+3.62,-1)))) if cn is not None else None
                BC={}
                for f_ in range(f0,nf1):
                    y_=base+4+f_*FH
                    if twr==0:
                        ph_=(f_*(.10 if TWN%2 else .5));key=round(ph_,3)%1 if TWN%2==0 else f_;am=.62
                        if key not in BC:BC[key]=free_(outline(vp,lambda u_:1.25+am*math.sin(6.2832*(max(3,round(vp.length/17))*u_+ph_))))
                        level(BC[key],y_,1,vp)
                    elif twr==1:
                        # balconies toward the sea and the street, broken by fins
                        if 0 not in BC:
                            e_=np.array(vp.exterior.coords)@sea_;o2=sea_*(e_.max()-(e_.max()-e_.min())*.62);w2=np.array([-sea_[1],sea_[0]]);BC[0]=free_(vp.buffer(1.55,join_style=2).intersection(Polygon([o2-w2*200,o2+w2*200,o2+w2*200+sea_*90,o2-w2*200+sea_*90])))
                        level(BC[0],y_,2 if TWN%2 else 0,vp)
                    elif twr==2:
                        if 0 not in BC:BC[0]=free_(vp.buffer(.95,join_style=2))
                        bz=BC[0]
                        if bz is not None:
                            side(bz,y_-.34,y_+.10,20,0.,vp);dk=bz.difference(vp)
                            for g_ in(dk.geoms if hasattr(dk,'geoms') else [dk]):
                                if g_.geom_type=='Polygon' and g_.area>.6:flat(g_,((y_+.10,1),(y_-.34,-1)))
                    elif twr==3:
                        key=(f_//2)%2
                        if key not in BC:
                            z3=vp.buffer(1.5,quad_segs=4);mr3=np.array(vp.minimum_rotated_rectangle.exterior.coords)[:4];rs=(math.dist(mr3[0],mr3[1])+math.dist(mr3[1],mr3[2]))*.5*.42
                            from shapely.ops import unary_union as _uu
                            BC[key]=[free_(z3.intersection(Point(mr3[j]).buffer(rs)).union(vp.buffer(.02))) for j in ((0,2) if key else (1,3))]
                        for bz in BC[key]:level(bz,y_,1,vp)
                    elif twr==4:
                        if vi not in BC:BC[vi]=free_(vp.buffer(1.1,join_style=2))
                        level(BC[vi],y_,2 if f_%6==5 else 0,vp)
                # fins between the bays
                if twr in(1,2):
                    E_=np.array(vp.exterior.coords);ff=1.75 if twr==1 else 1.05
                    for a,b in zip(E_[:-1],E_[1:]):
                        L=math.dist(a,b)
                        if L<3:continue
                        ux__=np.array([b[0]-a[0],b[1]-a[1]])/L;n2=np.array([ux__[1],-ux__[0]])
                        if vp.contains(Point(*(np.array(a)+ux__*L*.5+n2*.05))):n2=-n2
                        bays=max(1,round(L/3.5));st_=2 if twr==1 else 1
                        for j in range(0,bays+1,st_):
                            p_=np.array(a)+ux__*min(L-.14,max(.14,L*j/bays))+n2*ff*.5
                            if twr==1 and (BC.get(0) is None or not BC[0].buffer(.1).contains(Point(*p_))):continue
                            if line.distance(Point(*p_))<HW+2.9 or any(n_.contains(Point(*p_)) for n_ in near_):continue
                            box_(p_[0],p_[1],n2,ff*.5,.13 if twr==1 else .16,base+(4 if twr==1 else 0),v1+(.9 if twr==1 else .3))
                # coping, terrace balustrade and roof of this volume
                cp=big_(vp.buffer(.28,join_style=2));side(cp,v1-.12,v1+(1.0 if vi==len(VOL)-1 else .5),20,.3)
                if vi:flat(vp,((v1-.02,1),),21)
            TOPV=VOL[-1][0];ph2=big_(TOPV.buffer(-min(4.2,math.sqrt(TOPV.area)*.2),join_style=2))
            if ph2 is not None and ph2.area>30:
                side(ph2,top-.1,top+3.3,17,0.,None,True);ov=big_(ph2.buffer(.9,join_style=2));side(ov,top+3.3,top+3.62,20);flat(ov,((top+3.62,1),(top+3.3,-1)));p_=ph2.representative_point()
                box_(p_.x,p_.y,sea_,min(4,math.sqrt(ph2.area)*.24),min(3,math.sqrt(ph2.area)*.17),top+3.6,top+6.4);box_(p_.x+1,p_.y,sea_,.09,.09,top+6.4,top+13+TWN%4)
                for j in range(5):MOD.append((p_.x+rng.uniform(-3,3),top+3.62,p_.y+rng.uniform(-3,3),2.9,(8,5,9)[j%3],seed)) if ph2.buffer(-3).area>60 else None
        if is_la:
            z_=r_.random();la_=('modern' if z_<.34 else 'deco' if z_<.54 else 'brick' if z_<.76 else 'spanish') if nf>=3 else ('deco' if z_<.24 else 'stream' if z_<.48 else 'modern' if z_<.70 else 'brick' if z_<.80 else 'spanish')
            if t.get('building') in('church','school','parking','garage','garages'):la_='brick' if z_<.5 else 'deco'
            la_=t.get('_la',la_)
            seed=(seed//5)*5 or 5 if la_=='brick' else seed
            if d<26:print('LAB',la_,round(c.x),round(c.y),nf,step_dn)
            LAN=globals().setdefault('LAN',{});LAN[la_]=LAN.get(la_,0)+1
            rk_=np.array([line.distance(Point(*p_)) for p_ in ex]);ci_=int(rk_.argmin());pc_,pa_,pb_=ex[ci_],ex[ci_-1],ex[(ci_+1)%len(ex)]
            d1_=(pa_-pc_)/(np.linalg.norm(pa_-pc_)+1e-6);d2_=(pb_-pc_)/(np.linalg.norm(pb_-pc_)+1e-6);square_=abs(float(d1_@d2_))<.35 and min(math.dist(pa_,pc_),math.dist(pb_,pc_))>7 and rk_[ci_]<45 and pg.buffer(-.3).contains(Point(*(pc_+(d1_+d2_)*1.5)))
            if la_=='spanish' and square_ and r_.random()<.62: # a square corner tower under its own tiled roof
                q_=pc_+(d1_+d2_)*1.86;ty_=top+3.3;pp_=Polygon([q_+d1_*2+d2_*2,q_-d1_*2+d2_*2,q_-d1_*2-d2_*2,q_+d1_*2-d2_*2]);side(pp_,base+3.3,ty_,24)
                for dd_,oo_ in((d1_,d2_),(d2_,d1_),(-d1_,d2_),(-d2_,d1_)):MOD.append((q_[0]+dd_[0]*2.0,top,q_[1]+dd_[1]*2.0,math.atan2(dd_[0],dd_[1]),34,seed));
                C4=[q_+(d1_*u_+d2_*v_)*2.55 for u_,v_ in((1,1),(-1,1),(-1,-1),(1,-1))]
                for p0,p1 in zip(C4,C4[1:]+C4[:1]):
                    m_=(p0+p1)/2-q_;m_/=np.linalg.norm(m_);V.append(((p0[0],ty_,p0[1],0,0),(p1[0],ty_,p1[1],1.27,0),(q_[0],ty_+1.75,q_[1],.64,.75),(float(m_[0]*.55),.83,float(m_[1]*.55)),21,seed))
                pp2=Polygon(C4);side(pp2,ty_-.16,ty_+.02,20);flat(pp2,((ty_-.16,-1),))
            if la_=='deco' and square_ and nf>=2 and r_.random()<.7: # a stepped pylon marking the corner
                q_=pc_+(d1_+d2_)*.75;hh_=top+(3.4 if nf<4 else 4.6)
                for w_,y1_ in((1.35,hh_-1.6),(1.0,hh_-.7),(.62,hh_)):box_(q_[0],q_[1],d1_,w_,w_,base+3.4,y1_,18 if w_>1.2 else 20)
        BL_=[]
        EDG=[]
        for a,b in zip(ex,np.roll(ex,-1,0)):
            L=math.dist(a,b)
            if L<.25:continue
            if k=='ama' and stucco and L>12:
                m_=int(round(L/rng.uniform(7.5,10.5)));cu=np.concatenate([[0],np.cumsum([rng.uniform(.8,1.25) for _ in range(m_)])]);cu/=cu[-1]
                for u0,u1 in zip(cu[:-1],cu[1:]):EDG.append((a+(b-a)*u0,a+(b-a)*u1,rng.randrange(1,251),0 if skirt else rng.choice([0,0,.5,.9,1.3])))
            else:EDG.append((a,b,seed,0))
        seed0=seed
        for a,b,seed,up_ in EDG:
            L=math.dist(a,b)
            nr_=(-(b[1]-a[1])/L*-1,0,-(b[0]-a[0])/L) ;nr_=((b[1]-a[1])/L,0,-(b[0]-a[0])/L)
            pc=Point((a[0]+b[0])/2+nr_[0]*.3,(a[1]+b[1])/2+nr_[2]*.3)
            if pg.contains(pc):nr_=(-nr_[0],0,-nr_[2])
            if stucco and L>1.6:
                nb=max(1,int(round(L/(3.1 if k=='ama' else 3.7))));lay=(22 if d<95 else 25) if k=='ama' else ((23 if shop else 24) if d<70 else (26 if shop else 27))
                if L<2.3:nb=0
                quad(a,b,lo,lo,top+up_,top+up_,0,nb if nb else .02,(lo-base)/3.3,(top-base+min(up_,.45))/3.3,lay,seed,nr_)
                AO=am_front(a,b,seed,nr_,base,lo,top,nb,nf,d,own_,up_,skirt,0,0) if k=='ama' and d<190 else {}
                PO={}
                if la_ and L>4.2 and line.distance(pc)<52 and not blocked((a[0]+b[0])/2+nr_[0]*1.4,(a[1]+b[1])/2+nr_[2]*1.4,own_):
                    ua=np.array([b[0]-a[0],b[1]-a[1]])/L;na=np.array([nr_[0],nr_[2]]);a0_=np.array(a,float);cl_=line.distance(pc)<30;bw_=L/max(nb,1)
                    PT=lambda s_,e_:a0_+ua*s_+na*e_
                    def bx(s0,s1,e0,e1,y0_,y1_,ly=20,cap=True):
                        c0_,c1_,d0_,d1__=PT(s0,e0),PT(s1,e0),PT(s0,e1),PT(s1,e1);uw=(s1-s0)/3.3
                        quad(d0_,d1__,y0_,y0_,y1_,y1_,0,uw,(y0_-base)/3.3,(y1_-base)/3.3,ly,seed,nr_)
                        for p_,q_,sg_ in((c0_,d0_,-1),(d1__,c1_,1)):quad(p_,q_,y0_,y0_,y1_,y1_,0,(e1-e0)/3.3,(y0_-base)/3.3,(y1_-base)/3.3,ly,seed,(float(ua[0]*sg_),0,float(ua[1]*sg_)))
                        if cap:
                            for yy_,up__ in((y1_,1),(y0_,-1)):V.append(((c0_[0],yy_,c0_[1],0,0),(c1_[0],yy_,c1_[1],1,0),(d1__[0],yy_,d1__[1],1,.1),(c0_[0],yy_,c0_[1],0,0),(d1__[0],yy_,d1__[1],1,.1),(d0_[0],yy_,d0_[1],0,.1),(0,up__,0),20,seed))
                    ft=1 if shop or nf>2 else 0
                    if step_dn:ft=min(nf-1,max(ft,math.ceil((float(th.max())+2.2-base)/3.3)))
                    if la_=='modern' and nb>=2:
                        k_=1 if nb<5 else 2;st_=int(seed)%2;o_=1.0 if line.distance(Point(*PT(L/2,1.2)))>HW+3 else .45
                        i__=st_
                        while i__+k_<=nb:
                            f1=max(1,nf-(1 if nf>=4 and (i__//(k_+1))%2 else 0))
                            if nf>1:bx(i__*bw_+.12,(i__+k_)*bw_-.12,0,o_,base+3.3*ft-.1,base+f1*3.3+(.75 if f1==nf else -.05),18)
                            for i2 in range(i__,i__+k_):
                                for f2 in range(ft,f1):PO[(i2,f2)]=o_
                            i__+=k_+1+(1 if nb>7 and i__%3==0 else 0)
                        bx(-.1,L+.1,0,.42,top-.05,top+.20)
                        if ft:bx(-.05,L+.05,0,.85,base+3.02,base+3.26,20)
                        if nf==1:bx(L*.06,L*.42,0,.22,base+.0,top+1.1,18)
                    elif la_=='deco':
                        for i__ in range(nb+1):
                            mid_=abs(i__-nb/2)<1.6;s_=min(L-.24,max(.24,i__*bw_));bx(s_-.24,s_+.24,0,.30,base+(3.35 if shop else 0),top+(1.5 if mid_ else .75),20)
                        for w_,y_,e_ in((.24,1.0,.12),(.15,1.75,.16),(.07,2.4,.20)):bx(L*(.5-w_),L*(.5+w_),-.22,e_,top-.05,top+y_,18 if w_>.2 else 20)
                        bx(0,L,0,.14,top-.55,top-.40,18,False);bx(0,L,0,.14,top-.30,top-.15,18,False)
                        if shop:bx(-.1,L+.1,0,.16,base+3.3,base+3.62,18)
                        for f2 in range(1,nf):bx(0,L,0,.10,base+f2*3.3+.02,base+f2*3.3+.62,18,False)
                    elif la_=='grand':
                        bx(-.45,L+.45,0,.50,base+3.26,base+3.62);bx(-.3,L+.3,0,.30,base+3.62,base+3.82)
                        for i__ in range(0,nb+1):
                            s_=min(L-.36,max(.36,i__*bw_));w_=.36 if i__%2==0 else .20;bx(s_-w_,s_+w_,0,.32 if i__%2==0 else .18,base+3.8,top-1.5)
                            if i__%2==0:bx(s_-.50,s_+.50,0,.42,base+3.8,base+4.5);bx(s_-.44,s_+.44,0,.42,top-1.9,top-1.66);bx(s_-.54,s_+.54,0,.52,top-1.66,top-1.36);bx(s_-.42,s_+.42,-.2,.34,top+.55,top+1.55);bx(s_-.24,s_+.24,-.05,.20,top+1.55,top+2.2);bx(s_-.12,s_+.12,.0,.15,top+2.2,top+2.9)
                        for i__ in range(nb):
                            s_=(i__+.5)*bw_
                            for f2 in range(1,nf):bx(s_-1.12,s_+1.12,0,.20,base+f2*3.3+.70,base+f2*3.3+.82,20,cl_)
                            for f2 in (2,4):bx(s_-.95,s_+.95,0,.12,base+f2*3.3+.05,base+f2*3.3+.55,20,False);bx(s_-.55,s_+.55,.1,.20,base+f2*3.3+.16,base+f2*3.3+.44,20,False)
                        bx(-.1,L+.1,0,.16,top-1.36,top-.62);bx(-.3,L+.3,0,.52,top-.42,top-.20);bx(-.55,L+.55,0,.95,top-.20,top+.22);bx(-.35,L+.35,-.1,.60,top+.22,top+.50)
                        m_=int(L/.62)
                        for q__ in range(m_):s_=(q__+.5)*L/m_;bx(s_-.13,s_+.13,.14,.46,top-.66,top-.42,20,False);bx(s_-.09,s_+.09,.16,.34,top+.50,top+1.22,20,False)
                        bx(-.1,L+.1,.08,.42,top+1.22,top+1.40)
                    elif la_=='bank':
                        for i__ in range(nb+1):s_=min(L-.34,max(.34,i__*bw_));w_=.62 if i__ in(0,nb) else .30;bx(s_-w_ if i__ else 0,s_+w_ if i__<nb else L,0,.42 if i__ in(0,nb) else .30,base+(3.5 if shop else 0),top+(1.5 if i__ in(0,nb) else 1.0))
                        for i__ in range(nb):
                            s_=(i__+.5)*bw_;bx(s_-.07,s_+.07,0,.16,base+(3.5 if shop else 0),top-.5,20,False)
                            for f2 in range(1,nf):bx(s_-bw_/2+.3,s_+bw_/2-.3,0,.12,base+f2*3.3-.25,base+f2*3.3+.50,20,False);bx(s_-.42,s_+.42,.1,.19,base+f2*3.3-.10,base+f2*3.3+.34,20,False)
                        bx(-.2,L+.2,0,.48,top-.55,top-.25);bx(-.1,L+.1,-.1,.26,top-.05,top+.72)
                        if shop:bx(-.3,L+.3,0,.55,base+3.26,base+3.62);bx(-.15,L+.15,0,.34,base+6.7,base+6.95)
                    elif la_=='stream':
                        for f2 in range(nf):
                            for g_ in(.0,.22,.44):bx(-.05,L+.05,0,.10,base+f2*3.3+2.72+g_,base+f2*3.3+2.82+g_,20,cl_)
                        bx(-.6,L+.6,0,1.35,base+2.98,base+3.22,20);bx(-.62,L+.62,1.30,1.38,base+2.98,base+3.32,18,False);bx(L*.5-1.4,L*.5+1.4,-.1,.2,top-.1,top+1.7,18);bx(L*.5-.12,L*.5+.12,-.1,.55,top-1.2,top+2.6,20)
                    elif la_=='brick':
                        bx(-.15,L+.15,0,.62,top+.10,top+.42);bx(-.08,L+.08,0,.34,top-.28,top+.10);bx(0,L,0,.12,top-1.0,top-.86,20,False)
                        if cl_:
                            m_=int(L/.85)
                            for q__ in range(m_):bx((q__+.5)*L/m_-.13,(q__+.5)*L/m_+.13,.34,.56,top-.26,top+.10,20,False)
                        if shop or nf>2:bx(-.05,L+.05,0,.30,base+3.24,base+3.50)
                        for i__ in range(nb):
                            for f2 in range(1 if shop else 0,nf):s_=(i__+.5)*bw_;bx(s_-.95,s_+.95,0,.16,base+f2*3.3+2.42,base+f2*3.3+2.66,20,False)
                    elif la_=='spanish':
                        y0_,y1_,ee=top-.10,top+.80,.78;sl_=math.hypot(ee,y1_-y0_);p0,p1,p2,p3=PT(-.45,ee),PT(L+.45,ee),PT(L+.1,0),PT(-.1,0);nt=(float(na[0]*.75),.66,float(na[1]*.75))
                        for A__,B__,C__ in(((p0,y0_,0,0),(p1,y0_,(L+.9)/4,0),(p2,y1_,(L+.5)/4,sl_/4)),((p0,y0_,0,0),(p2,y1_,(L+.5)/4,sl_/4),(p3,y1_,.1,sl_/4))):V.append(tuple((q_[0][0],q_[1],q_[0][1],q_[2],q_[3]) for q_ in(A__,B__,C__))+(nt,21,seed))
                        bx(-.40,L+.40,.0,.72,top-.22,top-.12)
                        if cl_:
                            m_=int(L/.95)
                            for q__ in range(m_):bx((q__+.5)*L/m_-.07,(q__+.5)*L/m_+.07,0,.66,top-.42,top-.22,18,False)
                        if nf>1:bx(0,L,0,.10,base+3.3,base+3.46,20,False)
                        if shop:
                            for i__ in range(nb+1):s_=min(L-.3,max(.3,i__*bw_));bx(s_-.3,s_+.3,0,.24,base,base+3.3,20)
                    if step_dn and not shop and nb>=2 and '_la' not in t:
                        for i__ in range(nb): # garages where the ground floor is a plain retaining wall
                            s_=(i__+.5)*bw_;g_=float(TH([PT(s_,.6)[0]],[PT(s_,.6)[1]])[0]);cb_=base+ft*3.3-.35
                            if cb_-g_>2.5 and (i__+int(seed))%3!=2:bx(s_-1.32,s_+1.32,0,.10,g_-.3,g_+2.42,20,False);bx(s_-1.18,s_+1.18,.0,.13,g_-.3,g_+2.24,18,False)
                    if '_la' not in t and (shop or t.get('building')=='hotel') and L>9 and cl_ and not BL_ and r_.random()<.62: # a blade sign over the pavement
                        s_=L-1.3 if r_.random()<.5 else 1.3;hh_=min(6.6,max(2.8,(top-base)-3.0));p_=PT(s_,.98)
                        if line.distance(Point(*PT(s_,1.8)))>HW+1.6:BL_.append(1);out.setdefault('blade',[]).append([round(float(p_[0]),2),round(base+3.6+(.3 if nf>1 else .0),2),round(float(p_[1]),2),round(math.atan2(nr_[0],nr_[2]),3),round(hh_,2),rng.randrange(8)])
                if d<190 and L>1.2 and top-lo>4:
                    tx_,ty_=(b[0]-a[0])/L,(b[1]-a[1])/L
                    def ledge(y0_,y1_,e_):
                        a2=(a[0]+nr_[0]*e_-tx_*e_,a[1]+nr_[2]*e_-ty_*e_);b2=(b[0]+nr_[0]*e_+tx_*e_,b[1]+nr_[2]*e_+ty_*e_)
                        quad(a2,b2,y0_,y0_,y1_,y1_,0,1,0,.05,20,seed,nr_)
                        for yy_,up__ in((y1_,1),(y0_,-1)):V.append(((a[0],yy_,a[1],0,0),(b[0],yy_,b[1],1,0),(b2[0],yy_,b2[1],1,.1),(a[0],yy_,a[1],0,0),(b2[0],yy_,b2[1],1,.1),(a2[0],yy_,a2[1],0,.1),(0,up__,0),20,seed))
                    if k=='ama':
                        if not skirt:ledge(top+up_-.24,top+up_+.02,.26)
                        if d<120 and h>6:ledge(base+3.22,base+3.36,.09)
                    else:
                        ledge(top-.10,top+.03,.10)
                if nb and d<(95 if k=='ama' else 70):
                    ang=math.atan2(nr_[0],nr_[2]);bal=bstyle<.72 and L>6;stair=nb//2 if k=='tlv' and nb>=3 and ((bh and (bzone is None or bzone.distance(Point((a[0]+b[0])/2+nr_[0]*.3,(a[1]+b[1])/2+nr_[2]*.3))>.4)) or (not bh and int(seed)%5<2)) else -1;door=int(seed)%nb if k=='ama' and nb>=2 else -1
                    ux_,uy_=(b[0]-a[0])/L,(b[1]-a[1])/L;bw_lim=L/nb
                    # drainpipes at the party walls, meters at street level
                    if L>5 and not blocked(a[0]+ux_*.3+nr_[0]*.3,a[1]+uy_*.3+nr_[2]*.3,own_):
                        for f_ in range(nf):
                            if base+f_*3.3>lo+.2:MOD.append((a[0]+ux_*.28,base+f_*3.3,a[1]+uy_*.28,ang,10,seed))
                        if not shop and rng.random()<.5 and base>lo-2:MOD.append((a[0]+ux_*L/nb,base,a[1]+uy_*L/nb,ang,11,seed)) if nb>1 else None
                        if not shop and rng.random()<.5:MOD.append((b[0]-ux_*.5,base+.1,b[1]-uy_*.5,ang,18,seed))
                    for i_ in range(nb):
                        t_=(i_+.5)/nb;mx,my=a[0]+(b[0]-a[0])*t_,a[1]+(b[1]-a[1])*t_
                        ct_=max(cover(mx+nr_[0]*.25,my+nr_[2]*.25,own_),cover(mx+nr_[0]*1.2,my+nr_[2]*1.2,own_))
                        for f_ in range(nf):
                            if base+f_*3.3+.5<ct_:continue
                            if i_==stair:
                                MOD.append((mx,base+f_*3.3,my,ang,12,seed));continue
                            if (i_,f_) in AO:
                                ty,o_=AO[(i_,f_)];MOD.append((mx+nr_[0]*o_,base+f_*3.3,my+nr_[2]*o_,ang,ty,seed));continue
                            if i_==door and f_==0 and base>=lo+.9:
                                MOD.append((mx,base,my,ang,14,seed));continue
                            if bh and not(shop and f_==0):
                                y_=base+f_*3.3;inz=bzone is not None and bzone.distance(Point(mx+nr_[0]*.3,my+nr_[2]*.3))<.3
                                if f_==0:MOD.append((mx,base,my,ang,37,seed));continue
                                if rng.random()<.02:continue
                                ty=35 if inz and (i_+int(seed//5))%3 else 36
                                MOD.append((mx,y_,my,ang,ty,seed))
                                if inz and d<80 and rng.random()<.35:oo=rng.uniform(-1.1,1.1);GREEN.append([round(float(mx+ux_*oo+nr_[0]*.95),2),round(float(y_+.1),2),round(float(my+uy_*oo+nr_[2]*.95),2),11])
                                if not inz and rng.random()<.10:MOD.append((mx+ux_*1.45,y_,my+uy_*1.45,ang,5,seed))
                                continue
                            if k=='lax' and not(shop and f_==0):
                                y_=base+f_*3.3
                                if y_<lo+.5 or rng.random()<.04:continue
                                if step_dn and float(TH([mx+nr_[0]*.4],[my+nr_[2]*.4])[0])>y_+.45:continue
                                if f_==0 and i_==int(seed)%nb and not skirt:continue
                                if la_:
                                    o_=PO.get((i_,f_),0);z_=(i_*7+int(seed))%5
                                    ty={'modern':(36 if o_ else 13 if f_>0 and z_<3 else 35 if f_>0 else 33),'deco':(33 if z_<2 else 32),'stream':36,'grand':(34 if f_==nf-1 else 3 if f_==1 and i_%2==0 else 33 if i_%2 else 32),'bank':(32 if bw_lim<3.3 else 33),'brick':(32 if z_ else 33),'spanish':(34 if (i_+f_)%2==0 or z_==1 else 33 if z_<3 else 32)}[la_]
                                    if la_=='modern' and int(seed)%3==0 and o_:ty=33
                                    if la_=='brick' and nf>=3 and i_==nb//2 and nb>=3 and 0<f_ and L>11:MOD.append((mx,y_,my,ang,23,seed))
                                    if ty==36 and bw_lim<3.6:ty=33
                                    MOD.append((mx+nr_[0]*o_,y_,my+nr_[2]*o_,ang,ty,seed))
                                    if f_>0 and not o_ and ty in(32,33) and rng.random()<.07:MOD.append((mx+ux_*1.35,y_,my+uy_*1.35,ang,5,seed))
                                    if ty==13 and d<60 and rng.random()<.4:GREEN.append([round(float(mx+ux_*rng.uniform(-1,1)+nr_[0]*1.0),2),round(float(y_+.28),2),round(float(my+uy_*rng.uniform(-1,1)+nr_[2]*1.0),2),11])
                                    continue
                                ap=t.get('building') in('apartments','hotel') and bal and bstyle<.34 and i_%2==0 and f_>0
                                MOD.append((mx,y_,my,ang,(6 if bstyle<.2 else 3) if ap else (33 if (int(seed)+i_)%3==0 or L/nb>4.4 else 34 if int(seed)%6==1 else 32),seed))
                                if f_>0 and rng.random()<.03:MOD.append((mx+ux_*1.3,y_,my+uy_*1.3,ang,5,seed))
                                continue
                            if kk=='tlv' and f_==0:
                                if shop:MOD.append((mx,base,my,ang,7,seed)) if rng.random()<.5 else None
                                elif rng.random()<.7:MOD.append((mx,base,my,ang,4,seed))
                                continue
                            y_=base+f_*3.3
                            if y_<lo+.6 or rng.random()<.05:continue
                            if k=='ama':ty=(17 if int(seed)%4==0 else 1) if f_>0 and ((i_+int(seed))%3==0 or bstyle<.25) else (2 if rng.random()<.22 else 0)
                            else:
                                ty=(13 if bstyle<.24 else 3 if bstyle<.45 else 6) if bal and (i_%2==0 or bstyle<.2) else 4
                                if ty==4 and rng.random()<.4:MOD.append((mx+(b[0]-a[0])/L*1.25,y_,my+(b[1]-a[1])/L*1.25,ang,5,seed))
                            MOD.append((mx,y_,my,ang,ty,seed))
                            if ty in(0,1,4,6) and f_>0 and rng.random()<(.10 if k=='ama' else .06):MOD.append((mx,y_+(.72 if ty in(0,4) else 1.0),my,ang,15,rng.randrange(1,251)))
                            if ty in(0,2,4) and f_>0 and rng.random()<.05:MOD.append((mx+ux_*1.3,y_+1.6,my+uy_*1.3,ang,16,seed))
                            if ty in(1,3,6,13,17) and d<60:
                                for q_ in range(rng.choice([0,0,1,2] if k=='ama' else [0,0,0,1,2])):
                                    oo=rng.uniform(-.85,.85) if ty in(1,17) else rng.uniform(-1.35,1.35);nn_=.62 if ty==1 else .5 if ty==17 else 1.0
                                    GREEN.append([round(float(mx+(b[0]-a[0])/L*oo+nr_[0]*nn_),2),round(float(y_+(.12 if ty in(1,17) else .28)),2),round(float(my+(b[1]-a[1])/L*oo+nr_[2]*nn_),2),12 if k=='ama' and rng.random()<.45 else 11])
                continue
            if twr>=0:
                if L>1.6:quad(a,b,lo,lo,MAIN,MAIN,0,max(1,round(L/3.5))/4,(lo-base)/14,(MAIN-base)/14,tk,seed,nr_)
                else:quad(a,b,lo,lo,MAIN,MAIN,0,.02,0,.2,20,seed,nr_)
                continue
            w=WD[fam] if fam<7 else 10;hh=TH_[fam] if fam<7 else 10;reps=max(.25,round(L/w*4)/4) if L<w*2.2 else round(L/w);uo=rng.randrange(4)/4 if reps<1 else 0
            if k=='ama':quad(a,b,lo,lo,top,top,0,max(1,round(L/3.4)) if L>2.3 else .02,(lo-base)/3.6,(top-base)/3.6,25,seed,nr_);continue
            quad(a,b,lo,lo,top,top,uo,uo+reps,(lo-base)/hh,(top-base)/hh,layer if L>1.6 else 20,seed,nr_)
        seed=seed0
        # rooftop water tanks and solar panels
        if kk=='tlv' and d<150 and h<46 and area>70 and not skirt and twr<0:
            pi_=pg.buffer(-2)
            if not pi_.is_empty:
                bx0,by0,bx1,by1=pi_.bounds
                for _ in range(min(16,int(area/38)+1)):
                    X_,Y_=rng.uniform(bx0,bx1),rng.uniform(by0,by1)
                    if pi_.contains(Point(X_,Y_)):MOD.append((X_,top-.7,Y_,2.9+rng.uniform(-.12,.12),8 if rng.random()<.72 else 9,seed)) if k!='lax' else None
                if area>110:
                    q_=pi_.representative_point();MOD.append((q_.x,top-.7,q_.y,2.9,19,seed))
                    if rng.random()<.4 and pi_.contains(Point(q_.x+4,q_.y)):MOD.append((q_.x+4,top-.7,q_.y,2.9,20,seed))
        # a real closed tiled roof on larger and irregular houses: rings stepping up and in, so there is no open back to look into
        capped=False
        ox_,oz_=float(c.x),float(c.y)
        def tile3(A_,B_,C_):
            n_=np.cross(np.subtract(B_,A_),np.subtract(C_,A_)).astype(float);l_=np.linalg.norm(n_)
            if l_<1e-4:return
            n_/=l_;n_=n_ if n_[1]>0 else -n_;hz=np.array([-n_[2],0,n_[0]]);hl_=np.linalg.norm(hz);hz=hz/hl_ if hl_>.05 else np.array([1.,0,0]);dn=np.cross(n_,hz)
            V.append(tuple((float(p[0]),float(p[1]),float(p[2]),float(np.dot(np.subtract(p,(ox_,top,oz_)),hz)/4),float(np.dot(np.subtract(p,(ox_,top,oz_)),dn)/4)) for p in(A_,B_,C_))+(tuple(float(v) for v in n_),21,seed))
        def ring(outer,yo,inner,yi):
            P_=[np.array(outer.exterior.coords)[:-1]]+([np.array(inner.exterior.coords)[:-1]] if inner is not None else []);A2=np.concatenate(P_);Y=np.concatenate([[yo]*len(P_[0])]+([[yi]*len(P_[1])] if len(P_)>1 else []));T_=earcut.triangulate_float64(A2.astype(float),np.cumsum([len(q) for q in P_]).astype(np.uint32)).reshape(-1,3)
            for f in T_:tile3(*[(A2[m][0],Y[m],A2[m][1]) for m in f])
        if skirt and not hip:
            big=lambda g:None if g.is_empty else (g if g.geom_type=='Polygon' else max(g.geoms,key=lambda q:q.area))
            rcur_=big(pg.buffer(.42,join_style=2,mitre_limit=2.));y_=top+.05
            for a,b in zip(np.array(rcur_.exterior.coords)[:-1],np.array(rcur_.exterior.coords)[1:]):
                L=math.dist(a,b)
                if L<.05:continue
                nn=((b[1]-a[1])/L,0,-(b[0]-a[0])/L)
                if rcur_.contains(Point((a[0]+b[0])/2+nn[0]*.05,(a[1]+b[1])/2+nn[2]*.05)):nn=(-nn[0],0,-nn[2])
                quad(a,b,top-.17,top-.17,y_,y_,0,1,0,.1,20,seed,nn)
            for st in(1.5,1.5,1.5,1.5):
                nx=big(rcur_.buffer(-st,join_style=2,mitre_limit=2.))
                if nx is None or nx.area<3 or not rcur_.contains(nx):break
                ring(Polygon(rcur_.exterior),y_,Polygon(nx.exterior),y_+st*.40);rcur_=nx;y_+=st*.40
            ring(Polygon(rcur_.exterior),y_,None,0);capped=True
        # chimneys, and on flat roofs the stair head and tanks that break up every real skyline
        def bx(cx_,cz_,w_,d_,y0_,y1_,an,lay_):
            ca,sa=math.cos(an),math.sin(an);R_=lambda u,v:(cx_+u*ca-v*sa,cz_+u*sa+v*ca);q4=[R_(-w_/2,-d_/2),R_(w_/2,-d_/2),R_(w_/2,d_/2),R_(-w_/2,d_/2)]
            for a,b in zip(q4,q4[1:]+q4[:1]):
                L=math.dist(a,b);nn=((b[1]-a[1])/L,0,-(b[0]-a[0])/L);mx_,mz_=(a[0]+b[0])/2-cx_,(a[1]+b[1])/2-cz_
                if nn[0]*mx_+nn[2]*mz_<0:nn=(-nn[0],0,-nn[2])
                quad(a,b,y0_,y0_,y1_,y1_,0,.02,.1,.1+(y1_-y0_)/3.3,lay_,seed,nn)
            V.append(((q4[0][0],y1_,q4[0][1],0,0),(q4[1][0],y1_,q4[1][1],1,0),(q4[2][0],y1_,q4[2][1],1,1),(q4[0][0],y1_,q4[0][1],0,0),(q4[2][0],y1_,q4[2][1],1,1),(q4[3][0],y1_,q4[3][1],0,1),(0,1,0),20,seed))
        rq=random.Random(own_*17+3);in2=pg.buffer(-1.1)
        if not in2.is_empty and stucco:
            in2=in2 if in2.geom_type=='Polygon' else max(in2.geoms,key=lambda g:g.area);mr_=pg.minimum_rotated_rectangle;mc_=np.array(mr_.exterior.coords);an_=math.atan2(mc_[1][1]-mc_[0][1],mc_[1][0]-mc_[0][0]);x0_,z0_,x1_,z1_=in2.bounds
            def spot(m):
                for _ in range(12):
                    u,v=rq.uniform(x0_,x1_),rq.uniform(z0_,z1_)
                    if in2.contains(Point(u,v).buffer(m)):return u,v
            if k=='ama' or skirt:
                for _ in range(rq.choice([1,1,2] if k=='ama' else [0,1,1])):
                    s_=spot(.35)
                    if s_:w_=rq.uniform(.5,.85);h_=rq.uniform(1.5,2.3);bx(s_[0],s_[1],w_,w_*.8,top-.7,top+h_ if (skirt or hip) else top+h_*.6,an_,25);bx(s_[0],s_[1],w_+.18,w_*.8+.18,(top+h_ if (skirt or hip) else top+h_*.6),(top+h_ if (skirt or hip) else top+h_*.6)+.12,an_,20)
            elif d>=70 and h<46 and area>80:
                s_=spot(1.6)
                if s_:bx(s_[0],s_[1],rq.uniform(2.8,4.6),rq.uniform(2.6,3.4),top-.7,top+rq.uniform(1.9,2.7),an_,27)
                for _ in range(rq.choice([1,2,2,3])):
                    s_=spot(.6)
                    if s_:bx(s_[0],s_[1],rq.uniform(.9,1.6),.9,top-.1,top+rq.uniform(.7,1.3),an_,20)
        if k=='ama' and stucco and not skirt and not hip and d<420 and h<20 and top-base>3:am_roof(pg,base,top,seed,own_,d,area)
        # tiled hip roof on compact houses
        if hip:
            mr=pg.minimum_rotated_rectangle;mc=np.array(mr.exterior.coords)[:4] if mr.geom_type=='Polygon' else None
            if hip:
                e1=mc[1]-mc[0];e2=mc[2]-mc[1]
                if np.linalg.norm(e1)<np.linalg.norm(e2):mc=np.roll(mc,-1,0);e1=mc[1]-mc[0];e2=mc[2]-mc[1]
                l1,l2=np.linalg.norm(e1),np.linalg.norm(e2)
                if l2>3 and l1<34:
                    x_=e1/l1;y__=e2/l2;c_=mc.mean(0);hl,hw_=l1/2+.45,l2/2+.45;rh=hw_*.42;rl=max(hl-hw_,.05);ey=top+.06
                    W_=lambda u,v:c_+x_*u+y__*v
                    def fan(ps,nr2):
                        nv=np.array([x_[0]*nr2[0]+y__[0]*nr2[1],1,x_[1]*nr2[0]+y__[1]*nr2[1]]);nv/=np.linalg.norm(nv)
                        al=(lambda u,v:u) if abs(nr2[1])>abs(nr2[0]) else (lambda u,v:v);dn_=(lambda u,v:abs(v)) if abs(nr2[1])>abs(nr2[0]) else (lambda u,v:abs(u))
                        pp=[(W_(u,v)[0],y_,W_(u,v)[1],al(u,v)/4,-dn_(u,v)*1.08/4) for u,v,y_ in ps]
                        for q_ in range(1,len(pp)-1):V.append((pp[0],pp[q_],pp[q_+1],(float(nv[0]),float(nv[1]),float(nv[2])),21,seed))
                    fan([(-hl,-hw_,ey),(hl,-hw_,ey),(rl,0,ey+rh),(-rl,0,ey+rh)],(0,-.42));fan([(hl,hw_,ey),(-hl,hw_,ey),(-rl,0,ey+rh),(rl,0,ey+rh)],(0,.42))
                    fan([(hl,-hw_,ey),(hl,hw_,ey),(rl,0,ey+rh)],(.42,0));fan([(-hl,hw_,ey),(-hl,-hw_,ey),(-rl,0,ey+rh)],(-.42,0))
                    # eaves board
                    for (u0,v0),(u1,v1),nn_ in(((-hl,-hw_),(hl,-hw_),(0,-1)),((hl,-hw_),(hl,hw_),(1,0)),((hl,hw_),(-hl,hw_),(0,1)),((-hl,hw_),(-hl,-hw_),(-1,0))):
                        quad(W_(u0,v0),W_(u1,v1),ey-.22,ey-.22,ey+.02,ey+.02,0,1,0,.1,20,seed,(float(x_[0]*nn_[0]+y__[0]*nn_[1]),0,float(x_[1]*nn_[0]+y__[1]*nn_[1])))
        # parapet + roof
        ri=np.array(pg.exterior.coords)[:-1].astype(float);vv=ri;ix=earcut.triangulate_float64(vv,np.array([len(vv)],np.uint32)).reshape(-1,3);rt=(MAIN-.02 if twr>=0 else top-.7) if h>6 else top
        for f in ix:
            A_,B_,C_=vv[f[0]],vv[f[1]],vv[f[2]];V.append(((A_[0],rt,A_[1],(A_[0]-ox_)/4,(A_[1]-oz_)/4),(B_[0],rt,B_[1],(B_[0]-ox_)/4,(B_[1]-oz_)/4),(C_[0],rt,C_[1],(C_[0]-ox_)/4,(C_[1]-oz_)/4),(0,1,0),21,seed))
    np.array([(x,y,z,a_) for x,y,z,a_,_,_ in MOD],'f4').tofile(f'{k}_mod_f.bin');np.array([(t_,sd) for *_,t_,sd in MOD],'u1').tofile(f'{k}_mod_b.bin');print('modules',len(MOD),'green',len(GREEN));out['green']=GREEN
    print(globals().get('AMN'));print('top storeys',sub_,'dropped',dropped,'polys',len(V));json.dump(lm,open(f'{k}_lm.json','w'))
    PP,NN,UU,LL,SS=[],[],[],[],[]
    for v in V:
        ps=v[:-3];
        for i in range(0,len(ps),3):
            tri=[np.array(p) for p in ps[i:i+3]];g=np.cross(tri[1][:3]-tri[0][:3],tri[2][:3]-tri[0][:3])
            if np.dot(g,v[-3])<0:tri=[tri[0],tri[2],tri[1]]
            for p in tri:PP.append(p[:3]);UU.append(p[3:]);NN.append(v[-3]);LL.append(v[-2]);SS.append(v[-1])
    np.savez(f'{k}_b.npz',P=np.array(PP,'f4'),N=np.array(NN,'f4'),U=np.array(UU,'f4'),L=np.array(LL,'u1'),S=np.array(SS,'u1'));print('verts',len(PP))
if k=='lax':
    bb_=[];last_=-99;r3=random.Random(5)
    for i in range(20,n-20):
        if i-last_<26 or abs(cur[max(0,i-8):i+9]).max()>.006:continue
        side=r3.choice([-1,1]);o=HW+r3.uniform(7.5,12);x,y=q[i,0]-tan[i,1]*o*side,q[i,1]+tan[i,0]*o*side;tp=max(cover(x+dx_,y+dy_,-1) for dx_ in(-5,0,5) for dy_ in(-3,0,3));g0=float(TH([x],[y])[0]);h_=max(tp-g0,0)
        if h_>10.5 or r3.random()<.3:continue
        last_=i;bb_.append([round(float(x),2),round(g0,2),round(float(y),2),round(max(h_+1.4,6.2),2),round(math.atan2(tan[i,0],tan[i,1])+side*.38,3),len(bb_)%6])
    out['bill']=bb_;print('billboards',len(bb_))
# ---- trees
bt=unary_union([b[0] for b in B if b[0].distance(line)<60]) if k!='tyo' else None
bm=fill([list(b[0].exterior.coords) for b in B]);bd=edt(bm==0)*res
tr=[];rd=G4[...,0]
if kk=='tlv':
    sD=edt(sm==0)*res;side_sand=lambda x,y:k!='lax' and float(sample(sD,x,y))<70
if kk in('tyo','tlv'):
    for side in(-1,1):
        for i in range(0,n,5 if k=='tyo' else 6):
            nx,ny=-tan[i,1],tan[i,0];off=HW+(4.1 if k=='tyo' else 3.9);x,y=q[i,0]+nx*off*side,q[i,1]+ny*off*side
            if T.query([x,y])[0]<HW+2.6 or sample(bd,x,y)<2.2 or sample(sea,x,y)>0:continue
            tr.append((x,y,0 if k=='tyo' else (1 if side_sand(x,y) or rng.random()<(.2 if k!='lax' else .66 if abs(cur[i])<.004 else .15) else 0)))
    ys,xs=np.where((gm>0)&(bd>4))
    for j in rng.sample(range(len(ys)),min(len(ys),4500 if k=='tyo' else 900)):
        x,y=xs[j]*res+gx0,ys[j]*res+gy0;d=T.query([x,y])[0]
        if d<HW+5 or d>300 or sample(sea,x,y)>0:continue
        if any(abs(x-a)+abs(y-b)<7 for a,b,_ in tr[-1200:]):continue
        tr.append((x,y,(0 if rng.random()<.8 else 2) if k=='tyo' else (1 if rng.random()<.55 else 2)))
    if kk=='tlv':
        c_=0;a0=len(tr)
        while len(tr)-a0<(620 if k!='lax' else 2600) and c_<(40000 if k!='lax' else 90000):
            c_+=1;i=rng.randrange(n);o=rng.choice([-1,1])*(HW+6+rng.random()*95);x,y=q[i,0]-tan[i,1]*o,q[i,1]+tan[i,0]*o
            if T.query([x,y])[0]<HW+4.5 or float(sample(bd,x,y))<3.5 or sample(rd,x,y)>92 or sample(sea,x,y)>0 or sample(sm,x,y)>0 or any(abs(x-a)+abs(y-b)<6 for a,b,_ in tr):continue
            tr.append((x,y,rng.choice([0,0,2,2,1])))
    for e in els:
        if e['type']=='node' and e.get('tags',{}).get('natural')=='tree':
            x,y=P(e['lat'],e['lon']);d=T.query([x,y])[0]
            if HW+3<d<120 and sample(bd,x,y)>1.5:tr.append((x,y,(0 if k=='tyo' or not side_sand(x,y) else 1)))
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
    lg=0
    for i in range(3,n-3):
        for sd_ in(-1,1):
            for _ in range(3 if sd_*ss[i]<0 else 1):
                o=sd_*(HW+(1.75+rng.random()**1.5*9 if sd_*ss[i]<0 else 2.2+rng.random()*7));x,y=q[i,0]-tan[i,1]*o,q[i,1]+tan[i,0]*o
                if T.query([x,y])[0]<HW+1.65 or float(sample(bd,x,y))<1.2 or sample(seaD,x,y)>-3 or rng.random()>.35+.65*clus(x*2.2,y*2.2):continue
                tr.append((x,y,9 if rng.random()<.6 else 10));lg+=1
    print('ledge scrub',lg)
    a0=len(tr);c_=0
    while len(tr)-a0<11000 and c_<90000:
        c_+=1;i=rng.randrange(n);o=rng.choice([-1,1])*(HW+30+rng.random()**1.3*520);x,y=q[i,0]-tan[i,1]*o,q[i,1]+tan[i,0]*o
        if sample(seaD,x,y)>-5 or float(sample(bd,x,y))<4 or T.query([x,y])[0]<HW+16 or rng.random()>.25+clus(x*1.4+40,y*1.4)*1.1:continue
        tr.append((x,y,13 if rng.random()<.8 else 7))
    print('far scrub',len(tr)-a0)
    exec(open('rockface.py').read())
if k=='lax':# keep the two theatres in view from the road
    def shut(x,y):
        i=int(T.query([x,y])[1]);s_=i*2;l_=-(x-q[i,0])*tan[i,1]+(y-q[i,1])*tan[i,0];return (5964<s_<6022 and l_>0) or (5866<s_<5932 and l_<0)
    n0_=len(tr);tr=[t for t in tr if not shut(t[0],t[1]) or (t[2]==1 and int(t[0])%3==0 and T.query([t[0],t[1]])[0]<13)];out['bill']=[b_ for b_ in out['bill'] if not shut(b_[0],b_[2])];print('cleared',n0_-len(tr))
if k=='tlv':
    def onsand(x,y):return float(sample(sm,x,y))>0 or (float(sample(sD,x,y))<14)
    n0_=len(tr);tr=[t for t in tr if not (onsand(t[0],t[1]) and (t[2]!=1 or T.query([t[0],t[1]])[0]>HW+4.6))];print('off the sand',n0_-len(tr))
    LH=globals().get('LH') or {}
    for i in range(0,n):
        o=HW+6.4;x,y=q[i,0]-tan[i,1]*o,q[i,1]+tan[i,0]*o;x2,y2=q[i,0]-tan[i,1]*(HW+24),q[i,1]+tan[i,0]*(HW+24)
        if float(sample(sm,x2,y2))<=0 or i%14 not in(1,2,3,5,6,7):continue
        LH[len(tr)]=float(TH([x],[y])[0])+.30;tr.append((x+rng.uniform(-.15,.15),y+rng.uniform(-.15,.15),12))
if k in('ama','lax'):
    rg_=np.random.default_rng(9);m_=1100000 if k=='ama' else 900000;ii=rg_.integers(0,n,m_);oo_=rg_.choice([-1,1],m_)*(HW+(1.9 if k=='ama' else 6.2)+rg_.random(m_)**1.5*(62 if k=='ama' else 46));gx=q[ii,0]-tan[ii,1]*oo_+rg_.normal(0,.9,m_);gy=q[ii,1]+tan[ii,0]*oo_+rg_.normal(0,.9,m_)
    ok_=(T.query(np.c_[gx,gy])[0]>HW+(1.7 if k=='ama' else 5.6))&(sample(bd,gx,gy)>.8)&(sample(seaD,gx,gy)<-3 if k=='ama' else (sample(rd,gx,gy)<70)&(sample(pv_,gx,gy)==0))
    pn=.5+.5*np.sin(gx*.23+1.7*np.sin(gy*.11))*np.sin(gy*.27+1.3*np.sin(gx*.13));ok_&=rg_.random(m_)<.25+.75*pn;gx,gy=gx[ok_],gy[ok_]
    e_=1.2;hx_=(TH(gx+e_,gy)-TH(gx-e_,gy))/(2*e_);hy_=(TH(gx,gy+e_)-TH(gx,gy-e_))/(2*e_);sl_=np.hypot(hx_,hy_);ok_=(sl_<1.0)&((sl_>.05) if k=='lax' else True)
    if k=='ama':ok_&=RK.query(np.c_[gx,gy],distance_upper_bound=.7)[0]>.69
    gx,gy=gx[ok_],gy[ok_];nT=min(len(gx),150000 if k=='ama' else 70000);gx,gy=gx[:nT],gy[:nT];np.stack([gx,TH(gx,gy)-.06,gy],1).astype('f4').tofile(f'/home/claude/veloce/a/city/{k}_grass.bin');print('grass',nT)
xs=np.array([t[0] for t in tr]);ys=np.array([t[1] for t in tr]);hs=TH(xs,ys);LH=globals().get('LH',{})
if k=='ama':
    s_=np.hypot(TH(xs+2,ys)-TH(xs-2,ys),TH(xs,ys+2)-TH(xs,ys-2))/4;hs=hs-np.clip(s_*.75,0,1.5)
for i_,h_ in LH.items():hs[i_]=h_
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
if kk in('tyo','tlv'):
    pk=[];pr=[];gap=13 if k=='tyo' else 16;tk=cKDTree(np.array([(x,y) for x,y,_ in tr]))
    ok=lambda x,y,r:T.query([x,y])[0]>HW+2.2 and float(sample(bd,x,y))>r and sample(sea,x,y)==0
    for side in(-1,1):
        i=2
        while i<n-2:
            run=rng.randrange(2,8)
            for _ in range(run):
                if i>=n-2:break
                o=HW+2.55;x,y=q[i,0]-tan[i,1]*o*side,q[i,1]+tan[i,0]*o*side
                lamp=min(i%gap,gap-i%gap)<2 and ((1 if round(i/gap)%2 else -1)==side)
                if ok(x,y,1.35) and not lamp and abs(cur[i])<.02 and not(kk=='tlv' and sample(sm,x,y)>0):
                    a_=math.atan2(tan[i,0],tan[i,1])+(math.pi if side<0 else 0)+rng.uniform(-.02,.02);pk.append([round(float(x),2),round(float(TH([x],[y])[0]),2),round(float(y),2),round(a_,3),rng.randrange(6),rng.randrange(6)])
                i+=3
            i+=rng.choice([2,4,7,12])
        for i in range(4,n-4,9):
            i+=rng.randrange(-3,4);o=HW+rng.uniform(4.6,6.2);x,y=q[i,0]-tan[i,1]*o*side,q[i,1]+tan[i,0]*o*side
            if not ok(x,y,.7) or tk.query([x,y])[0]<1.6:continue
            pr.append([round(float(x),2),round(float(TH([x],[y])[0]),2),round(float(y),2),round(math.atan2(-tan[i,1]*-side,tan[i,0]*-side),3),rng.choice([0,0,1,2,3,3] if k=='tyo' else [0,1,2,2,3,4,4])])
    out['park']=pk;out['prop']=pr;print('parked',len(pk),'props',len(pr))
if k=='tlv':
    # sunshades stand in ruled blocks, as the beach attendants set them out, with lanes left open to the water
    um=[];r7=random.Random(3)
    for i in range(0,n):
        s_=i*2
        if (s_%148)>116:continue
        for w_ in range(9):
            if s_%4:break
            o=HW+31+w_*4.3;x,y=q[i,0]-tan[i,1]*o,q[i,1]+tan[i,0]*o
            if float(sample(sm,x,y))<=0 or float(sample(sea,x,y))>0 or -float(sample(seaD,x,y))<13 or T.query([x,y])[0]<HW+28:continue
            if r7.random()<.10+.5*(math.sin(s_*.021+w_*.2)>.75):continue
            if any((x-a_)**2+(y-b_)**2<12 for a_,b_,_ in um[-60:]):continue
            um.append((round(float(x)+r7.uniform(-.2,.2),1),round(float(y)+r7.uniform(-.2,.2),1),(s_//148)%4))
    out['umb']=um;print('umbrellas',len(um))
print('la',globals().get('LAN'),'blades',len(out.get('blade',[])));print('towers',globals().get('TWN',-1)+1);print('bauhaus',globals().get('BHN'));json.dump(out,open(f'{k}_city.json','w'));print('ok')
