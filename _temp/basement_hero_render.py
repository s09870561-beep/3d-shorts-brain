import bpy, sys, time
argv = sys.argv[sys.argv.index("--") + 1:]
cam_name, out = argv[0], argv[1]
sc = bpy.context.scene
sc.camera = bpy.data.objects[cam_name]
sc.frame_set(1)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.use_motion_blur = False          # stills
if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "IMAGE"
r.image_settings.file_format = "PNG"; r.image_settings.color_depth = "8"
r.image_settings.color_management = "FOLLOW_SCENE"
r.filepath = out
sc.eevee.taa_render_samples = 64
t = time.time(); bpy.ops.render.render(write_still=True)
print(f"HERO rendered {cam_name} -> {out} in {time.time()-t:.1f}s", flush=True)
