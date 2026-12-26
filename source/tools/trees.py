import bpy,numpy as np,math,sys,os
from scipy.spatial import cKDTree
S=int(os.environ.get('S','512'))
def grow(kind,seed):
    r=np.random.default_rng(seed);H,W,cb,dens=kind['H'],kind['W'],kind['cb'],kind['n']
    # attraction points inside the crown outline
    A=[]
    while len(A)<dens:
        t=r.random();y=cb+(H-cb)*t;R=W/2*kind['prof'](t);a=r.random()*6.283;q=math.sqrt(r.random()) if r.random()<.45 else r.uniform(.75,1.);lob=1+.22*math.sin(a*3+seed+y*.9)+.14*math.sin(a*5.3+y*1.7);p=(math.cos(a)*R*q*lob,y,math.sin(a)*R*q*lob)
        if math.sin(p[0]*1.5+seed)+math.sin(p[1]*1.7+1)+math.sin(p[2]*1.6+2)<kind.get('gap',9):A.append(p)
    A=np.array(A);N=[np.array([0,y,0.])+np.array([math.sin(y*.7+seed)*.06*y*.5,0,math.cos(y*.9)*.05*y*.5]) for y in np.arange(0,cb*1.02,.25)];par=[max(0,i-1) for i in range(len(N))];par[0]=-1
    st=kind.get('st',.24);di,dk=kind.get('di',3.6),kind.get('dk',.42)
    for it in range(170):
        T=cKDTree(np.array(N));d,i=T.query(A)
        ok=d<(di if it>12 else 9);kp=d>dk;acc={}
        for k in np.where(ok&kp)[0]:
            v=A[k]-N[i[k]];acc.setdefault(i[k],[]).append(v/np.linalg.norm(v))
        A=A[kp]
        if not acc or len(A)<6:break
        for k,v in acc.items():
            m=np.sum(v,0)/len(v)+np.array([0,kind['up'],0])+r.normal(0,.12,3);m/=np.linalg.norm(m)+1e-6;n=N[k]+m*st
            if T.query(n)[0]<.09:continue
            N.append(n);par.append(k)
    N=np.array(N);par=np.array(par);n=len(N);ar=np.zeros(n);ch=np.zeros(n,int)
    for k in range(n-1,0,-1):
        if ch[k]==0:ar[k]=1
        ar[par[k]]+=ar[k];ch[par[k]]+=1
    rad=kind['tr']*np.maximum(ar/ar[0],1e-6)**.46;rad=np.maximum(rad,.012)
    V=[];F=[]
    for k in range(1,n):
        a,b=N[par[k]],N[k];d=b-a;l=np.linalg.norm(d);d/=l;u=np.cross(d,[.31,.2,.93]);u/=np.linalg.norm(u);w=np.cross(d,u);sd=7 if rad[k]>.05 else 4;o=len(V)
        for p,q in((a,rad[par[k]] if ch[par[k]]==1 else rad[k]*1.12),(b,rad[k])):
            for j in range(sd):t=j/sd*6.283;V.append(p+(u*math.cos(t)+w*math.sin(t))*q)
        for j in range(sd):F.append((o+j,o+(j+1)%sd,o+sd+(j+1)%sd,o+sd+j))
    tw=np.where((ar<=kind.get('leafar',5))&(N[:,1]>cb*.85))[0];L=[]
    c0=np.array([0,cb+(H-cb)*.5,0]);LV=[];LF=[];LC=[];ls=kind['ls']
    for k in tw:
        for _ in range(kind['lpn']):
            p=N[k]+r.normal(0,kind['sp'],3);out=(p-c0)*[1,.8,1];out/=np.linalg.norm(out)+1e-6;nn=out*.8+r.normal(0,.55,3)+[0,.55,0];nn/=np.linalg.norm(nn);u=np.cross(nn,r.normal(0,1,3));u/=np.linalg.norm(u);w=np.cross(nn,u);s=ls*r.uniform(.7,1.3);o=len(LV);wd_=.07 if kind.get('needle') else .32;LV+= [p-u*s*.5,p+w*s*wd_,p+u*s*.55,p-w*s*wd_];LF.append((o,o+1,o+2,o+3))
            t=np.clip((p[1]-cb)/(H-cb),0,1);R=W/2*kind['prof'](t)+.3;dep=min(1.,math.hypot(p[0],p[2])/R);sh=.34+.42*dep**1.5+.30*t;clump=.86+.16*math.sin(p[0]*3.1+p[1]*2.3)*math.sin(p[2]*2.9+p[1]*1.9);c=np.array(kind['col'][r.integers(len(kind['col']))])*sh*clump*r.uniform(.8,1.2);LC.append(c)
    return np.array(V),F,np.array(LV),LF,LC,(N,par,rad,tw,c0,ch)
