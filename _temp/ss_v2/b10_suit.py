"""Simo's snow suit reads as white clay (f50-f60): give it cloth and gear.
- MAT_SNOWSUIT rebuilt: off-white cotton (0.56-0.68, a touch warm, darker than the 0.74 snow so he separates),
  cavity grime via AO, fold bump + fine weave, roughness 0.9, low sheen.
- SIMO_BELT (waist belt) and SIMO_STRAP (right shoulder -> left hip sling strap), cut from the suit mesh in rest
  coordinates so they carry its weights and follow the same modifier stack, pushed 4-6 mm outward. Leather.
Run before b8_enemy.py (the enemy copies Simo's hierarchy, so he gets them too).
"""
import bpy, bmesh
from mathutils import Vector

O = bpy.data.objects
suit = O['SIMO_SUIT']
root = O['SIMO_ROOT']
ws = suit.matrix_world.to_scale()[0]
toroot = root.matrix_world.inverted() @ suit.matrix_world


# ---------------- material ----------------
def rebuild_suit_mat():
    m = bpy.data.materials.get('MAT_SNOWSUIT') or bpy.data.materials.new('MAT_SNOWSUIT')
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'):
            nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    nt.links.new(b.outputs[0], out.inputs['Surface'])
    N = nt.nodes.new
    tc = N('ShaderNodeTexCoord')
    # colour: large blotchy wear (object coords are ~106 units per metre)
    blot = N('ShaderNodeTexNoise'); blot.inputs['Scale'].default_value = 0.08; blot.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], blot.inputs['Vector'])
    ramp = N('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (0.56, 0.555, 0.53, 1)
    ramp.color_ramp.elements[1].color = (0.68, 0.675, 0.65, 1)
    nt.links.new(blot.outputs[0], ramp.inputs['Fac'])
    ao = N('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.04 / 1.0
    ao.samples = 8
    aomix = N('ShaderNodeMix'); aomix.data_type = 'RGBA'; aomix.blend_type = 'MULTIPLY'
    aomix.inputs['Factor'].default_value = 0.35
    nt.links.new(ramp.outputs['Color'], aomix.inputs[6])
    nt.links.new(ao.outputs['Color'], aomix.inputs[7])
    nt.links.new(aomix.outputs[2], b.inputs['Base Color'])
    # bump: folds (5-8 cm) + weave (~3 mm)
    fold = N('ShaderNodeTexNoise'); fold.inputs['Scale'].default_value = 0.16; fold.inputs['Detail'].default_value = 3.0
    fold.inputs['Distortion'].default_value = 0.8
    nt.links.new(tc.outputs['Object'], fold.inputs['Vector'])
    weave = N('ShaderNodeTexWave'); weave.inputs['Scale'].default_value = 3.0
    weave.inputs['Distortion'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], weave.inputs['Vector'])
    hb = N('ShaderNodeBump'); hb.inputs['Strength'].default_value = 0.45; hb.inputs['Distance'].default_value = 0.02
    nt.links.new(fold.outputs[0], hb.inputs['Height'])
    wb = N('ShaderNodeBump'); wb.inputs['Strength'].default_value = 0.12; wb.inputs['Distance'].default_value = 0.002
    nt.links.new(weave.outputs[0], wb.inputs['Height'])
    nt.links.new(hb.outputs['Normal'], wb.inputs['Normal'])
    nt.links.new(wb.outputs['Normal'], b.inputs['Normal'])
    b.inputs['Roughness'].default_value = 0.9
    for k, v in (('Sheen Weight', 0.15), ('Subsurface Weight', 0.05), ('Specular IOR Level', 0.35)):
        if k in b.inputs:
            b.inputs[k].default_value = v
    if 'Sheen Tint' in b.inputs:
        b.inputs['Sheen Tint'].default_value = (0.8, 0.8, 0.78, 1)
    return m


rebuild_suit_mat()

leather = bpy.data.materials.get('MAT_LEATHER') or bpy.data.materials.new('MAT_LEATHER')
leather.use_nodes = True
lb = next(n for n in leather.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
lb.inputs['Base Color'].default_value = (0.13, 0.075, 0.04, 1)
lb.inputs['Roughness'].default_value = 0.6


# ---------------- belt + strap ----------------
def in_belt(p):
    return 0.965 <= p.z <= 1.02 and abs(p.x) < 0.20     # torso only: rest-pose wrists hang at this height


SH = Vector((-0.15, 0.0, 1.42))       # right shoulder (he faces -Y, so his right is -X)
HP = Vector((0.16, 0.0, 0.98))        # left hip
dxz = Vector((HP.x - SH.x, HP.z - SH.z)).normalized()
nrm = Vector((-dxz.y, dxz.x))
c0 = nrm.dot(Vector((SH.x, SH.z)))


def in_strap(p):
    return 0.97 <= p.z <= 1.48 and abs(p.x) < 0.21 and abs(nrm.dot(Vector((p.x, p.z))) - c0) < 0.022


def cut(name, keep, extra_m):
    old = O.get(name)
    if old:
        bpy.data.objects.remove(old)
    me = suit.data.copy()
    me.name = name
    bm = bmesh.new()
    bm.from_mesh(me)
    kill = [f for f in bm.faces if not keep(toroot @ f.calc_center_median())]
    bmesh.ops.delete(bm, geom=kill, context='FACES')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(me)
    bm.free()
    me.materials.clear()
    me.materials.append(leather)
    ob = O.new(name, me)
    for col in suit.users_collection:
        col.objects.link(ob)
    ob.parent = suit.parent
    ob.matrix_parent_inverse = suit.matrix_parent_inverse.copy()
    ob.matrix_basis = suit.matrix_basis.copy()
    for md in suit.modifiers:
        n = ob.modifiers.new(md.name, md.type)
        for prop in md.bl_rna.properties:
            if prop.is_readonly or prop.identifier in ('name', 'type'):
                continue
            try:
                setattr(n, prop.identifier, getattr(md, prop.identifier))
            except Exception:
                pass
        if md.type == 'SMOOTH' and md.name == 'ClothSmooth':
            n.iterations = 2               # a strip shrinks under heavy smoothing
    if 'Inflate' in ob.modifiers:
        ob.modifiers['Inflate'].strength = suit.modifiers['Inflate'].strength + extra_m / ws
    so = ob.modifiers.new('Thick', 'SOLIDIFY')
    so.thickness = 0.004 / ws
    so.offset = 1.0
    print(name, len(me.vertices), 'verts')
    return ob


belt = cut('SIMO_BELT', in_belt, 0.005)
strap = cut('SIMO_STRAP', in_strap, 0.004)
print('b10 ok')
