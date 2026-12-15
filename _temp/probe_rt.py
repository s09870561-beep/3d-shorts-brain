import bpy, sys
sc = bpy.context.scene; sc.frame_set(1865); e = sc.eevee
mode = sys.argv[sys.argv.index("--") + 1]
print("RT", e.use_raytracing, e.ray_tracing_method, e.ray_tracing_options.resolution_scale, "fgi", getattr(e, "fast_gi_resolution", None), getattr(e,"fast_gi_method",None), "denoise", e.ray_tracing_options.use_denoise)
r = sc.render; r.resolution_percentage = 100
if mode in ("nort", "rt8"): r.resolution_x, r.resolution_y = 540, 960; e.taa_render_samples = 8
else: e.taa_render_samples = 24
if mode == "nort": e.use_raytracing = False
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.3, 0.85, 0.55, 0.9
r.filepath = f"D:/3d shorts/_temp/bugcheck2/rt_{mode}.png"; r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
