import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
from bpy_extras.anim_utils import action_get_channelbag_for_slot as cbf
sc = bpy.context.scene; cam = sc.camera; OB = bpy.data.objects
def fcs(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    cb = cbf(ad.action, ad.action_slot); return list(cb.fcurves) if cb else []
def keyframes(idb, path=None):
    out = set()
    for fc in fcs(idb):
        if path is None or fc.data_path == path: out |= {round(k.co[0]) for k in fc.keyframe_points}
    return sorted(out)
ev = {"impacts": [], "keys": {}}
def zcurve(o, f0, f1):
    fz = next((fc for fc in fcs(o) if fc.data_path == "location" and fc.array_index == 2), None)
    return [(f, fz.evaluate(f)) for f in range(f0, f1 + 1)] if fz else []
groups = (("DIG_Clod", "clod", 1, 60), ("DIG_Turf", "turf", 1, 60), ("DIG_SumpChunk", "sumpchunk", 950, 990), ("FX_Mud_Clod", "mudclod", 120, 180))
for pref, kind, f0, f1 in groups:
    for o in sorted([o for o in OB if o.name.startswith(pref)], key=lambda o: o.name):
        zc = zcurve(o, f0, f1)
        if not zc: continue
        top = max(z for f, z in zc); hits = []
        for i in range(1, len(zc) - 1):
            f, z = zc[i]; zp, zn = zc[i - 1][1], zc[i + 1][1]
            if z <= zp and z < zn - 1e-4 and top - z > 0.25 and (zp - z) > 0.01: hits.append(f); break
        if not hits:
            for i in range(1, len(zc)):
                if abs(zc[i][1] - zc[i - 1][1]) < 1e-5 and zc[i - 1][1] < top - 0.25: hits.append(zc[i][0]); break
        if hits:
            f = hits[0]; sc.frame_set(f); v = w2c(sc, cam, o.matrix_world.translation)
            dims = max(o.dimensions) if max(o.dimensions) > 0 else 0.1
            ev["impacts"].append({"kind": kind, "name": o.name, "frame": f, "x": round(v.x, 3), "size": round(dims, 3)})
for o in sorted([o for o in OB if o.name.startswith("SHG_")], key=lambda o: o.name):
    k = keyframes(o, "location") + keyframes(o, "rotation_euler"); ks = [f for f in k if f > 1]
    ev["keys"][o.name] = ks[:3]
names = ["ANCHOR_Couch", "CHAR_Cat_Sleeping_01", "CHAR_Cat_Sleeping_02", "Sump_Lid", "PUMP_DROP", "HOUSE_DROP", "Sump_Check_Valve", "Radon_Fan_Housing", "Battery_Box", "BATTERY_SLIDE",
         "Wall_L", "Wall_R_Bowed", "Wall_Back", "Footing_L", "Footing_R", "Footing_Back", "French_Drain_Pipe", "Gravel_Trench_L", "Backfill_L", "Lawn_Backfill_L", "Tar_Coat_L",
         "COZY_Rug", "COZY_SideTable", "COZY_Mug", "COZY_AccentLamp", "COZY_Box_A", "COZY_Box_B", "COZY_Box_C", "COZY_Crate", "COZY_Pillows", "STRUCT_BreakerPanel", "FX_Dust_Burst", "STAT_POP", "FX_Rain", "FX_Radon_Wisp_0", "Radon_Pipe_Exterior", "Radon_Pipe_Interior", "Floor_Slab", "SubSlab_Gravel"]
names += [o.name for o in OB if o.name.startswith(("PROP_JamJar_0", "Rebar"))][:14]
for n in names:
    o = OB.get(n)
    if o: ev["keys"][n] = keyframes(o)
for n in ("LGT_Lightning", "LGT_ShopLamp", "LGT_Accent_Lamp"):
    ev["keys"][n + ".energy"] = [(round(k.co[0]), round(k.co[1], 2)) for fc in fcs(OB[n].data) if fc.data_path == "energy" for k in fc.keyframe_points]
rm = bpy.data.materials.get("Mat_Rain")
json.dump(ev, open("D:/3d shorts/_temp/basement_sfx_events.json", "w"), indent=1)
print("EV| impacts", len(ev["impacts"]), {k: sum(1 for i in ev["impacts"] if i["kind"] == k) for k in ("clod", "turf", "sumpchunk", "mudclod")})
for n, k in ev["keys"].items():
    if not n.startswith("SHG_"): print("EV|", n, k[:12])
fl = sorted({v[0] for n, v in ev["keys"].items() if n.startswith("SHG_") and v}); print("EV| shingle first-move frames", fl)
