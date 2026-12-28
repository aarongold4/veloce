# Fallen leaves as repeating tiles 3.2 m across. Alpha holds each leaf's rank: the ground shader shows a leaf once the drift there is deep enough, so one picture serves for a few strays and for a carpet.
import numpy as np,cv2,cairocffi as cairo,math,sys,importlib.util
sp=importlib.util.spec_from_file_location('t','/home/claude/veloce/source/tools/trees_tokyo.py');t=importlib.util.module_from_spec(sp);sp.loader.exec_module(t)
def tile(name,k,n,S=2048,M=3.2):
    r=np.random.default_rng(4);u=S/M;a=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S);b=cairo.ImageSurface(cairo.FORMAT_ARGB32,S,S);x=cairo.Context(a);y=cairo.Context(b);y.set_antialias(cairo.ANTIALIAS_NONE);cols=np.array(k['col'])
    for i in range(n):# the last to show is painted first
        rk=1-i/n;px,py=r.random(2)*S;an=r.random()*6.283;l=k['ls']*1.12*u*r.uniform(.7,1.2);ti=r.uniform(.45,1);c=cols[r.choice(len(cols),p=k['cw'])]*r.uniform(.50,1.02)
        if r.random()<.16:c=c*np.array([.62,.48,.40])
        for dx in(-S,0,S):
            for dy in(-S,0,S):
                if -60<px+dx<S+60 and -60<py+dy<S+60:
                    x.save();x.translate(4,5);x.push_group();t.leaf(x,k['leaf'],px+dx,py+dy,an,l,np.zeros(3),r,ti);x.pop_group_to_source();x.paint_with_alpha(.35);x.restore()
                    t.leaf(x,k['leaf'],px+dx,py+dy,an,l,c,r,ti);g=np.full(3,1-rk*.94);y.save();y.translate(px+dx,py+dy);y.rotate(an);y.scale(1,ti);y.set_source_rgb(*g)
                    if k['leaf']=='ginkgo':y.move_to(0,0);y.arc(0,0,l,-1.02,1.02);y.close_path()
                    else:w=l*.24;y.move_to(0,0);y.curve_to(l*.22,-w*1.25,l*.62,-w*1.05,l,0);y.curve_to(l*.62,w*1.05,l*.22,w*1.25,0,0)
                    y.fill();y.restore()
    A=np.frombuffer(a.get_data(),np.uint8).reshape(S,S,4).astype(np.float32)/255;B=np.frombuffer(b.get_data(),np.uint8).reshape(S,S,4)[...,0].astype(np.float32)/255;w=A[...,3:];rgb=A[...,:3]/np.maximum(w,1e-3);rgb=np.where(w>.02,rgb,.1);rgb=cv2.resize(rgb,(1024,1024),interpolation=cv2.INTER_AREA);B=cv2.resize(B,(1024,1024),interpolation=cv2.INTER_AREA)
    cv2.imwrite(f'/home/claude/veloce/a/t/{name}.webp',(np.dstack([rgb,B])*255).clip(0,255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,84]);print(name,'covered',float((B>.03).mean()))
tile('leaves_g',t.GK,5200);tile('leaves_z',t.ZK,9000)