smo=lambda t,a,b:max(0,min(1,(t-a)/(b-a)))
K={'tZ':dict(H=12.5,W=9.6,cb=3.0,n=2600,up=.32,tr=.23,ls=.17,lpn=12,sp=.20,prof=lambda t:(.22+1.0*t**.62)*(1-.55*smo(t,.72,1)**2),col=[(.085,.135,.035),(.105,.16,.045),(.07,.115,.032),(.13,.17,.05)],bark=(.20,.175,.15),gap=1.9),
 'tG':dict(H=14,W=6.2,cb=2.9,n=2400,up=.18,tr=.22,ls=.17,lpn=13,sp=.18,prof=lambda t:(.62+.5*min(t*3.5,1))*(1-t)**.62+.05,col=[(.15,.19,.035),(.18,.21,.04),(.12,.165,.035),(.26,.24,.04)],bark=(.21,.185,.16),gap=1.6),
 'tF':dict(H=9.6,W=10.6,cb=2.6,n=3400,up=.05,tr=.30,ls=.16,lpn=17,sp=.21,prof=lambda t:math.sqrt(max(0,1-(t*1.25-.35)**2)) if t*1.25-.35<1 else 0,col=[(.045,.085,.024),(.06,.105,.03),(.035,.07,.02),(.085,.125,.04)],bark=(.30,.28,.25),gap=2.3),
 'tE':dict(H=13.5,W=9.5,cb=3.6,n=1500,up=.25,tr=.26,ls=.24,lpn=9,sp=.27,prof=lambda t:(.45+.75*math.sin(min(1,t*1.15)*math.pi*.78)),col=[(.13,.165,.055),(.16,.185,.07),(.105,.14,.05),(.20,.19,.085)],bark=(.52,.49,.43),gap=1.2)}
K.update({'tO':dict(nl=.14,nc=.5,H=6.2,W=6.0,cb=1.3,n=1900,up=.10,tr=.24,ls=.105,lpn=20,sp=.17,prof=lambda t:math.sqrt(max(0,1-(t*1.35-.5)**2)) if t*1.35-.5<1 else 0,col=[(.125,.145,.085),(.15,.17,.105),(.095,.115,.06),(.18,.195,.13)],bark=(.24,.215,.18),gap=1.25),
 'tH':dict(nl=.16,nc=.52,H=6.8,W=6.4,cb=.9,n=2600,up=.12,tr=.17,ls=.12,lpn=20,sp=.19,prof=lambda t:math.sqrt(max(0,1-(t*1.25-.35)**2)) if t*1.25-.35<1 else 0,col=[(.050,.078,.026),(.066,.096,.032),(.040,.062,.02),(.10,.125,.045)],bark=(.20,.18,.155),gap=1.9),
 'tS':dict(nl=.3,nc=.62,H=2.5,W=3.1,cb=.22,n=1500,up=.16,tr=.06,ls=.085,lpn=22,sp=.12,prof=lambda t:math.sqrt(max(0,1-(t*1.2-.25)**2)) if t*1.2-.25<1 else 0,col=[(.075,.095,.035),(.095,.115,.042),(.06,.078,.028),(.15,.145,.06)],bark=(.20,.17,.13),gap=1.5,st=.12,di=1.6,dk=.2),
 'tP':dict(H=12.5,W=10.5,cb=8.2,n=1900,up=.22,tr=.27,ls=.20,lpn=24,sp=.27,needle=1,prof=lambda t:(1-t**2.4)**.5*min(1,.35+t*2.6),col=[(.055,.085,.028),(.07,.105,.034),(.042,.068,.022),(.10,.125,.045)],bark=(.27,.17,.115),gap=1.7),
 'tY':dict(nl=.4,nc=.62,H=10.5,W=2.1,cb=.45,n=5200,up=.95,tr=.085,ls=.13,lpn=20,sp=.13,st=.16,di=.9,dk=.17,leafar=7,prof=lambda t:(1-t)**.55*min(1,.55+t*2.2),col=[(.036,.058,.022),(.048,.074,.028),(.028,.046,.017),(.066,.088,.034)],bark=(.22,.185,.155),gap=9)})
def mesh(name,V,F,cols=None,flat=None):
    m=bpy.data.meshes.new(name);m.from_pydata([(v[0],-v[2],v[1]) for v in V],[],F);m.update();o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
    if cols is not None:
        at=m.color_attributes.new('c','FLOAT_COLOR','CORNER');at.data.foreach_set('color',np.repeat(np.c_[np.array(cols),np.ones(len(cols))],4,0).ravel().astype('f4'))
    return o
