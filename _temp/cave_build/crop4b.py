import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
f, out = int(a[0]), a[1]; x0, x1, y0, y1 = map(float, a[2:6])
sc = bpy.context.scene; sc.frame_set(f); r = sc.render; sc.eevee.light_threshold = float(a[6]) if len(a) > 6 else sc.eevee.light_threshold
r.resolution_percentage = 100; sc.eevee.taa_render_samples = 8
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = x0, x1, y0, y1
r.use_overwrite = True; r.filepath = out; r.image_settings.color_management = "FOLLOW_SCENE"
bpy.ops.render.render(write_still=True)
