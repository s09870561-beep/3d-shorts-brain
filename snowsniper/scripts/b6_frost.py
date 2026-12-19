"""Frost on Simo's face (brows, lashes, moustache, stubble) + rime on the hood hem, as GN-instanced ice needles.
SIMO_BODY modifier order: Armature -> MaskSkin -> FrostGN. Input 'Grow' (0..1) animates the frost spreading.
Skin: subsurface + cold-red cheeks/nose (COLD vertex group -> attribute -> colour mix).
"""
import bpy, bmesh, math
from mathutils import Vector

body = bpy.data.objects['SIMO_BODY']
hem = bpy.data.objects['SIMO_HEM']
root = bpy.data.objects['SIMO_ROOT']
ws = body.matrix_world.to_scale()[0]
me = body.data
toroot = root.matrix_world.inverted() @ body.matrix_world
gi = {g.index: g.name for g in body.vertex_groups}
rest = [toroot @ v.co for v in me.vertices]


def wsum(v, pre):
    return sum(g.weight for g in v.groups if gi.get(g.group, '').startswith(pre))


# mouth / eye centres (rest)
def centre(pre, thr=0.5):
    pts = [rest[v.index] for v in me.vertices if wsum(v, pre) > thr]
    return sum(pts, Vector()) / max(1, len(pts))


fc = centre(('eye_l', 'eye_r'))
mc = centre(('mouth_',), 0.3)
print('eye c', fc, 'mouth c', mc)
fr = body.vertex_groups.get('FROST') or body.vertex_groups.new(name='FROST')
cold = body.vertex_groups.get('COLD') or body.vertex_groups.new(name='COLD')
fr.remove(list(range(len(me.vertices))))
cold.remove(list(range(len(me.vertices))))
for v in me.vertices:
    p = rest[v.index]
    w = 0.0
    w = max(w, min(1.0, wsum(v, ('eyebrow',)) * 1.4))
    # lash lines: thin band at the lid edges around each eye
    for ex in (fc.x - 0.031, fc.x + 0.031):
        dx = (p.x - ex) / 0.020
        for ez, wt in ((fc.z + 0.010, 1.0), (fc.z - 0.009, 0.6)):
            dz = (p.z - ez) / 0.0045
            if dx * dx + dz * dz < 1.0 and p.y < fc.y + 0.01:
                w = max(w, wt)
    # moustache / beard stubble
    dxm = (p.x - mc.x) / 0.032
    if 0.006 < p.z - mc.z < 0.024 and abs(dxm) < 1.0 and p.y < mc.y + 0.02:
        w = max(w, 0.8)
    if -0.075 < p.z - mc.z < -0.02 and abs((p.x - mc.x) / 0.05) < 1.0 and p.y < mc.y + 0.03:
        w = max(w, 0.35)
    if w > 0.01:
        fr.add([v.index], w, 'REPLACE')
    # cold redness: cheeks + nose tip
    c = 0.0
    for cx in (fc.x - 0.045, fc.x + 0.045):
        d = ((p.x - cx) / 0.025) ** 2 + ((p.z - (fc.z - 0.035)) / 0.025) ** 2
        c = max(c, math.exp(-d))
    nose = Vector((fc.x, fc.y - 0.03, fc.z - 0.035))
    c = max(c, math.exp(-((p - nose).length / 0.014) ** 2))
    if c > 0.02 and p.z > 1.45:
        cold.add([v.index], c, 'REPLACE')

# ice needle mesh
nm = bpy.data.meshes.get('ICE_NEEDLE') or bpy.data.meshes.new('ICE_NEEDLE')
bm = bmesh.new()
bmesh.ops.create_cone(bm, cap_ends=True, segments=6, radius1=0.5, radius2=0.12, depth=4.0)
for v in bm.verts:
    v.co.z += 2.0
bm.to_mesh(nm)
bm.free()
needle = bpy.data.objects.get('ICE_NEEDLE') or bpy.data.objects.new('ICE_NEEDLE', nm)
if not needle.users_collection:
    bpy.data.collections['09_SRC'].objects.link(needle)
