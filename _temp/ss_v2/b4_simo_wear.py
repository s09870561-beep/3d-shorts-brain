"""Simo's white snow suit (with mittens) and hood, from a VOXEL REMESH of Eric's body (one clean shell),
weights copied from the nearest body vertices, deformed by SIMO_RIG. SIMO_BODY shows only face skin.
Classification uses rest-pose coordinates in SIMO_ROOT space (standing, facing -Y, Z up).
"""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.kdtree import KDTree

C = {c.name: c for c in bpy.data.collections}
body = bpy.data.objects['SIMO_BODY']
arm = bpy.data.objects['SIMO_RIG']
root = bpy.data.objects['SIMO_ROOT']
me = body.data
ws = body.matrix_world.to_scale()[0]
toroot = root.matrix_world.inverted() @ body.matrix_world
gi = {g.index: g.name for g in body.vertex_groups}
HEADP = ('head_', 'jaw_', 'eye', 'mouth_', 'eyelid', 'eyebrow')
HANDP = ('hand_', 'thumb', 'index', 'middle', 'ring', 'pinky')

# body KD tree (mesh-local rest coords)
kd = KDTree(len(me.vertices))
for v in me.vertices:
    kd.insert(v.co, v.index)
kd.balance()
rest_b = [toroot @ v.co for v in me.vertices]
eyes = [rest_b[v.index] for v in me.vertices
        if sum(g.weight for g in v.groups if gi.get(g.group, '').startswith(('eye_l', 'eye_r'))) > 0.5]
fc = sum(eyes, Vector()) / len(eyes)


def remesh(voxel_m):
    tmp_me = me.copy()
    tmp = bpy.data.objects.new('_tmp_remesh', tmp_me)
    bpy.context.scene.collection.objects.link(tmp)
    md = tmp.modifiers.new('R', 'REMESH')
    md.mode = 'VOXEL'
    md.voxel_size = voxel_m / ws
    md.adaptivity = 0.0
    dg = bpy.context.evaluated_depsgraph_get()
    out = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    bpy.data.objects.remove(tmp)
    bpy.data.meshes.remove(tmp_me)
    return out


def transfer_weights(ob):
    ob.vertex_groups.clear()          # remeshed data carries stale group names
    names = [g.name for g in body.vertex_groups]
    groups = {n: ob.vertex_groups.new(name=n) for n in names}
    for v in ob.data.vertices:
        hits = kd.find_n(v.co, 3)
        acc = {}
        tw = 0.0
        for co, idx, dist in hits:
            w = 1.0 / (dist + 1e-4)
            tw += w
            for g in me.vertices[idx].groups:
                acc[g.group] = acc.get(g.group, 0.0) + g.weight * w
        for gidx, val in acc.items():
            val /= tw
            if val > 0.002:
                groups[gi[gidx]].add([v.index], val, 'REPLACE')


def wsum_ob(ob, v, prefixes, gmap):
    return sum(g.weight for g in v.groups if gmap.get(g.group, '').startswith(prefixes))


def make(name, mesh, keep_fn):
    old = bpy.data.objects.get(name)
    if old:
        om = old.data
        bpy.data.objects.remove(old)
        if om.users == 0:
            bpy.data.meshes.remove(om)
    mesh.name = name
    ob = bpy.data.objects.new(name, mesh)
    C['03_Characters'].objects.link(ob)
    ob.parent = body.parent
    ob.matrix_parent_inverse = body.matrix_parent_inverse.copy()
    ob.matrix_basis = body.matrix_basis.copy()
    transfer_weights(ob)
    gmap = {g.index: g.name for g in ob.vertex_groups}
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    dv = ob.data.vertices
    kill = [bm.verts[i] for i in range(len(bm.verts)) if not keep_fn(toroot @ dv[i].co, dv[i], gmap)]
    bmesh.ops.delete(bm, geom=kill, context='VERTS')
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context='VERTS')
    bm.to_mesh(ob.data)
    bm.free()
    am = ob.modifiers.new('Armature', 'ARMATURE')
    am.object = arm
    return ob


def in_face(p):
    dx = (p.x - fc.x) / 0.066
    dz = (p.z - (fc.z - 0.05)) / 0.10
    return p.y < fc.y + 0.06 and dx * dx + dz * dz < 1.0


def suit_keep(p, v, gmap):
    return p.z > 0.11 and p.z < 1.47


