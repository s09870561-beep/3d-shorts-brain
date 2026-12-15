import json, os, urllib.request
OUT = r"D:\3d shorts\assets\polyhaven\basement_leap"
UA = {"User-Agent": "blender-asset-fetch/1.0"}
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180).read()
def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 1000: return "had"
    os.makedirs(os.path.dirname(path), exist_ok=True); d = get(url); open(path, "wb").write(d); return f"{len(d)//1024} KB"
jobs = []
f = json.loads(get("https://api.polyhaven.com/files/kloofendal_48d_partly_cloudy_puresky"))
jobs.append((f["hdri"]["2k"]["hdr"]["url"], os.path.join(OUT, "hdri", "kloofendal_48d_partly_cloudy_puresky_2k.hdr")))
for tid in ("weathered_planks", "plywood", "fabric_pattern_07"):
    f = json.loads(get(f"https://api.polyhaven.com/files/{tid}"))
    for m in ("Diffuse", "nor_gl", "Rough"):
        if m in f and "1k" in f[m]:
            e = f[m]["1k"]; fmt = "jpg" if "jpg" in e else list(e)[0]
            jobs.append((e[fmt]["url"], os.path.join(OUT, "tex", tid, os.path.basename(e[fmt]["url"]))))
for mid in ("side_table_01", "cardboard_box_01", "wooden_crate_02", "throw_pillows_01"):
    f = json.loads(get(f"https://api.polyhaven.com/files/{mid}"))
    g = f["gltf"]["1k"]["gltf"]
    jobs.append((g["url"], os.path.join(OUT, mid, os.path.basename(g["url"]))))
    for rel, inc in g.get("include", {}).items(): jobs.append((inc["url"], os.path.join(OUT, mid, rel)))
for url, path in jobs: print(os.path.relpath(path, OUT), save(url, path))
