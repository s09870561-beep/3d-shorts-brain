# Meteor reel - exterior: snow ground (z=-7.2), road, panel-block microdistricts with procedural
# window-grid facades, snowy roofs and distance haze. Classroom windows face +Y.
import bpy, bmesh, random
from mathutils import Vector

GZ = -7.2
C = bpy.data.collections['01_Terrain']
for o in list(bpy.data.objects):
    if o.name.startswith(('CITY_', 'GROUND_')):
        bpy.data.objects.remove(o, do_unlink=True)

def boxmesh(name, cmin, cmax, mat, coll=C):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    lo, hi = Vector(cmin), Vector(cmax)
    for v in bm.verts:
        v.co = Vector((lo.x if v.co.x < 0 else hi.x, lo.y if v.co.y < 0 else hi.y, lo.z if v.co.z < 0 else hi.z))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); coll.objects.link(o); me.materials.append(mat)
    return o

def haze_mix(nt, color_socket, loc, dist=1400.0, haze=(0.55, 0.62, 0.72)):
    """mix a surface colour toward the sky haze by camera distance (cheap aerial perspective)"""
    cd = nt.nodes.new('ShaderNodeCameraData'); cd.location = (loc[0] - 400, loc[1] - 200)
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.location = (loc[0] - 200, loc[1] - 200)
    dv.inputs[1].default_value = -dist
    nt.links.new(cd.outputs['View Distance'], dv.inputs[0])
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'EXPONENT'; ex.location = (loc[0] - 50, loc[1] - 200)
    nt.links.new(dv.outputs[0], ex.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.location = loc
    mx.inputs['A'].default_value = (*haze, 1)
    nt.links.new(ex.outputs[0], mx.inputs['Factor'])   # factor 1 near -> B (surface)
    nt.links.new(color_socket, mx.inputs['B'])
    return mx.outputs['Result'], ex.outputs[0]

# ---------- panel facade material ----------
m = bpy.data.materials.get('M_PanelBlock') or bpy.data.materials.new('M_PanelBlock')
m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (1400, 0)
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (1100, 0)
nt.links.new(b.outputs[0], out.inputs[0])
geo = nt.nodes.new('ShaderNodeNewGeometry'); geo.location = (-1400, 0)
sp = nt.nodes.new('ShaderNodeSeparateXYZ'); sp.location = (-1200, 200)
nt.links.new(geo.outputs['Position'], sp.inputs[0])
sn = nt.nodes.new('ShaderNodeSeparateXYZ'); sn.location = (-1200, -200)
nt.links.new(geo.outputs['Normal'], sn.inputs[0])
# horizontal coordinate along the facade: x for Y-facing faces, y for X-facing faces
ax = nt.nodes.new('ShaderNodeMath'); ax.operation = 'ABSOLUTE'; ax.location = (-1000, -200)
nt.links.new(sn.outputs['X'], ax.inputs[0])
sel = nt.nodes.new('ShaderNodeMix'); sel.data_type = 'FLOAT'; sel.location = (-800, 200)
nt.links.new(ax.outputs[0], sel.inputs['Factor'])
nt.links.new(sp.outputs['X'], sel.inputs['A']); nt.links.new(sp.outputs['Y'], sel.inputs['B'])
def frac_window(src, period, lo, hi, loc):
    md = nt.nodes.new('ShaderNodeMath'); md.operation = 'FLOORED_MODULO'; md.location = loc
    md.inputs[1].default_value = period; nt.links.new(src, md.inputs[0])
    a = nt.nodes.new('ShaderNodeMath'); a.operation = 'GREATER_THAN'; a.location = (loc[0] + 150, loc[1])
    a.inputs[1].default_value = lo; nt.links.new(md.outputs[0], a.inputs[0])
    c = nt.nodes.new('ShaderNodeMath'); c.operation = 'LESS_THAN'; c.location = (loc[0] + 150, loc[1] - 120)
    c.inputs[1].default_value = hi; nt.links.new(md.outputs[0], c.inputs[0])
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; mm.location = (loc[0] + 300, loc[1])
    nt.links.new(a.outputs[0], mm.inputs[0]); nt.links.new(c.outputs[0], mm.inputs[1])
    return mm.outputs[0]
wx = frac_window(sel.outputs['Result'], 3.0, 0.95, 2.05, (-600, 200))
zz = nt.nodes.new('ShaderNodeMath'); zz.operation = 'SUBTRACT'; zz.location = (-800, 0)
zz.inputs[1].default_value = GZ; nt.links.new(sp.outputs['Z'], zz.inputs[0])
wz = frac_window(zz.outputs[0], 2.8, 1.0, 2.25, (-600, 0))
mull = frac_window(sel.outputs['Result'], 3.0, 1.47, 1.53, (-600, -150))
seam = frac_window(sel.outputs['Result'], 3.0, 0.0, 0.05, (-600, -300))
seamz = frac_window(zz.outputs[0], 2.8, 0.0, 0.05, (-600, -450))
win0 = nt.nodes.new('ShaderNodeMath'); win0.operation = 'MULTIPLY'; win0.location = (-250, 100)
nt.links.new(wx, win0.inputs[0]); nt.links.new(wz, win0.inputs[1])
nm = nt.nodes.new('ShaderNodeMath'); nm.operation = 'SUBTRACT'; nm.location = (-250, -50)
nm.inputs[0].default_value = 1.0; nt.links.new(mull, nm.inputs[1])
win = nt.nodes.new('ShaderNodeMath'); win.operation = 'MULTIPLY'; win.location = (-200, 100)
nt.links.new(win0.outputs[0], win.inputs[0]); nt.links.new(nm.outputs[0], win.inputs[1])
seams = nt.nodes.new('ShaderNodeMath'); seams.operation = 'MAXIMUM'; seams.location = (-250, -250)
nt.links.new(seam, seams.inputs[0]); nt.links.new(seamz, seams.inputs[1])
# only on walls (not roofs)
az = nt.nodes.new('ShaderNodeMath'); az.operation = 'ABSOLUTE'; az.location = (-1000, -400)
nt.links.new(sn.outputs['Z'], az.inputs[0])
wall = nt.nodes.new('ShaderNodeMath'); wall.operation = 'LESS_THAN'; wall.location = (-800, -400)
wall.inputs[1].default_value = 0.5; nt.links.new(az.outputs[0], wall.inputs[0])
winw = nt.nodes.new('ShaderNodeMath'); winw.operation = 'MULTIPLY'; winw.location = (-50, 100)
nt.links.new(win.outputs[0], winw.inputs[0]); nt.links.new(wall.outputs[0], winw.inputs[1])
# per-building tint variation + panel noise
oi = nt.nodes.new('ShaderNodeObjectInfo'); oi.location = (-800, 500)
ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.location = (-600, 500)
ramp.color_ramp.elements[0].color = (0.40, 0.40, 0.39, 1)
ramp.color_ramp.elements[1].color = (0.54, 0.48, 0.42, 1)
e = ramp.color_ramp.elements.new(0.5); e.color = (0.47, 0.49, 0.51, 1)
nt.links.new(oi.outputs['Random'], ramp.inputs[0])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.location = (-600, 700); nz.inputs['Scale'].default_value = 0.4
nt.links.new(geo.outputs['Position'], nz.inputs['Vector'])
dirt = nt.nodes.new('ShaderNodeMix'); dirt.data_type = 'RGBA'; dirt.blend_type = 'MULTIPLY'; dirt.location = (-300, 500)
dirt.inputs['Factor'].default_value = 0.35
nt.links.new(ramp.outputs['Color'], dirt.inputs['A']); nt.links.new(nz.outputs['Color'], dirt.inputs['B'])
sd = nt.nodes.new('ShaderNodeMix'); sd.data_type = 'RGBA'; sd.blend_type = 'MULTIPLY'; sd.location = (-150, 650)
sd.inputs['B'].default_value = (0.6, 0.6, 0.6, 1)
nt.links.new(seams.outputs[0], sd.inputs['Factor']); nt.links.new(dirt.outputs['Result'], sd.inputs['A'])
# window colour: dark glass, some lit warm/cool randomly is NOT wanted (single warm accent) -> dark blue-grey
wc = nt.nodes.new('ShaderNodeMix'); wc.data_type = 'RGBA'; wc.location = (100, 400)
wn = nt.nodes.new('ShaderNodeTexWhiteNoise'); wn.location = (-300, 800); wn.noise_dimensions = '3D'
snap = nt.nodes.new('ShaderNodeVectorMath'); snap.operation = 'SNAP'; snap.location = (-500, 800)
snap.inputs[1].default_value = (3.0, 3.0, 2.8)
nt.links.new(geo.outputs['Position'], snap.inputs[0]); nt.links.new(snap.outputs[0], wn.inputs['Vector'])
wr = nt.nodes.new('ShaderNodeValToRGB'); wr.location = (-100, 800)
wr.color_ramp.elements[0].color = (0.16, 0.18, 0.22, 1)
wr.color_ramp.elements[1].color = (0.42, 0.45, 0.50, 1)
e2 = wr.color_ramp.elements.new(0.85); e2.color = (0.30, 0.33, 0.38, 1)
e3 = wr.color_ramp.elements.new(0.92); e3.color = (0.55, 0.50, 0.44, 1)   # curtains
nt.links.new(wn.outputs['Value'], wr.inputs[0])
nt.links.new(winw.outputs[0], wc.inputs['Factor']); nt.links.new(sd.outputs['Result'], wc.inputs['A'])
nt.links.new(wr.outputs['Color'], wc.inputs['B'])
# snow on roofs
roof = nt.nodes.new('ShaderNodeMath'); roof.operation = 'GREATER_THAN'; roof.location = (-800, -600)
roof.inputs[1].default_value = 0.7; nt.links.new(sn.outputs['Z'], roof.inputs[0])
sc = nt.nodes.new('ShaderNodeMix'); sc.data_type = 'RGBA'; sc.location = (300, 300)
sc.inputs['B'].default_value = (0.78, 0.81, 0.85, 1)
nt.links.new(roof.outputs[0], sc.inputs['Factor']); nt.links.new(wc.outputs['Result'], sc.inputs['A'])
hz, hf = haze_mix(nt, sc.outputs['Result'], (700, 300))
nt.links.new(hz, b.inputs['Base Color'])
rg = nt.nodes.new('ShaderNodeMix'); rg.data_type = 'FLOAT'; rg.location = (700, -100)
rg.inputs['A'].default_value = 0.85; rg.inputs['B'].default_value = 0.08
nt.links.new(winw.outputs[0], rg.inputs['Factor']); nt.links.new(rg.outputs['Result'], b.inputs['Roughness'])
mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.location = (700, -300); mt.inputs[1].default_value = 0.55
nt.links.new(winw.outputs[0], mt.inputs[0]); nt.links.new(mt.outputs[0], b.inputs['Metallic'])
m.use_fake_user = True

# ---------- ground snow with haze ----------
gm = bpy.data.materials['M_Snow']
gnt = gm.node_tree
gb = next(n for n in gnt.nodes if n.type == 'BSDF_PRINCIPLED')
if not any(n.type == 'CAMERA' for n in gnt.nodes):
    src = gb.inputs['Base Color'].links[0].from_socket
    hz, _ = haze_mix(gnt, src, (300, 500), 1600.0)
    gnt.links.new(hz, gb.inputs['Base Color'])

g = boxmesh('GROUND_Snow', (-3000, -400, GZ - 1), (3000, 4000, GZ), gm)
road_m = bpy.data.materials.get('M_Road') or bpy.data.materials.new('M_Road')
road_m.use_nodes = True
rb = next(n for n in road_m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
rb.inputs['Base Color'].default_value = (0.36, 0.37, 0.39, 1); rb.inputs['Roughness'].default_value = 0.75
boxmesh('GROUND_Road', (-3000, 42, GZ), (3000, 54, GZ + 0.02), road_m)

# ---------- panel blocks (microdistricts) ----------
random.seed(2013)
pm = bpy.data.materials['M_PanelBlock']
blocks = []
def place(x, y, length, depth, floors, along_x=True):
    h = floors * 2.8 + 0.6
    if along_x:
        lo, hi = (x - length / 2, y - depth / 2, GZ), (x + length / 2, y + depth / 2, GZ + h)
    else:
        lo, hi = (x - depth / 2, y - length / 2, GZ), (x + depth / 2, y + length / 2, GZ + h)
    o = boxmesh(f'CITY_Block{len(blocks):03d}', lo, hi, pm)
    blocks.append(o)

# near row across the road (5-storey Khrushchyovkas), then deeper 9- and 12-storey rows
y = 260
for row in range(9):
    x = -700 + random.uniform(-40, 40)
    floors_pool = [5, 5, 9] if row < 2 else [5, 9, 9, 12, 16]
    while x < 700:
        L = random.choice([48, 64, 80, 96, 120])
        along = random.random() > 0.25
        place(x + L / 2, y + random.uniform(-10, 10), L, 12.5, random.choice(floors_pool), along)
        x += L + random.uniform(18, 45)
    y += random.uniform(70, 120) * (1 + row * 0.25)
print('blocks', len(blocks), 'last row y', round(y))
