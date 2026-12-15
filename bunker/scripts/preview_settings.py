import bpy, os
sc = bpy.context.scene
sc.render.resolution_percentage = 50          # 540x960
sc.eevee.taa_render_samples = 8
try: sc.eevee.use_raytracing = False
except Exception: pass
sc.render.use_motion_blur = False
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 85
sc.render.filepath = os.environ.get("OUT", r"D:\3d shorts\bunker\renders\blockout\f_")
