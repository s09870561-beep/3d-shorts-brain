# Meteor reel - core materials. Object coords + box projection, albedo kept 0.03-0.80.
import bpy

def img(name):
    return bpy.data.images[name]

def reset(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
    return m, nt, out

def tex(nt, image, scale, noncolor, loc, coords='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (loc[0] - 500, loc[1])
    mp = nt.nodes.new('ShaderNodeMapping'); mp.location = (loc[0] - 300, loc[1])
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs[coords], mp.inputs['Vector'])
    t = nt.nodes.new('ShaderNodeTexImage'); t.location = loc
    t.image = image; t.projection = 'BOX'; t.projection_blend = 0.25
    if noncolor: t.image.colorspace_settings.name = 'Non-Color'
    nt.links.new(mp.outputs['Vector'], t.inputs['Vector'])
    return t

def maprange(nt, src, lo, hi, loc):
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.location = loc
    mr.inputs['To Min'].default_value = lo; mr.inputs['To Max'].default_value = hi
    nt.links.new(src, mr.inputs['Value'])
    return mr.outputs['Result']

def normal(nt, image, scale, loc, strength=0.6):
    t = tex(nt, image, scale, True, loc)
    nm = nt.nodes.new('ShaderNodeNormalMap'); nm.location = (loc[0] + 300, loc[1])
    nm.inputs['Strength'].default_value = strength
    nt.links.new(t.outputs['Color'], nm.inputs['Color'])
    return nm.outputs['Normal']

def ao_mult(nt, color_socket, loc, dist=0.4, fac=0.35):
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.location = loc
    ao.inputs['Distance'].default_value = dist
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.location = (loc[0] + 200, loc[1]); mx.inputs['Factor'].default_value = fac
    nt.links.new(color_socket, mx.inputs['A'])
    nt.links.new(ao.outputs['AO'], mx.inputs['B'])
    return mx.outputs['Result']

# ---------- classroom wall: oil-painted lower band + whitewash, plaster breakup ----------
m, nt, out = reset('M_ClassWall')
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (600, 0)
nt.links.new(b.outputs[0], out.inputs[0])
d = tex(nt, img('painted_plaster_wall_Diffuse'), 0.5, False, (-600, 300))
r = tex(nt, img('painted_plaster_wall_Rough'), 0.5, True, (-600, 0))
geo = nt.nodes.new('ShaderNodeNewGeometry'); geo.location = (-900, 600)
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location = (-700, 600)
nt.links.new(geo.outputs['Position'], sep.inputs[0])
band = nt.nodes.new('ShaderNodeMath'); band.operation = 'LESS_THAN'; band.location = (-500, 600)
band.inputs[1].default_value = 1.45
nt.links.new(sep.outputs['Z'], band.inputs[0])
line = nt.nodes.new('ShaderNodeMath'); line.operation = 'COMPARE'; line.location = (-500, 750)
line.inputs[1].default_value = 1.46; line.inputs[2].default_value = 0.012
nt.links.new(sep.outputs['Z'], line.inputs[0])
c = nt.nodes.new('ShaderNodeMix'); c.data_type = 'RGBA'; c.location = (-200, 500)
c.inputs['A'].default_value = (0.70, 0.69, 0.63, 1)     # whitewash
c.inputs['B'].default_value = (0.32, 0.45, 0.42, 1)     # Soviet teal oil paint
nt.links.new(band.outputs[0], c.inputs['Factor'])
c2 = nt.nodes.new('ShaderNodeMix'); c2.data_type = 'RGBA'; c2.location = (0, 500)
c2.inputs['B'].default_value = (0.20, 0.27, 0.25, 1)
nt.links.new(line.outputs[0], c2.inputs['Factor']); nt.links.new(c.outputs['Result'], c2.inputs['A'])
ov = nt.nodes.new('ShaderNodeMix'); ov.data_type = 'RGBA'; ov.blend_type = 'OVERLAY'; ov.location = (200, 400)
ov.inputs['Factor'].default_value = 0.35
nt.links.new(c2.outputs['Result'], ov.inputs['A']); nt.links.new(d.outputs['Color'], ov.inputs['B'])
nt.links.new(ao_mult(nt, ov.outputs['Result'], (300, 650)), b.inputs['Base Color'])
rr = maprange(nt, r.outputs['Color'], 0.62, 0.92, (-200, 0))
rmix = nt.nodes.new('ShaderNodeMix'); rmix.location = (200, 0)
rmix.inputs['B'].default_value = 0.42
nt.links.new(band.outputs[0], rmix.inputs['Factor']); nt.links.new(rr, rmix.inputs['A'])
nt.links.new(rmix.outputs['Result'], b.inputs['Roughness'])
nt.links.new(normal(nt, img('painted_plaster_wall_nor_gl'), 0.5, (-600, -300), 0.5), b.inputs['Normal'])

# ---------- floor: painted (red-brown) planks ----------
m, nt, out = reset('M_ClassFloor')
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (600, 0)
nt.links.new(b.outputs[0], out.inputs[0])
d = tex(nt, img('wood_planks_Diffuse'), 1 / 1.5, False, (-600, 300))
r = tex(nt, img('wood_planks_Rough'), 1 / 1.5, True, (-600, 0))
tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'; tint.location = (0, 300)
tint.inputs['Factor'].default_value = 0.55; tint.inputs['B'].default_value = (0.62, 0.36, 0.26, 1)
nt.links.new(d.outputs['Color'], tint.inputs['A'])
nt.links.new(ao_mult(nt, tint.outputs['Result'], (200, 400), 0.35, 0.4), b.inputs['Base Color'])
nt.links.new(maprange(nt, r.outputs['Color'], 0.40, 0.78, (0, 0)), b.inputs['Roughness'])
nt.links.new(normal(nt, img('wood_planks_nor_gl'), 1 / 1.5, (-600, -300), 0.5), b.inputs['Normal'])

# ---------- exterior facade: pale ochre lime render ----------
m, nt, out = reset('M_Facade')
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (600, 0)
nt.links.new(b.outputs[0], out.inputs[0])
d = tex(nt, img('painted_plaster_wall_Diffuse'), 0.5, False, (-600, 300))
r = tex(nt, img('painted_plaster_wall_Rough'), 0.5, True, (-600, 0))
mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.location = (0, 300)
mul.inputs['Factor'].default_value = 0.8; mul.inputs['B'].default_value = (0.86, 0.70, 0.55, 1)
nt.links.new(d.outputs['Color'], mul.inputs['A'])
nt.links.new(mul.outputs['Result'], b.inputs['Base Color'])
nt.links.new(maprange(nt, r.outputs['Color'], 0.70, 0.95, (0, 0)), b.inputs['Roughness'])
nt.links.new(normal(nt, img('painted_plaster_wall_nor_gl'), 0.5, (-600, -300), 0.7), b.inputs['Normal'])

# ---------- snow ----------
m, nt, out = reset('M_Snow')
b = nt.nodes.new('ShaderNodeBsdfPrincipled'); b.location = (600, 0)
nt.links.new(b.outputs[0], out.inputs[0])
d = tex(nt, img('snow_02_Diffuse'), 0.5, False, (-600, 300))
r = tex(nt, img('snow_02_Rough'), 0.5, True, (-600, 0))
cl = nt.nodes.new('ShaderNodeMix'); cl.data_type = 'RGBA'; cl.blend_type = 'MULTIPLY'; cl.location = (0, 300)
cl.inputs['Factor'].default_value = 1.0; cl.inputs['B'].default_value = (0.86, 0.90, 0.95, 1)
nt.links.new(d.outputs['Color'], cl.inputs['A'])
nt.links.new(cl.outputs['Result'], b.inputs['Base Color'])
nt.links.new(maprange(nt, r.outputs['Color'], 0.55, 0.9, (0, 0)), b.inputs['Roughness'])
b.inputs['Subsurface Weight'].default_value = 0.15
b.inputs['Subsurface Radius'].default_value = (0.5, 0.7, 1.0)
nt.links.new(normal(nt, img('snow_02_nor_gl'), 0.5, (-600, -300), 0.6), b.inputs['Normal'])

# ---------- glass: transparent + fresnel gloss, frost creeping from pane edges, dust smudges ----------
m, nt, out = reset('M_Glass')
m.use_backface_culling = False
tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (-1200, 0)
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location = (-1000, 0)
nt.links.new(tc.outputs['Generated'], sep.inputs[0])
def edge(axis_out, loc):
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.location = loc
    inv.inputs[0].default_value = 1.0; nt.links.new(axis_out, inv.inputs[1])
    mn = nt.nodes.new('ShaderNodeMath'); mn.operation = 'MINIMUM'; mn.location = (loc[0] + 150, loc[1])
    nt.links.new(axis_out, mn.inputs[0]); nt.links.new(inv.outputs[0], mn.inputs[1])
    return mn.outputs[0]
ex = edge(sep.outputs['X'], (-800, 100)); ez = edge(sep.outputs['Z'], (-800, -100))
emin = nt.nodes.new('ShaderNodeMath'); emin.operation = 'MINIMUM'; emin.location = (-500, 0)
nt.links.new(ex, emin.inputs[0]); nt.links.new(ez, emin.inputs[1])
nz = nt.nodes.new('ShaderNodeTexNoise'); nz.location = (-800, -350)
nz.inputs['Scale'].default_value = 9.0; nz.inputs['Detail'].default_value = 4.0; nz.inputs['Roughness'].default_value = 0.65
nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY_ADD'; add.location = (-350, 0)
add.inputs[1].default_value = 0.05    # noise pushes frost line in/out
nt.links.new(nz.outputs['Fac'], add.inputs[0]); nt.links.new(emin.outputs[0], add.inputs[2])
frost = nt.nodes.new('ShaderNodeMapRange'); frost.location = (-150, 0)
frost.inputs['From Min'].default_value = 0.035; frost.inputs['From Max'].default_value = 0.075
frost.inputs['To Min'].default_value = 0.7; frost.inputs['To Max'].default_value = 0.0
nt.links.new(add.outputs[0], frost.inputs['Value'])
# smudges -> gloss roughness
sm = nt.nodes.new('ShaderNodeTexNoise'); sm.location = (-500, -500)
sm.inputs['Scale'].default_value = 3.0; sm.inputs['Detail'].default_value = 6.0
nt.links.new(tc.outputs['Object'], sm.inputs['Vector'])
smr = nt.nodes.new('ShaderNodeMapRange'); smr.location = (-300, -500)
smr.inputs['From Min'].default_value = 0.45; smr.inputs['From Max'].default_value = 0.7
smr.inputs['To Min'].default_value = 0.02; smr.inputs['To Max'].default_value = 0.25
nt.links.new(sm.outputs['Fac'], smr.inputs['Value'])
tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.location = (100, 200)
tr.inputs['Color'].default_value = (0.93, 0.96, 0.95, 1)   # faint green tint of old glass
gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.location = (100, 0)
nt.links.new(smr.outputs['Result'], gl.inputs['Roughness'])
lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.location = (100, 400); lw.inputs['Blend'].default_value = 0.12
mx = nt.nodes.new('ShaderNodeMixShader'); mx.location = (350, 100)
nt.links.new(lw.outputs['Fresnel'], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
fb = nt.nodes.new('ShaderNodeBsdfPrincipled'); fb.location = (350, -250)
fb.inputs['Base Color'].default_value = (0.78, 0.82, 0.86, 1); fb.inputs['Roughness'].default_value = 0.55
fb.inputs['Subsurface Weight'].default_value = 0.0
fm = nt.nodes.new('ShaderNodeMixShader'); fm.location = (650, 0)
nt.links.new(frost.outputs['Result'], fm.inputs[0]); nt.links.new(mx.outputs[0], fm.inputs[1]); nt.links.new(fb.outputs[0], fm.inputs[2])
nt.links.new(fm.outputs[0], out.inputs[0])
m.surface_render_method = 'DITHERED'
print('materials ok')
