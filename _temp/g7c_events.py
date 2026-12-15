"""Gate 7 (cave): dump landing / pop / swing events from the FINAL animated cave.blend for frame-exact Foley."""
import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera; N = sc.frame_end
def fcs(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    try: return list(ad.action.fcurves)
    except AttributeError: pass
    out = []
    for lay in getattr(ad.action, "layers", []):
        for st in lay.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
SKIP = ("CAM_", "FXA_Arrow", "FXA_Path", "FXA_Wind", "FXA_Hook", "FXA_Steam", "FXA_Crack", "FXA_Frost", "PINE_", "FXA_Puff", "FXA_Water", "FXA_Ripple", "SUN_", "AREA_", "POINT_", "SPOT_")
ev = {"lands": [], "pops": [], "keys": {}}
for o in bpy.data.objects:
    if o.name.startswith(SKIP): continue
    f_ = fcs(o)
    fz = next((c for c in f_ if c.data_path == "location" and c.array_index == 2), None)
    if fz and len(fz.keyframe_points) >= 2:
        k0, k1 = int(fz.keyframe_points[0].co[0]), int(fz.keyframe_points[-1].co[0])
        zs = [(f, fz.evaluate(f)) for f in range(max(1, k0), min(N, k1) + 1)]
        for i in range(2, len(zs)):
            v_prev = zs[i - 1][1] - zs[i - 2][1]; v = zs[i][1] - zs[i - 1][1]
            if v_prev < -0.012 and v > -0.003:                   # fast downward motion stops = touchdown
                f = zs[i][0]; sc.frame_set(f); p = w2c(sc, cam, o.matrix_world.translation)
                ev["lands"].append({"name": o.name, "frame": f, "x": round(p.x, 3), "y": round(1 - p.y, 3), "on": 0 < p.x < 1 and 0 < p.y < 1 and p.z > 0,
                                    "speed": round(-v_prev * 30, 2), "size": round(max(o.dimensions) if max(o.dimensions) > 0 else max(o.scale) * 0.2, 3)})
    fs = next((c for c in f_ if c.data_path == "scale"), None)
    if fs and o.name.startswith(("SHELF_", "PROP_", "WALL_C", "WALL_Seal", "FLOOR_", "RUG", "FIREWOOD")):
        ev["pops"].append({"name": o.name, "frame": int(fs.keyframe_points[0].co[0]), "frames": [int(k.co[0]) for k in fs.keyframe_points][:4]})
for n in ("DOOR_Oak", "WINDOW_Frame", "HEARTH_Hatch", "PROP_Kettle", "FX_Flames", "FX_CharLogs", "CHIMNEY_Cap", "HEARTH_Mantel"):
    o = bpy.data.objects.get(n)
    if o: ev["keys"][n] = sorted({int(k.co[0]) for c in fcs(o) for k in c.keyframe_points})
json.dump(ev, open("D:/3d shorts/_temp/cave_sfx_events.json", "w"), indent=1)
from collections import defaultdict
g = defaultdict(list)
for e in ev["lands"]: g[e["name"].split("_")[0] + "_" + e["name"].split("_")[1][:6]].append(e["frame"])
for k, v in sorted(g.items()): print("EV| land", k, len(v), sorted(v)[:14])
gp = defaultdict(list)
for e in ev["pops"]: gp[e["name"][:8]].append(e["frame"])
for k, v in sorted(gp.items()): print("EV| pop", k, sorted(v)[:16])
for k, v in ev["keys"].items(): print("EV| keys", k, v[:14])