im = bpy.data.materials.get('MAT_ICE_FROST') or bpy.data.materials.new('MAT_ICE_FROST')
im.use_nodes = True
ib = next(n for n in im.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
ib.inputs['Base Color'].default_value = (0.78, 0.80, 0.80, 1)
ib.inputs['Roughness'].default_value = 0.18
if 'Transmission Weight' in ib.inputs:
    ib.inputs['Transmission Weight'].default_value = 0.35
if 'Coat Weight' in ib.inputs:
    ib.inputs['Coat Weight'].default_value = 0.5
nm.materials.clear()
nm.materials.append(im)


def sock(coll, name):
    c = [x for x in coll if x.name == name and getattr(x, 'enabled', True)]
    return c[0] if c else [x for x in coll if x.name == name][0]


def frost_group(name, density, scale_min, scale_max, attr):
    ng = bpy.data.node_groups.get(name)
    if ng:
        bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    itf = ng.interface
    itf.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    g = itf.new_socket('Grow', in_out='INPUT', socket_type='NodeSocketFloat')
    g.default_value = 1.0
    itf.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes
    L = ng.links
    gin = N.new('NodeGroupInput')
    gout = N.new('NodeGroupOutput')
    att = N.new('GeometryNodeInputNamedAttribute'); att.data_type = 'FLOAT'
    att.inputs['Name'].default_value = attr
    dist = N.new('GeometryNodeDistributePointsOnFaces'); dist.distribute_method = 'RANDOM'
    dist.inputs['Density'].default_value = density
    L.new(gin.outputs[0], dist.inputs['Mesh'])
    gt = N.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.05
    L.new(att.outputs['Attribute'], gt.inputs[0])
    L.new(gt.outputs[0], dist.inputs['Selection'])
    # grow: keep points whose random value < weight * grow
    rnd = N.new('FunctionNodeRandomValue'); rnd.data_type = 'FLOAT'
    att2 = N.new('GeometryNodeInputNamedAttribute'); att2.data_type = 'FLOAT'
    att2.inputs['Name'].default_value = attr
    cap = N.new('GeometryNodeCaptureAttribute')
    try:
        cap.capture_items.new('FLOAT', 'w')
    except Exception:
        pass
    L.new(dist.outputs['Points'], cap.inputs[0])
    L.new(att2.outputs['Attribute'], cap.inputs['w'])
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    L.new(cap.outputs['w'], mul.inputs[0])
    L.new(gin.outputs['Grow'], mul.inputs[1])
    lt = N.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'
    L.new(sock(rnd.outputs, 'Value'), lt.inputs[0])
    L.new(mul.outputs[0], lt.inputs[1])
    delp = N.new('GeometryNodeDeleteGeometry'); delp.domain = 'POINT'
    notn = N.new('FunctionNodeBooleanMath'); notn.operation = 'NOT'
    L.new(lt.outputs[0], notn.inputs[0])
    L.new(cap.outputs[0], delp.inputs['Geometry'])
    L.new(notn.outputs[0], delp.inputs['Selection'])
    oi = N.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = needle
    oi.transform_space = 'ORIGINAL'
    inst = N.new('GeometryNodeInstanceOnPoints')
    L.new(delp.outputs[0], inst.inputs['Points'])
    L.new(oi.outputs['Geometry'], inst.inputs['Instance'])
    # orientation: along the surface normal, random spin + tilt
    al = N.new('FunctionNodeAlignRotationToVector'); al.axis = 'Z'
    L.new(dist.outputs['Normal'], al.inputs['Vector'])
    # captured normal is on the distribute output (same points domain before deletion: fine for RANDOM)
    L.new(al.outputs[0], inst.inputs['Rotation'])
    rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT'
    sock(rs.inputs, 'Min').default_value = scale_min / ws
    sock(rs.inputs, 'Max').default_value = scale_max / ws
    L.new(sock(rs.outputs, 'Value'), inst.inputs['Scale'])
    jit = N.new('GeometryNodeRotateInstances')
    rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT_VECTOR'
    sock(rr.inputs, 'Min').default_value = (-0.7, -0.7, -3.14)
    sock(rr.inputs, 'Max').default_value = (0.7, 0.7, 3.14)
    L.new(inst.outputs[0], jit.inputs['Instances'])
    L.new(sock(rr.outputs, 'Value'), jit.inputs['Rotation'])
    jit.inputs['Local Space'].default_value = True
    join = N.new('GeometryNodeJoinGeometry')
    L.new(jit.outputs[0], join.inputs[0])
    L.new(gin.outputs[0], join.inputs[0])
    L.new(join.outputs[0], gout.inputs[0])
    return ng


ngf = frost_group('GN_FROST_FACE', density=60.0 * (ws / 0.0094) ** 0 / 1.0, scale_min=0.0004, scale_max=0.0010, attr='FROST')
md = body.modifiers.get('FrostGN') or body.modifiers.new('FrostGN', 'NODES')
md.node_group = ngf
# order: Armature, MaskSkin, FrostGN
if body.modifiers.find('FrostGN') != len(body.modifiers) - 1:
    body.modifiers.move(body.modifiers.find('FrostGN'), len(body.modifiers) - 1)

# hem rime: all of the hem
hv = hem.vertex_groups.get('RIME') or hem.vertex_groups.new(name='RIME')
hv.add(list(range(len(hem.data.vertices))), 0.7, 'REPLACE')
ngh = frost_group('GN_FROST_HEM', density=25.0, scale_min=0.0006, scale_max=0.0016, attr='RIME')
mh = hem.modifiers.get('FrostGN') or hem.modifiers.new('FrostGN', 'NODES')
mh.node_group = ngh

# skin: subsurface + cold red
sm = body.active_material
nt = sm.node_tree
b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
for k, v in (('Subsurface Weight', 0.18), ('Subsurface Scale', 0.008), ('Roughness', 0.48)):
    if k in b.inputs:
        b.inputs[k].default_value = v
if 'Subsurface Radius' in b.inputs:
    b.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
if not nt.nodes.get('COLDMIX'):
    src = b.inputs['Base Color'].links[0].from_socket
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'COLD'
    mx = nt.nodes.new('ShaderNodeMix'); mx.name = 'COLDMIX'; mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'
    mx.inputs['B'].default_value = (1.0, 0.62, 0.58, 1)
    mf = nt.nodes.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = 0.55
    nt.links.new(at.outputs['Fac'], mf.inputs[0])
    nt.links.new(mf.outputs[0], mx.inputs['Factor'])
    nt.links.new(src, mx.inputs['A'])
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
print('b6 ok', sum(1 for v in me.vertices for g in v.groups if g.group == fr.index))
