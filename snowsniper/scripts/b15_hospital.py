"""Appends the Sketchfab props (assets/snowsniper/props_sketchfab.blend) and builds the S20 hospital set.
CANTEEN (empty at the grip) + CANTEEN_MESH + CANTEEN_SPOUT (empty at the mouth), parked.
BULLET  : the copper projectile only (nose +Y), real size (7.9 mm x 31 mm), parked.
Hospital set at HOS = (0, 0, -40) under the wide ground (s_shots turns the sun off in S20):
  room 4.2 x 5 x 3 m, plaster walls (green dado, cream upper), board floor, window with snow light, iron bed,
  a tear-off day calendar (pages CAL_P0..P5 = 8..13 March 1940, Finnish) on the wall, interior lights.
"""
import bpy, bmesh, math, os
from mathutils import Vector, Matrix

C = {c.name: c for c in bpy.data.collections}
O = bpy.data.objects
LIB = r'D:/3d shorts/assets/snowsniper/props_sketchfab.blend'
HOS = Vector((0.0, 0.0, -40.0))


def link(ob, col='04_Props'):
    if not ob.users_collection:
        C[col].objects.link(ob)
    return ob


# ---------------- append ----------------
want = ['CANTEEN_MESH', 'BULLET_TIP', 'BED_FRAME', 'BED_SHEET', 'BED_PILLOW']
missing = [n for n in want if n not in O]
if missing:
    with bpy.data.libraries.load(LIB, link=False) as (src, dst):
        dst.objects = [n for n in src.objects if n in missing]
    for ob in dst.objects:
        link(ob)


def fix_rough(mat, lo=0.55, hi=0.92):
    """AI/scan roughness -> Map Range lo..hi; kill stray emission."""
    if not mat or not mat.node_tree:
        return
    nt = mat.node_tree
    b = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    if b is None:
        return
    rl = b.inputs['Roughness'].links
    if rl and rl[0].from_node.type != 'MAP_RANGE':
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = lo
        mr.inputs['To Max'].default_value = hi
        nt.links.new(rl[0].from_socket, mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], b.inputs['Roughness'])
    elif not rl:
        b.inputs['Roughness'].default_value = max(lo, min(hi, b.inputs['Roughness'].default_value))
    if 'Emission Strength' in b.inputs and not b.inputs['Emission Strength'].links:
        b.inputs['Emission Strength'].default_value = 0.0


# canteen: empty at the grip (body centre), spout empty at the top
cm = O['CANTEEN_MESH']
for s in cm.material_slots:
    fix_rough(s.material, 0.45, 0.85)
can = O.get('CANTEEN') or link(O.new('CANTEEN', None))
can.empty_display_size = 0.05
cm.parent = can
cm.matrix_parent_inverse = Matrix.Identity(4)
cm.matrix_basis = Matrix.Identity(4)
top = max(v.co.z for v in cm.data.vertices)
sp = O.get('CANTEEN_SPOUT') or link(O.new('CANTEEN_SPOUT', None), '08_Asset_Anchors')
sp.parent = can
sp.matrix_parent_inverse = Matrix.Identity(4)
sp.location = (0.0, 0.0, top + 0.004)
sp.empty_display_size = 0.01
can.location = (0, 0, -100)
cm.hide_render = False
can.hide_render = True

# bullet: projectile only, centred, nose +Y, scaled to 31 mm
bt = O['BULLET_TIP']
for s in bt.material_slots:
    m = s.material
    if m and m.node_tree:
        b = next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'), None)
        if b:
            b.inputs['Metallic'].default_value = 1.0
            if not b.inputs['Roughness'].links:
                b.inputs['Roughness'].default_value = 0.28
ys = [v.co.y for v in bt.data.vertices]
L0 = max(ys) - min(ys)
cy = 0.5 * (max(ys) + min(ys))
cxs = [v.co.x for v in bt.data.vertices]
czs = [v.co.z for v in bt.data.vertices]
ctr = Vector((0.5 * (max(cxs) + min(cxs)), cy, 0.5 * (max(czs) + min(czs))))
k = 0.031 / L0
for v in bt.data.vertices:
    v.co = (v.co - ctr) * k
