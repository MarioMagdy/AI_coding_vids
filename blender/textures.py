"""Free (CC0) surfaces and sky from polyhaven.com, saved in the current folder.

python textures.py kloofendal_48d_partly_cloudy_puresky asphalt_02 concrete_pavement concrete_floor_02 red_brick_03 plastered_wall plastered_wall_02
"""
import json,urllib.request,sys,os
def get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=60).read()
from concurrent.futures import ThreadPoolExecutor
def tex(n):
    try: d=json.loads(get(f'https://api.polyhaven.com/files/{n}'))
    except Exception as e: return n,'missing',str(e)[:60]
    if 'hdri' in d: open(n+'.hdr','wb').write(get(d['hdri']['2k']['hdr']['url'])); return n,'sky'
    got=[]
    for k,s in (('Diffuse','col'),('nor_gl','nor'),('Rough','rough')):
        if k in d: open(f'{n}_{s}.jpg','wb').write(get(d[k]['1k']['jpg']['url'])); got.append(s)
    return n,got
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(tex,sys.argv[1:]): print(*r)
