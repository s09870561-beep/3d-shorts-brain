import bpy, sys, time
argv = sys.argv[sys.argv.index("--") + 1:]; f, out = int(argv[0]), argv[1]
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"
r.image_settings.color_management = "FOLLOW_SCENE"
sc.frame_set(f); r.filepath = out
t = time.time(); bpy.ops.render.render(write_still=True)
print(f"SPOT f{f} -> {out} {time.time()-t:.0f}s mb={r.use_motion_blur} spp={sc.eevee.taa_render_samples}", flush=True)
