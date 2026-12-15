import bpy, sys
sc = bpy.context.scene; sc.frame_set(1355)
r = sc.render; r.resolution_percentage = 100; sc.eevee.taa_render_samples = 8
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.44, 0.72, 0.66, 0.82
r.filepath = sys.argv[-1]; r.use_overwrite = True; r.image_settings.color_management = "FOLLOW_SCENE"
bpy.ops.render.render(write_still=True)
