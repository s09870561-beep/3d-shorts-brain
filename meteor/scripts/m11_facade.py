# Meteor reel - school exterior: facade skin (y = 0.45 outward) with a grid of window openings,
# reveals via Solidify, simplified window units in the non-hero openings, tin sills with snow,
# floor cornices and a parapet. Our classroom = 3rd floor (floor z = 0), hero windows at x -2.35/0/2.35.
import bpy, bmesh
from mathutils import Vector

A = bpy.data.collections['03_Architecture']
for o in list(bpy.data.objects):
    if o.name.startswith(('FAC_',)):
        bpy.data.objects.remove(o, do_unlink=True)

GZ = -7.2; FLOORS = [-7.2, -3.6, 0.0]; TOP = 4.3
XMIN, XMAX = -31.5, 31.5
YF = 0.47
WIN_X = [-2.35, 0.0, 2.35]; W = 1.8
openings = []
for k in range(-4, 5):
    for f in FLOORS:
        for wx in WIN_X:
            cx = wx + k * 7.8
            if XMIN + 1 < cx - W / 2 and cx + W / 2 < XMAX - 1:
                openings.append((cx - W / 2, cx + W / 2, f + 0.85, f + 2.85, k == 0 and f == 0.0))

# ---------- facade skin: grid faces minus openings ----------
xs = sorted({XMIN, XMAX} | {o[0] for o in openings} | {o[1] for o in openings})
zs = sorted({GZ, TOP} | {o[2] for o in openings} | {o[3] for o in openings})
me = bpy.data.meshes.new('FAC_Skin'); bm = bmesh.new()
vid = {}
def V(x, z):
    if (x, z) not in vid: vid[(x, z)] = bm.verts.new((x, YF, z))
    return vid[(x, z)]
for i in range(len(xs) - 1):
    for j in range(len(zs) - 1):
        cx, cz = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
        if any(o[0] < cx < o[1] and o[2] < cz < o[3] for o in openings): continue
        bm.faces.new((V(xs[i], zs[j]), V(xs[i + 1], zs[j]), V(xs[i + 1], zs[j + 1]), V(xs[i], zs[j + 1])))
bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
for f in bm.faces:
    if f.normal.y < 0: f.normal_flip()
bm.to_mesh(me); bm.free()
skin = bpy.data.objects.new('FAC_Skin', me); A.objects.link(skin)
me.materials.append(bpy.data.materials['M_Facade'])
so = skin.modifiers.new('Reveal', 'SOLIDIFY'); so.thickness = 0.44; so.offset = -1.0; so.use_even_offset = True
# the skin must not double the classroom's own wall in the hero bay: fine, it sits in front of it.

def box(name, lo, hi, mat):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((lo[0] if v.co.x < 0 else hi[0], lo[1] if v.co.y < 0 else hi[1], lo[2] if v.co.z < 0 else hi[2]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); A.objects.link(o); me.materials.append(mat)
    return o

def merged(name, boxes, mats):
    """one object from many boxes (lo, hi, mat_index)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    for lo, hi, mi in boxes:
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r['verts']:
            v.co = Vector((lo[0] if v.co.x < 0 else hi[0], lo[1] if v.co.y < 0 else hi[1], lo[2] if v.co.z < 0 else hi[2]))
        for f in {f for v in r['verts'] for f in v.link_faces}:
            f.material_index = mi
    bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o = bpy.data.objects.new(name, me); A.objects.link(o)
    return o

# ---------- dark interior glass for the other classrooms ----------
dm = bpy.data.materials.get('M_OtherWindow') or bpy.data.materials.new('M_OtherWindow')
dm.use_nodes = True
db = next(n for n in dm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
db.inputs['Base Color'].default_value = (0.05, 0.055, 0.06, 1); db.inputs['Roughness'].default_value = 0.04
db.inputs['Specular IOR Level'].default_value = 0.9
frame_m = bpy.data.materials['M_WindowFrame']
tin = bpy.data.materials.get('M_Tin') or bpy.data.materials.new('M_Tin'); tin.use_nodes = True
tb = next(n for n in tin.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
tb.inputs['Base Color'].default_value = (0.42, 0.43, 0.44, 1); tb.inputs['Metallic'].default_value = 0.8; tb.inputs['Roughness'].default_value = 0.45
snow = bpy.data.materials['M_Snow']

units = []; sills = []
for (a, b, z0, z1, hero) in openings:
    # tin sill + snow cushion on every opening
    sills.append(((a - 0.05, YF - 0.02, z0 - 0.05), (b + 0.05, YF + 0.16, z0), 0))
    sills.append(((a - 0.02, YF - 0.02, z0), (b + 0.02, YF + 0.13, z0 + 0.045), 1))
    if hero: continue
    m = (a + b) / 2
    units += [((a, 0.30, z0), (b, 0.34, z0 + 0.07), 0), ((a, 0.30, z1 - 0.07), (b, 0.34, z1), 0),
              ((a, 0.30, z0), (a + 0.07, 0.34, z1), 0), ((b - 0.07, 0.30, z0), (b, 0.34, z1), 0),
              ((m - 0.045, 0.30, z0), (m + 0.045, 0.34, z1), 0), ((a, 0.30, z0 + 1.43), (b, 0.34, z0 + 1.52), 0),
              ((a, 0.315, z0), (b, 0.322, z1), 1)]
merged('FAC_OtherWindows', units, [frame_m, dm])
merged('FAC_Sills', sills, [tin, snow])

# ---------- cornices / plinth / parapet ----------
fm = bpy.data.materials['M_Facade']
bands = []
for f in FLOORS[1:]:
    bands.append(((XMIN, YF, f - 0.12), (XMAX, YF + 0.08, f + 0.02), 0))
bands.append(((XMIN, YF, GZ), (XMAX, YF + 0.10, GZ + 0.9), 0))           # plinth
bands.append(((XMIN, -0.4, TOP), (XMAX, YF + 0.12, TOP + 0.55), 0))      # parapet
bands.append(((XMIN, YF + 0.02, TOP + 0.55), (XMAX, YF + 0.16, TOP + 0.62), 1))   # snow on parapet
merged('FAC_Bands', bands, [fm, snow])
# roof slab with snow
box('FAC_Roof', (XMIN, -14, TOP - 0.3), (XMAX, YF, TOP), snow)
print('facade ok, openings', len(openings))
