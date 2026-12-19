"""Snow sniper: snow on the Poly Haven fir materials + forest scatter.
Tree lines: ENEMY line y 232-330 (x -140..140), OWN line behind Simo y -7..-90, hero trees round the enemy.
LOD0 near the enemy (hero), LOD1 mid, LOD2 far. Linked duplicates share meshes.
"""
import bpy, math, random
from mathutils import Vector
import importlib, sys
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')

sc = bpy.context.scene
C = {c.name: c for c in bpy.data.collections}
SNOW = (0.76, 0.78, 0.80, 1)


def add_snow(mat_name, up=0.35, soft=0.35, noise_scale=1.3, amount=1.0, color_socket_src=None):
    m = bpy.data.materials.get(mat_name)
    if not m or m.node_tree.nodes.get('SNOWMIX'):
        return
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bc = bsdf.inputs['Base Color']
    src = bc.links[0].from_socket if bc.links else None
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Normal'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = up
    mr.inputs['From Max'].default_value = up + soft
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = noise_scale
    nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
    nmr = nt.nodes.new('ShaderNodeMapRange')
    nmr.inputs['From Min'].default_value = 0.38
    nmr.inputs['From Max'].default_value = 0.55
    nt.links.new(nz.outputs['Fac'], nmr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(mr.outputs['Result'], mul.inputs[0])
    nt.links.new(nmr.outputs['Result'], mul.inputs[1])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.use_clamp = True
    mul2.inputs[1].default_value = amount
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.name = 'SNOWMIX'; mix.data_type = 'RGBA'
    if src:
        nt.links.new(src, mix.inputs['A'])
    else:
        mix.inputs['A'].default_value = bc.default_value
    mix.inputs['B'].default_value = SNOW
    nt.links.new(mul2.outputs[0], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], bc)
    # roughness toward 0.85 where snowy
    rr = bsdf.inputs['Roughness']
    rsrc = rr.links[0].from_socket if rr.links else None
    rmix = nt.nodes.new('ShaderNodeMix'); rmix.data_type = 'FLOAT'; rmix.name = 'SNOWROUGH'
    if rsrc:
        nt.links.new(rsrc, rmix.inputs['A'])
    else:
        rmix.inputs['A'].default_value = rr.default_value
    rmix.inputs['B'].default_value = 0.85
    nt.links.new(mul2.outputs[0], rmix.inputs['Factor'])
    nt.links.new(rmix.outputs['Result'], rr)
    # translucent colour also gets the snow (twig material)
    for n in nt.nodes:
        if n.type == 'BSDF_TRANSLUCENT':
            pass


add_snow('fir_tree_01_twig', up=0.15, soft=0.45, noise_scale=2.2, amount=0.6)
add_snow('fir_tree_01_bark', up=0.45, soft=0.3, noise_scale=3.0, amount=0.8)
for t in 'abc':
    add_snow('fir_tree_01_trunk_' + t, up=0.55, soft=0.3, noise_scale=3.0, amount=0.7)
add_snow('fir_tree_01_dead_branches', up=0.3, soft=0.4, noise_scale=3.0, amount=0.8)

# ---------- scatter ----------
import layout
importlib.reload(layout)
ground_h = layout.ground_z


forest = bpy.data.collections.get('01_Forest') or bpy.data.collections.new('01_Forest')
if forest.name not in C['01_Terrain'].children:
    C['01_Terrain'].children.link(forest)
for o in list(forest.objects):
    bpy.data.objects.remove(o)

SRC = {(t, l): bpy.data.objects[f'fir_tree_01_{t}_LOD{l}'] for t in 'abc' for l in (0, 1, 2)}
rnd = random.Random(7)
ENEMY = Vector((-8.0, 246.0))


def place(name, x, y, lod, kind=None, scale=None, rot=None):
    kind = kind or rnd.choice('aabbc')
    s = scale if scale is not None else rnd.uniform(0.75, 1.15)
    src = SRC[(kind, lod)]
    ob = bpy.data.objects.new(name, src.data)
    forest.objects.link(ob)
    ob.location = (x, y, ground_h(x, y) - 0.15)
    ob.rotation_euler = (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rot if rot is not None else rnd.uniform(0, 6.283))
    ob.scale = (s, s, s * rnd.uniform(0.9, 1.1))
    return ob


