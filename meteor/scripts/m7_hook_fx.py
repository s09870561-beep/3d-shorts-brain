# Meteor reel - hook FX on window W1 right casement:
#  FX_PeachOutline : #F5B88A tube tracing the casement, draws on f54-64 ("window" = 56), fades 84-92
#  FX_GhostCrack   : white fracture web flashing on the pane at "will" (70), gone by 78
import bpy, math, random
from mathutils import Vector

FX = bpy.data.collections['06_FX']
for n in ('FX_PeachOutline', 'FX_GhostCrack'):
    o = bpy.data.objects.get(n)
    if o: bpy.data.objects.remove(o, do_unlink=True)

def emis(name, rgb, strength):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*rgb, 1); em.inputs['Strength'].default_value = strength
    nt.links.new(em.outputs[0], out.inputs[0])
    return m, em

def srgb2lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
PEACH = tuple(srgb2lin(v / 255) for v in (0xF5, 0xB8, 0x8A))
M_out, em_out = emis('M_PeachOutline', PEACH, 5.0)

# casement glass opening of window W1 (x -0.9..0.9), right casement
X0, X1 = 0.045 + 0.005, 0.835 - 0.005
Z0, Z1 = 0.915 + 0.005, 2.255 - 0.005
YP = 0.052

ng = bpy.data.node_groups.get('GN_Outline')
if ng: bpy.data.node_groups.remove(ng)
ng = bpy.data.node_groups.new('GN_Outline', 'GeometryNodeTree')
ng.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
sd = ng.interface.new_socket(name='Draw', in_out='INPUT', socket_type='NodeSocketFloat'); sd.default_value = 1.0
ng.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N, L = ng.nodes, ng.links
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
# polyline rectangle starting top-left, clockwise (as seen from inside, looking +Y: +X is right)
pts = [(X0, Z1), (X1, Z1), (X1, Z0), (X0, Z0), (X0, Z1)]
prev = None
joins = N.new('GeometryNodeJoinGeometry')
segs = []
for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
    ln = N.new('GeometryNodeCurvePrimitiveLine')
    ln.inputs['Start'].default_value = (ax, YP, az); ln.inputs['End'].default_value = (bx, YP, bz)
    segs.append(ln)
for ln in reversed(segs):
    L.new(ln.outputs[0], joins.inputs[0])
# join gives 4 splines; make it one path: curve to points -> points to curve (ordered by index)
c2p = N.new('GeometryNodeCurveToPoints'); c2p.inputs['Count'].default_value = 60
L.new(joins.outputs[0], c2p.inputs['Curve'])
p2c = N.new('GeometryNodePointsToCurves')
L.new(c2p.outputs['Points'], p2c.inputs['Points'])
trim = N.new('GeometryNodeTrimCurve'); trim.mode = 'FACTOR'
L.new(p2c.outputs[0], trim.inputs['Curve'])
L.new(gi.outputs['Draw'], [s for s in trim.inputs if s.name == 'End' and s.enabled][0])
prof = N.new('GeometryNodeCurvePrimitiveCircle'); prof.inputs['Resolution'].default_value = 8
prof.inputs['Radius'].default_value = 0.007
c2m = N.new('GeometryNodeCurveToMesh')
L.new(trim.outputs[0], c2m.inputs['Curve']); L.new(prof.outputs[0], c2m.inputs['Profile Curve'])
sm = N.new('GeometryNodeSetMaterial'); sm.inputs['Material'].default_value = M_out
L.new(c2m.outputs[0], sm.inputs['Geometry']); L.new(sm.outputs[0], go.inputs[0])

me = bpy.data.meshes.new('FX_PeachOutline')
ol = bpy.data.objects.new('FX_PeachOutline', me); FX.objects.link(ol)
md = ol.modifiers.new('Outline', 'NODES'); md.node_group = ng
ol.visible_shadow = False
ident = [i.identifier for i in ng.interface.items_tree if getattr(i, 'name', '') == 'Draw' and i.in_out == 'INPUT'][0]
sock = getattr(md.properties.inputs, ident)
for fr, v in ((54, 0.0), (64, 1.0)):
    sock.value = v; sock.keyframe_insert('value', frame=fr)
for fr, v in ((1, 0.0), (83, 5.0), (90, 0.0)):
    em_out.inputs['Strength'].default_value = v
    em_out.inputs['Strength'].keyframe_insert('default_value', frame=fr)
em_out.inputs['Strength'].default_value = 5.0
em_out.inputs['Strength'].keyframe_insert('default_value', frame=53)

# ---------- ghost crack web ----------
random.seed(70)
cu = bpy.data.curves.new('FX_GhostCrack', 'CURVE'); cu.dimensions = '3D'
cu.bevel_depth = 0.0009; cu.bevel_resolution = 1
IMP = Vector((0.50, YP - 0.004, 1.62))
GX0, GX1, GZ0, GZ1 = 0.09, 0.79, 0.96, 2.21    # glass inside the sash bars
def inside(p):
    return GX0 < p.x < GX1 and GZ0 < p.z < GZ1
def poly(points):
    sp = cu.splines.new('POLY'); sp.points.add(len(points) - 1)
    for i, p in enumerate(points): sp.points[i].co = (p.x, p.y, p.z, 1)
rays = []
for k in range(16):
    a = k / 16 * 2 * math.pi + random.uniform(-0.2, 0.2)
    d = Vector((math.cos(a), 0, math.sin(a)))
    p = IMP.copy(); line = [p.copy()]
    for step in range(40):
        d = (d + Vector((random.uniform(-0.25, 0.25), 0, random.uniform(-0.25, 0.25)))).normalized()
        p = p + d * random.uniform(0.03, 0.06)
        if not inside(p): break
        line.append(p.copy())
    rays.append(line); poly(line)
for ring_r in (0.05, 0.11, 0.19, 0.30, 0.44):
    ring = []
    for line in rays:
        idx = min(len(line) - 1, int(ring_r / 0.045))
        ring.append(line[idx])
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if random.random() < 0.8:
            mid = (a + b) / 2 + Vector((random.uniform(-0.02, 0.02), 0, random.uniform(-0.02, 0.02)))
            poly([a, mid, b])
M_crack, em_c = emis('M_GhostCrack', (0.85, 0.93, 1.0), 0.0)
cu.materials.append(M_crack)
cr = bpy.data.objects.new('FX_GhostCrack', cu); FX.objects.link(cr)
cr.visible_shadow = False
for fr, hid in ((1, True), (70, False), (79, True)):
    cr.hide_render = hid; cr.hide_viewport = hid
    cr.keyframe_insert('hide_render', frame=fr); cr.keyframe_insert('hide_viewport', frame=fr)
for fr, v in ((69, 0.0), (70, 9.0), (72, 4.0), (74, 7.0), (78, 0.0)):
    em_c.inputs['Strength'].default_value = v
    em_c.inputs['Strength'].keyframe_insert('default_value', frame=fr)
print('hook fx ok', len(cu.splines), 'crack splines')
