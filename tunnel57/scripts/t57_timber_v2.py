"""Realistic timbering: weathered wood texture, individual ceiling boards with gaps, slightly irregular posts."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_materials.py").read().split("# ---- ground")[0])   # fix_pbr helper
import bpy, random, math
random.seed(21)
O = bpy.data.objects
BR = bpy.data.collections["Bracing"]
wood = O["ShaftBoard"].active_material
wood.name = "TimberWeathered"
fix_pbr(wood, 1.2, 1.2)
# warm it slightly so it sits in the terracotta palette
bs = next(n for n in wood.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
src = bs.inputs['Base Color'].links[0].from_socket
mul = wood.node_tree.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
mul.inputs[7].default_value = (1.15, 0.92, 0.75, 1)
wood.node_tree.links.new(src, mul.inputs[6]); wood.node_tree.links.new(mul.outputs[2], bs.inputs['Base Color'])

# remove old strip-style tunnel timbering
for o in list(BR.objects):
    if o.name.startswith(("TunnelLagging", "TunnelCap", "TunnelPost")):
        bpy.data.objects.remove(o, do_unlink=True)
for o in BR.objects:
    if o.type == 'MESH':
        o.data.materials.clear(); o.data.materials.append(wood)

tun = O["Cut_Tunnel"]; sc = bpy.context.scene
# read the tunnel length straight from its animation curve (no frame stepping -> instant)
fc_len = next(fc for fc in fcurves(tun) if fc.data_path == "scale" and fc.array_index == 0)
x_face = {f: -31.0 + fc_len.evaluate(f) for f in range(C("nine", 0.45), C("east") + 2)}
def frame_when(x):
    for f in sorted(x_face):
        if x_face[f] >= x:
            return f
x = -29.6
while x < 35.2:
    f = frame_when(x + 0.5)
    if f:
        j = lambda a: random.uniform(-a, a)
        parts = []
        # back post (irregular) + cap beam across the tunnel
        p = box("TunnelPost", x - 0.07, x + 0.07, 0.80, 0.95, -9.70, -8.70, wood, BR); p.rotation_euler.y = j(0.05); parts.append(p)
        c = box("TunnelCap", x - 0.09, x + 0.09, -0.05, 1.0, -8.74, -8.58, wood, BR); c.rotation_euler.x = j(0.03); parts.append(c)
        # ceiling boards across the bay with gaps
        bx = x - 0.66
        while bx < x + 0.7:
            w_ = random.uniform(0.16, 0.24)
            b = box("TunnelBoard", bx, bx + w_, -0.05, 1.0, -8.60, -8.56 + j(0.01), wood, BR)
            b.rotation_euler.x = j(0.02); parts.append(b)
            bx += w_ + random.uniform(0.03, 0.08)
        for o in parts:
            show_between(o, f)
    x += 1.5
bpy.ops.wm.save_mainfile()
print("timber v2 ok", len(BR.objects))
