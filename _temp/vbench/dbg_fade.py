import bpy, sys
g = {"__name__": "vbg"}
exec(open("D:/3d shorts/veins/scripts/world/bg_init.py", encoding="utf-8").read(), g)
exec(open("D:/3d shorts/veins/scripts/world/v3.py", encoding="utf-8").read(), g)
for mn in ("VeinGlass", "VeinInner"):
    nt = bpy.data.materials[mn].node_tree
    for n in nt.nodes:
        if n.label == "wallfade": n.inputs[1].default_value = .5; n.inputs[2].default_value = .7; n.inputs[4].default_value = 1.
    for n in nt.nodes:
        if n.type == "MIX" and n.data_type == "RGBA" and tuple(n.inputs[7].default_value)[:3] == tuple(g["lin"]("#3B0E1A")): n.inputs[7].default_value = (0, 1, 0, 1)
sc = bpy.context.scene; sc.render.resolution_percentage = 34; sc.eevee.taa_render_samples = 8
for f in (30, 301):
    g["state"](f); sc.render.filepath = f"D:/3d shorts/_temp/vbench/dbg_{f}.png"; bpy.ops.render.render(write_still=True)
