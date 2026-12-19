"""S14-S16 props.
GHOST_HOOD : linked copy of SIMO_HOOD (same rig/modifiers), lifted to scope height via delta_location; pale-blue
             translucent emission. Shown only in S14.
ARROW_E    : white 3D arrow (shaft + head), the enemy's line of sight; s_shots places it per frame.
ARROW_DROP : yellow short arrow (head drop), s_shots places it.
LENS_E     : dark mirror disc on the enemy scope objective (the flash / the reflection of the clearing).
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

C = {c.name: c for c in bpy.data.collections}
O = bpy.data.objects


def link(ob, col='05_FX'):
    if not ob.users_collection:
        C[col].objects.link(ob)
    return ob


def emit_mat(name, color, strength, alpha):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*color, 1)
    em.inputs['Strength'].default_value = strength
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    mx.inputs[0].default_value = alpha
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    return m


# ---------------- ghost hood ----------------
hood = O['SIMO_HOOD']
g = O.get('GHOST_HOOD')
if g is None:
    g = hood.copy()                     # shares mesh data + modifier settings (Armature -> SIMO_RIG)
    g.name = 'GHOST_HOOD'
    for col in hood.users_collection:
        col.objects.link(g)
g.parent = hood.parent
g.matrix_parent_inverse = hood.matrix_parent_inverse.copy()
g.matrix_basis = hood.matrix_basis.copy()
gm = emit_mat('MAT_GHOST', (0.55, 0.78, 1.0), 1.6, 0.38)
g.material_slots[0].link = 'OBJECT'
g.material_slots[0].material = gm
g.visible_shadow = False
g.hide_render = True


# ---------------- arrows (unit length along +Y, scaled per frame) ----------------
def arrow_mesh(name, shaft_r, head_r, head_len):
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name)
    bm = bmesh.new()
    sh = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=shaft_r, radius2=shaft_r, depth=1.0)
    bmesh.ops.rotate(bm, verts=sh['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'))
    bmesh.ops.translate(bm, verts=sh['verts'], vec=(0, 0.5, 0))
    hd = bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=head_r, radius2=0.0, depth=head_len)
    bmesh.ops.rotate(bm, verts=hd['verts'], cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'))
    bmesh.ops.translate(bm, verts=hd['verts'], vec=(0, 1.0 + head_len / 2, 0))
    bm.to_mesh(me)
    bm.free()
    return me


aw = emit_mat('MAT_ARROW_W', (0.86, 0.92, 1.0), 2.2, 0.92)
ay = emit_mat('MAT_ARROW_Y', (1.0, 0.80, 0.12), 2.6, 0.95)
for nm, mt, sr, hr, hl in (('ARROW_E', aw, 0.006, 0.02, 0.06), ('ARROW_DROP', ay, 0.004, 0.012, 0.025)):
    me = arrow_mesh(nm, sr, hr, hl)
    me.materials.clear()
    me.materials.append(mt)
    ob = link(O.get(nm) or O.new(nm, me))
    ob.data = me
    ob.visible_shadow = False
    ob.hide_render = True
    ob.location = (0, 0, -100)

# ---------------- enemy scope objective glass ----------------
lm = bpy.data.materials.get('MAT_LENS') or bpy.data.materials.new('MAT_LENS')
lm.use_nodes = True
lb = next(n for n in lm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
lb.inputs['Base Color'].default_value = (0.10, 0.13, 0.16, 1)
lb.inputs['Metallic'].default_value = 1.0
lb.inputs['Roughness'].default_value = 0.03
lb.inputs['Coat Weight'].default_value = 1.0
me = bpy.data.meshes.get('LENS_E') or bpy.data.meshes.new('LENS_E')
bm = bmesh.new()
bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=0.017)
for v in bm.verts:                      # slight dome so the reflection bends like a real objective
    r = v.co.length / 0.017
    v.co.z = 0.003 * (1 - r * r)
bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(-math.pi / 2, 3, 'X'))   # normal +Y
bm.to_mesh(me)
bm.free()
me.materials.clear()
me.materials.append(lm)
for p in me.polygons:
    p.use_smooth = True
le = link(O.get('LENS_E') or O.new('LENS_E', me), '04_Props')
le.parent = O['RIFLE_E']
le.matrix_parent_inverse = Matrix.Identity(4)
le.location = O['RIFLE_E_SCOPE_LENS'].location + Vector((0, 0.004, 0))
print('b13 ok')
