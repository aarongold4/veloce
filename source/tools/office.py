# Office interiors for the towers: rooms built from Poly Haven models (CC0) plus simple desks, screens and ceilings, rendered with Cycles.
# The camera stands 4.4 m outside a 5 x 3.2 m opening, which is how the game projects them back on to a room.
import bpy,sys,math,random
from mathutils import Vector
which=[int(a) for a in sys.argv[1:]] or range(6);D='/home/claude/work/off/'
def run(s):
    bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;R=random.Random(s*7+3)
    mats={}
    def M(name,c,r=.6,m=0.,e=0.,ec=None):
        k=(name,c,e)
        if k in mats:return mats[k]
        a=bpy.data.materials.new(name);a.use_nodes=True;b=next(n for n in a.node_tree.nodes if n.type=='BSDF_PRINCIPLED');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
        if e:b.inputs['Emission Color'].default_value=(*(ec or c),1);b.inputs['Emission Strength'].default_value=e
        mats[k]=a;return a
    cubes={}
    def box(x,y,z,w,d,h,mat,rot=0):
        me=cubes.get(mat.name)
        if me is None:
            me=bpy.data.meshes.new('c'+mat.name);v=[(a,b,c) for a in(-.5,.5) for b in(-.5,.5) for c in(-.5,.5)];me.from_pydata(v,[],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]);me.materials.append(mat);cubes[mat.name]=me
        o=bpy.data.objects.new('b',me);o.location=(x,y,z);o.scale=(w,d,h);o.rotation_euler[2]=rot;sc.collection.objects.link(o);return o
    lib={}
    def put(n,x,y,rot=0,z=0,sc_=1):
        if n not in lib:
            b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{D}{n}/{n}.gltf');new=[o for o in bpy.data.objects if o not in b];ms=[o for o in new if o.type=='MESH']
            c=bpy.data.collections.new(n);mn=[1e9]*3;mx=[-1e9]*3
            bpy.context.view_layer.update()
            for o in ms:
                for v in o.bound_box:
                    w=o.matrix_world@Vector(v)
                    for i in range(3):mn[i]=min(mn[i],w[i]);mx[i]=max(mx[i],w[i])
            for o in new:
                for q in list(o.users_collection):q.objects.unlink(o)
                c.objects.link(o)
            c.instance_offset=((mn[0]+mx[0])/2,(mn[1]+mx[1])/2,mn[2]);lib[n]=c
        e=bpy.data.objects.new(n,None);e.instance_type='COLLECTION';e.instance_collection=lib[n];e.location=(x,y,z);e.rotation_euler[2]=rot;e.scale=(sc_,)*3;sc.collection.objects.link(e)
    # y runs into the room, the opening is at y=0, x centred
    H=3.0;W=16.;DP=[8.5,6.2,5.2,9.,7.5,8.][s]
    wall=[(.74,.74,.72),(.68,.70,.70),(.70,.66,.58),(.62,.62,.60),(.75,.73,.69),(.55,.58,.60)][s];flo=[(.16,.18,.21),(.20,.19,.18),(.33,.22,.13),(.24,.24,.24),(.28,.19,.12),(.12,.14,.17)][s]
    white=M('white',(.78,.78,.76),.5);dark=M('dark',(.03,.03,.035),.5);grey=M('grey',(.35,.36,.37),.5);wood=M('wood',(.42,.28,.17),.45);steel=M('steel',(.5,.5,.5),.3,1.)
    box(0,DP/2,-.05,W,DP+1,.1,M('floor',flo,.9 if s not in(2,4) else .35));box(0,DP+.05,H/2+.4,W,.1,H+.8,M('wall',wall,.9))
    if s in(2,):
        for sg in(-1,1):box(sg*2.75,DP/2,H/2+.3,.1,DP,H+.6,M('wall',wall,.9))
    # ceiling
    lum=M('lum',(1,1,1),.5,0,[9,8,0,8,0,7][s],[(1,.97,.92),(1,.95,.88),(1,.85,.65),(.93,.97,1),(1,.82,.6),(.95,.98,1)][s])
    if s in(0,1,3,5):
        box(0,DP/2,H+.05,W,DP+1,.1,M('ceil',(.72,.72,.70),.95))
        g=M('grid',(.55,.55,.54),.6)
        x=-W/2
        while x<W/2:box(x,DP/2,H-.004,.022,DP,.012,g);x+=.6
        y=0
        while y<DP:box(0,y,H-.004,W,.022,.012,g);y+=.6
        for i in range(-4,5):
            for j in range(4):
                X,Y=i*1.8+.3,.9+j*2.4
                if Y>DP-.4:continue
                if s==5 and (i+j)%2:continue
                if s==3:box(X,Y,H-.012,.22,1.18,.012,lum)
                else:box(X,Y,H-.012,.56 if s==0 else 1.16,1.16 if s==0 else .26,.012,lum)
                box(X+.9,Y+.6,H-.01,.24,.24,.02,grey)
    else:
        box(0,DP/2,H+.45,W,DP+1,.1,M('ceil',(.30,.29,.28) if s==4 else (.74,.72,.68),.95))
        if s==4:
            for i in range(-3,4):box(i*2.2,DP/2,H+.22,.18,DP,.32,M('beam',(.22,.21,.20),.8))
            bpy.ops.mesh.primitive_cylinder_add(radius=.2,depth=W,location=(0,2.6,H+.02),rotation=(0,math.pi/2,0));bpy.context.object.data.materials.append(steel)
        for i in(range(-2,3) if s==4 else (-1,1)):
            for Y in((1.6,4.4) if s==4 else (1.8,)):
                X=i*1.9 if s==4 else i*1.0;bpy.ops.mesh.primitive_uv_sphere_add(radius=.13,location=(X,Y,H-.45));bpy.context.object.data.materials.append(M('bulb',(1,1,1),.5,0,38,(1,.74,.46)));box(X,Y,H,.012,.012,.9,dark)
    scr=[M('scr%d'%i,(.02,.02,.02),.3,0,e,c) for i,(e,c) in enumerate([(2.2,(.55,.72,1)),(1.8,(.85,.9,1)),(1.6,(.3,.75,.6)),(1.5,(1,.75,.4)),(0.02,(1,1,1))])]
    def screen(x,y,z,rot,w=.58):
        c,si=math.cos(rot),math.sin(rot);box(x,y,z+.36,w,.03,.35,dark,rot);box(x-si*-.017*1,y+c*-.017,z+.36,w-.03,.006,.32,R.choice(scr),rot);box(x,y+.02,z+.1,.05,.03,.2,grey,rot);box(x,y,z+.008,.22,.16,.015,grey,rot)
        for k in range(3):box(x+c*(k-1)*.15,y+si*(k-1)*.15-.0,z+.36+R.uniform(-.08,.08),.11,.036,.07*R.uniform(.4,1.4),R.choice(scr[:4]),rot)
    def chair(x,y,rot,col):
        m=M('ch%s'%str(col),col,.85);c,si=math.cos(rot),math.sin(rot);box(x,y,.47,.48,.46,.08,m,rot);box(x-si*.24,y+c*.24,.80,.44,.06,.55,m,rot);box(x,y,.24,.05,.05,.42,steel)
        for k in range(5):a=k*1.2566;box(x+math.cos(a)*.15,y+math.sin(a)*.15,.06,.30,.035,.03,dark,a)
        for sg in(-1,1):box(x+c*sg*.27,y+si*sg*.27,.66,.05,.26,.03,dark,rot)
    def clutter(x,y,z):
        for _ in range(R.randint(2,5)):
            q=R.random();X,Y=x+R.uniform(-.62,.62),y+R.uniform(-.2,.2)
            if q<.45:box(X,Y,z+.02+R.random()*.03,.21,.29,.02+R.random()*.06,M('p%d'%R.randint(0,4),R.choice([(.8,.8,.77),(.7,.72,.75),(.55,.12,.1),(.1,.2,.4),(.75,.6,.3)]),.8),R.uniform(-.4,.4))
            elif q<.7:
                bpy.ops.mesh.primitive_cylinder_add(radius=.04,depth=.1,location=(X,Y,z+.05));bpy.context.object.data.materials.append(M('m%d'%R.randint(0,2),R.choice([(.8,.8,.8),(.1,.15,.3),(.5,.1,.08)]),.4))
            else:box(X,Y,z+.1,.08,.24,.2,M('b%d'%R.randint(0,3),R.choice([(.1,.1,.12),(.4,.08,.06),(.08,.2,.14)]),.6))
    def desk(x,y,rot=0,w=1.5,top=None):
        box(x,y,.73,w,.72,.035,top or (white if s!=4 else wood),rot)
        for a in(-1,1):box(x+a*(w/2-.06),y,.36,.05,.62,.72,grey if s!=4 else dark,rot)
    if s in(0,3,5):
        rows=[1.5,4.3,6.6] if s==0 else [1.9,5.1] if s==5 else [1.3,3.6,6.2]
        cc=[(.05,.06,.08),(.08,.18,.32),(.25,.25,.26)][0 if s==0 else 1 if s==3 else 2]
        for Y in rows:
            for i in range(-4,5):
                X=i*1.62+(.3 if s==3 else 0)
                desk(X,Y);desk(X,Y+.75);box(X,Y+.375,1.0,1.56,.04,.5,M('scrn%d'%s,[(.30,.36,.40),(.36,.38,.36),(.22,.28,.42)][0 if s==0 else 1 if s==3 else 2],.9))
                for sg in((0,) if R.random()<.45 else (-.33,.33)):screen(X+sg,Y+.16,.75,math.pi*0+R.uniform(-.12,.12));screen(X+sg,Y+.62,.75,math.pi+R.uniform(-.12,.12))
                clutter(X,Y-.05,.75);clutter(X,Y+.8,.75)
                if R.random()<.85:chair(X+R.uniform(-.2,.2),Y-.72,math.pi+R.uniform(-.7,.7),cc)
                if R.random()<.85:chair(X+R.uniform(-.2,.2),Y+1.45,R.uniform(-.7,.7),cc)
        for i in range(-5,6):
            if R.random()<.55:box(i*1.4,DP-.3,.55,1.1,.45,1.1,grey);clutter(i*1.4,DP-.3,1.1)
            if R.random()<.5:box(i*1.4+.7,DP-.03,1.65,1.1,.03,.8,M('wb%d'%(i%3),[(.85,.86,.87),(.62,.52,.38),(.2,.34,.5)][i%3],.4))
        put('potted_plant_01',-2.2,DP-1.1,.4);put('pachira_aquatica_01',2.6,.7,1.1,0,1.);put('potted_plant_04',R.uniform(-1,1),DP-.9)
        put('wall_clock',.6,DP-.04,0,2.3)
        for X in(-5.2,5.2) if s==0 else (-3.9,):box(X,DP*.5,H/2,.5,.5,H,white)
    if s==1: # meeting room behind the glass
        box(0,2.7,.73,4.4,1.35,.05,wood);box(0,2.7,.36,3.,.5,.7,dark)
        for i in range(-2,3):chair(i*.85+R.uniform(-.06,.06),1.72,math.pi+R.uniform(-.25,.25),(.06,.06,.07));chair(i*.85,3.7,R.uniform(-.25,.25),(.06,.06,.07))
        for i in range(-2,3):clutter(i*.8,2.5,.755)
        box(0,DP-.06,1.6,2.3,.06,1.3,dark);box(0,DP-.10,1.6,2.2,.02,1.2,M('tv',(.02,.02,.02),.3,0,2.,(.42,.62,.95)))
        for k in range(4):box(-.7+k*.45,DP-.115,1.35+.1*k,.28,.01,.2+.18*k,M('bar%d'%k,(.1,.1,.1),.3,0,3.,[(1,.6,.2),(.3,.9,.6),(.9,.95,1),(1,.35,.3)][k]))
        put('modern_wooden_cabinet',-3.6,DP-.4);put('potted_plant_01',2.35,DP-.7);put('pachira_aquatica_01',-2.3,DP-.8)
        for sg in(-1,1):box(sg*4.6,DP/2,H/2,.08,DP,H,M('wall',wall,.9))
    if s==2:
        put('metal_office_desk',.2,2.6,0);screen(-.1,2.6,.78,.1);screen(.6,2.62,.78,-.15);clutter(.2,2.4,.78);chair(.2,3.5,.2,(.12,.07,.04));put('modern_arm_chair_01',-1.6,1.5,2.4);put('modern_arm_chair_01',1.7,1.4,-2.3)
        put('wooden_bookshelf_worn',-1.4,DP-.35);put('wooden_bookshelf_worn',1.3,DP-.35);put('potted_plant_04',-2.3,3.2);put('pachira_aquatica_01',2.3,3.9);box(0,DP-.03,1.9,.8,.03,.55,M('art',(.45,.2,.12),.6))
        for sh in(-1.4,1.3):put('book_encyclopedia_set_01',sh,DP-.35,0,1.0)
    if s==4: # lounge and cafe corner
        put('sofa_02',-1.5,2.2,math.pi);put('modern_coffee_table_01',-1.5,1.1);put('modern_arm_chair_01',.3,1.3,-2.0);put('modern_arm_chair_01',-3.2,1.2,2.)
        box(2.6,4.6,.55,3.4,.7,1.1,wood);box(2.6,4.6,1.12,3.6,.85,.05,dark)
        for i in range(4):bpy.ops.mesh.primitive_cylinder_add(radius=.18,depth=.05,location=(1.4+i*.75,3.9,.75));bpy.context.object.data.materials.append(wood);box(1.4+i*.75,3.9,.37,.04,.04,.74,dark)
        for z in(1.5,1.95,2.4):
            box(2.6,DP-.2,z,3.6,.3,.035,wood)
            for i in range(22):
                bpy.ops.mesh.primitive_cylinder_add(radius=R.uniform(.035,.055),depth=R.uniform(.12,.3),location=(.95+i*.155,DP-.2,z+.12));bpy.context.object.data.materials.append(M('j%d'%(i%6),[(.75,.75,.72),(.3,.12,.06),(.1,.2,.14),(.6,.45,.2),(.15,.2,.3),(.5,.1,.08)][i%6],.25))
        for i in range(-3,1):desk(i*1.7-.6,5.4,0,1.5);screen(i*1.7-.6,5.5,.75,0);chair(i*1.7-.6,4.7,math.pi+R.uniform(-.4,.4),(.1,.1,.1))
        put('pachira_aquatica_01',1.2,1.7);put('potted_plant_01',-4.,DP-1.);put('steel_frame_shelves_01',-2.6,DP-.4)
    w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND');bg.inputs[0].default_value=(.10,.12,.18,1);bg.inputs[1].default_value=.5
    cam=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',cam);sc.collection.objects.link(co);co.location=(0,-4.4,1.5);co.rotation_euler=(math.pi/2,0,0);sc.camera=co
    cam.sensor_fit='HORIZONTAL';cam.sensor_width=36;cam.lens=36*4.4/5.0;cam.shift_y=(1.6-1.5)/5.0;cam.clip_start=4.35
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=40;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.04;sc.render.use_persistent_data=False;sc.cycles.use_denoising=True;sc.cycles.max_bounces=6;sc.render.resolution_x=800;sc.render.resolution_y=512;sc.render.resolution_percentage=100;sc.view_settings.view_transform='AgX';sc.view_settings.exposure=.35;sc.render.image_settings.file_format='PNG';sc.render.filepath=f'{D}off{s}.png';bpy.ops.render.render(write_still=True)
for s in which:run(s);print('done',s,flush=True)
