"""S18 wide world: the big crane-up must not find the edge of the 900 m set.
GROUND_WIDE : 8 x 8 km terrain under/around GROUND_FAR (sits 0.6 m below it inside its extent), rolling hills
              outside. MAT_WIDE paints forest canopy (noise mask), open snow fields, a frozen river (Kollaa) and
              aerial haze by camera distance.
World       : NIGHTMIX node darkens the camera-ray sky for the S18 time-lapse (factor driven by s_shots).
"""
import bpy, bmesh, math, sys
from mathutils import Vector, noise
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import layout

C = {c.name: c for c in bpy.data.collections}
O = bpy.data.objects


def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)


def wide_h(x, y):
    inside = abs(x) < 450 and -300 < y < 600
    base = layout.height(max(-450, min(450, x)), max(-300, min(600, y)))
    r = max(abs(x) - 450, 0.0, -300 - y, y - 600)
    hills = 32.0 * noise.noise(Vector((x / 900.0, y / 900.0, 2.2))) + 10.0 * noise.noise(Vector((x / 260.0, y / 260.0, 5.1)))
    return base - 0.6 + smooth(r / 700.0) * (hills + 8.0) if not inside else base - 0.6


me = bpy.data.meshes.get('GROUND_WIDE') or bpy.data.meshes.new('GROUND_WIDE')
bm = bmesh.new()
n = 200
S = 8000.0
cy = 150.0
vs = {}
for j in range(n + 1):
    for i in range(n + 1):
        # denser rings near the middle: warp the grid so cells are ~15 m near the set and ~80 m far out
        u = i / n * 2 - 1
        v = j / n * 2 - 1
        wu = math.copysign(abs(u) ** 1.6, u)
        wv = math.copysign(abs(v) ** 1.6, v)
        x = wu * S / 2
        y = cy + wv * S / 2
        vs[i, j] = bm.verts.new((x, y, wide_h(x, y)))
for j in range(n):
    for i in range(n):
        bm.faces.new((vs[i, j], vs[i + 1, j], vs[i + 1, j + 1], vs[i, j + 1]))
bm.to_mesh(me)
bm.free()
for p in me.polygons:
    p.use_smooth = True
ob = O.get('GROUND_WIDE') or O.new('GROUND_WIDE', me)
if not ob.users_collection:
    C['01_Terrain'].objects.link(ob)

m = bpy.data.materials.get('MAT_WIDE') or bpy.data.materials.new('MAT_WIDE')
m.use_nodes = True
nt = m.node_tree
for nd in list(nt.nodes):
    nt.nodes.remove(nd)
N = nt.nodes.new
L = nt.links.new
out = N('ShaderNodeOutputMaterial')
b = N('ShaderNodeBsdfPrincipled')
L(b.outputs[0], out.inputs['Surface'])
geo = N('ShaderNodeNewGeometry')
# forest mask
fm = N('ShaderNodeTexNoise'); fm.inputs['Scale'].default_value = 1 / 220.0; fm.inputs['Detail'].default_value = 6.0
fm.inputs['Roughness'].default_value = 0.6
L(geo.outputs['Position'], fm.inputs['Vector'])
fmr = N('ShaderNodeMapRange'); fmr.inputs['From Min'].default_value = 0.46; fmr.inputs['From Max'].default_value = 0.50
L(fm.outputs[0], fmr.inputs['Value'])
# canopy texture: dark spruce with snow flecks
cn = N('ShaderNodeTexNoise'); cn.inputs['Scale'].default_value = 1 / 3.0; cn.inputs['Detail'].default_value = 3.0
L(geo.outputs['Position'], cn.inputs['Vector'])
cr = N('ShaderNodeValToRGB')
cr.color_ramp.elements[0].position = 0.45
cr.color_ramp.elements[0].color = (0.05, 0.075, 0.06, 1)
cr.color_ramp.elements[1].position = 0.62
cr.color_ramp.elements[1].color = (0.52, 0.56, 0.58, 1)
L(cn.outputs[0], cr.inputs['Fac'])
# river: |y - (560 + 70 sin(x/420))| < 14
sx = N('ShaderNodeSeparateXYZ')
L(geo.outputs['Position'], sx.inputs[0])
d1 = N('ShaderNodeMath'); d1.operation = 'DIVIDE'; d1.inputs[1].default_value = 420.0
L(sx.outputs['X'], d1.inputs[0])
sn = N('ShaderNodeMath'); sn.operation = 'SINE'
L(d1.outputs[0], sn.inputs[0])
ry = N('ShaderNodeMath'); ry.operation = 'MULTIPLY_ADD'; ry.inputs[1].default_value = 70.0; ry.inputs[2].default_value = 560.0
L(sn.outputs[0], ry.inputs[0])
dy = N('ShaderNodeMath'); dy.operation = 'SUBTRACT'
L(sx.outputs['Y'], dy.inputs[0]); L(ry.outputs[0], dy.inputs[1])
ady = N('ShaderNodeMath'); ady.operation = 'ABSOLUTE'
L(dy.outputs[0], ady.inputs[0])
riv = N('ShaderNodeMapRange'); riv.inputs['From Min'].default_value = 16.0; riv.inputs['From Max'].default_value = 11.0
L(ady.outputs[0], riv.inputs['Value'])
# no forest on the river banks
nf = N('ShaderNodeMath'); nf.operation = 'SUBTRACT'
L(fmr.outputs['Result'], nf.inputs[0]); L(riv.outputs['Result'], nf.inputs[1])
nf.use_clamp = True