def mat(kind,b=None):
    m=bpy.data.materials.new('m');m.use_nodes=True;n=m.node_tree;n.nodes.clear();o=n.nodes.new('ShaderNodeOutputMaterial');e=n.nodes.new('ShaderNodeEmission');n.links.new(e.outputs[0],o.inputs[0])
    if kind=='n':
        g=n.nodes.new('ShaderNodeNewGeometry');v=n.nodes.new('ShaderNodeVectorTransform');v.vector_type='NORMAL';v.convert_from='WORLD';v.convert_to='CAMERA';n.links.new(g.outputs['Normal'],v.inputs[0]);a=n.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=(.5,.5,-.5);a.inputs[2].default_value=(.5,.5,.5);n.links.new(v.outputs[0],a.inputs[0]);n.links.new(a.outputs[0],e.inputs[0])
    elif kind=='c':
        a=n.nodes.new('ShaderNodeVertexColor');a.layer_name='c';n.links.new(a.outputs[0],e.inputs[0])
    else:
        t=n.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=6;r=n.nodes.new('ShaderNodeValToRGB');r.color_ramp.elements[0].position=.35;r.color_ramp.elements[1].position=.65;r.color_ramp.elements[0].color=(*[x*.38 for x in b],1);r.color_ramp.elements[1].color=(*[x*.95 for x in b],1);g=n.nodes.new('ShaderNodeTexCoord');n.links.new(g.outputs['Object'],t.inputs['Vector']);n.links.new(t.outputs[0],r.inputs[0]);n.links.new(r.outputs[0],e.inputs[0])
    return m
