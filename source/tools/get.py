import urllib.request,json,os,concurrent.futures as cf
H={'User-Agent':'veloce-game'}
def j(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=H)).read())
def dl(u,f):
    os.makedirs(os.path.dirname(f) or '.',exist_ok=True)
    if not os.path.exists(f):open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=H)).read())
T=['asphalt_02','concrete_pavement','rectangular_paving','leafy_grass','coast_sand_01','rock_face_03','marble_cliff_02','aerial_grass_rock','concrete_wall_006','clay_roof_tiles_02','roof_09','worn_asphalt','palm_bark']
def t(n):
    f=j('https://api.polyhaven.com/files/'+n)
    for m,k in(('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Rough','rough')):
        if m in f:dl(f[m]['1k']['jpg']['url'],f'ph/{n}_{k}.jpg')
    return n
with cf.ThreadPoolExecutor(6) as x:print(list(x.map(t,T)))
for n,r in(('kloofendal_48d_partly_cloudy_puresky','4k'),('belfast_sunset_puresky','4k'),('qwantani_moonrise_puresky','4k')):
    for q in('1k',r):dl(f'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/{q}/{n}_{q}.hdr',f'hdr/{n}_{q}.hdr')
for n in('tree_small_02','jacaranda_tree','island_tree_01','island_tree_02','shrub_02','street_lamp_01','street_lamp_02','shrub_04','pachira_aquatica_01'):
    f=j('https://api.polyhaven.com/files/'+n);g=f['gltf']['1k']['gltf'];dl(g['url'],f'mod/{n}/{n}.gltf')
    for p,i in g['include'].items():dl(i['url'],f'mod/{n}/{p}')
