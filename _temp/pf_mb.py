import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
r.use_border = True; r.use_crop_to_border = True; r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.55, 1.0, 0.35, 0.75
sc.frame_set(10); r.filepath = "D:/3d shorts/_temp/bench/mb_on.png"; bpy.ops.render.render(write_still=True)
for n in ("Earth_Cutaway_Block", "Lawn_Top"): bpy.data.objects[n].cycles.use_motion_blur = False
r.filepath = "D:/3d shorts/_temp/bench/mb_off.png"; bpy.ops.render.render(write_still=True)
r.use_motion_blur = False; r.filepath = "D:/3d shorts/_temp/bench/mb_none.png"; bpy.ops.render.render(write_still=True)
print("MB| done")
