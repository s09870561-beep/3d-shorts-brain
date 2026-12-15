# Meteor reel - classroom shell, window wall with 3 Soviet double windows.
# Interior: x -3.6..3.6, y -8..0, z 0..3.2. Window wall y 0..0.45, exterior faces +Y.
# Classroom is on the 3rd floor: exterior ground at z = -7.2.
import bpy, bmesh
from mathutils import Vector

def coll(name):
    return bpy.data.collections[name]

def clear_prefix(prefixes):
    for o in list(bpy.data.objects):
        if o.name.startswith(prefixes):
            bpy.data.objects.remove(o, do_unlink=True)

def box(name, cmin, cmax, mat, c=None, bevel=0.0):
    c = c or bpy.data.collections['03_Architecture']
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo, hi = Vector(cmin), Vector(cmax)
    for v in bm.verts:
        v.co = Vector((lo.x if v.co.x < 0 else hi.x, lo.y if v.co.y < 0 else hi.y, lo.z if v.co.z < 0 else hi.z))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    c.objects.link(o)
    if mat: me.materials.append(mat)
    if bevel > 0:
        b = o.modifiers.new('Bevel', 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
        for p in me.polygons: p.use_smooth = True
        o.modifiers.new('WN', 'WEIGHTED_NORMAL')
    return o

def mat(name):
    m = bpy.data.materials.get(name)
    if not m:
        m = bpy.data.materials.new(name); m.use_nodes = True
    return m

def principled(name, rgb, rough, extra=None):
    m = mat(name)
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = rough
    return m

clear_prefix(('ARCH_', 'WIN_', 'GLASS_', 'SILL_', 'RAD_'))
A = coll('03_Architecture')

M_frame = principled('M_WindowFrame', (0.70, 0.69, 0.64), 0.45)   # old white oil paint
M_wall = mat('M_ClassWall')       # built in m2_materials
M_floor = mat('M_ClassFloor')
M_ceil = principled('M_Ceiling', (0.72, 0.72, 0.70), 0.9)
M_facade = mat('M_Facade')
M_rad = principled('M_Radiator', (0.62, 0.62, 0.58), 0.5)
M_glass = mat('M_Glass')

W_HALF = 3.6; DEPTH = 8.0; H = 3.2; WT = 0.45
Z0, Z1, ZT = 0.85, 2.85, 2.30          # sill, head, transom
OPEN = [(-3.25, -1.45), (-0.90, 0.90), (1.45, 3.25)]

# floor / ceiling / side + back walls
box('ARCH_Floor', (-W_HALF, -DEPTH, -0.25), (W_HALF, WT, 0.0), M_floor)
box('ARCH_Ceiling', (-W_HALF, -DEPTH, H), (W_HALF, WT, H + 0.3), M_ceil)
box('ARCH_WallL', (-W_HALF - 0.3, -DEPTH, -0.25), (-W_HALF, WT, H + 0.3), M_wall)
box('ARCH_WallR', (W_HALF, -DEPTH, -0.25), (W_HALF + 0.3, WT, H + 0.3), M_wall)
box('ARCH_WallBack', (-W_HALF - 0.3, -DEPTH - 0.3, -0.25), (W_HALF + 0.3, -DEPTH, H + 0.3), M_wall)

# window wall pieces (inner plaster face at y=0, facade at y=WT)
segs = []
xs = [-W_HALF] + [v for o in OPEN for v in o] + [W_HALF]
for i in range(0, len(xs), 2):
    segs.append(box(f'ARCH_Pier{i//2}', (xs[i], 0, -0.25), (xs[i + 1], WT, H + 0.3), M_wall))
for i, (a, b) in enumerate(OPEN):
    box(f'ARCH_Spandrel{i}', (a, 0, -0.25), (b, WT, Z0), M_wall)
    box(f'ARCH_Lintel{i}', (a, 0, Z1), (b, WT, H + 0.3), M_wall)

# Windows: two frame layers (inner y 0.06..0.12, outer y 0.33..0.39), border + mullion + transom,
# each opening = 2 casements below the transom + 2 small panes above.
def frame_layer(tag, a, b, y0, y1):
    t, mt = 0.065, 0.09
    pieces = [
        ((a, y0, Z0), (b, y1, Z0 + t)),
        ((a, y0, Z1 - t), (b, y1, Z1)),
        ((a, y0, Z0), (a + t, y1, Z1)),
        ((b - t, y0, Z0), (b, y1, Z1)),
        ((a, y0, ZT - mt / 2), (b, y1, ZT + mt / 2)),
        (((a + b) / 2 - mt / 2, y0, Z0), ((a + b) / 2 + mt / 2, y1, Z1)),
    ]
    for k, (lo, hi) in enumerate(pieces):
        box(f'WIN_{tag}_F{k}', lo, hi, M_frame, A, bevel=0.008)
    # sash bars inside each casement (makes the double-frame read as real joinery)
    m = (a + b) / 2
    for s, (ca, cb) in enumerate(((a + t, m - mt / 2), (m + mt / 2, b - t))):
        st = 0.04
        for k, (lo, hi) in enumerate((
            ((ca, y0 - 0.01, Z0 + t), (cb, y1 + 0.01, Z0 + t + st)),
            ((ca, y0 - 0.01, ZT - mt / 2 - st), (cb, y1 + 0.01, ZT - mt / 2)),
            ((ca, y0 - 0.01, Z0 + t), (ca + st, y1 + 0.01, ZT - mt / 2)),
            ((cb - st, y0 - 0.01, Z0 + t), (cb, y1 + 0.01, ZT - mt / 2)),
        )):
            box(f'WIN_{tag}_S{s}{k}', lo, hi, M_frame, A, bevel=0.006)
        gy = (y0 + y1) / 2
        box(f'GLASS_{tag}_C{s}', (ca + st, gy - 0.002, Z0 + t + st), (cb - st, gy + 0.002, ZT - mt / 2 - st), M_glass, A)
        box(f'GLASS_{tag}_T{s}', (ca, gy - 0.002, ZT + mt / 2), (cb, gy + 0.002, Z1 - t), M_glass, A)

for i, (a, b) in enumerate(OPEN):
    frame_layer(f'W{i}in', a, b, 0.06, 0.12)
    frame_layer(f'W{i}out', a, b, 0.33, 0.39)
    # inner sill board + radiator under each window
    box(f'SILL_{i}', (a - 0.12, -0.26, Z0 - 0.04), (b + 0.12, 0.08, Z0), M_frame, A, bevel=0.01)
    for f in range(14):
        x = (a + b) / 2 - 0.55 + f * 0.085
        box(f'RAD_{i}_{f}', (x, -0.17, 0.16), (x + 0.065, -0.07, 0.68), M_rad, A, bevel=0.012)

for o in A.objects:
    if o.name.startswith('ARCH_'):
        pass
for o in A.objects:
    if o.name.startswith('GLASS_'): o.visible_shadow = False
print('room objects:', len([o for o in A.objects]))
