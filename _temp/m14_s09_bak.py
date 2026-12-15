# Meteor reel - S09A (f665-697) "The blast hits." Glass bursts inward on "hits" (679), slow motion 679-693.
# Shards: Voronoi-fractured panes, one mesh, per-shard attributes; GN moves them by time T (seconds).
# Ghosts: pale-blue outlines of the kids at the window (f520 poses). Real kids crouch under desks.
import bpy, bmesh, math, random
from mathutils import Vector, Euler
exec(open(r"D:\3d shorts\meteor\scripts\m12_kids.py").read())
D = bpy.data; sc = bpy.context.scene
FX = D.collections['06_FX']
random.seed(679)

# ---------------- shards ----------------
def clip(poly, a, b):
    """keep the half-plane of points closer to a than to b"""
    n = b - a; mid = (a + b) / 2
    out = []
    for i in range(len(poly)):
        p, q = poly[i], poly[(i + 1) % len(poly)]
        dp, dq = (p - mid).dot(n), (q - mid).dot(n)
        if dp <= 0: out.append(p)
        if (dp <= 0) != (dq <= 0):
            t = dp / (dp - dq); out.append(p + (q - p) * t)
    return out

panes = []   # (x0, x1, z0, z1, y)
for cx in (-2.35, 0.0, 2.35):
    a, b = cx - 0.9, cx + 0.9; m = cx; t, mt, st = 0.065, 0.09, 0.04
    for ca, cb in ((a + t, m - mt / 2), (m + mt / 2, b - t)):
        panes.append((ca + st, cb - st, 0.915 + st, 2.255 - st, 0.09, 18))
        panes.append((ca, cb, 2.345, 2.785, 0.09, 7))

