import urllib.request,json,os,sys,concurrent.futures as cf,cv2,numpy as np
H={'User-Agent':'veloce-game'}
g=lambda u:urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=120).read()
D=json.load(open('/tmp/tx.json'))
def t(n):
    try:
        f=json.loads(g('https://api.polyhaven.com/files/'+n))
        for m,k in(('Diffuse','d'),('nor_gl','n')):
            p=f'walls/{n}_{k}.jpg'
            if not os.path.exists(p):open(p,'wb').write(g(f[m]['1k']['jpg']['url']))
        return n,cv2.resize(cv2.imread(f'walls/{n}_d.jpg'),(320,320),interpolation=cv2.INTER_AREA),D[n].get('dimensions')
    except Exception as e:return n,None,str(e)
N=sys.argv[1:]
with cf.ThreadPoolExecutor(5) as x:R=list(x.map(t,N))
W=np.zeros((320*((len(N)+5)//6),1920,3),np.uint8)
for i,(n,m,d) in enumerate(R):
    if m is None:print(n,d);continue
    cv2.putText(m,n,(5,16),0,.45,(0,255,255),2);cv2.putText(m,str(d),(5,34),0,.4,(0,0,255),1);W[i//6*320:i//6*320+320,i%6*320:i%6*320+320]=m
cv2.imwrite('shots/w.jpg',W)
