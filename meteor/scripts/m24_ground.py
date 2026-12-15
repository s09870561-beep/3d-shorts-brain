# Meteor reel - outdoor ground: bright, non-tiling snow (GROUND_Snow) + slushy road with tyre ruts (GROUND_Road).
# M_Snow stays on the facade parts; the ground gets its own procedural material (no image tile = no repeat).
import bpy
D = bpy.data
HAZE = (0.66, 0.70, 0.76, 1)

def nn(nt, t, x, y, **kw):
    n = nt.nodes.new(t); n.location = (x, y)
    for k, v in kw.items(): setattr(n, k, v)
    return n

def fresh(name):
    m = D.materials.get(name) or D.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    return m, nt

def distance_haze(nt, col_socket, x, y, dist=1100.0):
    """mix a colour towards the city haze colour with camera distance (same curve as the panel blocks)"""
    L = nt.links
    cam = nn(nt, 'ShaderNodeCameraData', x, y - 200)
    dv = nn(nt, 'ShaderNodeMath', x + 180, y - 200, operation='DIVIDE'); dv.inputs[1].default_value = -dist
    L.new(cam.outputs['View Distance'], dv.inputs[0])
    ex = nn(nt, 'ShaderNodeMath', x + 360, y - 200, operation='EXPONENT'); L.new(dv.outputs[0], ex.inputs[0])
    f = nn(nt, 'ShaderNodeMath', x + 540, y - 200, operation='SUBTRACT'); f.inputs[0].default_value = 0.92
    L.new(ex.outputs[0], f.inputs[1])
    cl = nn(nt, 'ShaderNodeClamp', x + 720, y - 200); L.new(f.outputs[0], cl.inputs[0])
    mx = nn(nt, 'ShaderNodeMix', x + 900, y, data_type='RGBA'); mx.inputs['B'].default_value = HAZE
    L.new(cl.outputs[0], mx.inputs['Factor']); L.new(col_socket, mx.inputs['A'])
    return mx.outputs['Result']

