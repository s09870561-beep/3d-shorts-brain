import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
wt = sc.world.node_tree; sun = bpy.data.objects["LGT_Sun_Overcast"].data
from bpy_extras.anim_utils import action_get_channelbag_for_slot as cbf
def fc(idb, path):
    ad = idb.animation_data; return next(f for f in cbf(ad.action, ad.action_slot).fcurves if f.data_path == path)
fw = fc(wt, 'nodes["Background"].inputs[1].default_value'); fs = fc(sun, "energy")
base = {id(f): {round(k.co[0]): k.co[1] for k in f.keyframe_points} for f in (fw, fs)}
for lift in (1.18, 1.45, 1.75):
    for f, v0 in ((fw, 0.145), (fs, 0.62)):
        for k in f.keyframe_points:
            if round(k.co[0]) == 1962: k.co[1] = v0 * lift
        f.update()
    sc.frame_set(2150); r.filepath = "D:/3d shorts/_temp/bench/lift_%.2f.png" % lift; bpy.ops.render.render(write_still=True); print("LP| rendered", lift, flush=True)
