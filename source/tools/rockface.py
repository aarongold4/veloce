# One continuous limestone face along the mountain side: a fine sheet laid over the terrain and pushed out by the scans' own height maps.
ST=.55;H5=cv2.imread('/home/claude/work/tex/rock/marble_cliff_05_disp.jpg',0).astype(np.float32)/255;H6=cv2.imread('/home/claude/work/tex/rock/marble_cliff_06_disp.jpg',0).astype(np.float32)/255
H5=cv2.resize(H5,(256,256),interpolation=cv2.INTER_AREA);H6=cv2.resize(H6,(256,256),interpolation=cv2.INTER_AREA)
T5,T6=8.25,5.5;NR=46;R0=HW+3.1
smp=lambda A,u,v:map_coordinates(A,[(-v%1)*256,(u%1)*256],order=1,mode='wrap')
def vn2(x,y,s):
    g=np.random.default_rng(s).random((256,256)).astype(np.float32);xi,yi=np.floor(x),np.floor(y);fx,fy=x-xi,y-yi;fx=fx*fx*(3-2*fx);fy=fy*fy*(3-2*fy);a=lambda i,j:g[(yi.astype(int)+j)%256,(xi.astype(int)+i)%256]
    return (a(0,0)*(1-fx)+a(1,0)*fx)*(1-fy)+(a(0,1)*(1-fx)+a(1,1)*fx)*fy
