import bpy, time
sc = bpy.context.scene
sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; sc.render.image_settings.file_format = "JPEG"
for f in (12, 104):
    sc.frame_set(f); sc.render.filepath = rf"D:\3d shorts\bunker\renders\test\turf_{f:04d}"
    t = time.time(); bpy.ops.render.render(write_still=True); print("SPEED", f, round(time.time() - t, 1), "s", flush=True)
