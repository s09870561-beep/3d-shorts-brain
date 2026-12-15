import bpy, sys
sc = bpy.context.scene; sc.frame_set(1865)
mode = sys.argv[sys.argv.index("--") + 1]
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.eevee.taa_render_samples = 8
r.use_border = True; r.use_crop_to_border = True
r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 0.3, 0.85, 0.55, 0.9
vols = [o.name for o in bpy.data.objects if o.type == "MESH" and not o.hide_render and any(m and m.node_tree and any(n.type == "OUTPUT_MATERIAL" and n.inputs["Volume"].is_linked for n in m.node_tree.nodes) for m in o.data.materials)]
print("VOLS", vols)
if mode == "noblz": bpy.data.objects["FX_Blizzard"].hide_render = True
if mode == "novol":
    for n in vols: bpy.data.objects[n].hide_render = True
    wo = sc.world.node_tree; print("WORLDVOL", [n.name for n in wo.nodes if n.type == "OUTPUT_WORLD" and n.inputs["Volume"].is_linked])
r.filepath = f"D:/3d shorts/_temp/bugcheck2/vol_{mode}.png"; r.image_settings.file_format = "PNG"
bpy.ops.render.render(write_still=True)
