import bpy
sc = bpy.context.scene
sc.render.resolution_percentage = 50          # 540x960
sc.eevee.taa_render_samples = 4
try: sc.eevee.use_raytracing = False
except Exception: pass
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 85
sc.render.filepath = r"D:\3d shorts\derinkuyu\renders\blockout\f_"
