# Shop interiors at twice the detail: 1024-pixel views cut from 360-degree photographs (Poly Haven, CC0), one strip per kind of city.
import cv2,numpy as np
src=open('/home/claude/veloce/source/tools/rooms.py').read();exec(src[:src.index('S=[')]);i=src.index('S=[');exec(src[i:src.index('old=')])
V={n+4:s for n,s in enumerate(S)}
V.update({0:('cowboy_town_saloon',22,74),1:('witsand_woolshop',112,74),2:('warm_restaurant',292,76),3:('museum_of_ethnography',252,76),4:('phone_shop',262,42,3),5:('small_workshop',22,70,2)})
BR={0:[(214,30,258,86)],11:[(0,288,120,319),(238,288,304,312),(296,180,319,222)],6:[(48,106,92,146)]}
def one(l):
    a=view(*V[l],N=1024) if len(V[l])>2 else view(V[l][0],V[l][1],N=1024)
    if l in BR:
        m=np.zeros((1024,1024),np.uint8)
        for x0,y0,x1,y1 in BR[l]:m[int(y0*3.2):int(y1*3.2),int(x0*3.2):int(x1*3.2)]=255
        a=cv2.inpaint(a,m,9,cv2.INPAINT_TELEA)
    b=cv2.GaussianBlur(a,(0,0),1.6);return cv2.addWeighted(a,1.55,b,-.55,0)
SETS={'t':[0,1,2,4,5,6,8,11,12,13,14,15,17],'d':[1,2,3,4,5,7,8,9,11,12,13,14,15,17]}
for k,L in SETS.items():
    im=np.vstack([one(l) for l in L]);p=f'/home/claude/veloce/a/t/shops_{k}.webp';cv2.imwrite(p,im,[cv2.IMWRITE_WEBP_QUALITY,80]);import os;print(k,im.shape,os.path.getsize(p))
    s=[cv2.resize(im[i*1024:(i+1)*1024],(300,300),interpolation=cv2.INTER_AREA) for i in range(len(L))]+[np.zeros((300,300,3),np.uint8)]*2
    cv2.imwrite(f'shots/s_{k}.jpg',np.vstack([np.hstack(s[r*7:r*7+7]) for r in range(2)]))
