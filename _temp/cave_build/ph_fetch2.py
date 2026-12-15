import json, os, urllib.request, sys
OUT = r"D:\3d shorts\assets\polyhaven\cave\models"
UA = {"User-Agent": "blender-asset-fetch/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()
for mid in sys.argv[1:]:
    f = json.loads(get(f"https://api.polyhaven.com/files/{mid}")); g = f["gltf"]["1k"]["gltf"]
    tot = sum(i.get("size", 0) for i in g["include"].values()) + g.get("size", 0)
    binsz = sum(i.get("size", 0) for r, i in g["include"].items() if r.endswith(".bin"))
    print(f"{mid}: total {tot/1e6:.1f} MB, mesh {binsz/1e6:.1f} MB", flush=True)
    if binsz > 40e6: print("  SKIP (too heavy)"); continue
    jobs = [(g["url"], os.path.join(OUT, mid, os.path.basename(g["url"])))] + [(i["url"], os.path.join(OUT, mid, r)) for r, i in g["include"].items()]
    for u, p in jobs:
        if os.path.exists(p) and os.path.getsize(p) > 1000: continue
        os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "wb").write(get(u))
    print("  ok", flush=True)
