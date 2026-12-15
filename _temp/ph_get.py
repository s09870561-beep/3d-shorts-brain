import json, os, urllib.request, sys
OUT = r"D:\3d shorts\assets\bunker\polyhaven"
UA = {"User-Agent": "blender-asset-fetch/1.0"}
def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000: return "had"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    data = get(url); open(path, "wb").write(data); return f"{len(data)//1024} KB"
jobs = []
f = json.loads(get("https://api.polyhaven.com/files/suburban_garden"))
jobs.append((f["hdri"]["4k"]["hdr"]["url"], os.path.join(OUT, "hdri", "suburban_garden_4k.hdr")))
for tid in ("brown_mud_02", "forest_ground_04", "dirt_floor"):
    f = json.loads(get(f"https://api.polyhaven.com/files/{tid}"))
    for m in ("Diffuse", "nor_gl", "Rough", "Displacement"):
        if m in f and "2k" in f[m]:
            e = f[m]["2k"]; fmt = "jpg" if "jpg" in e else list(e)[0]
            jobs.append((e[fmt]["url"], os.path.join(OUT, "tex", tid, os.path.basename(e[fmt]["url"]))))
f = json.loads(get("https://api.polyhaven.com/files/grass_medium_01"))
b = f["blend"]["2k"]["blend"]
jobs.append((b["url"], os.path.join(OUT, "grass_medium_01", os.path.basename(b["url"]))))
for rel, inc in b.get("include", {}).items():
    jobs.append((inc["url"], os.path.join(OUT, "grass_medium_01", rel)))
for url, path in jobs:
    print(os.path.relpath(path, OUT), save(url, path))