def mixc(fac, a, bb):
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'
    L(fac, mx.inputs['Factor'])
    if isinstance(a, tuple):
        mx.inputs[6].default_value = a
    else:
        L(a, mx.inputs[6])
    if isinstance(bb, tuple):
        mx.inputs[7].default_value = bb
    else:
        L(bb, mx.inputs[7])
    return mx.outputs[2]


col = mixc(nf.outputs[0], (0.74, 0.77, 0.80, 1), cr.outputs['Color'])
col = mixc(riv.outputs['Result'], col, (0.50, 0.58, 0.66, 1))
# aerial haze
cd = N('ShaderNodeCameraData')
hz = N('ShaderNodeMapRange'); hz.inputs['From Min'].default_value = 500.0; hz.inputs['From Max'].default_value = 4200.0
hz.inputs['To Max'].default_value = 0.75
L(cd.outputs['View Distance'], hz.inputs['Value'])
col = mixc(hz.outputs['Result'], col, (0.66, 0.72, 0.80, 1))
L(col, b.inputs['Base Color'])
rg = N('ShaderNodeMix'); rg.data_type = 'FLOAT'
L(riv.outputs['Result'], rg.inputs['Factor']); rg.inputs[2].default_value = 0.9; rg.inputs[3].default_value = 0.2
L(rg.outputs[0], b.inputs['Roughness'])
bp = N('ShaderNodeBump'); bp.inputs['Distance'].default_value = 1.5
bs = N('ShaderNodeMath'); bs.operation = 'MULTIPLY'; bs.inputs[1].default_value = 0.5
L(nf.outputs[0], bs.inputs[0]); L(bs.outputs[0], bp.inputs['Strength'])
L(cn.outputs[0], bp.inputs['Height'])
L(bp.outputs['Normal'], b.inputs['Normal'])
ob.data.materials.clear()
ob.data.materials.append(m)

# ---------------- world night control ----------------
w = bpy.context.scene.world
wn = w.node_tree
bgs = wn.nodes['BG_SKY']
nm = wn.nodes.get('NIGHTMIX')
if nm is None:
    nm = wn.nodes.new('ShaderNodeMix'); nm.name = 'NIGHTMIX'; nm.data_type = 'RGBA'; nm.blend_type = 'MIX'
    src = bgs.inputs['Color'].links[0].from_socket
    wn.links.new(src, nm.inputs[6])
    wn.links.new(nm.outputs[2], bgs.inputs['Color'])
nm.inputs['Factor'].default_value = 0.0
nm.inputs[7].default_value = (0.012, 0.018, 0.045, 1)
print('b14 ok')
