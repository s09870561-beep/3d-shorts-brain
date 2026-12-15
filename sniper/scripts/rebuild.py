import bpy
exec(compile(open(r"D:\3d shorts\sniper\scripts\b3_anim.py",encoding="utf8").read(),"b3","exec"),{"__name__":"b3"})
bpy.context.scene.render.resolution_percentage=100; bpy.context.scene.eevee.taa_render_samples=32; bpy.ops.wm.save_mainfile()
