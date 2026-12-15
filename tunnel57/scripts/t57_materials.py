exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, os, shutil


def material_of(objname):
    return bpy.data.objects[objname].active_material


def fix_pbr(m, size_m, normal_strength=1.0):
    t = m.node_tree
    tc = next(n for n in t.nodes if n.type == 'TEX_COORD')
    mp = next(n for n in t.nodes if n.type == 'MAPPING')
    for l in list(mp.inputs['Vector'].links):
        t.links.remove(l)
    t.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    mp.inputs['Scale'].default_value = (1 / size_m,) * 3
    for n in t.nodes:
        if n.type == 'TEX_IMAGE':
            n.projection = 'BOX'
            n.projection_blend = 0.3
        if n.type == 'NORMAL_MAP':
            n.inputs['Strength'].default_value = normal_strength
    for d in [n for n in t.nodes if n.type == 'DISPLACEMENT']:
        for l in list(d.outputs[0].links):
            t.links.remove(l)
    return t


def tint_diffuse(m, colour_low, colour_high=None, by_depth=None):
    """multiply diffuse by a colour (optionally a z-gradient: by_depth=(z_top, z_bottom))"""
    t = m.node_tree
    bs = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
    src = bs.inputs['Base Color'].links[0].from_socket
    mul = t.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    t.links.new(src, mul.inputs[6])
    if by_depth:
        tc = next(n for n in t.nodes if n.type == 'TEX_COORD')
        sep = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Object'], sep.inputs[0])
        mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = by_depth[0]; mr.inputs[2].default_value = by_depth[1]
        t.links.new(sep.outputs['Z'], mr.inputs[0])
        ramp = t.nodes.new('ShaderNodeValToRGB')
        els = ramp.color_ramp.elements
        els[0].position = 0.0; els[0].color = (*colour_high, 1)   # top
        els[1].position = 1.0; els[1].color = (*colour_low, 1)    # bottom
        for pos, col in by_depth[2]:
            e = els.new(pos); e.color = (*col, 1)
        t.links.new(mr.outputs[0], ramp.inputs[0]); t.links.new(ramp.outputs[0], mul.inputs[7])
    else:
        mul.inputs[7].default_value = (*colour_low, 1)
    t.links.new(mul.outputs[2], bs.inputs['Base Color'])


# ---- ground: humus band on top, Berlin sand below, darker with depth
g = material_of("Ground")
fix_pbr(g, 2.4, 1.4)
tint_diffuse(g, (0.62, 0.48, 0.34), (0.45, 0.33, 0.24),
             by_depth=(-0.2, -24, [(0.035, (0.45, 0.33, 0.24)), (0.07, (1.25, 1.02, 0.72)), (0.45, (1.12, 0.90, 0.62))]))
fix_pbr(material_of("Street_West"), 2.4)
fix_pbr(material_of("DeathStrip"), 2.0)
tint_diffuse(material_of("DeathStrip"), (1.15, 1.02, 0.85))
fix_pbr(material_of("Yard_East"), 2.0)

# ---- move downloaded textures into project assets
dst = r"D:\3d shorts\assets\polyhaven"
os.makedirs(dst, exist_ok=True)
for im in bpy.data.images:
    if im.source != 'FILE':
        continue
    p = bpy.path.abspath(im.filepath)
    if p.lower().startswith("d:"):
        continue
    np_ = os.path.join(dst, os.path.basename(p))
    if im.packed_file:
        im.filepath_raw = np_; im.save(); im.unpack(method='REMOVE')
    elif os.path.exists(p):
        shutil.copy2(p, np_)
    im.filepath = np_; im.reload()
bpy.ops.wm.save_mainfile()
print("materials ok")
