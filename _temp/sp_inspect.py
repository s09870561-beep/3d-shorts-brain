import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot as cb
from mathutils import Vector
OB = bpy.data.objects; sc = bpy.context.scene
def keys(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return [(fc.data_path[:50], fc.array_index, [(round(k.co[0]), round(k.co[1], 3), k.interpolation) for k in fc.keyframe_points]) for fc in cb(ad.action, ad.action_slot).fcurves]
for n in ("Backfill_L", "Backfill_R", "Backfill_Back", "Lawn_Backfill_L", "Lawn_Backfill_R", "Lawn_Backfill_Back"):
    o = OB[n]; sc.frame_set(950); bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
    print("SP|", n, "origin", tuple(round(v, 3) for v in o.location), "rest bounds z", round(min(p.z for p in bb), 3), round(max(p.z for p in bb), 3), "par", o.parent.name if o.parent else None)
    for k in keys(o): print("SP|    ", k)
o = OB["OUT_RadonVent"]; print("SP| OUT_RadonVent", o.type, "mat", [m.name for m in o.data.materials], "users of mat", o.data.materials[0].users, "bevel", o.data.bevel_factor_start, o.data.bevel_factor_end)
for k in keys(o): print("SP|    obj", k)
for k in keys(o.data): print("SP|    data", k)
m = o.data.materials[0]; print("SP| mat nodes", [(n.type, n.name) for n in m.node_tree.nodes], m.surface_render_method)
for k in keys(m.node_tree): print("SP|    mat", k)
print("SP| other users", [x.name for x in OB if x.type == "CURVE" and x.data.materials and x.data.materials[0] == m])
