# Meteor reel - classroom set dressing. Poly Haven CC0 props + procedural boards/posters/fixtures.
# Room: x -3.6..3.6, y -8..0 (window wall at y 0), floor 0, ceiling 3.2. Students face +X (board wall x=+3.6).
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler
D = bpy.data
random.seed(215)
PROPS = D.collections['04_Props']
DRESS = D.collections.get('DRESSING') or D.collections.new('DRESSING')
if DRESS.name not in PROPS.children: PROPS.children.link(DRESS)
SRC = D.collections.get('_PROP_SRC') or D.collections.new('_PROP_SRC')
if SRC.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(SRC)
bpy.context.view_layer.layer_collection.children[SRC.name].exclude = True

def clear(prefix):
    for o in [o for o in D.objects if o.name.startswith(prefix)]:
        D.objects.remove(o, do_unlink=True)
clear('DR_')

# ---- move imported asset collections into the excluded source collection ----
ASSETS = ['wall_clock', 'metal_office_desk', 'wooden_bookshelf_worn', 'book_encyclopedia_set_01', 'potted_plant_02',
          'potted_plant_04', 'painted_wooden_cabinet_02', 'binder_notebook', 'stationery_supplies']
for a in ASSETS:
    c = D.collections.get(a)
    if c and c.name in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.unlink(c); SRC.children.link(c)
bp = D.objects.get('Sketchfab_model')
if bp and any(ch.name.startswith('Backpack') for ch in bp.children_recursive):
    bp.name = 'SRC_Backpack'
    for o in [bp] + list(bp.children_recursive):
        for c in list(o.users_collection): c.objects.unlink(o)
        SRC.objects.link(o)

def asset_objs(a):
    return [o for o in D.collections[a].objects if o.type == 'MESH']

def place(name, objs, loc, rz=0.0, s=1.0, rx=0.0):
    """linked copies of objs under an empty at loc (asset origin = its floor centre)"""
    root = D.objects.new('DR_' + name, None); DRESS.objects.link(root)
    root.location = loc; root.rotation_euler = (math.radians(rx), 0, math.radians(rz)); root.scale = (s, s, s)
    for o in objs:
        n = o.copy(); n.name = f'DR_{name}_{o.name}'; DRESS.objects.link(n)
        n.parent = root
        n.matrix_parent_inverse = Matrix.Identity(4)
        n.matrix_basis = o.matrix_world.copy()
    return root

# ---------------- materials ----------------
def mat(name, col, rough=0.6, emit=None, estr=0.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m

def board_mat():
    m = D.materials.get('M_Chalkboard') or D.materials.new('M_Chalkboard'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 2.5; n1.inputs['Detail'].default_value = 6
    n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 18; n2.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], n1.inputs['Vector']); nt.links.new(tc.outputs['Object'], n2.inputs['Vector'])
    cr = nt.nodes.new('ShaderNodeValToRGB')       # eraser smudge: green slate -> chalk-dusted lighter green
    cr.color_ramp.elements[0].position = 0.42; cr.color_ramp.elements[0].color = (0.035, 0.085, 0.060, 1)
    cr.color_ramp.elements[1].position = 0.78; cr.color_ramp.elements[1].color = (0.11, 0.17, 0.13, 1)
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MULTIPLY_ADD'
    nt.links.new(n2.outputs['Fac'], mx.inputs[0]); mx.inputs[1].default_value = 0.25
    nt.links.new(n1.outputs['Fac'], mx.inputs[2])
    nt.links.new(mx.outputs[0], cr.inputs['Fac'])
    nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.88
    nt.links.new(b.outputs[0], out.inputs[0])
    return m

