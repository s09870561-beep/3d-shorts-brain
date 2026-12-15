"""Review-clip render settings for background Blender. Usage: blender -b file --python chunk_settings.py -- <chunk_name> -s A -e B -a"""
import bpy, sys, os
name = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "chunk"
out = rf"D:\3d shorts\derinkuyu\renders\{name}"; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 16
try: sc.eevee.use_raytracing = True
except Exception: pass
sc.render.use_motion_blur = True
sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 90
sc.render.filepath = out + r"\f_"
