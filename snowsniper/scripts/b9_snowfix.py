"""Snow anti-tiling (the 2 m Poly Haven tile repeated as a visible grid on the long views, f70/f118).
- Poly Haven normal strength fades with camera distance (full < 6 m, 0.12 past 45 m).
- Large-scale wind-drift bump (world coords, 6-30 m features) takes over in the distance.
- Faint macro brightness variation (+-3 %) on base colour; albedo stays 0.03-0.80.
Idempotent: removes its own AT_* nodes first.
Also: FOREST_WALL_S, a dark card 40 m behind Simo's own tree line, so the enemy's long-lens scope view
(S04/S08/S12) has a dark backdrop for the white breath/snow puff instead of a pale snow slope.
"""
import bpy

m = bpy.data.materials['MAT_SNOW']
nt = m.node_tree
for n in [n for n in nt.nodes if n.name.startswith('AT_')]:
    nt.nodes.remove(n)
bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
nmap = next((n for n in nt.nodes if n.type == 'NORMAL_MAP'), None)


def node(t, name, **inp):
    n = nt.nodes.new(t)
    n.name = 'AT_' + name
    for k, v in inp.items():
        n.inputs[k].default_value = v
    return n


cd = node('ShaderNodeCameraData', 'CAMDATA')
fade = node('ShaderNodeMapRange', 'FADE', **{'From Min': 1.5, 'From Max': 14.0, 'To Min': 1.0, 'To Max': 0.0})
nt.links.new(cd.outputs['View Distance'], fade.inputs['Value'])
if nmap is not None:
    base_strength = nmap.inputs['Strength'].default_value
    mul = node('ShaderNodeMath', 'NSTR')
    mul.operation = 'MULTIPLY'
    mul.inputs[1].default_value = base_strength
    nt.links.new(fade.outputs['Result'], mul.inputs[0])
    nt.links.new(mul.outputs[0], nmap.inputs['Strength'])
    detail_normal = nmap.outputs['Normal']
else:
    detail_normal = None

geo = node('ShaderNodeNewGeometry', 'GEO')
drift = node('ShaderNodeTexNoise', 'DRIFT', Scale=0.06, Detail=3.0, Roughness=0.5)
nt.links.new(geo.outputs['Position'], drift.inputs['Vector'])
# anisotropic wind ripples: stretch the noise along X by scaling the vector
stretch = node('ShaderNodeVectorMath', 'STRETCH')
stretch.operation = 'MULTIPLY'
stretch.inputs[1].default_value = (0.35, 1.0, 1.0)
nt.links.new(geo.outputs['Position'], stretch.inputs[0])
rip = node('ShaderNodeTexNoise', 'RIPPLE', Scale=0.45, Detail=2.0, Roughness=0.45)
nt.links.new(stretch.outputs['Vector'], rip.inputs['Vector'])
hsum = node('ShaderNodeMath', 'HSUM')
hsum.operation = 'MULTIPLY_ADD'
hsum.inputs[1].default_value = 0.35
nt.links.new(rip.outputs[0], hsum.inputs[0])
nt.links.new(drift.outputs[0], hsum.inputs[2])
far_w = node('ShaderNodeMath', 'FARW')
far_w.operation = 'SUBTRACT'
far_w.inputs[0].default_value = 1.25
nt.links.new(fade.outputs['Result'], far_w.inputs[1])
bump = node('ShaderNodeBump', 'BUMP', Distance=0.6)
nt.links.new(far_w.outputs[0], bump.inputs['Strength'])
nt.links.new(hsum.outputs[0], bump.inputs['Height'])
if detail_normal is not None:
    nt.links.new(detail_normal, bump.inputs['Normal'])
nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])

# macro brightness +-3 %
cr = node('ShaderNodeMapRange', 'BRIGHT', **{'To Min': 0.955, 'To Max': 1.025})
nt.links.new(drift.outputs[0], cr.inputs['Value'])
col = node('ShaderNodeMix', 'COL')
col.data_type = 'RGBA'
col.blend_type = 'MULTIPLY'
col.inputs['Factor'].default_value = 1.0
# Mix sockets share names across float/vector/colour: colour A/B are inputs 6/7, colour Result is output 2
col.inputs[6].default_value = tuple(bsdf.inputs['Base Color'].default_value)
nt.links.new(cr.outputs['Result'], col.inputs[7])
nt.links.new(col.outputs[2], bsdf.inputs['Base Color'])
print('snow anti-tiling ok; normal map', nmap is not None)

