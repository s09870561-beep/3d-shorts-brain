import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(bpy.data.filepath)) if False else "D:/3d shorts/_temp/dam_build")
import dm_states as ST, dm_cam as CM
sc=bpy.context.scene
ST.apply("river_valley", flow=1.3); CM.set_pose("river_valley")
vs=sc.view_settings; print("VIEW", vs.view_transform, vs.look, vs.exposure, vs.gamma, sc.display_settings.display_device)
print("PROPS", {k:sc.get(k) for k in ("lvl_res","riv_off","night","flow")})
cam=sc.camera; print("CAM", cam.name, cam.matrix_world.translation[:], cam.data.lens, cam.data.clip_start, cam.data.clip_end, cam.data.dof.use_dof)
for o in sc.objects:
    if o.type=='LIGHT' and not o.hide_render: print("LIGHT", o.name, o.data.type, round(o.data.energy,3), o.data.color[:])
w=sc.world; print("WORLD", w.name)
for n in w.node_tree.nodes:
    ins={i.name:(i.default_value if hasattr(i,'default_value') and not i.is_linked and not hasattr(i.default_value,'__len__') else ('L' if i.is_linked else '-')) for i in n.inputs}
    print("  WN", n.bl_idname, n.name, ins, getattr(n,'sky_type',''))
print("ENGINE", sc.render.engine, "comp", sc.render.use_compositing, sc.compositing_node_group)
