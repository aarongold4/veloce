import urllib.request,json,os,concurrent.futures as cf
H={'User-Agent':'veloce-game'}
def j(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=H)).read())
def dl(u,f):
    os.makedirs(os.path.dirname(f) or '.',exist_ok=True)
    if not os.path.exists(f):open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=H)).read())

for n in('coastal_cliff_01','coastal_cliff_02','coastal_cliff_04','namaqualand_cliff_01','namaqualand_cliff_02','rock_face_01','rock_face_02','mountainside','coast_rocks_05','rock_moss_set_01','shrub_01','shrub_03','searsia_burchellii','searsia_lucida','wild_rooibos_bush','didelta_spinosa','grass_medium_01','grass_medium_02','fir_tree_01','potted_plant_04'):
    try:
        f=j('https://api.polyhaven.com/files/'+n);g=f['gltf']['1k']['gltf'];dl(g['url'],f'mod/{n}/{n}.gltf')
        for p,i in g['include'].items():dl(i['url'],f'mod/{n}/{p}')
    except Exception as e:print(n,e)
def t(a):
    n,r=a;f=j('https://api.polyhaven.com/files/'+n)
    for m,k in(('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Displacement','disp')):
        if m in f:dl(f[m][r]['jpg']['url'],f'ph2/{n}_{k}.jpg')
with cf.ThreadPoolExecutor(6) as x:list(x.map(t,[('asphalt_02','2k'),('worn_asphalt','2k'),('marble_cliff_02','2k'),('rock_face_03','2k'),('beige_wall_001','1k'),('white_plaster_02','1k'),('painted_plaster_wall','1k'),('yellow_plaster','1k'),('forest_ground_04','1k'),('aerial_rocks_02','2k'),('rock_wall_10','2k'),('rock_wall_08','1k'),('mossy_rock','1k'),('concrete_wall_006','1k'),('clay_roof_tiles_02','1k')]))