def near(name,k,G,ext,top):
    # the close-up tree: real branches, and sprays of leaves on cards where the twigs end
    N,par,rad,tw,c0,ch=G;H,W,cb=k['H'],k['W'],k['cb'];rg=np.random.default_rng(3);P=[];Q=[];UV=[];C=[];M=[];I=[]
    lim=max(rad)*k.get('nl',.115);ln=np.zeros(len(N))
    for i in range(1,len(N)):ln[i]=ln[par[i]]+np.linalg.norm(N[i]-N[par[i]])
    for i in range(1,len(N)):
        if rad[i]<lim:continue
        a,b=N[par[i]],N[i];d=b-a;l=np.linalg.norm(d);d/=l
        # one ring frame for the whole tree keeps neighbouring rings aligned
        sd=8 if rad[i]>.1 else 5 if rad[i]>.05 else 3;u=np.cross(d,[.31,.2,.93]);u/=np.linalg.norm(u);w=np.cross(d,u);o=len(P);r0=rad[par[i]] if ch[par[i]]==1 else rad[i]*1.12
        fl=lambda y,r:r*(1+.55*max(0,1-y/.55)**2)
        for p,r,v in((a-d*.02,fl(a[1],r0),ln[par[i]]),(b,fl(b[1],rad[i]),ln[i])):
            for j in range(sd+1):
                t=j/sd*6.283;n_=u*math.cos(t)+w*math.sin(t);P.append(p+n_*r);Q.append(n_);UV.append((j/sd*max(1,round(rad[i]*2*3.14/.55)),v/.9));C.append(.55+.45*min(1,math.hypot(*p[[0,2]])/(W*.3)) if p[1]>cb else 1);M.append(0)
        for j in range(sd):I+=[o+j,o+sd+1+j,o+j+1,o+j+1,o+sd+1+j,o+sd+2+j]
    size=k['sp']*4.6;cell=size*k.get('nc',.40);seen={}
    for i in rg.permutation(tw):
        q=tuple((N[i]//cell).astype(int))
        if q in seen:continue
        seen[q]=i
    for i in seen.values():
        p=N[i];out=(p-c0)*[1,.8,1];out/=np.linalg.norm(out)+1e-6;t=np.clip((p[1]-cb)/(H-cb),0,1);R=W/2*k['prof'](t)+.3;dep=min(1.,math.hypot(p[0],p[2])/R);sh=.34+.42*dep**1.5+.30*t
        for c_ in range(2):
            n_=out*.55+rg.normal(0,.6,3)+[0,.35,0];n_/=np.linalg.norm(n_);u=np.cross(n_,rg.normal(0,1,3));u/=np.linalg.norm(u);w=np.cross(n_,u);s_=size*rg.uniform(.42,.60);o=len(P);tl=rg.integers(4);fx=rg.random()<.5
            for (a,b) in((-1,-1),(1,-1),(1,1),(-1,1)):
                P.append(p+(u*a+w*b)*s_);nn=out*.8+n_*.35+[0,.3,0]+(u*a+w*b)*.35;Q.append(nn/np.linalg.norm(nn));aa=-a if fx else a;UV.append(((tl%2+(aa*.5+.5))/2,(tl//2+(b*.5+.5))/2));C.append(sh*rg.uniform(.9,1.1));M.append(1)
            I+=[o,o+1,o+2,o,o+2,o+3]
    P=np.array(P,'f4');Q=np.array(Q,'f4');UV=np.array(UV,'f4');n=len(P);b=np.zeros(n,dtype=[('p','<i2',3),('c','u1'),('m','u1'),('n','i1',4),('uv','<i2',2)]);b['p']=np.round(P*1000);b['c']=np.clip(np.array(C)*170,0,255);b['m']=M;b['n'][:,:3]=np.round(Q*127);b['uv']=np.round(UV*512);ix=np.array(I,'<u2' if n<65536 else '<u4');assert n<65536
    open(f'/home/claude/veloce/a/m/tree_{name}.bin','wb').write(np.array([n,len(ix)],'<u4').tobytes()+b.tobytes()+ix.tobytes());print(name,'near',n,'verts',len(ix)//3,'tris',len(seen),'sprays','size',round(ext,2),round(top,2),flush=True)
    # the spray itself, four of them
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.render.film_transparent=True;s.render.resolution_x=s.render.resolution_y=1024;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.threads=2
    LV=[];LF=[];LC=[];TV=[];TF=[];rr=np.random.default_rng(11);rel=k['ls']/size*(.66 if not k.get('needle') else 1)
    for tl in range(4):
        cx,cy=tl%2+.5,tl//2+.5;tips=[]
        for b_ in range(9):
            a=b_/9*6.283+rr.uniform(-.3,.3);L=rr.uniform(.28,.43);p=np.array([cx,cy,0.]);dr=a
            for q in range(7):
                p2=p+np.array([math.cos(dr),math.sin(dr),0])*L/7;w_=.006*(1-q/8);nx,ny=-math.sin(dr)*w_,math.cos(dr)*w_;o=len(TV);TV+=[(p[0]+nx,p[1]+ny,-.02),(p[0]-nx,p[1]-ny,-.02),(p2[0]-nx,p2[1]-ny,-.02),(p2[0]+nx,p2[1]+ny,-.02)];TF.append((o,o+1,o+2,o+3));p=p2;dr+=rr.normal(0,.16);tips.append((p.copy(),dr,q))
        for p,dr,q in tips:
            for _ in range(int((3.2 if not k.get('needle') else 15)*(.12/rel)**.8+.5)):
                a=dr+rr.normal(0,1.0);l=rel*rr.uniform(.75,1.25);e=np.array([math.cos(a),math.sin(a),0]);til=rr.uniform(-.75,.75);wv=np.array([-math.sin(a)*math.cos(til),math.cos(a)*math.cos(til),math.sin(til)]);b0=p+rr.normal(0,.018,3)*[1,1,1];w_=l*(.05 if k.get('needle') else .30);o=len(LV);z_=rr.uniform(0,.08)
                LV+=[b0+[0,0,z_],b0+e*l*.28+wv*w_*.86+[0,0,z_],b0+e*l*.62+wv*w_*.82+[0,0,z_],b0+e*l+[0,0,z_+rr.uniform(-.02,.02)],b0+e*l*.62-wv*w_*.82+[0,0,z_],b0+e*l*.28-wv*w_*.86+[0,0,z_]];LF.append((o,o+1,o+2,o+3));LF.append((o,o+3,o+4,o+5));LC.append(None);cc_=np.array(k['col'][rr.integers(len(k['col']))])*rr.uniform(.62,1.32)*(.62+.45*abs(math.cos(til)))*(.55+6*z_);LC[-1]=cc_*.90;LC.append(cc_*1.12)
    m=bpy.data.meshes.new('l');m.from_pydata([tuple(v) for v in LV],[],LF);m.update();o=bpy.data.objects.new('l',m);s.collection.objects.link(o);at=m.color_attributes.new('c','FLOAT_COLOR','CORNER');at.data.foreach_set('color',np.repeat(np.c_[np.array(LC),np.ones(len(LC))],4,0).ravel().astype('f4'));m.materials.append(mat('c'))
    m=bpy.data.meshes.new('t');m.from_pydata(TV,[],TF);m.update();o=bpy.data.objects.new('t',m);s.collection.objects.link(o);m.materials.append(mat('b',k['bark']))
    c=bpy.data.cameras.new('c');c.type='ORTHO';c.ortho_scale=2;co=bpy.data.objects.new('c',c);co.location=(1,1,3);s.collection.objects.link(co);s.camera=co;s.render.filepath='/tmp/spray.exr';bpy.ops.render.render(write_still=True);im=bpy.data.images.load('/tmp/spray.exr');p=np.array(im.pixels[:],np.float32).reshape(1024,1024,4)[::-1]
    import cv2
    al=p[...,3];rgb=p[...,:3]/np.maximum(al,1e-3)[...,None];w=(al>.3).astype(np.float32);acc=rgb*w[...,None];ww=w.copy()
    for sg in(2,6,20,60):
        b=cv2.GaussianBlur(rgb*w[...,None],(0,0),sg);bw=cv2.GaussianBlur(w,(0,0),sg);f=(ww<.5)&(bw>1e-3);acc[f]=(b/np.maximum(bw,1e-4)[...,None])[f];ww[f]=1
    sr=np.where(acc<.0031308,acc*12.92,1.055*np.clip(acc,1e-6,1)**(1/2.4)-.055);cv2.imwrite(f'/home/claude/veloce/a/t/{name}_s.webp',(np.dstack([sr[...,::-1],np.clip(al,0,1)])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84])
for name in sys.argv[1:]:
    k=K[name];bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.render.film_transparent=True;s.render.resolution_x=S;s.render.resolution_y=S;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.threads=2;s.cycles.pixel_filter_type='BOX'
    V,F,LV,LF,LC,N=grow(k,5);print(name,len(F),len(LF),flush=True);ext=max(np.abs(LV[:,[0,2]]).max()*2*1.02,1);top=LV[:,1].max()*1.01;near(name,k,N,ext,top)
    if os.environ.get('NEAR'):continue
    bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.render.film_transparent=True;s.render.resolution_x=S;s.render.resolution_y=S;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.threads=2;s.cycles.pixel_filter_type='BOX';wd=mesh('w',V,F);lf=mesh('l',LV,LF,LC)
    c=bpy.data.cameras.new('c');c.type='ORTHO';co=bpy.data.objects.new('c',c);s.collection.objects.link(co);s.camera=co;c.ortho_scale=1;asp=ext/top
    # fill the square frame: scale the objects, not the pixels
    for o in(wd,lf):o.scale=(1/ext,1/ext,1/top)
    import mathutils;ims={}
    for ps in('a','n'):
        for o,mm in((wd,mat('n') if ps=='n' else mat('b',k['bark'])),(lf,mat('n') if ps=='n' else mat('c'))):o.data.materials.clear();o.data.materials.append(mm)
        fr=[]
        for v in range(8):
            a=v/8*2*math.pi;co.location=(math.sin(a)*3,-math.cos(a)*3,.5);co.rotation_euler=(math.pi/2,0,a);s.render.filepath=f'/tmp/tr_{ps}{v}.exr';bpy.ops.render.render(write_still=True)
            im=bpy.data.images.load(s.render.filepath);p=np.array(im.pixels[:],np.float32).reshape(S,S,4)[::-1];fr.append(p);bpy.data.images.remove(im)
        ims[ps]=np.vstack([np.hstack(fr[:4]),np.hstack(fr[4:])])
    import cv2
    a=ims['a'];al=a[...,3:];rgb=a[...,:3]/np.maximum(al,1e-3);solid=(al[...,0]>.25).astype(np.uint8)
    # bleed colour outwards so mipmaps keep it
    def bleed(x):
        w=solid.astype(np.float32);o=x*w[...,None];acc=o.copy();ww=w.copy()
        for sg in(2,6,20):
            b=cv2.GaussianBlur(o,(0,0),sg);bw=cv2.GaussianBlur(w,(0,0),sg);m=(ww<.5)&(bw>1e-3);acc[m]=(b/np.maximum(bw,1e-4)[...,None])[m];ww[m]=1
        return acc
    sr=np.where(rgb<.0031308,rgb*12.92,1.055*np.clip(rgb,1e-6,1)**(1/2.4)-.055);sr=bleed(sr.astype(np.float32));nn=bleed(np.clip(ims['n'][...,:3]/np.maximum(ims['n'][...,3:],1e-3),0,1).astype(np.float32))
    O='/home/claude/veloce/a/t/';cv2.imwrite(O+name+'_a.webp',(np.dstack([sr[...,::-1],np.clip(al,0,1)])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]);cv2.imwrite(O+name+'_n.webp',(nn[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]);print(name,'size',round(ext,2),round(top,2),flush=True)
