import bpy
sc = bpy.context.scene
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 8
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 85
sc.render.filepath = r"D:\3d shorts\bunker\renders\c1_preview\f_"
sc.frame_start, sc.frame_end = 1, 240
