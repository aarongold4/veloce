from geo import *;from PIL import Image,ImageDraw
k='lax';els=load(k);P=proj(k)
for e in els:
    t=e.get('tags',{})
    if e['type']=='way' and t.get('name') in('Laurel Canyon Boulevard','Highland Avenue','North Highland Avenue','North Laurel Canyon Boulevard') and t.get('highway') in OK:
        g=e['geometry'];print(t['name'],t['highway'],round(g[0]['lat'],4),round(g[0]['lon'],4),round(g[-1]['lat'],4),round(g[-1]['lon'],4))
G,pos=graph(k,els)
W=[(34.1016,-118.3420),(34.1015,-118.3530),(34.1012,-118.3620),(34.1009,-118.3690),(34.0980,-118.3655),(34.0980,-118.3530),(34.0978,-118.3390),(34.1012,-118.3387),(34.1016,-118.3420)]
r=route(k,G,pos,W);ch=True
while ch:
    ch=False
    for i in range(1,len(r)-1):
        if r[i-1]==r[i+1]:del r[i:i+2];ch=True;break
print(len(r),sum(math.dist(a,b) for a,b in zip(r,r[1:])));json.dump(r,open('route_lax.json','w'))
xs=[p[0] for p in r];ys=[p[1] for p in r];x0,x1,y0,y1=min(xs)-150,max(xs)+150,min(ys)-250,max(ys)+150;s=1800/(x1-x0)
im=Image.new('RGB',(1800,int((y1-y0)*s)),'white');d=ImageDraw.Draw(im);T=lambda p:((p[0]-x0)*s,(p[1]-y0)*s)
for e in els:
    t=e.get('tags',{})
    if e['type']=='way':
        q=[T(P(g['lat'],g['lon'])) for g in e['geometry']]
        if 'building' in t and len(q)>2:d.polygon(q,fill='#bbb')
        elif t.get('highway') in OK:d.line(q,fill='#88a')
d.line([T(p) for p in r],fill='red',width=4);im.save('plan_lax.png')
