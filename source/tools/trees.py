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
    st=.24;di,dk=3.6,.42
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
            p=N[k]+r.normal(0,kind['sp'],3);out=(p-c0)*[1,.8,1];out/=np.linalg.norm(out)+1e-6;nn=out*.8+r.normal(0,.55,3)+[0,.55,0];nn/=np.linalg.norm(nn);u=np.cross(nn,r.normal(0,1,3));u/=np.linalg.norm(u);w=np.cross(nn,u);s=ls*r.uniform(.7,1.3);o=len(LV);LV+= [p-u*s*.5,p+w*s*.32,p+u*s*.55,p-w*s*.32];LF.append((o,o+1,o+2,o+3))
            t=np.clip((p[1]-cb)/(H-cb),0,1);R=W/2*kind['prof'](t)+.3;dep=min(1.,math.hypot(p[0],p[2])/R);sh=.34+.42*dep**1.5+.30*t;clump=.86+.16*math.sin(p[0]*3.1+p[1]*2.3)*math.sin(p[2]*2.9+p[1]*1.9);c=np.array(kind['col'][r.integers(len(kind['col']))])*sh*clump*r.uniform(.8,1.2);LC.append(c)
    return np.array(V),F,np.array(LV),LF,LC,N
smo=lambda t,a,b:max(0,min(1,(t-a)/(b-a)))
K={'tZ':dict(H=12.5,W=9.6,cb=3.0,n=2600,up=.32,tr=.23,ls=.17,lpn=12,sp=.20,prof=lambda t:(.22+1.0*t**.62)*(1-.55*smo(t,.72,1)**2),col=[(.085,.135,.035),(.105,.16,.045),(.07,.115,.032),(.13,.17,.05)],bark=(.20,.175,.15),gap=1.9),
 'tG':dict(H=14,W=6.2,cb=2.9,n=2400,up=.18,tr=.22,ls=.17,lpn=13,sp=.18,prof=lambda t:(.62+.5*min(t*3.5,1))*(1-t)**.62+.05,col=[(.15,.19,.035),(.18,.21,.04),(.12,.165,.035),(.26,.24,.04)],bark=(.21,.185,.16),gap=1.6),
 'tF':dict(H=9.6,W=10.6,cb=2.6,n=3400,up=.05,tr=.30,ls=.16,lpn=17,sp=.21,prof=lambda t:math.sqrt(max(0,1-(t*1.25-.35)**2)) if t*1.25-.35<1 else 0,col=[(.045,.085,.024),(.06,.105,.03),(.035,.07,.02),(.085,.125,.04)],bark=(.30,.28,.25),gap=2.3),
 'tE':dict(H=13.5,W=9.5,cb=3.6,n=1500,up=.25,tr=.26,ls=.24,lpn=9,sp=.27,prof=lambda t:(.45+.75*math.sin(min(1,t*1.15)*math.pi*.78)),col=[(.13,.165,.055),(.16,.185,.07),(.105,.14,.05),(.20,.19,.085)],bark=(.52,.49,.43),gap=1.2)}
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
for name in sys.argv[1:]:
    k=K[name];bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.cycles.max_bounces=0;s.render.film_transparent=True;s.render.resolution_x=S;s.render.resolution_y=S;s.view_settings.view_transform='Raw';s.render.image_settings.file_format='OPEN_EXR';s.render.image_settings.color_mode='RGBA';s.render.threads=2;s.cycles.pixel_filter_type='BOX'
    V,F,LV,LF,LC,N=grow(k,5);print(name,len(F),len(LF),flush=True);wd=mesh('w',V,F);lf=mesh('l',LV,LF,LC);ext=max(np.abs(LV[:,[0,2]]).max()*2*1.02,1);top=LV[:,1].max()*1.01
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
