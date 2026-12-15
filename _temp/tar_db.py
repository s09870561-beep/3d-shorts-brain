import bpy
from bpy_extras.anim_utils import action_get_channelbag_for_slot as cb
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; sc.frame_set(861)
o = bpy.data.objects["FX_Dust_Burst"]; m = o.active_material
print("DB| nodes", [(n.type, n.name) for n in m.node_tree.nodes])
for idb in (o, m.node_tree):
    ad = idb.animation_data
    if ad and ad.action: print("DB| anim", idb.name, [(fc.data_path[:60], [(int(k.co[0]), round(k.co[1], 3)) for k in fc.keyframe_points][:8]) for fc in cb(ad.action, ad.action_slot).fcurves])
print("DB| f861 scale", tuple(o.scale), "hide", o.hide_render)
r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.40, 0.55, 0.30, 0.70
o.hide_render = True; r.filepath = "D:/3d shorts/_temp/bench/tar_nodust.png"; bpy.ops.render.render(write_still=True); print("DB| rendered no dust")
