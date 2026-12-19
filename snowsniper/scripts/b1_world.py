"""Snow sniper: terrain (far + near heightfields, mound), snow material, sun, world.
Layout (metres): Simo prone at the origin facing +Y. Mound crest y=0.80. Enemy tree line y=235-300,
enemy at ENEMY=(-8, 246). Own tree line behind Simo (y < -6).
"""
import bpy, bmesh, math, random
from mathutils import Vector, noise

sc = bpy.context.scene
C = {c.name: c for c in bpy.data.collections}
import sys
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import importlib, layout
importlib.reload(layout)
from layout import SUN_DIR, ENEMY, height


def grid(name, size_x, size_y, nx, ny, cx=0.0, cy=0.0, edge_drop=0.0, col='01_Terrain'):
    me = bpy.data.meshes.get(name)
    if me is None:
        me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    verts = []
    for j in range(ny + 1):
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x = cx + (u - 0.5) * size_x
            y = cy + (v - 0.5) * size_y
            z = height(x, y)
            if edge_drop:
                e = min(u, 1 - u, v, 1 - v)  # 0 at border
                f = max(0.0, 1.0 - e / 0.06)
                z -= edge_drop * f * f
            verts.append(bm.verts.new((x, y, z)))
    for j in range(ny):
        for i in range(nx):
            a = j * (nx + 1) + i
            bm.faces.new((verts[a], verts[a + 1], verts[a + nx + 2], verts[a + nx + 1]))
    uv = bm.loops.layers.uv.new('UVMap')
    for f in bm.faces:
        for l in f.loops:
            l[uv].uv = (l.vert.co.x / 2.0, l.vert.co.y / 2.0)   # 1 UV unit = 2 m (texture size)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.get(name)
    if ob is None:
        ob = bpy.data.objects.new(name, me)
        C[col].objects.link(ob)
    return ob


def snow_material():
    m = bpy.data.materials.get('MAT_SNOW')
    src = bpy.data.materials.get('snow_02')
    if m is None:
        m = src.copy() if src else bpy.data.materials.new('MAT_SNOW')
        m.name = 'MAT_SNOW'
        m.use_fake_user = False
    m.use_nodes = True
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    # base colour: drop the albedo map, use a slightly blue snow tone kept under 0.80
    for l in list(bsdf.inputs['Base Color'].links):
        nt.links.remove(l)
    bsdf.inputs['Base Color'].default_value = (0.74, 0.77, 0.80, 1)
    # roughness: route the PH map through a map range 0.55-0.92
    rl = bsdf.inputs['Roughness'].links
    if rl and rl[0].from_node.type != 'MAP_RANGE':
        src_sock = rl[0].from_socket
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['To Min'].default_value = 0.55
        mr.inputs['To Max'].default_value = 0.92
        nt.links.new(src_sock, mr.inputs['Value'])
        nt.links.new(mr.outputs['Result'], bsdf.inputs['Roughness'])
    # subsurface for soft snow
    for k, v in (('Subsurface Weight', 0.35), ('Subsurface Scale', 0.02)):
        if k in bsdf.inputs:
            bsdf.inputs[k].default_value = v
    if 'Subsurface Radius' in bsdf.inputs:
        bsdf.inputs['Subsurface Radius'].default_value = (0.6, 0.8, 1.0)
    # no displacement in EEVEE path (heightfield carries the shape)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL')
    for l in list(out.inputs['Displacement'].links):
        nt.links.remove(l)
    # mapping scale: UVs are already metres/2
    for n in nt.nodes:
        if n.type == 'MAPPING':
            n.inputs['Scale'].default_value = (1, 1, 1)
    return m


far = grid('GROUND_FAR', 900, 900, 240, 240, 0, 150)
near = grid('GROUND_NEAR', 16, 16, 320, 320, 0, -0.5, edge_drop=0.05)
far.location.z = -0.02     # far ground sits just under the near patch
mat = snow_material()
for ob in (far, near):
    ob.data.materials.clear()
    ob.data.materials.append(mat)