o = D.objects.get('FX_Shards')
if o: D.objects.remove(o, do_unlink=True)
for m_ in [m_ for m_ in D.meshes if m_.name.startswith('FX_Shards')]: D.meshes.remove(m_)
me = D.meshes.new('FX_Shards'); bm = bmesh.new()
lay_c = []; data = []
for (x0, x1, z0, z1, y, n) in panes:
    seeds = [Vector((random.uniform(x0, x1), random.uniform(z0, z1))) for _ in range(n)]
    # bias seeds toward an impact point -> smaller shards there
    imp = Vector(((x0 + x1) / 2 + random.uniform(-0.1, 0.1), z0 + (z1 - z0) * 0.55))
    seeds += [imp + Vector((random.gauss(0, 0.08), random.gauss(0, 0.08))) for _ in range(n // 2)]
    rect = [Vector((x0, z0)), Vector((x1, z0)), Vector((x1, z1)), Vector((x0, z1))]
    for i, s in enumerate(seeds):
        poly = rect[:]
        for j, o in enumerate(seeds):
            if i != j and (o - s).length < 0.6:
                poly = clip(poly, s, o)
                if len(poly) < 3: break
        if len(poly) < 3: continue
        c2 = sum(poly, Vector((0, 0))) / len(poly)
        th = 0.004
        front = [bm.verts.new((p.x, y - th / 2, p.y)) for p in poly]
        back = [bm.verts.new((p.x, y + th / 2, p.y)) for p in poly]
        try:
            bm.faces.new(front); bm.faces.new(list(reversed(back)))
            for k in range(len(poly)):
                bm.faces.new((front[k], front[(k + 1) % len(poly)], back[(k + 1) % len(poly)], back[k]))
        except ValueError:
            continue
        c = Vector((c2.x, y, c2.y))
        # blast pushes inward (-Y); edge shards slower, centre shards fastest, slight radial spread
        rad = Vector((c2.x - imp.x, 0, c2.y - imp.y))
        edge = min(c2.x - x0, x1 - c2.x, c2.y - z0, z1 - c2.y)
        sp = random.uniform(7, 13) * min(1.0, 0.35 + edge * 6)
        v = Vector((rad.x * 3 + random.gauss(0, 0.6), -sp, rad.z * 3 + random.uniform(0.2, 1.4)))
        ax = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
        w = random.uniform(6, 28)
        for vv in front + back:
            data.append((vv, c, v, ax, w))
bm.verts.index_update()
data = [(d[0].index,) + d[1:] for d in data]
bm.to_mesh(me); bm.free()
def attr(name, typ, vals):
    a = me.attributes.get(name) or me.attributes.new(name, typ, 'POINT')
    if typ == 'FLOAT_VECTOR':
        flat = [x for v in vals for x in v]; a.data.foreach_set('vector', flat)
    else:
        a.data.foreach_set('value', vals)
order = sorted(data, key=lambda d: d[0])
attr('sc', 'FLOAT_VECTOR', [d[1] for d in order])
attr('sv', 'FLOAT_VECTOR', [d[2] for d in order])
attr('sax', 'FLOAT_VECTOR', [d[3] for d in order])
attr('sw', 'FLOAT', [d[4] for d in order])
for n in ('FX_Shards',):
    o = D.objects.get(n)
    if o: D.objects.remove(o, do_unlink=True)
sh = D.objects.new('FX_Shards', me); FX.objects.link(sh)

# shard glass: glossy, bright edges, faint green body
gm = D.materials.get('M_ShardGlass') or D.materials.new('M_ShardGlass'); gm.use_nodes = True
t_ = gm.node_tree; t_.nodes.clear()
so = t_.nodes.new('ShaderNodeOutputMaterial')
fr_ = t_.nodes.new('ShaderNodeFresnel'); fr_.inputs['IOR'].default_value = 1.8
gl = t_.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.04
gl.inputs['Color'].default_value = (0.80, 0.80, 0.80, 1)
tp = t_.nodes.new('ShaderNodeBsdfTransparent'); tp.inputs['Color'].default_value = (0.80, 0.84, 0.82, 1)
mx_ = t_.nodes.new('ShaderNodeMixShader')
t_.links.new(fr_.outputs[0], mx_.inputs[0]); t_.links.new(tp.outputs[0], mx_.inputs[1]); t_.links.new(gl.outputs[0], mx_.inputs[2])
lw_ = t_.nodes.new('ShaderNodeLayerWeight'); lw_.inputs['Blend'].default_value = 0.15
ee = t_.nodes.new('ShaderNodeEmission'); ee.inputs['Color'].default_value = (0.62, 0.80, 1.0, 1)
em_ = t_.nodes.new('ShaderNodeMath'); em_.operation = 'MULTIPLY'; em_.inputs[1].default_value = 2.5
t_.links.new(lw_.outputs['Fresnel'], em_.inputs[0]); t_.links.new(em_.outputs[0], ee.inputs['Strength'])
ad_ = t_.nodes.new('ShaderNodeAddShader')
t_.links.new(mx_.outputs[0], ad_.inputs[0]); t_.links.new(ee.outputs[0], ad_.inputs[1])
t_.links.new(ad_.outputs[0], so.inputs[0])
gm.surface_render_method = 'BLENDED'; gm.use_backface_culling = False
me.materials.append(gm)
sh.visible_shadow = False

# GN: p = c + rot(ax, w*T)(p - c) + v*T + 0.5 g T^2, floor clamp
ng = D.node_groups.get('GN_Shards')
if ng: D.node_groups.remove(ng)
ng = D.node_groups.new('GN_Shards', 'GeometryNodeTree')
ng.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
sT = ng.interface.new_socket(name='T', in_out='INPUT', socket_type='NodeSocketFloat'); sT.default_value = 0.0
ng.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
N, L = ng.nodes, ng.links
gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
def na(name, typ):
    n = N.new('GeometryNodeInputNamedAttribute'); n.data_type = typ; n.inputs['Name'].default_value = name; return n
A_c, A_v, A_ax, A_w = na('sc', 'FLOAT_VECTOR'), na('sv', 'FLOAT_VECTOR'), na('sax', 'FLOAT_VECTOR'), na('sw', 'FLOAT')
pos = N.new('GeometryNodeInputPosition')
ang = N.new('ShaderNodeMath'); ang.operation = 'MULTIPLY'
L.new(A_w.outputs['Attribute'], ang.inputs[0]); L.new(gi.outputs['T'], ang.inputs[1])
vr = N.new('ShaderNodeVectorRotate'); vr.rotation_type = 'AXIS_ANGLE'
L.new(pos.outputs[0], vr.inputs['Vector']); L.new(A_c.outputs['Attribute'], vr.inputs['Center'])
L.new(A_ax.outputs['Attribute'], vr.inputs['Axis']); L.new(ang.outputs[0], vr.inputs['Angle'])
vt = N.new('ShaderNodeVectorMath'); vt.operation = 'SCALE'
L.new(A_v.outputs['Attribute'], vt.inputs[0]); L.new(gi.outputs['T'], vt.inputs['Scale'])
t2 = N.new('ShaderNodeMath'); t2.operation = 'MULTIPLY'
L.new(gi.outputs['T'], t2.inputs[0]); L.new(gi.outputs['T'], t2.inputs[1])
gz = N.new('ShaderNodeMath'); gz.operation = 'MULTIPLY'; gz.inputs[1].default_value = -4.9
L.new(t2.outputs[0], gz.inputs[0])
cz = N.new('ShaderNodeCombineXYZ'); L.new(gz.outputs[0], cz.inputs['Z'])
a1 = N.new('ShaderNodeVectorMath'); a1.operation = 'ADD'
L.new(vr.outputs[0], a1.inputs[0]); L.new(vt.outputs[0], a1.inputs[1])
a2 = N.new('ShaderNodeVectorMath'); a2.operation = 'ADD'
L.new(a1.outputs[0], a2.inputs[0]); L.new(cz.outputs[0], a2.inputs[1])
sep = N.new('ShaderNodeSeparateXYZ'); L.new(a2.outputs[0], sep.inputs[0])
mx = N.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; mx.inputs[1].default_value = 0.004
L.new(sep.outputs['Z'], mx.inputs[0])
com = N.new('ShaderNodeCombineXYZ')
L.new(sep.outputs['X'], com.inputs['X']); L.new(sep.outputs['Y'], com.inputs['Y']); L.new(mx.outputs[0], com.inputs['Z'])
setp = N.new('GeometryNodeSetPosition')
L.new(gi.outputs['Geometry'], setp.inputs['Geometry']); L.new(com.outputs[0], setp.inputs['Position'])
L.new(setp.outputs[0], go.inputs[0])
md = sh.modifiers.new('Shards', 'NODES'); md.node_group = ng
ident = [i.identifier for i in ng.interface.items_tree if getattr(i, 'name', '') == 'T' and i.in_out == 'INPUT'][0]
sock = getattr(md.properties.inputs, ident)
for fr, T in ((1, 0.0), (679, 0.0), (681, 0.055), (685, 0.085), (693, 0.13), (697, 0.26), (720, 0.9), (760, 2.2)):
    sock.value = T; sock.keyframe_insert('value', frame=fr)
for fr, hid in ((1, True), (679, False)):
    sh.hide_render = hid; sh.hide_viewport = hid
    sh.keyframe_insert('hide_render', frame=fr); sh.keyframe_insert('hide_viewport', frame=fr)
# intact glass disappears at the burst
for o in D.objects:
    if o.name.startswith('GLASS_') and '_in_' not in o.name:
        for fr, hid in ((1, False), (679, True)):
            o.hide_render = hid; o.keyframe_insert('hide_render', frame=fr)

# ---------------- ghost material ----------------
gm2 = D.materials.get('M_Ghost') or D.materials.new('M_Ghost'); gm2.use_nodes = True
nt = gm2.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial')
lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.35
em = nt.nodes.new('ShaderNodeEmission'); em.inputs["Color"].default_value = (0.30, 0.58, 1.0, 1)
pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.4
nt.links.new(lw.outputs['Facing'], pw.inputs[0])
st = nt.nodes.new('ShaderNodeMath'); st.operation = 'MULTIPLY'; st.inputs[1].default_value = 4.5; st.name = 'GHOST_STR'
nt.links.new(pw.outputs[0], st.inputs[0]); nt.links.new(st.outputs[0], em.inputs['Strength'])
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
ad = nt.nodes.new('ShaderNodeAddShader')
nt.links.new(em.outputs[0], ad.inputs[0]); nt.links.new(tr.outputs[0], ad.inputs[1])
nt.links.new(ad.outputs[0], out.inputs[0])
gm2.surface_render_method = 'BLENDED'

def set_visible(root, ranges):
    objs = [root] + list(root.children_recursive)
    for o in objs:
        if o.type not in ('MESH',): continue
        keys = [(1, True)]
        for a, b in ranges: keys += [(a, False), (b + 1, True)]
        for fr, hid in keys:
            o.hide_render = hid; o.keyframe_insert('hide_render', frame=fr)
            o.hide_viewport = hid; o.keyframe_insert('hide_viewport', frame=fr)

# ghosts: same poses AND silhouettes (hair) as the window kids at f520
exec(open(r"D:\3d shorts\meteor\scripts\m16_wardrobe.py").read())
LOOK = Vector((-14.0, 40.0, 26.0))
random.seed(520)
GH = [('GHOST_a', 'KID_W1a', -0.50, -0.40, 1.36, 9), ('GHOST_b', 'KID_W1b', 0.42, -0.40, 1.42, 9),
      ('GHOST_c', 'KID_W1c', -0.02, -0.78, 1.47, 5), ('GHOST_d', 'KID_W1d', 0.80, -0.88, 1.33, 4),
      ('GHOST_e', 'KID_W1e', -0.92, -0.86, 1.40, 4), ('GHOST_f', 'KID_W0a', -2.40, -0.40, 1.38, 9),
      ('GHOST_g', 'KID_W2a', 2.30, -0.40, 1.35, 9)]
for name, who, x, y, h, lean in GH:
    root, rig = make_kid(name, (x, y, 0), 180 + random.uniform(-8, 8), h, 'KID_idle', offset=random.randint(0, 200), lean=lean)
    style_kid(name, *KID_LOOKS[who][:5])
    bpy.context.view_layer.update()
    if y > -0.5:
        window_pose(name, rig, (x - 0.20, -0.06, 0.92), (x + 0.20, -0.06, 0.92), LOOK + Vector((x, 0, 0)), head_inf=0.8)
    for o in root.children_recursive:
        if o.type == 'MESH':
            for s in o.material_slots:
                s.link = 'OBJECT'; s.material = gm2
            o.visible_shadow = False
    set_visible(root, [(672, 700)])

# under the desks from the drop (598): the same kids, backs to the glass, arms over their heads
UNDER = [('KID_U1', 'KID_W1a', 0.05, -2.95), ('KID_U2', 'KID_W1d', 1.25, -2.95), ('KID_U3', 'KID_W1c', -1.15, -2.95),
         ('KID_U4', 'KID_W1b', 0.05, -3.95), ('KID_U5', 'KID_W1e', 1.25, -3.95), ('KID_U6', 'KID_W2a', -1.15, -3.95)]
for name, who, x, y in UNDER:
    root, rig = make_kid(name, (x, y, 0), random.uniform(-25, 25), random.uniform(1.32, 1.45), 'KID_crouch',
                         offset=random.randint(0, 60), lean=0)
    hs, hc, sk, sh, pt, _ = KID_LOOKS[who]
    style_kid(name, hs, hc, sk, sh, pt)
    set_face(name, None, Squint=1.0, BrowsUp=1.0, JawOpen=0.35)
    bpy.context.view_layer.update()
    # duck and cover: both wrists to the back of the head, head tucked
    W = rig.matrix_world
    hd = W @ rig.pose.bones[bone(rig, 'Head')].tail
    left = (W @ rig.pose.bones[bone(rig, 'LeftArm')].head) - (W @ rig.pose.bones[bone(rig, 'RightArm')].head)
    left.z = 0; left.normalize()
    fwd = left.cross(Vector((0, 0, 1)))       # facing direction
    window_pose(name, rig, hd - fwd * 0.06 + left * 0.06 + Vector((0, 0, -0.06)),
                hd - fwd * 0.06 - left * 0.06 + Vector((0, 0, -0.06)), hd + fwd * 2.0 + Vector((0, 0, -1.4)), head_inf=0.5)
    flat_hands(rig, curl=0.25)
    set_visible(root, [(598, 1000)])

# ---------------- daylight through the windows (S08-S09): sky card + cool window area lights ----------------
L7 = D.collections['07_Lights_Cams']
def vis_keys(ob, a, b):
    for fr, hid in ((1, True), (a, False), (b + 1, True)):
        ob.hide_render = hid; ob.hide_viewport = hid
        ob.keyframe_insert('hide_render', frame=fr); ob.keyframe_insert('hide_viewport', frame=fr)
o = D.objects.get('SKY_Card')
if o: D.objects.remove(o, do_unlink=True)
cm = D.meshes.get('SKY_Card') or D.meshes.new('SKY_Card'); cm.clear_geometry()
cm.from_pydata([(-40, 30, -4), (40, 30, -4), (40, 30, 30), (-40, 30, 30)], [], [(0, 1, 2, 3)])
card = D.objects.new('SKY_Card', cm); L7.objects.link(card)
sm = D.materials.get('M_SkyCard') or D.materials.new('M_SkyCard'); sm.use_nodes = True
st_ = sm.node_tree; st_.nodes.clear()
so2 = st_.nodes.new('ShaderNodeOutputMaterial'); em2 = st_.nodes.new('ShaderNodeEmission')
tc = st_.nodes.new('ShaderNodeTexCoord'); sx = st_.nodes.new('ShaderNodeSeparateXYZ')
mr = st_.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -4; mr.inputs['From Max'].default_value = 30
cr = st_.nodes.new('ShaderNodeValToRGB')
cr.color_ramp.elements[0].color = (0.95, 0.90, 0.82, 1); cr.color_ramp.elements[1].color = (0.48, 0.62, 0.85, 1)
st_.links.new(tc.outputs['Object'], sx.inputs[0]); st_.links.new(sx.outputs['Z'], mr.inputs['Value'])
st_.links.new(mr.outputs[0], cr.inputs[0]); st_.links.new(cr.outputs[0], em2.inputs['Color'])
em2.inputs['Strength'].default_value = 2.2
st_.links.new(em2.outputs[0], so2.inputs[0])
cm.materials.append(sm)
card.visible_diffuse = card.visible_glossy = card.visible_shadow = card.visible_volume_scatter = False
card.visible_transmission = False
vis_keys(card, 598, 697)
for i, cx in enumerate((-2.35, 0.0, 2.35)):
    n = f'L_Window{i}'
    o = D.objects.get(n)
    if o: D.objects.remove(o, do_unlink=True)
    ld = D.lights.get(n) or D.lights.new(n, 'AREA')
    ld.shape = 'RECTANGLE'; ld.size = 1.7; ld.size_y = 1.9; ld.energy = 420; ld.color = (0.80, 0.88, 1.0)
    lo = D.objects.new(n, ld); L7.objects.link(lo)
    lo.location = (cx, 0.5, 1.85); lo.rotation_euler = (math.radians(-62), 0, 0)   # emits toward -Y, tilted down onto the desks
    vis_keys(lo, 598, 697)

# ---------------- camera S09A: low behind the desks, slow lateral glide ----------------
rig_c = D.objects['CAM_RIG_MASTER']; cd = D.cameras['CAM_Main']
def key(fr, loc, rot, lens=35, focus=None):
    rig_c.location = loc; rig_c.rotation_euler = Euler([math.radians(v) for v in rot])
    rig_c.keyframe_insert('location', frame=fr); rig_c.keyframe_insert('rotation_euler', frame=fr)
    cd.lens = lens; cd.keyframe_insert('lens', frame=fr)
    if focus: cd.dof.focus_distance = focus; cd.dof.keyframe_insert('focus_distance', frame=fr)
key(664, (0.45, 2.35, 1.26), (80.0, 0, 171), lens=45)      # placeholder hold of the previous setup
key(665, (2.75, -5.30, 0.62), (94.0, 0, 26), lens=35, focus=3.6)
key(697, (2.45, -5.30, 0.62), (94.5, 0, 24), lens=35, focus=3.6)
def fcs(idb):
    act = idb.animation_data.action
    try: return list(act.fcurves)
    except Exception: return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
for idb in (rig_c, cd):
    for fc in fcs(idb):
        for k in fc.keyframe_points:
            if k.co.x == 664: k.interpolation = 'CONSTANT'
            if 665 <= k.co.x < 697: k.interpolation = 'LINEAR'
print('S09A ok, shards verts', len(me.vertices))