# ---- dark wall behind Simo's own tree line ----
import bmesh, sys, math
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import layout
me = bpy.data.meshes.get('FOREST_WALL_S') or bpy.data.meshes.new('FOREST_WALL_S')
# 7 m tall (24 m showed as a flat band above Simo's tree line from the enemy side), top 40 % fades out
bm = bmesh.new()
uvl = bm.loops.layers.uv.new('UVMap')
pts = []
for k in range(97):
    x = -120 + k * 2.5
    y = -8 - 3 * math.sin(x / 11.0) - 40.0
    z0 = layout.height(x, y) - 1.0
    pts.append((bm.verts.new((x, y, z0)), bm.verts.new((x, y, z0 + 8.0))))
for k in range(96):
    fc = bm.faces.new((pts[k][0], pts[k][1], pts[k + 1][1], pts[k + 1][0]))
    for l, (u, v) in zip(fc.loops, ((k / 96, 0), (k / 96, 1), ((k + 1) / 96, 1), ((k + 1) / 96, 0))):
        l[uvl].uv = (u, v)
bm.to_mesh(me); bm.free()
wall = bpy.data.objects.get('FOREST_WALL_S') or bpy.data.objects.new('FOREST_WALL_S', me)
if not wall.users_collection:
    bpy.data.collections['01_Terrain'].objects.link(wall)
wm = bpy.data.materials.get('MAT_FOREST_WALL_S') or bpy.data.materials.new('MAT_FOREST_WALL_S')
wm.use_nodes = True
nt2 = wm.node_tree
for n in list(nt2.nodes):
    if n.type not in ('BSDF_PRINCIPLED', 'OUTPUT_MATERIAL'):
        nt2.nodes.remove(n)
wb = next(n for n in nt2.nodes if n.type == 'BSDF_PRINCIPLED')
wb.inputs['Base Color'].default_value = (0.035, 0.05, 0.045, 1)
wb.inputs['Roughness'].default_value = 0.95
uvn = nt2.nodes.new('ShaderNodeUVMap')
sep = nt2.nodes.new('ShaderNodeSeparateXYZ')
nt2.links.new(uvn.outputs['UV'], sep.inputs[0])
fade_a = nt2.nodes.new('ShaderNodeMapRange')
fade_a.inputs['From Min'].default_value = 0.6
fade_a.inputs['From Max'].default_value = 1.0
fade_a.inputs['To Min'].default_value = 1.0
fade_a.inputs['To Max'].default_value = 0.0
fade_a.interpolation_type = 'SMOOTHSTEP'
nt2.links.new(sep.outputs['Y'], fade_a.inputs['Value'])
nt2.links.new(fade_a.outputs['Result'], wb.inputs['Alpha'])
try:
    wm.surface_render_method = 'DITHERED'
except Exception:
    pass
wall.data.materials.clear()
wall.data.materials.append(wm)
wall.visible_shadow = False
print('FOREST_WALL_S ok')

# ---- extra trees in the enemy's scope frame behind Simo (x -4..4, 12-40 m behind him) ----
import random
rnd = random.Random(1940)
forest = bpy.data.collections['01_Forest']
for o in [o for o in forest.objects if o.name.startswith('TREE_OX_')]:
    bpy.data.objects.remove(o)
srcs = [o for o in forest.objects if o.name.startswith('TREE_O_') and o.type == 'MESH']
srcs.sort(key=lambda o: o.matrix_world.translation.length)
srcs = srcs[:20]                       # nearest ones are LOD1
for i in range(16):
    x = rnd.uniform(-4.5, 4.5)
    y = -12.0 - rnd.uniform(0, 28)
    s_ = srcs[rnd.randrange(len(srcs))]
    ob = bpy.data.objects.new('TREE_OX_%02d' % i, s_.data)
    forest.objects.link(ob)
    ob.location = (x, y, layout.height(x, y) - 0.15)
    ob.rotation_euler = (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.03, 0.03), rnd.uniform(0, 6.283))
    sc = rnd.uniform(0.8, 1.2)
    ob.scale = (sc, sc, sc * rnd.uniform(0.9, 1.1))
print('backdrop trees', len([o for o in forest.objects if o.name.startswith('TREE_OX_')]))
