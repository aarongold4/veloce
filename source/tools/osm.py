import urllib.request,urllib.parse,sys,json,time
A={'tlv':(32.0560,34.7570,32.0960,34.7820),'tyo':(35.6500,139.7300,35.6800,139.7720),'ama':(40.6120,14.5600,40.6420,14.6500)}
for k in sys.argv[1:]:
    s,w,n,e=A[k]; bb=f'({s},{w},{n},{e})'
    q=f'[out:json][timeout:170];(way["highway"]{bb};way["building"]{bb};relation["building"]{bb};way["natural"="coastline"]{bb};way["leisure"]{bb};way["landuse"]{bb};way["natural"]{bb};node["natural"="tree"]{bb};way["man_made"]{bb};way["railway"]{bb};way["waterway"]{bb};);out body geom;'
    for u in ['https://maps.mail.ru/osm/tools/overpass/api/interpreter','https://overpass.kumi.systems/api/interpreter']:
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'veloce-game-bake/1.0'}),timeout=180).read()
            d=json.loads(r); open(k+'.json','wb').write(r); print(k,len(r),len(d['elements'])); break
        except Exception as x: print(k,u,x)