cnt = 0


def edge_y(x):
    return 236 + 7 * math.sin(x / 23.0) + 4 * math.sin(x / 7.3)


# enemy tree line: a dense front edge (3 staggered rows), young firs underneath, sparse depth behind
for row in range(3):
    x = -170.0 + rnd.uniform(0, 3)
    while x < 170:
        y = edge_y(x) + 1.5 + row * 4.2 + rnd.uniform(-1.4, 1.4)
        d = (Vector((x, y)) - ENEMY).length
        if d > 3.4:
            lod = 0 if d < 16 else (1 if d < 50 else 2)
            place('TREE_E%d_%04d' % (row, cnt), x, y, lod, scale=rnd.uniform(1.0, 1.5))
            cnt += 1
        x += rnd.uniform(2.6, 4.6)
for i in range(1100):
    x = rnd.uniform(-170, 170)
    y = edge_y(x) + rnd.uniform(-0.5, 30)
    d = (Vector((x, y)) - ENEMY).length
    if d < 2.6:
        continue
    lod = 1 if d < 30 else 2
    place('TREE_U_%04d' % i, x, y, lod, kind=rnd.choice('bc'), scale=rnd.uniform(0.35, 0.8))
    cnt += 1
for i in range(900):
    x = rnd.uniform(-180, 180)
    y = edge_y(x) + 14 + rnd.expovariate(1 / 22.0)
    if y > 380:
        continue
    place('TREE_D_%03d' % i, x, y, 2, scale=rnd.uniform(1.0, 1.6))
    cnt += 1
# dark forest wall deep behind the enemy edge (blocks the bright horizon between trunks)
import bmesh
wall_me = bpy.data.meshes.get('FOREST_WALL') or bpy.data.meshes.new('FOREST_WALL')
bm = bmesh.new()
pts = []
for k in range(121):
    x = -190 + k * (380 / 120)
    y = edge_y(x) + 48
    z0 = ground_h(x, y) - 1.0
    pts.append((bm.verts.new((x, y, z0)), bm.verts.new((x, y, z0 + 24))))
for k in range(120):
    bm.faces.new((pts[k][0], pts[k + 1][0], pts[k + 1][1], pts[k][1]))
bm.to_mesh(wall_me); bm.free()
wall = bpy.data.objects.get('FOREST_WALL') or bpy.data.objects.new('FOREST_WALL', wall_me)
if not wall.users_collection:
    C['01_Terrain'].objects.link(wall)
wm = bpy.data.materials.get('MAT_FOREST_WALL') or bpy.data.materials.new('MAT_FOREST_WALL')
wm.use_nodes = True
wb = next(n for n in wm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
wb.inputs['Base Color'].default_value = (0.035, 0.05, 0.045, 1)
wb.inputs['Roughness'].default_value = 0.95
wall.data.materials.clear(); wall.data.materials.append(wm)

# own tree line behind Simo
for i in range(500):
    x = rnd.uniform(-90, 90)
    edge = -8 - 3 * math.sin(x / 11.0)
    y = edge - rnd.expovariate(1 / 18.0)
    if y < -120:
        continue
    if abs(x) < 4 and y > -11:
        continue
    d = Vector((x, y)).length
    lod = 1 if d < 25 else 2
    place('TREE_O_%03d' % i, x, y, lod)
    cnt += 1
# a few lone small firs in the clearing (scale cue)
for i in range(14):
    x = rnd.uniform(-70, 70)
    y = rnd.uniform(40, 200)
    if abs(x - ENEMY.x * y / 246.0) < 12:
        continue          # keep the sight-line clear
    place('TREE_F_%02d' % i, x, y, 2, kind='c', scale=rnd.uniform(0.25, 0.45))
    cnt += 1
print('b2 ok trees', cnt)