# ---------------- snow ----------------
m, nt = fresh('M_SnowGround'); N, L = nt.nodes, nt.links
out = nn(nt, 'ShaderNodeOutputMaterial', 1900, 0)
bs = nn(nt, 'ShaderNodeBsdfPrincipled', 1600, 0); L.new(bs.outputs[0], out.inputs[0])
tc = nn(nt, 'ShaderNodeTexCoord', -1200, 0)
# large drifts (tens of metres) + medium mottling + fine grain, all world-space -> nothing repeats
big = nn(nt, 'ShaderNodeTexNoise', -900, 300); big.inputs['Scale'].default_value = 0.018
big.inputs['Detail'].default_value = 4; big.inputs['Roughness'].default_value = 0.55
mid = nn(nt, 'ShaderNodeTexNoise', -900, 0); mid.inputs['Scale'].default_value = 0.22
mid.inputs['Detail'].default_value = 6; mid.inputs['Roughness'].default_value = 0.6
fine = nn(nt, 'ShaderNodeTexNoise', -900, -300); fine.inputs['Scale'].default_value = 3.5
fine.inputs['Detail'].default_value = 3
for t in (big, mid, fine): L.new(tc.outputs['Object'], t.inputs['Vector'])
# albedo: blue-white snow with slightly greyer, trodden patches
cr = nn(nt, 'ShaderNodeValToRGB', -600, 300)
cr.color_ramp.elements[0].position = 0.35; cr.color_ramp.elements[0].color = (0.60, 0.63, 0.67, 1)
cr.color_ramp.elements[1].position = 0.62; cr.color_ramp.elements[1].color = (0.79, 0.80, 0.82, 1)
L.new(big.outputs['Fac'], cr.inputs[0])
mm = nn(nt, 'ShaderNodeMix', -300, 250, data_type='RGBA', blend_type='MULTIPLY'); mm.inputs['Factor'].default_value = 0.12
L.new(cr.outputs['Color'], mm.inputs['A'])
mr = nn(nt, 'ShaderNodeMapRange', -600, 0); mr.inputs['From Min'].default_value = 0.35; mr.inputs['From Max'].default_value = 0.65
mr.inputs['To Min'].default_value = 0.88; mr.inputs['To Max'].default_value = 1.0
L.new(mid.outputs['Fac'], mr.inputs['Value'])
L.new(mr.outputs[0], mm.inputs['B'])
col = distance_haze(nt, mm.outputs['Result'], 0, 250)
L.new(col, bs.inputs['Base Color'])
# roughness: wind-packed crust vs powder, plus a sparkle layer (tiny voronoi cells go glossy)
rr = nn(nt, 'ShaderNodeMapRange', -300, -150); rr.inputs['To Min'].default_value = 0.58; rr.inputs['To Max'].default_value = 0.86
L.new(mid.outputs['Fac'], rr.inputs['Value'])
vo = nn(nt, 'ShaderNodeTexVoronoi', -900, -600); vo.inputs['Scale'].default_value = 60
L.new(tc.outputs['Object'], vo.inputs['Vector'])
sp = nn(nt, 'ShaderNodeMapRange', -600, -600); sp.inputs['From Min'].default_value = 0.93; sp.inputs['From Max'].default_value = 0.99
sp.inputs['To Min'].default_value = 0.0; sp.inputs['To Max'].default_value = 1.0
L.new(vo.outputs['Color'], sp.inputs['Value'])   # random cell colour -> ~5% of cells sparkle
spm = nn(nt, 'ShaderNodeMix', 0, -300, data_type='FLOAT'); spm.inputs['B'].default_value = 0.18
L.new(sp.outputs[0], spm.inputs['Factor']); L.new(rr.outputs[0], spm.inputs['A'])
L.new(spm.outputs[0], bs.inputs['Roughness'])
bs.inputs['Specular IOR Level'].default_value = 0.45
# soft sastrugi relief: drift-scale + fine grain bump
b1 = nn(nt, 'ShaderNodeBump', 1200, -400); b1.inputs['Strength'].default_value = 0.35; b1.inputs['Distance'].default_value = 0.4
L.new(mid.outputs['Fac'], b1.inputs['Height'])
b2 = nn(nt, 'ShaderNodeBump', 1400, -400); b2.inputs['Strength'].default_value = 0.15; b2.inputs['Distance'].default_value = 0.02
L.new(fine.outputs['Fac'], b2.inputs['Height']); L.new(b1.outputs['Normal'], b2.inputs['Normal'])
L.new(b2.outputs['Normal'], bs.inputs['Normal'])
# subtle subsurface so lit snow isn't chalky
bs.inputs['Subsurface Weight'].default_value = 0.08
bs.inputs['Subsurface Radius'].default_value = (0.4, 0.6, 1.0)
g = D.objects['GROUND_Snow']; g.data.materials.clear(); g.data.materials.append(m)

