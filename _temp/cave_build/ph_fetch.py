import json, os, urllib.request, concurrent.futures as cf
OUT = r"D:\3d shorts\assets\polyhaven\cave"
UA = {"User-Agent": "blender-asset-fetch/1.0"}
def get(url): return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
def save(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 1000: return path, "had"
    os.makedirs(os.path.dirname(path), exist_ok=True); d = get(url); open(path, "wb").write(d); return path, f"{len(d)//1024} KB"
jobs = []
for hid in ("kloofendal_overcast_puresky", "snowy_field"):
    f = json.loads(get(f"https://api.polyhaven.com/files/{hid}"))
    jobs.append((f["hdri"]["2k"]["hdr"]["url"], os.path.join(OUT, "hdri", f"{hid}_2k.hdr")))
TEX = {"snow_02": "2k", "rock_face_03": "2k", "stacked_stone_wall": "1k", "old_stone_wall": "1k", "white_plaster_rough_01": "1k",
       "oak_wood_planks": "1k", "dark_wooden_planks": "1k", "poly_wool_herringbone": "1k", "rustic_stone_wall": "1k", "gravel_floor": "1k"}
for tid, res in TEX.items():
    f = json.loads(get(f"https://api.polyhaven.com/files/{tid}"))
    for m in ("Diffuse", "nor_gl", "Rough", "Displacement"):
        if m in f and res in f[m]:
            e = f[m][res]; fmt = "jpg" if "jpg" in e else ("png" if "png" in e else list(e)[0])
            jobs.append((e[fmt]["url"], os.path.join(OUT, "tex", tid, os.path.basename(e[fmt]["url"]))))
MODELS = ["fir_tree_01", "pine_tree_01", "pine_sapling_medium", "boulder_01", "rock_moss_set_02",
          "namaqualand_rocks_01", "dead_tree_trunk", "pot_enamel_01", "wooden_bowl_01", "ceramic_pot", "wooden_candlestick",
          "brass_candleholders", "wicker_basket_01", "wooden_lantern_01", "dry_branches_medium_01", "pine_roots", "wooden_axe", "stone_01"]
for mid in MODELS:
    f = json.loads(get(f"https://api.polyhaven.com/files/{mid}"))
    g = f["gltf"]["1k"]["gltf"]
    jobs.append((g["url"], os.path.join(OUT, "models", mid, os.path.basename(g["url"]))))
    for rel, inc in g.get("include", {}).items(): jobs.append((inc["url"], os.path.join(OUT, "models", mid, rel)))
print("jobs", len(jobs), flush=True)
with cf.ThreadPoolExecutor(6) as ex:
    res = []
    for r in ex.map(save, jobs):
        res.append(r)
        if r[1] != "had": print(r, flush=True)
print(len(res), "files;", sum(1 for _, s in res if s != "had"), "downloaded")
