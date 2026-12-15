import bpy, time
from bpy_extras.anim_utils import action_get_channelbag_for_slot as cb
o = bpy.data.objects["FX_Haze_Basement"]; m = o.active_material
def keys(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    return [(fc.data_path, [(int(k.co[0]), round(k.co[1], 4)) for k in fc.keyframe_points][:12]) for fc in cb(ad.action, ad.action_slot).fcurves]
print("HZ| obj", keys(o), "scale", tuple(o.scale), "hide", o.hide_render)
print("HZ| mat", m.name, keys(m.node_tree), [(n.type, n.name) for n in m.node_tree.nodes])
sc = bpy.context.scene; r = sc.render; r.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; r.use_overwrite = True
sc.frame_set(1); o.hide_render = True; r.filepath = "D:/3d shorts/_temp/bench/hz_off_0001.png"; bpy.ops.render.render(write_still=True); print("HZ| rendered f1 haze off")
