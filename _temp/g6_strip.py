import bpy, sys
argv = sys.argv[sys.argv.index("--") + 1:]; frames = [int(x) for x in argv[0].split(",")]; out = argv[1]
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = 50; r.use_motion_blur = False
sc.eevee.taa_render_samples = 12; sc.eevee.use_raytracing = False
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "IMAGE"
r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
for f in frames:
    sc.frame_set(f); r.filepath = f"{out}/s_{f:04d}.png"; bpy.ops.render.render(write_still=True); print("STRIP", f, flush=True)
