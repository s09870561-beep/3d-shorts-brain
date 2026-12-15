import bpy, time
sc = bpy.context.scene
exec(bpy.data.texts["t57_handlers.py"].as_string())
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 12
sc.render.use_motion_blur = False
ims = sc.render.image_settings; ims.media_type = 'IMAGE'; ims.file_format = 'PNG'
for f in (150, 700, 1290):
    sc.frame_set(f)
    t = time.time()
    sc.render.filepath = rf"D:\3d shorts\_temp\timing_{f}.png"
    bpy.ops.render.render(write_still=True)
    print(f"TIMING frame {f}: {time.time()-t:.1f}s")
