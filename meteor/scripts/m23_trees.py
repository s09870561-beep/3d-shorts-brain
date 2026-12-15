# Meteor reel - bare winter trees between the school and the panel blocks (depth layers + Russian yard feel).
# Model: "leafless tree_2" by sambath21052009 (Sketchfab, CC BY) - credit in the post.
import bpy, math, random
from mathutils import Vector
D = bpy.data
random.seed(1502)
GZ = -7.2    # ground level outside (classroom floor is z 0, second storey)

SRC = D.collections.get('_TREE_SRC') or D.collections.new('_TREE_SRC')
if SRC.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(SRC)
r = D.objects.get('Sketchfab_model')
if r and any(o.name.startswith('Object_3') for o in r.children_recursive):
    for o in list(r.children_recursive):
        if o.type != 'MESH': continue
        if o.data.materials and o.data.materials[0].name == 'Plane':
            D.objects.remove(o, do_unlink=True); continue
        mw = o.matrix_world.copy(); o.parent = None
        o.matrix_world = mw
        o.location.z += 1.15                       # trunk base to z 0
        for c in list(o.users_collection): c.objects.unlink(o)
        SRC.objects.link(o); o.name = 'TREE_' + o.name
    for o in [r] + list(r.children_recursive):
        if o.name in D.objects and not o.name.startswith('TREE_'): D.objects.remove(o, do_unlink=True)
bpy.context.view_layer.layer_collection.children[SRC.name].exclude = True

# bark material: matte, no emission, snow settles on up-facing surfaces
m = D.materials.get('Group_670')
if m and not m.node_tree.nodes.get('TREE_SNOW'):
    nt = m.node_tree; N, L = nt.nodes, nt.links
    bs = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    bs.inputs['Emission Strength'].default_value = 0.0; bs.inputs['Roughness'].default_value = 0.85
    bs.inputs['Metallic'].default_value = 0.0
    src = bs.inputs['Base Color'].links[0].from_socket if bs.inputs['Base Color'].is_linked else None
    geo = N.new('ShaderNodeNewGeometry'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(geo.outputs['Normal'], sep.inputs[0])
    mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.8
    L.new(sep.outputs['Z'], mr.inputs['Value'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'TREE_SNOW'
    mx.inputs['B'].default_value = (0.78, 0.80, 0.83, 1)
    if src: L.new(src, mx.inputs['A'])
    else: mx.inputs['A'].default_value = (0.16, 0.13, 0.11, 1)
    L.new(mr.outputs[0], mx.inputs['Factor']); L.new(mx.outputs['Result'], bs.inputs['Base Color'])

TREES = D.collections.get('TREES') or D.collections.new('TREES')
if TREES.name not in D.collections['01_Terrain'].children: D.collections['01_Terrain'].children.link(TREES)
for o in list(TREES.objects): D.objects.remove(o, do_unlink=True)
def tree(x, y, s=None):
    e = D.objects.new('TREE_I', None); TREES.objects.link(e)
    e.instance_type = 'COLLECTION'; e.instance_collection = SRC
    e.location = (x, y, GZ); e.rotation_euler = (0, 0, random.uniform(0, 2 * math.pi))
    s = s or random.uniform(0.8, 1.25); e.scale = (s, s, s * random.uniform(0.9, 1.15))
# school yard: a few close trees (big in frame, left and right of the window view)
for x, y in ((-26, 14), (-12, 22), (17, 18), (31, 11), (-40, 26), (44, 25)):
    tree(x + random.uniform(-2, 2), y + random.uniform(-2, 2), random.uniform(1.0, 1.3))
# both sides of the road
for side in (37.0, 59.0):
    x = -180.0
    while x < 180.0:
        tree(x + random.uniform(-3, 3), side + random.uniform(-1.5, 1.5)); x += random.uniform(11, 17)
# yards between the blocks
for i in range(60):
    tree(random.uniform(-300, 300), random.uniform(75, 250))
print('trees ok', len(TREES.objects))
