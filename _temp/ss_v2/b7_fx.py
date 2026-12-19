"""Snow sniper FX kit (static objects; the shot handler animates them).
BREATH_ROOT + BREATH_0..4 : volume puffs (custom props dens, seed) -- also reused for the muzzle snow PLUME_0..5
MUZZLE_FLASH (+ light), GLINT_E / GLINT_S (camera-facing star sprites), DUST (diamond dust in the air)
"""
import bpy, bmesh, math
from mathutils import Vector

C = {c.name: c for c in bpy.data.collections}
FX = C['05_FX']


def link(ob, col=FX):
    if not ob.users_collection:
        col.objects.link(ob)
    return ob


def ico(name, r=1.0, sub=3):
    me = bpy.data.meshes.get(name) or bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=sub, radius=r)
    bm.to_mesh(me)
    bm.free()
    return me


def volume_mat(name, color=(0.92, 0.93, 0.94), aniso=0.45, scale=2.6, glow=0.0):
    m = bpy.data.materials.get(name)
    if m:
        bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    pv = nt.nodes.new('ShaderNodeVolumePrincipled')
    pv.inputs['Color'].default_value = (*color, 1)
    pv.inputs['Anisotropy'].default_value = aniso
    tc = nt.nodes.new('ShaderNodeTexCoord')
    # object colour carries the animation: R = density / 10, G,B = noise drift, alpha = seed
    oi = nt.nodes.new('ShaderNodeObjectInfo')
    sepc = nt.nodes.new('ShaderNodeSeparateColor')
    nt.links.new(oi.outputs['Color'], sepc.inputs[0])
    sv = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(sepc.outputs[1], sv.inputs[0])
    nt.links.new(sepc.outputs[2], sv.inputs[1])
    nt.links.new(oi.outputs['Alpha'], sv.inputs[2])
    sv10 = nt.nodes.new('ShaderNodeVectorMath'); sv10.operation = 'SCALE'; sv10.inputs['Scale'].default_value = 10.0
    nt.links.new(sv.outputs[0], sv10.inputs[0])
    add = nt.nodes.new('ShaderNodeVectorMath'); add.operation = 'ADD'
    nt.links.new(tc.outputs['Object'], add.inputs[0])
    nt.links.new(sv10.outputs[0], add.inputs[1])
    d10 = nt.nodes.new('ShaderNodeMath'); d10.operation = 'MULTIPLY'; d10.inputs[1].default_value = 100.0
    nt.links.new(sepc.outputs[0], d10.inputs[0])
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = 8.0
    nz.inputs['Roughness'].default_value = 0.62
    nt.links.new(add.outputs[0], nz.inputs['Vector'])
    # spherical falloff
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    nt.links.new(tc.outputs['Object'], ln.inputs[0])
    fall = nt.nodes.new('ShaderNodeMapRange')
    fall.inputs['From Min'].default_value = 1.0
    fall.inputs['From Max'].default_value = 0.25
    nt.links.new(ln.outputs['Value'], fall.inputs['Value'])
    # shape = clamp(falloff + (noise - 0.5) * 1.3 - 0.25): a solid core, edges broken into wisps
    sub = nt.nodes.new('ShaderNodeMath'); sub.operation = 'MULTIPLY_ADD'
    nt.links.new(nz.outputs[0], sub.inputs[0])
    sub.inputs[1].default_value = 1.3
    sub.inputs[2].default_value = -0.65 - 0.25
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'ADD'; mul.name = 'SHAPE'; mul.use_clamp = True
    nt.links.new(sub.outputs[0], mul.inputs[0])
    nt.links.new(fall.outputs['Result'], mul.inputs[1])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; mul2.use_clamp = False
    nt.links.new(mul.outputs[0], mul2.inputs[0])
    nt.links.new(d10.outputs[0], mul2.inputs[1])
    mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0.0
    nt.links.new(mul2.outputs[0], mx.inputs[0])
    nt.links.new(mx.outputs[0], pv.inputs['Density'])
    # warm in-scatter from the low 3000 K sun (EEVEE's volume sun scatter alone read grey-blue):
    # emission ~ density, gold, so the cloud is the brightest thing in frame as the shot table asks
    em = nt.nodes.new('ShaderNodeMath'); em.operation = 'MULTIPLY'; em.name = 'GLOW'
    em.inputs[1].default_value = glow
    nt.links.new(mx.outputs[0], em.inputs[0])
    nt.links.new(em.outputs[0], pv.inputs['Emission Strength'])
    pv.inputs['Emission Color'].default_value = (1.0, 0.70, 0.42, 1)
    nt.links.new(pv.outputs['Volume'], out.inputs['Volume'])
    return m


