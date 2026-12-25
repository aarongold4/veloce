from geo import *;from PIL import Image,ImageDraw
W={'tyo':[(35.6578,139.7510),(35.6530,139.7510),(35.6548,139.7440),(35.6600,139.7440),(35.6625,139.7449),(35.6668,139.7490),(35.6672,139.7545),(35.6578,139.7510)],
'tlv':[(32.0795,34.7675),(32.0735,34.7647),(32.0665,34.7625),(32.0630,34.7605),(32.0635,34.7665),(32.0690,34.7690),(32.0745,34.7680),(32.0795,34.7705),(32.0795,34.7675)],
'ama':[(40.6150,14.5620),(40.6190,14.5790),(40.6330,14.5990),(40.6362,14.6090)]}
PX={'tyo':[(448,500),(563,187),(400,133),(290,88),(240,220),(80,490),(183,765),(280,807),(403,820),(428,560),(448,500)],
'tlv':[(945,140),(905,260),(803,590),(795,680),(750,815),(800,840),(845,745),(838,683),(865,605),(882,455),(928,320),(992,312),(992,230),(1035,97),(958,60),(945,140)],
'ama':[(1194,526),(1590,250),(1800,130),(1955,83),(1997,104),(2014,74)]}
OFF={'tyo':0,'tlv':685,'ama':1163}
import sys
BB=json.load(open('bb.json')) if len(sys.argv)>1 else {}
save={}
for k in W:
    els=load(k);G,pos=graph(k,els,{'primary':1,'secondary':1} if k=='ama' else OK)
    if BB:
        x0,y0,s=BB[k];la0,lo0=CFG[k]['o'];q=proj(k)(la0+.001,lo0+.001);W[k]=[(la0+.001*((y/s+y0)/q[1]),lo0+.001*(((x-OFF[k])/s+x0)/q[0])) for x,y in PX[k]]
    r=route(k,G,pos,W[k]);ch=True
    while ch:
        ch=False
        for i in range(1,len(r)-1):
            if r[i-1]==r[i+1]:del r[i:i+2];ch=True;break
    L=sum(math.dist(a,b) for a,b in zip(r,r[1:]));print(k,len(r),round(L))
    xs=[p[0] for p in r];ys=[p[1] for p in r];x0,x1,y0,y1=min(xs)-150,max(xs)+150,min(ys)-150,max(ys)+150;s=900/max(x1-x0,y1-y0)
    save[k]=[x0,y0,s]
    json.dump(r,open(f'route_{k}.json','w'))
    im=Image.new('RGB',(int((x1-x0)*s),int((y1-y0)*s)),'white');d=ImageDraw.Draw(im);T=lambda p:((p[0]-x0)*s,(p[1]-y0)*s);P=proj(k)
    for e in els:
        t=e.get('tags',{})
        if e['type']=='way':
            q=[T(P(g['lat'],g['lon'])) for g in e['geometry']]
            if 'building' in t and len(q)>2:d.polygon(q,fill='#bbb')
            elif t.get('highway') in OK:d.line(q,fill='#88a',width=1)
            elif t.get('natural')=='coastline':d.line(q,fill='blue',width=3)
    d.line([T(p) for p in r],fill='red',width=4);d.ellipse([T(r[0])[0]-6,T(r[0])[1]-6,T(r[0])[0]+6,T(r[0])[1]+6],fill='green')
    im.save(f'plan_{k}.png')
if not BB:json.dump(save,open('bb.json','w'))
ims=[Image.open(f'plan_{k}.png') for k in W];w=sum(i.width for i in ims);o=Image.new('RGB',(w,900));x=0
for i in ims:o.paste(i,(x,0));x+=i.width
o.save('plan.png');print(o.size)
