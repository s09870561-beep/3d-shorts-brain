"""Fetch Poly Haven 1k gltf models + 2k PBR texture sets for the dam reel into D:/3d shorts/assets/polyhaven/dam.
Reuses anything already cached under assets/polyhaven/cave (copied, not re-downloaded)."""
import json, os, shutil, time, urllib.request, concurrent.futures as cf

OUT = r"D:\3d shorts\assets\polyhaven\dam"
CAVE = r"D:\3d shorts\assets\polyhaven\cave"
UA = {"User-Agent": "blender-asset-fetch/1.0"}


def get(url):
    for t in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except Exception as e:
            err = e; time.sleep(2 + 2 * t)
    raise err


def save(job):
    url, path = job
    if os.path.exists(path) and os.path.getsize(path) > 1000: return path, "had"
    os.makedirs(os.path.dirname(path), exist_ok=True); d = get(url)
    open(path + ".part", "wb").write(d); os.replace(path + ".part", path); return path, f"{len(d)//1024} KB"


MODELS = ["fir_sapling", "fir_sapling_medium", "pine_sapling_small", "tree_small_02", "island_tree_02", "searsia_lucida",
          "fern_02", "grass_medium_02", "grass_bermuda_01", "moss_01", "shrub_02", "shrub_04", "nettle_plant", "celandine_01",
          "dandelion_01", "weed_plant_02",
          "boulder_01", "namaqualand_boulder_02", "namaqualand_boulder_03", "namaqualand_boulder_04", "namaqualand_boulder_05",
          "namaqualand_boulder_06", "rock_07", "rock_09", "rock_face_01", "rock_face_02", "mountainside", "namaqualand_cliff_01",
          "rock_moss_set_01", "rock_moss_set_02", "stone_01", "namaqualand_stones_01", "street_lamp_01", "root_cluster_01",
          "tree_stump_01", "pine_roots"]
TEX = ["rock_face_03", "cliff_side", "lichen_rock", "rocky_terrain_02", "aerial_grass_rock", "sparse_grass", "leafy_grass",
       "forest_ground_04", "river_small_rocks", "ganges_river_pebbles", "dry_riverbed_rock", "brown_mud_leaves_01",
       "stony_dirt_path", "excavated_soil_wall", "brown_mud_rocks_01", "brown_mud_02", "quarry_wall", "rock_wall_08",
       "wood_textured_concrete", "concrete_wall_008", "stone_block_wall", "mossy_stone_wall", "rustic_stone_wall_02",
       "clay_roof_tiles_03", "roof_slates_02", "white_stucco_02", "beige_wall_001", "weathered_planks", "medieval_wood",
       "weathered_brown_planks", "cobblestone_floor_03", "grassy_cobblestone", "red_brick_03", "rust_coarse_01",
       "rusty_metal_02", "metal_plate", "bark_brown_02"]
MAPS = {"Diffuse": "diff", "nor_gl": "nor_gl", "Rough": "rough", "Displacement": "disp", "AO": "ao"}

jobs = []
for mid in MODELS:
    cdir = os.path.join(CAVE, "models", mid); ddir = os.path.join(OUT, "models", mid)
    if os.path.isdir(cdir) and not os.path.isdir(ddir):
        shutil.copytree(cdir, ddir); print("copied", mid); continue
    f = json.loads(get(f"https://api.polyhaven.com/files/{mid}"))
    g = f["gltf"]["1k"]["gltf"]
    jobs.append((g["url"], os.path.join(ddir, os.path.basename(g["url"]))))
    for rel, inc in g.get("include", {}).items(): jobs.append((inc["url"], os.path.join(ddir, rel)))
for tid in TEX:
    f = json.loads(get(f"https://api.polyhaven.com/files/{tid}"))
    for m, short in MAPS.items():
        if m in f and "2k" in f[m]:
            e = f[m]["2k"]; fmt = "jpg" if "jpg" in e else ("png" if "png" in e else list(e)[0])
            jobs.append((e[fmt]["url"], os.path.join(OUT, "tex", tid, f"{tid}_{short}_2k.{fmt}")))
print("jobs", len(jobs), flush=True)
with cf.ThreadPoolExecutor(6) as ex:
    res = list(ex.map(save, jobs))
for p, s in res:
    if s != "had": pass
print(len(res), "files;", sum(1 for _, s in res if s != "had"), "downloaded;",
      round(sum(os.path.getsize(p) for p, _ in res) / 1e6), "MB total")
