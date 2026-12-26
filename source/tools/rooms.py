# Photographed interiors (Poly Haven, CC0) cut from 360-degree pictures, plus the four original shop pictures, stacked into one strip.
import cv2,numpy as np
I='/home/claude/work/hdint/'
def view(n,yaw,hf=80,pitch=2,N=512):
    im=cv2.imread(I+n+'.jpg');H,W=im.shape[:2];t=np.tan(np.radians(hf/2));x,y=np.meshgrid(np.linspace(-t,t,N*2),np.linspace(t*.80,-t*.80,N*2));p=np.radians(pitch);z=np.ones_like(x);y2=y*np.cos(p)+z*np.sin(p);z2=z*np.cos(p)-y*np.sin(p)
    lon=np.arctan2(x,z2)+np.radians(yaw);lat=np.arctan2(y2,np.hypot(x,z2));u=(lon/(2*np.pi))%1*W;v=(.5-lat/np.pi)*H
    pad=cv2.copyMakeBorder(im,0,0,0,W//4,cv2.BORDER_WRAP);o=cv2.remap(pad,u.astype(np.float32),v.astype(np.float32),cv2.INTER_LINEAR);o=cv2.resize(o,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    l=(o**2.2)@np.array([.07,.72,.21]);k=np.clip(.62/np.percentile(l,88),.6,2.2);o=np.clip((o**2.2)*k,0,1)**(1/2.2);g=o.mean(2,keepdims=True);return np.clip((g+(o-g)*1.05)*255,0,255).astype(np.uint8)
S=[('phone_shop',262,58,15),('phone_shop',5,56,17),('witsand_woolshop',285),('witsand_woolshop',150),('decor_shop',292),('decor_shop',90),('gear_store',255),('warm_bar',255,76,13),('cowboy_town_saloon',285),('warm_restaurant_night',262),('comfy_cafe',45),('comfy_cafe',225),('bush_restaurant',150),('colorful_studio',330),('gym_01',180),('newman_cafeteria',97),
 ('hotel_room',120),('hotel_room',315),('reading_room',307),('reading_room',150),('relax_inn_seaview_suite',285),('relax_inn_seaview_suite',112),('wooden_lounge',165),('kiara_interior',37),('artist_workshop',45),('artist_workshop',217)]
old=cv2.imread('/home/claude/veloce/a/t/shops.webp') if __import__('os').path.exists('/home/claude/veloce/a/t/shops.webp') else cv2.imread('/home/claude/work/shops_old.png');cv2.imwrite('/home/claude/work/shops_old.png',old)
L=[cv2.resize(old[14:500,i*512+6:i*512+506],(512,512),interpolation=cv2.INTER_AREA) for i in range(4)]+[view(*s) for s in S]
def off(i):
    o=cv2.imread(f'/home/claude/work/off/off{i}.png').astype(np.float32)/255;H=o.shape[0];o=cv2.resize(o[int(H*.072):],(512,512),interpolation=cv2.INTER_AREA);l=(o**2.2)@np.array([.07,.72,.21]);k=np.clip(.55/np.percentile(l,88),.7,3.);return (np.clip((o**2.2)*k,0,1)**(1/2.2)*255).astype(np.uint8)
# paint out brand names
for lay,R_ in {4:[(232,160,312,204),(100,160,170,212)],5:[(0,198,320,252)],11:[(0,288,120,319),(238,288,304,312),(296,180,319,222)],6:[(48,106,92,146)]}.items():
    m=np.zeros((512,512),np.uint8)
    for x0,y0,x1,y1 in R_:m[int(y0*1.6):int(y1*1.6),int(x0*1.6):int(x1*1.6)]=255
    L[lay]=cv2.inpaint(L[lay].copy(),m,7,cv2.INPAINT_TELEA)
L.append(None)
for slot,i in zip((10,16,18,19,29,30),range(6)):L[slot]=off(i)
cv2.imwrite('/home/claude/work/tex/rooms.png',np.vstack(L));cv2.imwrite('/home/claude/work/shots/rooms.jpg',np.vstack([np.hstack([cv2.resize(L[r*6+c],(320,320)) if r*6+c<len(L) else np.zeros((320,320,3),np.uint8) for c in range(6)]) for r in range(5)]));print(len(L))
