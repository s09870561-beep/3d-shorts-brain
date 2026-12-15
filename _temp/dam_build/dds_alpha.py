"""Foliage cut-out fix: Poly Haven 1k glTF ships JPG diffuse without alpha. Fetch each model's Alpha map,
bake it into the diffuse as BC3 DDS (alpha in A, coverage-correct mips).  System python."""
import json, os, sys, time, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dds_make as DM
MOD = "D:/3d shorts/assets/polyhaven/dam/models"
OUTD = "D:/3d shorts/assets/polyhaven/dam/model_tex"
safe = lambda n: "".join(c if c.isalnum() or c in "-_." else "_" for c in n)
UA = {"User-Agent": "asset-fetch/1.0"}


def get(url, tries=4):
    for t in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read()
        except Exception as e:
            print("retry", url, e); time.sleep(2 + 2 * t)
    raise RuntimeError(url)


done = []
for mid in sorted(os.listdir(MOD)):
    gl = [f for f in os.listdir(f"{MOD}/{mid}") if f.endswith(".gltf")]
    if not gl: continue
    g = json.load(open(f"{MOD}/{mid}/{gl[0]}", encoding="utf-8"))
    masked = []
    for mt in g["materials"]:
        if mt.get("alphaMode") in ("MASK", "BLEND"):
            bc = mt["pbrMetallicRoughness"].get("baseColorTexture", {}).get("index")
            if bc is None: continue
            im = g["images"][g["textures"][bc]["source"]]
            masked.append((mt["name"], im["name"], im["uri"]))
    if not masked: continue
    files = json.loads(get(f"https://api.polyhaven.com/files/{mid}"))
    akeys = [k for k in files if "alpha" in k.lower() or "opacity" in k.lower()]
    for mname, iname, uri in {(m[1]): m for m in masked}.values():
        part = mname[len(mid):].strip("_")          # '' | 'leaves' | 'twig' | 'twigs' | 'glass'
        key = next((k for k in akeys if part and k.lower().startswith(part.lower())), None) or \
              next((k for k in akeys if k in ("Alpha", "opacity")), None) or (akeys[0] if akeys else None)
        if key is None: print("NO ALPHA", mid, mname); continue
        url = files[key]["1k"]["jpg"]["url"]
        ap = f"{MOD}/{mid}/textures/{url.split('/')[-1]}"
        if not os.path.exists(ap): open(ap, "wb").write(get(url))
        src = f"{MOD}/{mid}/{uri}"
        dst = f"{OUTD}/{safe(iname)}.dds"
        DM.make(src, dst, "BC3", ap, srgb=True)
        done.append(dict(name=iname, material=mname, alpha=ap, dst=dst))
        print("BC3", iname, "<-", os.path.basename(ap))
json.dump(done, open(f"{OUTD}/alpha_manifest.json", "w", encoding="utf-8"), indent=1)
print("ALPHA DONE", len(done))
