import bpy
d = bpy.data.objects["SUN_Fill_West"].data; d.shadow_maximum_resolution = 0.08
bpy.ops.wm.save_mainfile(compress=True); print("FILLRES", d.shadow_maximum_resolution)
