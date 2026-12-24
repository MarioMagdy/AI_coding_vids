"""Free (CC0) furniture from polyhaven.com, saved in the current folder: python furniture.py dining_chair_02 ..."""
import json, os, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()
def one(n):
    try:
        g = json.loads(get(f"https://api.polyhaven.com/files/{n}"))["gltf"]["1k"]["gltf"]; os.makedirs(n, exist_ok=True); open(f"{n}/{n}.gltf", "wb").write(get(g["url"]))
        for p, f in g["include"].items():
            assert ".." not in p and not p.startswith("/"); os.makedirs(os.path.dirname(f"{n}/{p}") or n, exist_ok=True); open(f"{n}/{p}", "wb").write(get(f["url"]))
        return n, "ok", len(g["include"])
    except Exception as e: return n, "missing", str(e)[:80]
with ThreadPoolExecutor(8) as ex: [print(*r) for r in ex.map(one, sys.argv[1:])]
