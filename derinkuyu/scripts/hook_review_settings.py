import bpy
sc = bpy.context.scene
sc.render.resolution_percentage = 50          # 540x960
sc.eevee.taa_render_samples = 16
try: sc.eevee.use_raytracing = True
except Exception: pass
sc.render.use_motion_blur = True
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
sc.render.filepath = r"D:\3d shorts\derinkuyu\renders\hook_v3\f_"
