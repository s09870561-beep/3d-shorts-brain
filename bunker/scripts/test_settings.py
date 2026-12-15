import bpy, os
sc = bpy.context.scene
sc.render.resolution_percentage = int(os.environ.get("PCT", "50"))
sc.eevee.taa_render_samples = int(os.environ.get("SAMPLES", "16"))
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
sc.render.filepath = os.environ.get("OUT", r"D:\3d shorts\bunker\renders\test\t_")
