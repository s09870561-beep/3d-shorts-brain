import bpy, sys
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST, cv_cam as CM
mode = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; sc.frame_set(790); ST.apply("wall_hearth"); CM.set_pose("wall_hearth")
o = bpy.data.objects["VOL_CarbonMonoxide"]
print("CO hide_render", o.hide_render, o.display_type, o.hide_get(), o.visible_camera, "mat", o.active_material and o.active_material.name, "verts", len(o.data.vertices))
if mode == "shadow": o.visible_shadow = True
if mode == "dense":
    n = o.active_material.node_tree.nodes.get("DENSITY_SCALE"); n.outputs[0].default_value = 20.0
if mode == "plain":
    nt = o.active_material.node_tree; pv = next(n for n in nt.nodes if n.type == "PRINCIPLED_VOLUME")
    for l in list(pv.inputs["Density"].links): nt.links.remove(l)
    pv.inputs["Density"].default_value = 3.0
sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; sc.render.use_overwrite = True
sc.render.filepath = r"D:\3d shorts\_temp\cave_build\prev\vol_%s.png" % mode
bpy.ops.render.render(write_still=True); print("OK", mode, flush=True)