bul = O.get('BULLET') or link(O.new('BULLET', None), '05_FX')
bt.parent = bul
bt.matrix_parent_inverse = Matrix.Identity(4)
bt.matrix_basis = Matrix.Identity(4)
bul.location = (0, 0, -100)
bt.hide_render = True


# ---------------- hospital room ----------------
def mat(name, col, rough, noise_scale=0.0, var=0.0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'):
            nt.nodes.remove(n)
    b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value = rough
    if noise_scale:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = noise_scale
        nz.inputs['Detail'].default_value = 6.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        rp = nt.nodes.new('ShaderNodeValToRGB')
        rp.color_ramp.elements[0].color = tuple(max(0.03, c * (1 - var)) for c in col) + (1,)
        rp.color_ramp.elements[1].color = tuple(min(0.8, c * (1 + var)) for c in col) + (1,)
        nt.links.new(nz.outputs[0], rp.inputs['Fac'])
        nt.links.new(rp.outputs['Color'], b.inputs['Base Color'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08
        nt.links.new(nz.outputs[0], bp.inputs['Height'])
        nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    else:
        b.inputs['Base Color'].default_value = (*col, 1)
    return m


M_UP = mat('MAT_H_WALL', (0.70, 0.67, 0.58), 0.85, 3.0, 0.06)
M_DADO = mat('MAT_H_DADO', (0.38, 0.47, 0.40), 0.55, 3.0, 0.05)
M_FLOOR = mat('MAT_H_FLOOR', (0.30, 0.21, 0.13), 0.6, 1.2, 0.25)
M_CEIL = mat('MAT_H_CEIL', (0.72, 0.71, 0.66), 0.9, 2.0, 0.04)
M_WOOD = mat('MAT_H_WOOD', (0.50, 0.44, 0.34), 0.6, 8.0, 0.1)
M_SNOWLIGHT = bpy.data.materials.get('MAT_H_SNOWOUT') or bpy.data.materials.new('MAT_H_SNOWOUT')
M_SNOWLIGHT.use_nodes = True
sb = next(n for n in M_SNOWLIGHT.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
sb.inputs['Base Color'].default_value = (0.75, 0.78, 0.80, 1)
sb.inputs['Emission Color'].default_value = (0.80, 0.86, 1.0, 1)
sb.inputs['Emission Strength'].default_value = 3.0

for o in [o for o in O if o.name.startswith('H_')]:
    bpy.data.objects.remove(o)


def box(name, c, size, m):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(m)
    ob = link(O.new(name, me), '04_Props')
    ob.location = HOS + Vector(c)
    return ob


W, D, H = 4.2, 5.0, 3.0
t = 0.12
box('H_FLOOR', (0, 0, -t / 2), (W, D, t), M_FLOOR)
box('H_CEIL', (0, 0, H + t / 2), (W, D, t), M_CEIL)
box('H_WALL_S', (0, -D / 2 - t / 2, H / 2), (W, t, H), M_UP)
box('H_WALL_W', (-W / 2 - t / 2, 0, H / 2), (t, D, H), M_UP)
# east wall with the window (x = +W/2): window 1.1 wide x 1.3 tall, sill at 1.0 m, centred at y = 0.6
wy, ww, wz0, wh = 0.6, 1.1, 1.0, 1.3
box('H_WALL_E1', (W / 2 + t / 2, (-D / 2 + (wy - ww / 2)) / 2, H / 2), (t, (wy - ww / 2) + D / 2, H), M_UP)
box('H_WALL_E2', (W / 2 + t / 2, (D / 2 + (wy + ww / 2)) / 2, H / 2), (t, D / 2 - (wy + ww / 2), H), M_UP)
box('H_WALL_E3', (W / 2 + t / 2, wy, wz0 / 2), (t, ww, wz0), M_UP)
box('H_WALL_E4', (W / 2 + t / 2, wy, (wz0 + wh + H) / 2), (t, ww, H - wz0 - wh), M_UP)
box('H_WIN_BAR_V', (W / 2 + 0.02, wy, wz0 + wh / 2), (0.04, 0.04, wh), M_WOOD)
box('H_WIN_BAR_H', (W / 2 + 0.02, wy, wz0 + wh * 0.62), (0.04, ww, 0.04), M_WOOD)
box('H_WIN_SILL', (W / 2 - 0.06, wy, wz0 - 0.02), (0.16, ww + 0.1, 0.04), M_WOOD)
box('H_SNOWOUT', (W / 2 + 2.0, wy, wz0 + wh / 2), (0.05, 4.0, 4.0), M_SNOWLIGHT)
# north wall (y = +D/2): the calendar wall, with a green dado to 1.2 m
box('H_WALL_N', (0, D / 2 + t / 2, H / 2), (W, t, H), M_UP)
for nm, (c, sz) in {'H_DADO_N': ((0, D / 2 - 0.006, 0.6), (W, 0.012, 1.2)),
                    'H_DADO_W': ((-W / 2 + 0.006, 0, 0.6), (0.012, D, 1.2)),
                    'H_DADO_S': ((0, -D / 2 + 0.006, 0.6), (W, 0.012, 1.2))}.items():
    box(nm, c, sz, M_DADO)

# bed: head against the west wall, along X
for n in ('BED_FRAME', 'BED_SHEET', 'BED_PILLOW'):
    ob = O[n]
    for s in ob.material_slots:
        fix_rough(s.material)
    ob.location = HOS + Vector((0.0, -0.3, 0.0))
    ob.rotation_euler = (0, 0, 0)

# ---------------- tear-off day calendar on the north wall ----------------
CAL = HOS + Vector((0.9, D / 2 - 0.02, 1.62))
M_PAPER = mat('MAT_H_PAPER', (0.78, 0.74, 0.64), 0.8, 30.0, 0.05)
M_INK = mat('MAT_H_INK', (0.06, 0.05, 0.05), 0.7)
M_RED = mat('MAT_H_INKRED', (0.55, 0.06, 0.05), 0.7)
M_BOARD = mat('MAT_H_BOARD', (0.32, 0.20, 0.11), 0.5, 10.0, 0.15)
board = box('H_CAL_BOARD', (CAL - HOS) + Vector((0, 0.006, 0.02)), (0.30, 0.012, 0.40), M_BOARD)
font = None
for fp in (r'C:/Windows/Fonts/georgiab.ttf', r'C:/Windows/Fonts/timesbd.ttf'):
    if os.path.exists(fp):
        font = bpy.data.fonts.load(fp, check_existing=True)
        break
days = [(8, 'PERJANTAI'), (9, 'LAUANTAI'), (10, 'SUNNUNTAI'), (11, 'MAANANTAI'), (12, 'TIISTAI'), (13, 'KESKIVIIKKO')]


def text(name, body, size, m, loc, parent):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = 0.0002
    if font:
        cu.font = font
    cu.materials.append(m)
    ob = link(O.new(name, cu), '04_Props')
    ob.parent = parent
    ob.matrix_parent_inverse = Matrix.Identity(4)
    ob.location = loc
    ob.rotation_euler = (math.radians(90), 0, 0)   # text faces -Y (into the room), reads along +X
    return ob


for i, (dn, wd) in enumerate(days):
    # a page: hinge empty at the top edge, the paper plane hangs down from it; s_shots flips/tears them
    hinge = link(O.new('H_CAL_HINGE_%d' % i, None), '08_Asset_Anchors')
    hinge.location = CAL + Vector((0, -0.002 - 0.0012 * (5 - i), 0.15))
    pm = bpy.data.meshes.new('H_CAL_P%d' % i)
    bm = bmesh.new()
    for (x, z) in ((-0.12, 0.0), (0.12, 0.0), (0.12, -0.30), (-0.12, -0.30)):
        bm.verts.new((x, 0, z))
    bm.faces.new(bm.verts)
    bm.to_mesh(pm)
    bm.free()
    pm.materials.append(M_PAPER)
    pg = link(O.new('H_CAL_P%d' % i, pm), '04_Props')
    pg.parent = hinge
    pg.matrix_parent_inverse = Matrix.Identity(4)
    text('H_CAL_M%d' % i, 'MAALISKUU 1940', 0.022, M_INK, (0, -0.0008, -0.04), pg)
    text('H_CAL_D%d' % i, str(dn), 0.15, M_RED if wd == 'SUNNUNTAI' else M_INK, (0, -0.0008, -0.15), pg)
    text('H_CAL_W%d' % i, wd, 0.024, M_INK, (0, -0.0008, -0.255), pg)

# interior light: cool window light + warm practical, haze-free
for nm, typ, loc, en, col, rad in (('H_LIGHT_WIN', 'AREA', (W / 2 - 0.05, wy, wz0 + wh / 2), 140.0, (0.78, 0.86, 1.0), 1.0),
                                   ('H_LIGHT_LAMP', 'POINT', (-1.2, 1.6, 2.3), 35.0, (1.0, 0.72, 0.45), 0.12)):
    ld = bpy.data.lights.get(nm) or bpy.data.lights.new(nm, typ)
    ld.energy = en
    ld.color = col
    if typ == 'AREA':
        ld.size = 1.1
        ld.size_y = 1.3
        ld.shape = 'RECTANGLE'
    else:
        ld.shadow_soft_size = rad
    ob = O.get(nm) or link(O.new(nm, ld), '06_Lights')
    ob.location = HOS + Vector(loc)
    if typ == 'AREA':
        ob.rotation_euler = (0, math.radians(-90), 0)          # facing -X into the room
# pendant enamel lamp over the bed: the waking POV looks at the ceiling, which read as a blank grey slab
M_ENAMEL = mat('MAT_H_ENAMEL', (0.20, 0.29, 0.24), 0.35, 4.0, 0.04)
M_ENAMEL_IN = mat('MAT_H_ENAMEL_IN', (0.74, 0.72, 0.66), 0.4)
M_BULB = bpy.data.materials.get('MAT_H_BULB') or bpy.data.materials.new('MAT_H_BULB')
M_BULB.use_nodes = True
bb = next(n for n in M_BULB.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
bb.inputs['Base Color'].default_value = (0.8, 0.7, 0.55, 1)
bb.inputs['Emission Color'].default_value = (1.0, 0.62, 0.32, 1)
bb.inputs['Emission Strength'].default_value = 9.0
LAMP = Vector((-0.55, -0.35, H - 0.62))
me = bpy.data.meshes.new('H_LAMP_SHADE')
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=False, cap_tris=False, segments=48, radius1=0.21, radius2=0.035, depth=0.15)
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
me.materials.append(M_ENAMEL)
me.materials.append(M_ENAMEL_IN)
sh = link(O.new('H_LAMP_SHADE', me), '04_Props')
sh.location = HOS + LAMP + Vector((0, 0, 0.075))
sd = sh.modifiers.new('Solid', 'SOLIDIFY')
sd.thickness = 0.004
sd.material_offset = 1
bv = sh.modifiers.new('Bevel', 'BEVEL')
bv.width = 0.002
box('H_LAMP_CORD', tuple(LAMP + Vector((0, 0, 0.15 + (H - LAMP.z - 0.15) / 2))), (0.008, 0.008, H - LAMP.z - 0.15), M_INK)
box('H_LAMP_ROSE', tuple(Vector((LAMP.x, LAMP.y, H - 0.015))), (0.10, 0.10, 0.03), M_ENAMEL_IN)
bme = bpy.data.meshes.new('H_LAMP_BULB')
bm = bmesh.new()
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.035)
bm.to_mesh(bme)
bm.free()
for p in bme.polygons:
    p.use_smooth = True
bme.materials.append(M_BULB)
bl = link(O.new('H_LAMP_BULB', bme), '04_Props')
bl.location = HOS + LAMP + Vector((0, 0, 0.01))
bl.visible_shadow = False
O['H_LIGHT_LAMP'].location = HOS + LAMP + Vector((0, 0, -0.02))
O['H_LIGHT_LAMP'].data.energy = 45.0
print('b15 ok; font', font.name if font else None)
