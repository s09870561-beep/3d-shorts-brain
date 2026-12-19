"""Rolled hem along the hood's face opening (clean edge for extreme close-ups).
Takes the boundary loop of SIMO_HOOD nearest the face, smooths it, sweeps an 8-sided 7 mm tube,
copies weights from the hood (nearest vertex) and deforms with SIMO_RIG.
"""
import bpy, bmesh, math
from mathutils import Vector
from mathutils.kdtree import KDTree

hood = bpy.data.objects['SIMO_HOOD']
arm = bpy.data.objects['SIMO_RIG']
root = bpy.data.objects['SIMO_ROOT']
ws = hood.matrix_world.to_scale()[0]
toroot = root.matrix_world.inverted() @ hood.matrix_world
fromroot = toroot.inverted()

bm = bmesh.new()
bm.from_mesh(hood.data)
bnd = [e for e in bm.edges if e.is_boundary]
# walk loops
adj = {}
for e in bnd:
    a, b = e.verts
    adj.setdefault(a.index, []).append(b.index)
    adj.setdefault(b.index, []).append(a.index)
seen, loops = set(), []
for s in adj:
    if s in seen:
        continue
    loop, prev, cur = [s], None, s
    seen.add(s)
    while True:
        nx = [n for n in adj[cur] if n != prev and n not in seen]
        if not nx:
            break
        prev, cur = cur, nx[0]
        loop.append(cur)
        seen.add(cur)
    loops.append(loop)
co = {v.index: (toroot @ v.co) for v in bm.verts}
bm.free()
# face loop: the one whose centre is most forward (min rest y) and high (z ~ 1.55)
def score(l):
    c = sum((co[i] for i in l), Vector()) / len(l)
    return c.y + abs(c.z - 1.56)
loops = [l for l in loops if len(l) > 40]
face = min(loops, key=score)
pts = [co[i].copy() for i in face]
print('loops', [len(l) for l in loops], 'face loop', len(face))
# resample + smooth (closed loop)
for it in range(30):
    pts = [(pts[i - 1] + pts[i] * 2 + pts[(i + 1) % len(pts)]) / 4 for i in range(len(pts))]
# decimate to ~140 points by arc length
L = [0.0]
for i in range(1, len(pts) + 1):
    L.append(L[-1] + (pts[i % len(pts)] - pts[i - 1]).length)
n = 140
res = []
j = 0
for k in range(n):
    t = L[-1] * k / n
    while L[j + 1] < t:
        j += 1
    f = (t - L[j]) / max(L[j + 1] - L[j], 1e-9)
    res.append(pts[j].lerp(pts[(j + 1) % len(pts)], f))
centre = sum(res, Vector()) / n
# push the hem 4 mm outward from the face plane (rest y bigger = toward the back is +y; face looks -y)
R = 0.007
ring = 8
me = bpy.data.meshes.get('SIMO_HEM') or bpy.data.meshes.new('SIMO_HEM')
bm = bmesh.new()
rows = []
for k in range(n):
    p = res[k]
    tng = (res[(k + 1) % n] - res[k - 1]).normalized()
    out = (p - centre)
    out.y = 0
    out = (out - tng * out.dot(tng)).normalized()
    side = tng.cross(out).normalized()
    p2 = p + out * 0.003
    row = []
    for r in range(ring):
        a = 2 * math.pi * r / ring
        q = p2 + (out * math.cos(a) + side * math.sin(a)) * R
        row.append(bm.verts.new(fromroot @ q))
    rows.append(row)
for k in range(n):
    for r in range(ring):
        a, b = rows[k][r], rows[k][(r + 1) % ring]
        c, d = rows[(k + 1) % n][(r + 1) % ring], rows[(k + 1) % n][r]
        bm.faces.new((a, b, c, d))
bm.to_mesh(me)
bm.free()
ob = bpy.data.objects.get('SIMO_HEM')
if ob is None:
    ob = bpy.data.objects.new('SIMO_HEM', me)
    bpy.data.collections['03_Characters'].objects.link(ob)
ob.parent = hood.parent
ob.matrix_parent_inverse = hood.matrix_parent_inverse.copy()
ob.matrix_basis = hood.matrix_basis.copy()
for p in me.polygons:
    p.use_smooth = True
# weights from hood
kd = KDTree(len(hood.data.vertices))
for v in hood.data.vertices:
    kd.insert(v.co, v.index)
kd.balance()
ob.vertex_groups.clear()
hg = {g.index: g.name for g in hood.vertex_groups}
grp = {}
for v in me.vertices:
    _, idx, _ = kd.find(v.co)
    for g in hood.data.vertices[idx].groups:
        nm = hg[g.group]
        if nm in ('LOOSE',):
            continue
        if nm not in grp:
            grp[nm] = ob.vertex_groups.new(name=nm)
        grp[nm].add([v.index], g.weight, 'REPLACE')
if not ob.modifiers.get('Armature'):
    ob.modifiers.new('Armature', 'ARMATURE').object = arm
ob.data.materials.clear()
ob.data.materials.append(bpy.data.materials['MAT_SNOWSUIT'])
print('hem ok', len(me.vertices))