breath_mat = volume_mat('MAT_BREATH', color=(0.93, 0.94, 0.95), aniso=0.5, scale=3.2, glow=0.25)   # wispy: finer noise, deeper cut
plume_mat = volume_mat('MAT_PLUME', color=(0.90, 0.92, 0.95), aniso=0.3, scale=3.4, glow=0.05)
# the blast plume reads as round balls with the breath's noise: deeper, distorted noise so its edges tear into wisps
for n_ in plume_mat.node_tree.nodes:
    if n_.type == 'MATH' and n_.operation == 'MULTIPLY_ADD':
        n_.inputs[1].default_value = 2.1
        n_.inputs[2].default_value = -1.05 - 0.30
    if n_.type == 'TEX_NOISE':
        n_.inputs['Scale'].default_value = 2.6
        n_.inputs['Distortion'].default_value = 0.7
me_ico = ico('FX_ICO', 1.0, 3)
root = bpy.data.objects.get('BREATH_ROOT') or link(bpy.data.objects.new('BREATH_ROOT', None))
for i in range(5):
    n = 'BREATH_%d' % i
    ob = bpy.data.objects.get(n) or link(bpy.data.objects.new(n, me_ico))
    ob.parent = root
    ob['dens'] = 0.0
    ob['seed'] = Vector((i * 3.7, i * 1.3, i * 5.1))
    ob.data.materials.clear()
    ob.data.materials.append(breath_mat)
    ob.display_type = 'WIRE'
    ob.visible_shadow = True
for i in range(6):
    n = 'PLUME_%d' % i
    ob = bpy.data.objects.get(n) or link(bpy.data.objects.new(n, ico('FX_ICO_P%d' % i, 1.0, 3)))
    ob['dens'] = 0.0
    ob['seed'] = Vector((i * 2.1, i * 4.4, i * 0.9))
    ob.data.materials.clear()
    ob.data.materials.append(plume_mat)
    ob.display_type = 'WIRE'
    ob.location = (0, 0, -100)

# muzzle flash: 5-point star of stretched cones + point light
fm = bpy.data.materials.get('MAT_FLASH') or bpy.data.materials.new('MAT_FLASH')
fm.use_nodes = True
fnt = fm.node_tree
for n in list(fnt.nodes):
    fnt.nodes.remove(n)
fo = fnt.nodes.new('ShaderNodeOutputMaterial')
em = fnt.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value = (1.0, 0.62, 0.25, 1)
em.inputs['Strength'].default_value = 14.0     # 60 clipped to white; 14 keeps the gold
lw = fnt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
mixs = fnt.nodes.new('ShaderNodeMixShader')
tr = fnt.nodes.new('ShaderNodeBsdfTransparent')
fnt.links.new(lw.outputs['Facing'], mixs.inputs[0])
fnt.links.new(em.outputs[0], mixs.inputs[1])
fnt.links.new(tr.outputs[0], mixs.inputs[2])
fnt.links.new(mixs.outputs[0], fo.inputs['Surface'])
fme = bpy.data.meshes.get('MUZZLE_FLASH') or bpy.data.meshes.new('MUZZLE_FLASH')
bm = bmesh.new()
for k in range(5):
    a = 2 * math.pi * k / 5
    geo = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=0.035, radius2=0.0, depth=0.16)
    d = Vector((math.cos(a) * 0.7, 0.35, math.sin(a) * 0.7)).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d)
    bmesh.ops.rotate(bm, verts=geo['verts'], cent=(0, 0, 0), matrix=q.to_matrix())
    bmesh.ops.translate(bm, verts=geo['verts'], vec=d * 0.08)
geo = bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.06, radius2=0.0, depth=0.45)
q = Vector((0, 0, 1)).rotation_difference(Vector((0, 1, 0)))
bmesh.ops.rotate(bm, verts=geo['verts'], cent=(0, 0, 0), matrix=q.to_matrix())
bmesh.ops.translate(bm, verts=geo['verts'], vec=Vector((0, 0.22, 0)))
bm.to_mesh(fme)
bm.free()
fme.materials.clear()
fme.materials.append(fm)
flash = bpy.data.objects.get('MUZZLE_FLASH') or link(bpy.data.objects.new('MUZZLE_FLASH', fme))
flash.visible_shadow = False
lt = bpy.data.objects.get('FLASH_LIGHT')
if lt is None:
    ld = bpy.data.lights.new('FLASH_LIGHT', 'POINT')
    lt = link(bpy.data.objects.new('FLASH_LIGHT', ld), C['06_Lights'])
lt.data.color = (1.0, 0.6, 0.3)
lt.data.energy = 0.0
lt.data.shadow_soft_size = 0.05
lt.parent = flash
flash.hide_render = True

