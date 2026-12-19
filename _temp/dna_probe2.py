import bpy
from mathutils import Vector as V
def fcs(idb):
    a = idb.animation_data.action if idb.animation_data else None
    if not a: return []
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
rg = bpy.data.objects["CAM_RIG_MASTER"]; cd = bpy.data.objects["CAM_MAIN"].data
for fc in fcs(rg) + fcs(cd):
    ks = [(round(k.co.x), round(k.co.y, 3), k.interpolation, k.easing) for k in fc.keyframe_points if k.co.x <= 215 or k.co.x >= 1060]
    print("KEY", fc.data_path, fc.array_index, ks)
sc = bpy.context.scene; print("TIP", tuple(sc["fingertip"]))
mn = V((1e9,)*3); mx = V((-1e9,)*3)
for o in bpy.data.objects["CELL_ROOT"].children_recursive:
    if o.type == "MESH":
        for c in o.bound_box:
            w = o.matrix_world @ V(c); mn = V(map(min, mn, w)); mx = V(map(max, mx, w))
print("CELL", tuple(round(x, 2) for x in mn), tuple(round(x, 2) for x in mx))
