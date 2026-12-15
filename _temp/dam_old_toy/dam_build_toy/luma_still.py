"""Alpha-masked luma check: render state at 50 % with transparent film (backdrop excluded), print diorama/grass luma."""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm_states as ST, dm_cam as CM
a = sys.argv[sys.argv.index("--") + 1:]; st, out = a[0], a[1]
sc = bpy.context.scene; ST.apply(st); CM.set_pose(st)
sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; sc.render.film_transparent = True
sc.render.image_settings.color_mode = "RGBA"; sc.render.use_overwrite = True; sc.render.filepath = out
sc.render.image_settings.color_management = "FOLLOW_SCENE"
for o in bpy.data.objects:
    if o.name.startswith(("TREE_", "BUSH_", "GRASS_")): o.hide_render = True
bpy.ops.render.render(write_still=True)
