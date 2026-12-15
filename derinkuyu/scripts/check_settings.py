import bpy
sc = bpy.context.scene
sc.render.resolution_percentage = 40
sc.eevee.taa_render_samples = 16
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
sc.render.filepath = r"D:\3d shorts\derinkuyu\renders\review\chk_"
