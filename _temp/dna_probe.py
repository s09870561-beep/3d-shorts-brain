import bpy
ob = bpy.data.objects["THREAD_S01"]
ad = ob.animation_data; act = ad.action if ad else None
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
for fc in fcs(ob):
    print("THREAD", fc.data_path, [(round(k.co.x), round(k.co.y, 3), k.interpolation, k.easing) for k in fc.keyframe_points][:10])
for o in bpy.data.objects:
    if o.type == "ARMATURE":
        F = fcs(o); xs = sorted({round(k.co.x) for fc in F for k in fc.keyframe_points if k.co.x < 120})
        print("ARM", o.name, len(F), xs)