def chalk_mat():
    m = D.materials.get('M_Chalk') or D.materials.new('M_Chalk'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (0.74, 0.75, 0.72, 1); b.inputs['Roughness'].default_value = 0.95
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 140; n.inputs['Detail'].default_value = 2
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.35; cr.inputs['From Max'].default_value = 0.6
    cr.inputs['To Min'].default_value = 0.25; cr.inputs['To Max'].default_value = 0.95
    nt.links.new(n.outputs['Fac'], cr.inputs['Value']); nt.links.new(cr.outputs[0], b.inputs['Alpha'])
    nt.links.new(b.outputs[0], out.inputs[0])
    m.surface_render_method = 'DITHERED'
    return m

def box(name, a, b, m):
    me = D.meshes.new(name); bm = bmesh.new(); bm.loops.layers.uv.new('UVMap')
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    for v in bm.verts:
        v.co = Vector((a[i] + (b[i] - a[i]) * (v.co[i] + 0.5) for i in range(3)))
    bm.to_mesh(me); bm.free()
    o = D.objects.new(name, me); DRESS.objects.link(o); me.materials.append(m)
    return o

def text(name, body, loc, size, rot, m, align='LEFT'):
    cu = D.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.align_x = align
    cu.extrude = 0.0004
    o = D.objects.new(name, cu); DRESS.objects.link(o)
    o.location = loc; o.rotation_euler = Euler([math.radians(r) for r in rot]); cu.materials.append(m)
    return o

M_wood = mat('M_BoardFrame', (0.22, 0.13, 0.07), 0.55)
M_ledge = mat('M_BoardLedge', (0.30, 0.30, 0.28), 0.5)
M_chalk = chalk_mat(); M_board = board_mat()

# ---------------- front wall (x = +3.6): green chalkboard ----------------
XF = 3.6
box('DR_Board', (XF - 0.03, -5.70, 0.88), (XF, -2.30, 2.12), M_board)
for nm, a, b in (('T', (XF - 0.05, -5.76, 2.12), (XF, -2.24, 2.17)), ('B', (XF - 0.05, -5.76, 0.83), (XF, -2.24, 0.88)),
                 ('L', (XF - 0.05, -5.76, 0.83), (XF, -5.70, 2.17)), ('R', (XF - 0.05, -2.30, 0.83), (XF, -2.24, 2.17))):
    box('DR_BoardFrame' + nm, a, b, M_wood)
box('DR_BoardLedge', (XF - 0.09, -5.76, 0.86), (XF - 0.03, -2.24, 0.88), M_ledge)
TR = (90, 0, -90)      # text facing -X, reading along -Y
xt = XF - 0.0315
text('DR_TxtDate', 'Пятница, 15 февраля', (xt, -3.55, 1.93), 0.095, TR, M_chalk)
text('DR_TxtWork', 'Классная работа', (xt, -3.30, 1.76), 0.095, TR, M_chalk)
text('DR_TxtEq1', 'x² − 5x + 6 = 0', (xt, -2.55, 1.52), 0.085, TR, M_chalk)
text('DR_TxtEq2', 'D = b² − 4ac = 25 − 24 = 1', (xt, -2.55, 1.36), 0.075, TR, M_chalk)
text('DR_TxtEq3', 'x1 = 3,   x2 = 2', (xt, -2.55, 1.21), 0.075, TR, M_chalk)
text('DR_TxtHw', 'Д/з: № 214, 216', (xt, -4.55, 1.10), 0.07, TR, M_chalk)
# chalk + sponge on the ledge
place('Eraser', [D.objects['stationery_supplies_eraser']], (XF - 0.06, -4.9, 0.885), 90, 1.4)

# clock above the board, reading 9:18 (two minutes before 9:20)
ck = place('Clock', asset_objs('wall_clock'), (XF - 0.05, -4.0, 2.55), -90, 1.0)
def set_hand(objname, deg_cw):
    o = D.objects[f'DR_Clock_{objname}']
    o.matrix_basis = Matrix.Rotation(math.radians(deg_cw), 4, 'Y') @ D.objects[objname].matrix_world
set_hand('wall_clock_hours_hand', 279 - 305)
set_hand('wall_clock_minute_hand', 108 - 60)
set_hand('wall_clock_second_hand', 198 - 180)

# teacher's desk + notebook + pencils
place('TeacherDesk', asset_objs('metal_office_desk'), (2.60, -6.55, 0.0), 90)
place('TeacherBinder', [D.objects['binder_notebook_closed']], (2.50, -6.80, 0.79), 75)
place('TeacherCup', [D.objects[n] for n in D.collections['stationery_supplies'].objects.keys()], (2.80, -5.95, 0.86), 20)

# ---------------- back wall (x = -3.6): bookcases + painted cabinet ----------------
bs = place('Bookcase1', asset_objs('wooden_bookshelf_worn'), (-3.30, -6.45, 0.0), 90)
place('Cabinet', asset_objs('painted_wooden_cabinet_02'), (-3.25, -4.95, 0.0), 90, 0.9)
books = asset_objs('book_encyclopedia_set_01')
for i, z in enumerate((0.39, 0.67, 0.96, 1.28, 1.66)):
    sel = books[random.randint(0, 6):][:random.randint(9, 14)]
    place(f'Books{i}', sel, (-3.25, -6.45 + random.uniform(-0.62, -0.25), z), 90, 1.0)

# ---------------- side wall (y = -8): portraits row, posters, door ----------------
YB = -8.0
M_frame = mat('M_PictureFrame', (0.16, 0.10, 0.06), 0.45)
def picture(name, cx, cz, w, h, inner):
    box(f'DR_{name}_F', (cx - w / 2 - 0.03, YB, cz - h / 2 - 0.03), (cx + w / 2 + 0.03, YB + 0.025, cz + h / 2 + 0.03), M_frame)
    box(f'DR_{name}_P', (cx - w / 2, YB + 0.025, cz - h / 2), (cx + w / 2, YB + 0.03, cz + h / 2), inner)

def portrait_mat(i):
    """generic 19th-century scholar engraving, drawn by portraits.py (no real person)"""
    m = D.materials.get(f'M_Portrait{i}') or D.materials.new(f'M_Portrait{i}'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = D.images.load(rf"D:\3d shorts\assets\meteor_portraits\portrait_{i}.png", check_existing=True); t.extension = 'EXTEND'
    # seen looking along -Y: screen right is -X, so u = 1 - generated.x, v = generated.z
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); iv = nt.nodes.new('ShaderNodeMath')
    iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1.0; cb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['X'], iv.inputs[1])
    nt.links.new(iv.outputs[0], cb.inputs['X']); nt.links.new(sp.outputs['Z'], cb.inputs['Y']); nt.links.new(cb.outputs[0], t.inputs['Vector'])
    nt.links.new(t.outputs['Color'], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.6
    nt.links.new(b.outputs[0], out.inputs[0])
    return m

for i in range(6):
    picture(f'Portrait{i}', -2.9 + i * 0.62, 2.55, 0.40, 0.52, portrait_mat(i))

def poster_mat(name, kind):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if kind == 'table':          # periodic-table-like grid of coloured cells
        br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 9
        br.inputs['Mortar Size'].default_value = 0.01; br.offset = 0.0
        br.inputs['Color1'].default_value = (0.62, 0.30, 0.22, 1); br.inputs['Color2'].default_value = (0.30, 0.45, 0.62, 1)
        br.inputs['Mortar'].default_value = (0.78, 0.76, 0.70, 1); br.inputs['Row Height'].default_value = 0.5
        br.inputs['Brick Width'].default_value = 0.5
        nt.links.new(tc.outputs['UV'], br.inputs['Vector']); col = br.outputs['Color']
    else:                       # map: green lowlands / brown uplands / blue sea
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.5; n.inputs['Detail'].default_value = 8
        nt.links.new(tc.outputs['UV'], n.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeValToRGB'); e = cr.color_ramp.elements
        e[0].position = 0.38; e[0].color = (0.25, 0.42, 0.62, 1); e[1].position = 0.70; e[1].color = (0.55, 0.38, 0.20, 1)
        e2 = e.new(0.42); e2.color = (0.30, 0.52, 0.28, 1); e3 = e.new(0.55); e3.color = (0.62, 0.60, 0.30, 1)
        cr.color_ramp.interpolation = 'CONSTANT'
        nt.links.new(n.outputs['Fac'], cr.inputs['Fac']); col = cr.outputs['Color']
    nt.links.new(col, b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.55
    nt.links.new(b.outputs[0], out.inputs[0])
    return m

picture('PosterTable', -2.30, 1.55, 1.10, 0.75, poster_mat('M_PosterTable', 'table'))
picture('PosterMap', -0.70, 1.55, 1.20, 0.80, poster_mat('M_PosterMap', 'map'))
M_door = mat('M_Door', (0.30, 0.17, 0.09), 0.45)
box('DR_Door', (1.55, YB, 0.0), (2.50, YB + 0.04, 2.10), M_door)
box('DR_DoorFrame', (1.48, YB, 0.0), (2.57, YB + 0.02, 2.17), mat('M_DoorFrame', (0.62, 0.60, 0.55), 0.4))
box('DR_DoorHandle', (1.65, YB + 0.04, 1.00), (1.80, YB + 0.07, 1.03), mat('M_Brass', (0.55, 0.42, 0.18), 0.3))
# coat hooks rail with a few coats' worth of colour: simple hanging slabs read as coats at distance
M_rail = mat('M_HookRail', (0.25, 0.15, 0.08), 0.5)
box('DR_HookRail', (2.80, YB, 1.62), (3.55, YB + 0.03, 1.70), M_rail)

# ---------------- window sills: plants (very Russian classroom) ----------------
pl2 = asset_objs('potted_plant_02'); pl4 = asset_objs('potted_plant_04')
for i, (x, kind) in enumerate(((-3.05, 2), (-1.62, 4), (1.62, 2), (3.05, 4), (0.86, 4))):
    if kind == 2: place(f'Plant{i}', pl2, (x, -0.10, 0.85), random.uniform(0, 360), 0.42)
    else: place(f'Plant{i}', pl4, (x, -0.10, 0.85), random.uniform(0, 360), 1.0)

# ---------------- desks: notebooks, books, pencils; backpacks on the floor ----------------
desks = sorted([o for o in D.objects if o.name.startswith('DESK_')], key=lambda o: o.name)
nb = [D.objects['binder_notebook']]; nbc = [D.objects['binder_notebook_closed']]
pens = [D.objects[n] for n in ('stationery_supplies_pen_blue', 'stationery_supplies_pencil_used')]
bpk = [o for o in D.objects['SRC_Backpack'].children_recursive if o.type == 'MESH'] if D.objects.get('SRC_Backpack') else []
for i, d in enumerate(desks):
    c = d.matrix_world.translation
    pts = [d.matrix_world @ Vector(v) for v in d.bound_box]
    cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8
    r = random.random()
    if r < 0.45: place(f'DeskNote{i}', nbc if random.random() < 0.5 else nb, (cx + random.uniform(-0.05, 0.05), cy + random.uniform(-0.1, 0.1), 0.884), 90 + random.uniform(-25, 25), 0.75)
    elif r < 0.75: place(f'DeskBooks{i}', books[:random.randint(1, 3)], (cx, cy + random.uniform(-0.1, 0.1), 0.884), random.uniform(0, 360), 1.0, rx=90)
    if random.random() < 0.5: place(f'DeskPen{i}', [random.choice(pens)], (cx + 0.12, cy + random.uniform(-0.15, 0.15), 0.884), random.uniform(0, 360), 1.0)
    if bpk and random.random() < 0.55:
        place(f'Bag{i}', bpk, (cx - 0.15 + random.uniform(-0.1, 0.1), cy - 0.48, 0.123), random.uniform(-40, 40) + 90, 0.78)

# backpack variety: one Sketchfab bag in muted Soviet-era school colours (the raw model is a loud royal blue)
def bag_tint(mat):
    nt = mat.node_tree
    if nt.nodes.get('TINT_bag'): return
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); tgt = bs.inputs['Base Color']
    src = tgt.links[0].from_socket if tgt.is_linked else None
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_type = 'OBJECT'; at.attribute_name = 'bag_rgb'
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    if src: nt.links.new(src, bw.inputs[0])
    else: bw.inputs[0].default_value = tuple(tgt.default_value)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.35
    mr.inputs['To Min'].default_value = 0.6; mr.inputs['To Max'].default_value = 1.2; nt.links.new(bw.outputs[0], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; mul.name = 'TINT_bag'
    nt.links.new(at.outputs['Color'], mul.inputs[0]); nt.links.new(mr.outputs[0], mul.inputs['Scale'])
    nt.links.new(mul.outputs[0], tgt)
    if bs.inputs['Roughness'].is_linked is False: bs.inputs['Roughness'].default_value = 0.8
for mn in ('Backpack', 'Trim', 'Padding'):
    if D.materials.get(mn): bag_tint(D.materials[mn])
BAG_RGB = [(0.12, 0.13, 0.20), (0.22, 0.12, 0.07), (0.30, 0.07, 0.07), (0.10, 0.16, 0.11), (0.20, 0.20, 0.21),
           (0.32, 0.22, 0.10), (0.08, 0.08, 0.09), (0.16, 0.10, 0.18)]
for k, e in enumerate(sorted([o for o in D.objects if o.name.startswith('DR_Bag') and o.type == 'EMPTY'], key=lambda o: o.name)):
    for ch in e.children_recursive:
        ch['bag_rgb'] = BAG_RGB[k % len(BAG_RGB)]

# ---------------- ceiling: fluorescent fixtures (housing + glowing diffuser + soft area light) ----------------
M_hous = mat('M_LampHousing', (0.70, 0.70, 0.68), 0.35)
M_diff = mat('M_LampDiffuser', (0.78, 0.80, 0.80), 0.3, emit=(0.92, 0.96, 1.0), estr=6.0)
for o in [o for o in D.objects if o.name.startswith('L_Fluor')]: D.objects.remove(o, do_unlink=True)
L7 = D.collections['07_Lights_Cams']
for j, y in enumerate((-2.4, -5.4)):
    for i, x in enumerate((-2.2, 0.0, 2.2)):
        box(f'DR_Lamp{j}{i}', (x - 0.65, y - 0.14, 3.12), (x + 0.65, y + 0.14, 3.20), M_hous)
        box(f'DR_LampDiff{j}{i}', (x - 0.60, y - 0.10, 3.105), (x + 0.60, y + 0.10, 3.12), M_diff)
        ld = D.lights.get(f'L_Fluor{j}{i}') or D.lights.new(f'L_Fluor{j}{i}', 'AREA')
        ld.shape = 'RECTANGLE'; ld.size = 1.2; ld.size_y = 0.2; ld.energy = 45; ld.color = (0.92, 0.96, 1.0)
        lo = D.objects.new(f'L_Fluor{j}{i}', ld); L7.objects.link(lo); lo.location = (x, y, 3.09)

# DR_ objects: no tiny shadow casters that cost a lot, keep everything else normal
for o in DRESS.objects:
    if o.type == 'MESH' and o.name.startswith('DR_Lamp'): o.visible_shadow = False
lc = bpy.context.view_layer.layer_collection.children[SRC.name]
lc.exclude = False; bpy.context.view_layer.update(); lc.exclude = True; bpy.context.view_layer.update()
print('dressing ok', len(DRESS.objects))
