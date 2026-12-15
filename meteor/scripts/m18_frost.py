# Meteor reel - real window frost: grows from the bottom corners, crystalline veins (Voronoi cell edges),
# ragged growth front, translucent. Replaces the uniform cotton band on M_Glass.
import bpy
D = bpy.data
m = D.materials['M_Glass']; nt = m.node_tree; N, L = nt.nodes, nt.links
for n in [n for n in N if n.name.startswith('FR_')]: N.remove(n)
mix = N['Mix Shader.001']

def node(t, name, **kw):
    n = N.new(t); n.name = 'FR_' + name
    for k, v in kw.items(): setattr(n, k, v)
    return n
def math(op, a=None, b=None, name='m', clamp=False):
    n = node('ShaderNodeMath', name, operation=op); n.use_clamp = clamp
    for i, x in enumerate((a, b)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: L.new(x, n.inputs[i])
    return n.outputs[0]

tc = N['Texture Coordinate']
sep = node('ShaderNodeSeparateXYZ', 'sep'); L.new(tc.outputs['Generated'], sep.inputs[0])
x, z = sep.outputs['X'], sep.outputs['Z']
# distance (in pane-fraction units) to each bottom corner, z stretched so the growth is wider than tall
z2 = math('MULTIPLY', z, 1.35, 'z2')
def corner(cx):
    dx = math('SUBTRACT', x, cx, 'dx'); dx2 = math('MULTIPLY', dx, dx, 'dx2')
    dz2 = math('MULTIPLY', z2, z2, 'dz2')
    return math('SQRT', math('ADD', dx2, dz2, 'r2'), None, 'r')
cd = math('MINIMUM', corner(0.0), corner(1.0), 'cd')
base_c = math('SUBTRACT', 1.0, math('DIVIDE', cd, 0.42, 'cdn'), 'basec')            # 1 at corner -> 0 at r=.42
base_b = math('SUBTRACT', 1.0, math('DIVIDE', z, 0.10, 'zn'), 'baseb')             # thin bottom band
# thin rim along the other edges (frost creeps along the putty line)
ex = math('MINIMUM', x, math('SUBTRACT', 1.0, x, 'ix'), 'ex')
ez = math('MINIMUM', ex, math('SUBTRACT', 1.0, z, 'iz'), 'ez')
base_r = math('MULTIPLY', math('SUBTRACT', 1.0, math('DIVIDE', ez, 0.025, 'en'), 'r0'), 0.55, 'baser')
base = math('MAXIMUM', math('MAXIMUM', base_c, base_b, 'b1'), base_r, 'base')
# ragged growth front
nz = node('ShaderNodeTexNoise', 'noise'); nz.inputs['Scale'].default_value = 7.0; nz.inputs['Detail'].default_value = 8
nz.inputs['Roughness'].default_value = 0.7
L.new(tc.outputs['Object'], nz.inputs['Vector'])
grow = math('MULTIPLY_ADD', nz.outputs['Fac'], 0.55, 'grow')
L.new(base, grow.node.inputs[2])
front = math('MULTIPLY', math('SUBTRACT', grow, 0.60, 'g0'), 3.0, 'front', clamp=True)
# crystal veins: Voronoi distance-to-edge at two scales (feathers + fine needles)
warp = node('ShaderNodeTexNoise', 'warp'); warp.inputs['Scale'].default_value = 22.0; warp.inputs['Detail'].default_value = 3
L.new(tc.outputs['Object'], warp.inputs['Vector'])
stretch = node('ShaderNodeVectorMath', 'stretch', operation='MULTIPLY'); stretch.inputs[1].default_value = (1.0, 1.0, 0.45)
L.new(tc.outputs['Object'], stretch.inputs[0])
wadd = node('ShaderNodeVectorMath', 'wadd', operation='MULTIPLY_ADD'); wadd.inputs[1].default_value = (0.035, 0.035, 0.035)
L.new(warp.outputs['Color'], wadd.inputs[0]); L.new(stretch.outputs[0], wadd.inputs[2])
def veins(scale, w):
    v = node('ShaderNodeTexVoronoi', f'vor{scale}'); v.feature = 'DISTANCE_TO_EDGE'
    v.inputs['Scale'].default_value = scale; v.inputs['Randomness'].default_value = 1.0
    L.new(wadd.outputs[0], v.inputs['Vector'])
    return math('SUBTRACT', 1.0, math('DIVIDE', v.outputs['Distance'], w, f'vd{scale}'), f'vl{scale}', clamp=True)
vein = math('MAXIMUM', veins(30.0, 0.16), math('MULTIPLY', veins(110.0, 0.22), 0.7, 'vf'), 'vein')
crys = math('ADD', 0.10, math('MULTIPLY', vein, 0.90, 'vw'), 'crys')
fac = math('MULTIPLY', math('MULTIPLY', front, crys, 'fc'), 0.85, 'fac', clamp=True)
L.new(fac, mix.inputs['Factor'])
# frost look: bright, rough, a touch of blue, not opaque cotton
pb = N['Principled BSDF']
pb.inputs['Base Color'].default_value = (0.78, 0.81, 0.84, 1); pb.inputs['Roughness'].default_value = 0.42
pb.inputs['Transmission Weight'].default_value = 0.35
print('frost ok')
