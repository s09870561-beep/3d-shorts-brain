import bpy
from mathutils import Vector
O = bpy.data.objects
rs = O['RIFLE_S']
print('children', [c.name for c in rs.children_recursive][:40])
def world(o):
    if o.parent is None: return o.matrix_basis.copy()
    return world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
Ri = world(rs).inverted()
pts = []
for c in rs.children_recursive:
    if c.type != 'MESH': continue
    M = Ri @ world(c)
    for v in c.data.vertices:
        p = M @ v.co
        pts.append((p, c.name))
print('n verts', len(pts))
import collections
bins = collections.defaultdict(lambda: [-9, -9, None])
for p, n in pts:
    b = round(p.y / 0.01) * 0.01
    e = bins[round(b, 2)]
    if p.z > e[0]: e[0] = p.z; e[2] = n
    if abs(p.x) < 0.0025 and p.z > e[1]: e[1] = p.z
for y in sorted(bins):
    if -1.3 <= y <= 0.05:
        e = bins[y]
        print('Y %6.2f  zmax %7.4f  zmax_centre %7.4f  %s' % (y, e[0], e[1], e[2]))
for n in ('RIFLE_S_FRONT_POST', 'RIFLE_S_REAR_NOTCH', 'RIFLE_S_EYE'):
    print(n, (Ri @ world(O[n])).translation)
