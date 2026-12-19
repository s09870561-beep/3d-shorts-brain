"""The enemy sniper: a duplicate of Simo's rigged character (own rig), dark greatcoat + dark fur hat,
prone at layout.ENEMY facing -Y (toward Simo) behind RIFLE_E (scoped Mosin with sling).
"""
import bpy, math, sys, importlib
from mathutils import Vector, Matrix
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import layout, pose_lib, simo_pose
for m in (layout, pose_lib, simo_pose):
    importlib.reload(m)

O = bpy.data.objects
C = {c.name: c for c in bpy.data.collections}
MAP = {'SIMO_ROOT': 'ENEMY_ROOT', 'SIMO_ASSET': 'ENEMY_ASSET', 'SIMO_RIG': 'ENEMY_RIG',
       'SIMO_BODY': 'ENEMY_BODY', 'SIMO_SUIT': 'ENEMY_COAT', 'SIMO_HOOD': 'ENEMY_HAT', 'SIMO_HEM': 'ENEMY_HATBAND'}

# delete an old copy
for n in list(MAP.values()):
    pass
old = [o for o in O if o.name.startswith('ENEMY_') or o.name.startswith('E__')]
for o in old:
    bpy.data.objects.remove(o)

copies = {}


def dup(o, parent_copy):
    c = o.copy()
    c.name = MAP.get(o.name, 'E__' + o.name)
    C['03_Characters'].objects.link(c)
    if parent_copy is not None:
        c.parent = parent_copy
    copies[o.name] = c
    for ch in o.children:
        if ch.name.startswith('GHOST_'):
            continue                    # S14 diagram ghost is Simo-only
        dup(ch, c)
    return c


root = dup(O['SIMO_ROOT'], None)
erig = O['ENEMY_RIG']
for c in copies.values():
    for md in getattr(c, 'modifiers', []):
        if md.type == 'ARMATURE':
            md.object = erig
    if c.type == 'MESH' and c.modifiers.get('FrostGN'):
        c.modifiers.remove(c.modifiers['FrostGN'])


def mat(name, base, rough=0.85, fuzz=False):
    """(Re)builds the node tree every run so edits here always reach the saved file."""
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'):
            nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.name = 'VAR'
    nz.inputs['Scale'].default_value = 9.0 if fuzz else 0.45   # object coords are ~100 units/m (asset scale 0.0094)
    nz.inputs['Detail'].default_value = 6.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    rp = nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].color = tuple(c * 0.7 for c in base) + (1,)
    rp.color_ramp.elements[1].color = tuple(min(0.8, c * 1.2) for c in base) + (1,)
    nt.links.new(nz.outputs[0], rp.inputs['Fac'])
    nt.links.new(rp.outputs['Color'], b.inputs['Base Color'])
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25 if fuzz else 0.08
    nt.links.new(nz.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    return m


coat = mat('MAT_GREATCOAT', (0.085, 0.078, 0.062), 0.9)   # reads mid-grey on snow fill; keep it dark
fur = mat('MAT_FURHAT', (0.075, 0.055, 0.04), 0.95, fuzz=True)
for m_, sh in ((coat, 0.12), (fur, 0.35)):   # low warm sheen: a white sheen made both read light grey
    b_ = next(n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b_.inputs['Sheen Weight'].default_value = sh
    b_.inputs['Sheen Tint'].default_value = (0.45, 0.38, 0.3, 1)
    b_.inputs['Specular IOR Level'].default_value = 0.3
for n, m in (('ENEMY_COAT', coat), ('ENEMY_HAT', fur), ('ENEMY_HATBAND', fur)):
    o = O[n]
    o.material_slots[0].link = 'OBJECT'
    o.material_slots[0].material = m

# rifle + pose
E = layout.ENEMY.copy()
gz = layout.ground_z(E.x, E.y)
re_ = O['RIFLE_E']
target = Vector((0.0, 0.12, 0.15))                      # Simo's head
muzzle = Vector((E.x + 0.1, E.y - 1.55, gz + 0.32))
fwd = (target - muzzle).normalized()
re_.matrix_world = Matrix.Translation(muzzle) @ fwd.to_track_quat('Y', 'Z').to_matrix().to_4x4()
bpy.context.view_layer.update()
base = Vector((E.x, E.y, gz - layout.height(0, 0) * 0.0))
simo_pose.pose(erig, root, re_, facing=math.pi, base_loc=Vector((E.x, E.y, gz + 0.17)), chest_yaw=-4.0)
print('enemy ok', [c.name for c in copies.values() if c.type in ('MESH', 'ARMATURE')])
print('enemy eye', pose_lib.head(erig, 'eye_r_013'), 'rifle eye', O['RIFLE_E_EYE'].matrix_world.translation)

# shooting lane: the edge rows put a tree trunk 5.5 m in front of his scope. Remove trees whose trunk is
# within (0.9 m + crown) of the line scope -> Simo's face, so the scope views (S04/S08/S12) and Simo's
# iron-sight view (S17) are clear.
from mathutils.geometry import intersect_point_line
sp = O['RIFLE_E_SCOPE_EYEPIECE'].matrix_world.translation.copy()
face = Vector((0.0, 0.1, 0.15))
gone = []
for o in list(C['01_Forest'].all_objects) if '01_Forest' in C else []:
    if not o.name.startswith('TREE_'):
        continue
    p = o.matrix_world.translation
    q, t = intersect_point_line(p, sp, face)
    if not (0.0 < t < 1.0):
        continue
    s = o.matrix_world.to_scale().x
    lateral = (Vector((q.x, q.y)) - Vector((p.x, p.y))).length
    if lateral < 0.9 + 1.1 * s and q.z - p.z < 14.0 * s:
        gone.append(o.name)
        bpy.data.objects.remove(o)
print('lane cleared', len(gone), gone[:12])
dg = bpy.context.evaluated_depsgraph_get()
d = face - sp
hit = bpy.context.scene.ray_cast(dg, sp + d.normalized() * 0.4, d.normalized(), distance=d.length - 1.6)
print('lane ray', 'blocked by ' + hit[4].name if hit[0] else 'clear')
