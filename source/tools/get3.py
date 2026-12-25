import urllib.request,json,os
H={'User-Agent':'veloce-game'}
def j(u):return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=H)).read())
def dl(u,f):
    os.makedirs(os.path.dirname(f) or '.',exist_ok=True)
    if not os.path.exists(f):open(f,'wb').write(urllib.request.urlopen(urllib.request.Request(u,headers=H)).read())
for n in('tree_small_02','island_tree_01','jacaranda_tree','covered_car','outdoor_table_chair_set_01','modular_street_seating','utility_box_01','metal_trash_can','street_lamp_01','street_lamp_02','concrete_road_barrier','trashbag','plastic_monobloc_chair_01','ship_pinnace','planter_pot_clay'):
    try:
        g=j('https://api.polyhaven.com/files/'+n)['gltf']['1k']['gltf'];s=sum(i['size'] for i in g['include'].values());print(n,s//10**6,'MB',flush=True)
        if s>260e6:continue
        dl(g['url'],f'mod/{n}/{n}.gltf')
        for p,i in g['include'].items():
            if '..' not in p:dl(i['url'],f'mod/{n}/{p}')
    except Exception as e:print(n,e)