fb=lambda x,y,s:.55*vn2(x,y,s)+.28*vn2(x*2.1+3,y*2.1,s+1)+.17*vn2(x*4.3,y*4.3+7,s+2)
sg_=np.arange(0,(n-1)*2-1,ST);fi=sg_/2;i0=fi.astype(int);ft=(fi-i0)[:,None];QQ=q[i0]*(1-ft)+q[i0+1]*ft;TT=tan[i0]*(1-ft)+tan[i0+1]*ft;TT/=np.hypot(*TT.T)[:,None];RR=ry[i0]*(1-ft[:,0])+ry[i0+1]*ft[:,0]
sd=-ss[i0];mh=np.stack([-TT[:,1]*sd,TT[:,0]*sd],1);o_=np.arange(R0,HW+72,.5);m_=len(sg_)
X=QQ[:,0:1]+mh[:,0:1]*o_;Y=QQ[:,1:2]+mh[:,1:2]*o_;h=TH(X,Y);dr=T.query(np.stack([X,Y],-1).reshape(-1,2))[0].reshape(X.shape)
h=gaussian_filter(h,(1.6,.7));okm=np.minimum.accumulate(dr>=.90*o_,axis=1)
# arc length along each profile, resampled into rows that widen with height
seg=np.hypot(np.diff(h,axis=1),.5);al=np.c_[np.zeros(m_),np.cumsum(seg,1)];rows=np.r_[0,np.cumsum(np.where(np.arange(NR-1)<26,.52,.52*1.085**(np.arange(NR-1)-25)))]
OO=np.zeros((m_,NR));HH=np.zeros((m_,NR));lim=np.array([al[a,max(0,okm[a].sum()-1)] for a in range(m_)])
for a in range(m_):OO[a]=np.interp(rows,al[a],o_);HH[a]=np.interp(rows,al[a],h[a])
# the uphill reach is smoothed along the road so neighbouring profiles stay in step
OO=gaussian_filter(OO,(3,0));dh=np.gradient(HH,axis=1);do=np.gradient(OO,axis=1);ln_=np.hypot(dh,do)+1e-6;slp=dh/np.maximum(do,.02)
XX=QQ[:,0:1]+mh[:,0:1]*OO;YY=QQ[:,1:2]+mh[:,1:2]*OO;BD=sample(bd,XX,YY).astype(float)
U=np.repeat(sg_[:,None],NR,1);V=np.repeat(rows[None],m_,0)
ss_=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
hs_=HH-RR[:,None]
w=ss_(.55,1.05,gaussian_filter(slp,(2.5,1.2)))*ss_(1.2,4.2,BD)*ss_(0,3.,lim[:,None]-V)
chg=np.abs(np.gradient(ss.astype(float)))>0;cd=edt(~chg)*2;w*=ss_(4,16,np.interp(sg_,np.arange(n)*2,cd))[:,None]
ed=np.minimum(sg_,sg_[-1]-sg_);w*=ss_(0,10,ed)[:,None];w=gaussian_filter(w,(4,1.6))*ss_(.45,.8,gaussian_filter(slp,(2.5,1.2)))
# big forms: buttresses and chimneys, slabs that step back along the bedding, then the scans' relief
but=fb(U/13,V/38+HH*0,11);chim=np.abs(fb(U/7.5+.35*vn2(U/9,V/9,5),V/30,21)-.5);bed=HH+1.6*fb(U/22,V/22,31)+U*.05
bs=3.1;bf=(bed/bs)%1;bid=np.floor(bed/bs);jut=vn2(U/6+bid*17.3,bid*3.7,41);step_=(jut-.35)*ss_(0,.10,bf)*ss_(1,.86,bf)
mx=ss_(.38,.62,fb(U/17+5,V/14,51));r5=smp(H5,U/T5,V/T5);r6=smp(H6,U/T6,V/T6);rel=np.clip((r5-H5.mean())/H5.std(),-2.5,2.5)*(1-mx)*.10+np.clip((r6-H6.mean())/H6.std(),-2.5,2.5)*mx*.19
ov=vn2(U/27,V/19,61);slab=vn2(U/4.2+bid*9.1,V/60,81)
D_=1.15+4.2*(but-.42)-1.9*ss_(.075,.0,chim)+1.9*step_+.7*(np.floor(slab*4)/4-.4)+1.1*(ov-.5)*ss_(4,9,V)+rel;D_=np.clip(D_,.35,3.9)*np.minimum(1,.45+V/5.5)
D_=D_*w-1.5*(1-w)
NX=-dh/ln_;NY=do/ln_;OO2=OO+NX*D_;HH2=HH+NY*D_
P3=np.stack([QQ[:,0:1]+mh[:,0:1]*OO2,HH2,QQ[:,1:2]+mh[:,1:2]*OO2],-1)
du=np.gradient(P3,axis=0);dv=np.gradient(P3,axis=1);nr_=np.cross(dv,du);nr_*=np.where(sd<0,-1,1)[:,None,None];nr_/=np.linalg.norm(nr_,axis=-1,keepdims=True)+1e-9
# must point to the road / the sky
tw_=np.stack([-mh[:,0:1]*np.ones(NR),np.ones((m_,NR))*.6,-mh[:,1:2]*np.ones(NR)],-1);fl=(nr_*tw_).sum(-1).mean();nr_*=np.sign(fl);print('rock normal sign',fl)
ao=np.clip(.62+.42*(D_-gaussian_filter(D_,(3,3)))+.30*(D_-gaussian_filter(D_,(9,9))),.12,1)*(.72+.28*ss_(0,1.6,V))
vis=w>.03;print('rock sheet',m_,NR,'solid',vis.mean().round(3))
np.savez(f'ama_rock.npz',P=P3.astype('f4'),N=nr_.astype('f4'),U=U.astype('f4'),V=V.astype('f4'),A=ao.astype('f4'),M=mx.astype('f4'),K=vis)
# plants root where the rock makes a ledge
led=np.argwhere((nr_[...,1]>.80)&(w>.55)&(V>1.5));rng.shuffle(tl_:=led.tolist());used={};c0=len(tr);LH={}
for a,b in tl_:
    x,h_,y=P3[a,b];kk=(int(x/1.3),int(h_/1.6),int(y/1.3))
    if kk in used or fb(np.array([U[a,b]/11.]),np.array([V[a,b]/9.]),71)[0]<.44:continue
    used[kk]=1;ty=rng.choice([9,9,10,10,10,8]) ;ty=10 if ty==8 and V[a,b]<5 else ty;LH[len(tr)]=float(h_)-(.15 if ty!=8 else .5);tr.append((float(x),float(y),ty))
    if len(tr)-c0>3600:break
print('ledge plants',len(tr)-c0)
# keep the plain ground out of the way behind the sheet
pt=P3[vis][:, [0,2]];RK=cKDTree(np.stack([XX[vis],YY[vis]],1))
for ci,(cx,cy,s_,mm_,hc) in enumerate(chunks):
    if s_>4:continue
    g=np.arange(mm_)*s_;A_,B_=np.meshgrid(cx+g,cy+g);dd_=RK.query(np.stack([A_,B_],-1).reshape(-1,2),distance_upper_bound=2.3)[0].reshape(A_.shape);hc-=np.where(dd_<2.3,1.9,0).astype(np.float32)
pickle.dump(chunks,open('ama_terr.pkl','wb'))