# ---------------- road: grey slush with two tyre-rut bands per lane ----------------
m, nt = fresh('M_RoadSlush'); L = nt.links
out = nn(nt, 'ShaderNodeOutputMaterial', 1900, 0)
bs = nn(nt, 'ShaderNodeBsdfPrincipled', 1600, 0); L.new(bs.outputs[0], out.inputs[0])
tc = nn(nt, 'ShaderNodeTexCoord', -1400, 0)
sep = nn(nt, 'ShaderNodeSeparateXYZ', -1200, 0)
yc = nn(nt, 'ShaderNodeVectorMath', -1300, 100, operation='SUBTRACT'); yc.inputs[1].default_value = (0, 48.0, 0)
L.new(tc.outputs['Object'], yc.inputs[0]); L.new(yc.outputs[0], sep.inputs[0])
# ruts: road mesh spans y 42..54 -> centred on 48 -> 4 rut bands at |y| ~1.6 / 4.4 (two lanes each way)
ay = nn(nt, 'ShaderNodeMath', -1000, 0, operation='ABSOLUTE'); L.new(sep.outputs['Y'], ay.inputs[0])
# wobble the ruts along X so they aren't ruler-straight
wn = nn(nt, 'ShaderNodeTexNoise', -1200, -300); wn.inputs['Scale'].default_value = 0.03; L.new(tc.outputs['Object'], wn.inputs['Vector'])
wo = nn(nt, 'ShaderNodeMath', -1000, -300, operation='MULTIPLY_ADD'); wo.inputs[1].default_value = 0.6; wo.inputs[2].default_value = -0.3
L.new(wn.outputs['Fac'], wo.inputs[0])
ayw = nn(nt, 'ShaderNodeMath', -800, 0, operation='ADD'); L.new(ay.outputs[0], ayw.inputs[0]); L.new(wo.outputs[0], ayw.inputs[1])
def rut(c, x, y):
    d = nn(nt, 'ShaderNodeMath', x, y, operation='SUBTRACT'); d.inputs[1].default_value = c; L.new(ayw.outputs[0], d.inputs[0])
    a = nn(nt, 'ShaderNodeMath', x + 160, y, operation='ABSOLUTE'); L.new(d.outputs[0], a.inputs[0])
    s = nn(nt, 'ShaderNodeMapRange', x + 320, y); s.inputs['From Min'].default_value = 0.55; s.inputs['From Max'].default_value = 0.15
    L.new(a.outputs[0], s.inputs['Value'])
    return s.outputs[0]
r1 = rut(1.6, -600, 200); r2 = rut(4.4, -600, -100)
rm = nn(nt, 'ShaderNodeMath', -100, 100, operation='MAXIMUM'); L.new(r1, rm.inputs[0]); L.new(r2, rm.inputs[1])
# streaky slush noise, stretched along X (direction of travel)
sm = nn(nt, 'ShaderNodeMapping', -1000, -600); sm.inputs['Scale'].default_value = (0.08, 1.0, 1.0)
L.new(tc.outputs['Object'], sm.inputs['Vector'])
sn = nn(nt, 'ShaderNodeTexNoise', -800, -600); sn.inputs['Scale'].default_value = 1.2; sn.inputs['Detail'].default_value = 8
L.new(sm.outputs[0], sn.inputs['Vector'])
ruts = nn(nt, 'ShaderNodeMath', 100, 0, operation='MULTIPLY'); L.new(rm.outputs[0], ruts.inputs[0])
sn2 = nn(nt, 'ShaderNodeMapRange', -500, -600); sn2.inputs['To Min'].default_value = 0.55; L.new(sn.outputs['Fac'], sn2.inputs['Value'])
L.new(sn2.outputs[0], ruts.inputs[1])
cr = nn(nt, 'ShaderNodeValToRGB', 300, 150)
cr.color_ramp.elements[0].color = (0.56, 0.58, 0.61, 1)    # packed grey snow
cr.color_ramp.elements[1].color = (0.11, 0.10, 0.10, 1)    # wet dark asphalt in the ruts
L.new(ruts.outputs[0], cr.inputs[0])
col = distance_haze(nt, cr.outputs['Color'], 500, 150)
L.new(col, bs.inputs['Base Color'])
ro = nn(nt, 'ShaderNodeMapRange', 600, -200); ro.inputs['To Min'].default_value = 0.75; ro.inputs['To Max'].default_value = 0.35
L.new(ruts.outputs[0], ro.inputs['Value']); L.new(ro.outputs[0], bs.inputs['Roughness'])
bp = nn(nt, 'ShaderNodeBump', 1300, -400); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.05
L.new(sn.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], bs.inputs['Normal'])
r = D.objects['GROUND_Road']; r.data.materials.clear(); r.data.materials.append(m)
print('ground ok')
