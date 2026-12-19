import bpy, collections
O = bpy.data.objects
rs = O['RIFLE_SCOPE']
def world(o):
    if o.parent is None: return o.matrix_basis.copy()
    return world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis
Ri = world(rs).inverted()
bins = collections.defaultdict(list)
for c in rs.children_recursive:
    if c.type != 'MESH' or c.name.startswith('SCOPE_FROST'): continue
    M = Ri @ world(c)
    for v in c.data.vertices:
        p = M @ v.co
        if True:
            bins[round(p.y / 0.05) * 0.05].append(p)
for y in sorted(bins):
    ps = bins[y]
    print('Y %6.2f n %4d z %.4f..%.4f x %.4f..%.4f' % (y, len(ps), min(p.z for p in ps), max(p.z for p in ps), min(p.x for p in ps), max(p.x for p in ps)))
for c in rs.children:
    print('child', c.name, c.type, tuple(round(v, 4) for v in (Ri @ world(c)).translation))
print('rs world', world(rs).translation, world(rs).to_euler())