# glint sprite: camera-facing plane with a 4-point star (procedural)
if bpy.data.materials.get('MAT_GLINT'):
    bpy.data.materials.remove(bpy.data.materials['MAT_GLINT'])
gm = bpy.data.materials.new('MAT_GLINT')
gm.use_nodes = True
g = gm.node_tree
for n in list(g.nodes):
    g.nodes.remove(n)
go = g.nodes.new('ShaderNodeOutputMaterial')
tc = g.nodes.new('ShaderNodeTexCoord')
sep = g.nodes.new('ShaderNodeSeparateXYZ')
g.links.new(tc.outputs['Generated'], sep.inputs[0])
def node_math(op, a=None, b=None):
    n = g.nodes.new('ShaderNodeMath'); n.operation = op
    if a is not None:
        if isinstance(a, (int, float)):
            n.inputs[0].default_value = a
        else:
            g.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, (int, float)):
            n.inputs[1].default_value = b
        else:
            g.links.new(b, n.inputs[1])
    return n
# centred coords u,v in [-1,1]
u = node_math('MULTIPLY_ADD', sep.outputs['X']); u.inputs[1].default_value = 2.0; u.inputs[2].default_value = -1.0
v = node_math('MULTIPLY_ADD', sep.outputs['Y']); v.inputs[1].default_value = 2.0; v.inputs[2].default_value = -1.0
au = node_math('ABSOLUTE', u.outputs[0]); av = node_math('ABSOLUTE', v.outputs[0])
# rays: exp(-|v|*k) * (1-|u|) and vice versa; core: exp(-(u^2+v^2)*k)
r1 = node_math('MULTIPLY', av.outputs[0], -60.0); e1 = node_math('EXPONENT', r1.outputs[0])
f1 = node_math('SUBTRACT', 1.0, au.outputs[0]); f1b = node_math('POWER', f1.outputs[0], 2.0)
ray1 = node_math('MULTIPLY', e1.outputs[0], f1b.outputs[0])
r2 = node_math('MULTIPLY', au.outputs[0], -60.0); e2 = node_math('EXPONENT', r2.outputs[0])
f2 = node_math('SUBTRACT', 1.0, av.outputs[0]); f2b = node_math('POWER', f2.outputs[0], 2.0)
ray2 = node_math('MULTIPLY', e2.outputs[0], f2b.outputs[0])
uu = node_math('MULTIPLY', u.outputs[0], u.outputs[0]); vv = node_math('MULTIPLY', v.outputs[0], v.outputs[0])
rr = node_math('ADD', uu.outputs[0], vv.outputs[0]); rc = node_math('MULTIPLY', rr.outputs[0], -40.0)
core = node_math('EXPONENT', rc.outputs[0])
halo = node_math('MULTIPLY', rr.outputs[0], -4.0); halo2 = node_math('EXPONENT', halo.outputs[0])
halo3 = node_math('MULTIPLY', halo2.outputs[0], 0.18)
s1 = node_math('ADD', ray1.outputs[0], ray2.outputs[0])
s2 = node_math('ADD', s1.outputs[0], core.outputs[0])
s3 = node_math('ADD', s2.outputs[0], halo3.outputs[0])
oinf = g.nodes.new('ShaderNodeObjectInfo')
gsep = g.nodes.new('ShaderNodeSeparateColor')
g.links.new(oinf.outputs['Color'], gsep.inputs[0])
g50 = node_math('MULTIPLY', gsep.outputs[0], 50.0)
s4 = node_math('MULTIPLY', s3.outputs[0], g50.outputs[0])
em = g.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (1.0, 0.86, 0.62, 1)
g.links.new(s4.outputs[0], em.inputs['Strength'])
tr = g.nodes.new('ShaderNodeBsdfTransparent')
ad = g.nodes.new('ShaderNodeAddShader')
g.links.new(em.outputs[0], ad.inputs[0]); g.links.new(tr.outputs[0], ad.inputs[1])
g.links.new(ad.outputs[0], go.inputs['Surface'])
try:
    gm.surface_render_method = 'BLENDED'
except Exception:
    pass
pme = bpy.data.meshes.get('GLINT_PLANE') or bpy.data.meshes.new('GLINT_PLANE')
bm = bmesh.new()
bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
bm.to_mesh(pme)
bm.free()
uvl = pme.uv_layers.new() if not pme.uv_layers else pme.uv_layers[0]
pme.materials.clear()
pme.materials.append(gm)
for n in ('GLINT_E', 'GLINT_S'):
    ob = bpy.data.objects.get(n) or link(bpy.data.objects.new(n, pme))
    ob['glow'] = 0.0
    ob.visible_shadow = False
    ob.location = (0, 0, -100)
print('b7 ok')