# sun
sun = bpy.data.objects.get('SUN')
if sun is None:
    ld = bpy.data.lights.new('SUN', 'SUN')
    sun = bpy.data.objects.new('SUN', ld)
    C['06_Lights'].objects.link(sun)
sun.data.energy = 4.2
sun.data.angle = math.radians(0.6)
try:
    sun.data.use_temperature = True
    sun.data.temperature = 3000
except Exception:
    sun.data.color = (1.0, 0.72, 0.45)
sun.rotation_mode = 'QUATERNION'
sun.rotation_quaternion = (-SUN_DIR).to_track_quat('-Z', 'Y')
for k, v in (('shadow_maximum_resolution', 0.001), ('use_shadow_jitter', False)):
    try:
        setattr(sun.data, k, v)
    except Exception:
        pass

# world: HDRI for light, clean gradient sky for camera rays
w = sc.world
nt = w.node_tree
nodes = nt.nodes
env = next(n for n in nodes if n.type == 'TEX_ENVIRONMENT')
bg = next(n for n in nodes if n.type == 'BACKGROUND')
out = next(n for n in nodes if n.type == 'OUTPUT_WORLD')
bg.inputs['Strength'].default_value = 0.45
if not nodes.get('SKYMIX'):
    lp = nodes.new('ShaderNodeLightPath'); lp.name = 'LP'
    tc = nodes.new('ShaderNodeTexCoord'); tc.name = 'TC_SKY'
    sep = nodes.new('ShaderNodeSeparateXYZ'); sep.name = 'SEP_SKY'
    ramp = nodes.new('ShaderNodeValToRGB'); ramp.name = 'RAMP_SKY'
    dot = nodes.new('ShaderNodeVectorMath'); dot.name = 'SUNDOT'; dot.operation = 'DOT_PRODUCT'
    pw = nodes.new('ShaderNodeMath'); pw.name = 'SUNPOW'; pw.operation = 'POWER'
    mixg = nodes.new('ShaderNodeMix'); mixg.name = 'SUNGLOW'; mixg.data_type = 'RGBA'; mixg.blend_type = 'ADD'
    bgs = nodes.new('ShaderNodeBackground'); bgs.name = 'BG_SKY'
    mix = nodes.new('ShaderNodeMixShader'); mix.name = 'SKYMIX'
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    nt.links.new(tc.outputs['Generated'], dot.inputs[0])
    nt.links.new(dot.outputs['Value'], pw.inputs[0])
    nt.links.new(pw.outputs[0], mixg.inputs['Factor'])
    nt.links.new(ramp.outputs['Color'], mixg.inputs['A'])
    nt.links.new(mixg.outputs['Result'], bgs.inputs['Color'])
    nt.links.new(lp.outputs['Is Camera Ray'], mix.inputs['Fac'])
    nt.links.new(bg.outputs['Background'], mix.inputs[1])
    nt.links.new(bgs.outputs['Background'], mix.inputs[2])
    nt.links.new(mix.outputs['Shader'], out.inputs['Surface'])
nodes['SUNDOT'].inputs[1].default_value = SUN_DIR
nodes['SUNPOW'].inputs[1].default_value = 24.0
nodes['SUNGLOW'].inputs['B'].default_value = (1.0, 0.55, 0.25, 1)
nodes['BG_SKY'].inputs['Strength'].default_value = 1.0
r = nodes['RAMP_SKY'].color_ramp
while len(r.elements) > 2:
    r.elements.remove(r.elements[-1])
r.elements[0].position = 0.0
r.elements[0].color = (0.62, 0.60, 0.62, 1)     # below/at horizon: pale haze
r.elements[1].position = 0.35
r.elements[1].color = (0.16, 0.30, 0.62, 1)     # zenith blue
e = r.elements.new(0.03)
e.color = (0.95, 0.74, 0.55, 1)                 # warm horizon band
e = r.elements.new(0.10)
e.color = (0.55, 0.66, 0.85, 1)
print('b1 ok', len(near.data.vertices), len(far.data.vertices))
