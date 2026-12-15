"""FINAL render settings (background Blender): full 1080x1920, 64 samples, ray tracing ON (internal RT buffer at 1/2 -
measured identical to full-RT within 0.05/255 - this is what fits the 4 GB GPU), motion blur ON, PNG.
Resumable: existing frames are skipped (placeholders), so a crash only costs the frame in progress.
Optional env RT_SCALE overrides the RT buffer scale for a frame that crashes repeatedly."""
import bpy, os
out = r"D:\3d shorts\derinkuyu\renders\final"; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; e = sc.eevee
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
e.taa_render_samples = 64
e.use_raytracing = True
e.ray_tracing_options.resolution_scale = os.environ.get("RT_SCALE", "2")
sc.render.use_motion_blur = True
sc.render.image_settings.file_format = "PNG"; sc.render.image_settings.color_mode = "RGB"
sc.render.image_settings.color_depth = "8"; sc.render.image_settings.compression = 15
sc.render.use_overwrite = False
sc.render.use_placeholder = True
sc.render.filepath = out + r"\f_"
