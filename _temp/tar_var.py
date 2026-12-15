import bpy, numpy as np
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; sc.frame_set(861)
r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.40, 0.80, 0.30, 0.70
tm = bpy.data.materials["Mat_Tar"]; N = tm.node_tree.nodes; wv = N["P_TarStroke"]; bp = next(n for n in N if n.type == "BUMP")
sh = bpy.data.objects["LGT_Tar_Sheen"].data
from bpy_extras.anim_utils import action_get_channelbag_for_slot as cb
fc = next(f for f in cb(sh.animation_data.action, sh.animation_data.action_slot).fcurves if f.data_path == "energy")
def run(tag, e_scale, strength, scale):
    for k in fc.keyframe_points:
        k.co[1] = k.co[1] * e_scale if k.co[1] > 0 else 0
    fc.update(); bp.inputs["Strength"].default_value = strength; wv.inputs["Scale"].default_value = scale
    sc.frame_set(861); r.filepath = f"D:/3d shorts/_temp/bench/tar_{tag}.png"; bpy.ops.render.render(write_still=True)
    print("TV|", tag, "sheen W", round(sh.energy, 1), flush=True)
    for k in fc.keyframe_points: k.co[1] = k.co[1] / e_scale if k.co[1] > 0 else 0
    fc.update()
run("cur", 1.0, 0.32, 22); run("sheen35_bump", 0.25, 0.8, 8); run("sheen0_bump", 0.0001, 0.8, 8)