def hood_keep(p, v, gmap):
    return p.z >= 1.38 and not in_face(p)


big = remesh(0.009)
suit = make('SIMO_SUIT', big, suit_keep)
hood = make('SIMO_HOOD', remesh(0.007), hood_keep)

gs = {g.index: g.name for g in suit.vertex_groups}
mit = suit.vertex_groups.new(name='MITTEN')
for v in suit.data.vertices:
    w = wsum_ob(suit, v, HANDP, gs)
    if w > 0.05:
        mit.add([v.index], min(1.0, w * 1.6), 'REPLACE')
# hood volume: more at the back/top (rest y > face, z high) -> vertex group drives the extra inflate
gh = hood.vertex_groups.new(name='LOOSE')
for v in hood.data.vertices:
    p = toroot @ v.co
    back = max(0.0, min(1.0, (p.y - fc.y - 0.06) / 0.12))
    top = max(0.0, min(1.0, (p.z - 1.62) / 0.12))
    gh.add([v.index], 0.30 + 0.70 * max(back, top) * (0.8 + 0.4 * max(0.0, -((p.x) / 0.1) ** 2 + 1)), 'REPLACE')


def tex(name, kind, size):
    t = bpy.data.textures.get(name) or bpy.data.textures.new(name, kind)
    t.noise_scale = size
    return t


s1 = suit.modifiers.new('MittenSmooth', 'SMOOTH'); s1.factor = 1.0; s1.iterations = 25; s1.vertex_group = 'MITTEN'
s2 = suit.modifiers.new('ClothSmooth', 'SMOOTH'); s2.factor = 0.5; s2.iterations = 4
d1 = suit.modifiers.new('Inflate', 'DISPLACE'); d1.strength = 0.014 / ws; d1.mid_level = 0.0
d2 = suit.modifiers.new('Folds', 'DISPLACE'); d2.texture = tex('TX_FOLDS', 'CLOUDS', 0.30)
d2.texture_coords = 'GLOBAL'; d2.strength = 0.010 / ws; d2.mid_level = 0.5

h1 = hood.modifiers.new('HoodSmooth', 'SMOOTH'); h1.factor = 1.0; h1.iterations = 10
h2 = hood.modifiers.new('Inflate', 'DISPLACE'); h2.strength = 0.028 / ws; h2.mid_level = 0.0; h2.vertex_group = 'LOOSE'
h3 = hood.modifiers.new('Folds', 'DISPLACE'); h3.texture = tex('TX_FOLDS', 'CLOUDS', 0.30)
h3.texture_coords = 'GLOBAL'; h3.strength = 0.016 / ws; h3.mid_level = 0.5
h4 = hood.modifiers.new('Creases', 'DISPLACE'); h4.texture = tex('TX_CREASE', 'STUCCI', 0.06)
h4.texture_coords = 'GLOBAL'; h4.strength = 0.004 / ws; h4.mid_level = 0.5
sol = hood.modifiers.new('Thick', 'SOLIDIFY'); sol.thickness = 0.005 / ws; sol.offset = -1

# body: face skin only
allv = range(len(me.vertices))
vis = body.vertex_groups.get('VISIBLE_SKIN') or body.vertex_groups.new(name='VISIBLE_SKIN')
vis.remove(list(allv))


def in_face_margin(p):
    dx = (p.x - fc.x) / 0.078
    dz = (p.z - (fc.z - 0.05)) / 0.118
    return p.y < fc.y + 0.075 and dx * dx + dz * dz < 1.0


vis.add([i for i in allv if in_face_margin(rest_b[i])], 1.0, 'REPLACE')
mk = body.modifiers.get('MaskSkin') or body.modifiers.new('MaskSkin', 'MASK')
mk.vertex_group = 'VISIBLE_SKIN'
ai = body.modifiers.find(next(m.name for m in body.modifiers if m.type == 'ARMATURE'))
if body.modifiers.find('MaskSkin') < ai:
    body.modifiers.move(body.modifiers.find('MaskSkin'), len(body.modifiers) - 1)

m = bpy.data.materials.get('MAT_SNOWSUIT')
for ob in (suit, hood):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    for p in ob.data.polygons:
        p.use_smooth = True
print('b4 ok suit', len(suit.data.vertices), 'hood', len(hood.data.vertices))
