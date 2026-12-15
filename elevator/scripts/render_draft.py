"""Draft render: 360x640, 4 samples, no motion blur -> PNG frames (resumable)."""
import bpy, os
sc = bpy.context.scene
exec(bpy.data.texts["e_handlers.py"].as_string())
sc.render.resolution_percentage = 33
sc.eevee.taa_render_samples = 4
sc.render.use_motion_blur = False
sc.render.use_overwrite = False; sc.render.use_placeholder = False
ims = sc.render.image_settings
try: ims.media_type = 'IMAGE'
except Exception: pass
ims.file_format = 'PNG'; ims.color_mode = 'RGB'; ims.compression = 15
out = r"D:\3d shorts\elevator\renders\draft_v2"; os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, "d_")
bpy.ops.render.render(animation=True)
print("DRAFT DONE", flush=True)
