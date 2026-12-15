import bpy
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; sc.frame_set(45); r.filepath = "D:/3d shorts/_temp/bench/pf_f45.png"; bpy.ops.render.render(write_still=True)
