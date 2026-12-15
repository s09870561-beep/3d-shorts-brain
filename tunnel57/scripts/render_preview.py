# Background render override: fast half-res preview with sound.
import bpy
sc = bpy.context.scene
exec(bpy.data.texts["t57_handlers.py"].as_string())   # 145 m counter
sc.render.resolution_percentage = 50
sc.eevee.taa_render_samples = 24
sc.render.filepath = r"D:\3d shorts\tunnel57\renders\Tunnel57_PREVIEW_"
bpy.ops.render.render(animation=True)
