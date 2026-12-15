# Meteor reel - facial shape keys on the kid head (mesh local: Z up, face toward -Y).
# Keys: JawOpen (lower face rotates about the jaw hinge), BrowsUp (inner brows lift = awe/fear),
# Squint (lower lids + cheeks up, for the blinding flash). Built once on the SOURCE meshes; each kid
# gets its own mesh copies (copy_face) so per-kid values can be keyed.
import bpy, math
import numpy as np
D = bpy.data

def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def add_key(me, name, newco):
    # shape keys are created through an object; use any object that uses this mesh
    user = next(o for o in D.objects if o.data == me)
    if not me.shape_keys:
        user.shape_key_add(name='Basis', from_mix=False)
    kb = me.shape_keys.key_blocks.get(name) or user.shape_key_add(name=name, from_mix=False)
    kb.data.foreach_set('co', newco.ravel())
    kb.slider_max = 1.0
    return kb

def components(me):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    comp = np.full(len(bm.verts), -1); c = 0
    for v in bm.verts:
        if comp[v.index] >= 0: continue
        st = [v]
        while st:
            q = st.pop()
            if comp[q.index] >= 0: continue
            comp[q.index] = c
            st += [e.other_vert(q) for e in q.link_edges]
        c += 1
    # boundary verts on the lip line: lower if their inner neighbours sit lower
    lower_b = np.zeros(len(bm.verts), bool); bnd = np.zeros(len(bm.verts), bool)
    for v in bm.verts:
        if v.is_boundary and abs(v.co.x) < 0.024 and v.co.y < -0.05 and 1.025 < v.co.z < 1.040:
            bnd[v.index] = True
            nb = [e.other_vert(v).co.z for e in v.link_edges if not e.other_vert(v).is_boundary]
            if nb and sum(nb) / len(nb) < v.co.z: lower_b[v.index] = True
    bm.free()
    return comp, bnd, lower_b

def head_keys(me):
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    x, y, z = co[:, 0], co[:, 1], co[:, 2]
    comp, bnd, lower_b = components(me)
    sizes = np.bincount(comp)
    # the mouth bag = component centred just behind the lips (y ~ -0.037, z ~ 1.034, ~4 cm tall)
    bag = -1
    for k in range(len(sizes)):
        c = co[comp == k].mean(0)
        if abs(c[0]) < 0.005 and -0.05 < c[1] < -0.02 and 1.02 < c[2] < 1.045: bag = k
    # ---- JawOpen: everything below the lip line rotates about the jaw hinge (0, 0.010, 1.058)
    zl = 1.0350 - 0.0036 * np.clip(np.abs(x) / 0.016, 0, 1.4) ** 2
    w = smooth(zl - 0.0002, zl - 0.0025, z)
    w[bnd] = np.where(lower_b[bnd], 1.0, 0.0)
    w *= smooth(0.935, 0.975, z)                     # fade out into the neck
    w *= smooth(0.078, 0.050, np.abs(x))             # fade toward the ears
    w *= smooth(0.045, 0.010, y)                     # front half only
    if bag >= 0:
        ib = comp == bag
        w[ib] = smooth(zl[ib] + 0.002, zl[ib] - 0.006, z[ib])
    a = 0.13 * w
    # mouth interior darkening attribute (read by the skin shader): the bag, and the lip inner faces
    md = np.zeros(len(co))
    if bag >= 0: md[comp == bag] = 1.0
    at = me.attributes.get('mouth_dark') or me.attributes.new('mouth_dark', 'FLOAT', 'POINT')
    at.data.foreach_set('value', md.astype(np.float32))
    ry, rz = y - 0.010, z - 1.058
    ny = 0.010 + ry * np.cos(a) - rz * np.sin(a)
    nz = 1.058 + ry * np.sin(a) + rz * np.cos(a)
    jaw = co.copy(); jaw[:, 1] = ny; jaw[:, 2] = nz
    add_key(me, 'JawOpen', jaw)
    # ---- BrowsUp: forehead band above the eyes lifts, most at the inner brow
    w = smooth(1.090, 1.100, z) * smooth(1.150, 1.115, z) * smooth(0.075, 0.020, np.abs(x)) * smooth(0.0, -0.05, y)
    br = co.copy(); br[:, 2] += 0.0045 * w
    add_key(me, 'BrowsUp', br)
    # ---- Squint: under-eye skin and cheek push up toward the eye
    d = np.sqrt((np.abs(x) - 0.030) ** 2 + ((z - 1.070) * 1.3) ** 2)
    w = smooth(0.030, 0.008, d) * smooth(1.082, 1.070, z) * smooth(0.0, -0.05, y)
    sq = co.copy(); sq[:, 2] += 0.0035 * w
    add_key(me, 'Squint', sq)

def brow_keys(me):
    co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    x = co[:, 0]
    up = co.copy(); up[:, 2] += 0.0045 * smooth(0.075, 0.020, np.abs(x)) + 0.0010
    add_key(me, 'BrowsUp', up)
    sq = co.copy(); sq[:, 2] -= 0.0020
    add_key(me, 'Squint', sq)

FACE_PARTS = ('Object_36', 'Object_28')   # head skin, eyebrows

def skin_mouth_shader():
    m = D.materials['mat8mat']; nt = m.node_tree
    if nt.nodes.get('MOUTH_DARK'): return
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    lk = bs.inputs['Base Color'].links[0]
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'mouth_dark'; at.name = 'MOUTH_DARK'
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MIX'
    mx.inputs['B'].default_value = (0.09, 0.025, 0.025, 1)
    nt.links.new(at.outputs['Fac'], mx.inputs['Factor'])
    nt.links.new(lk.from_socket, mx.inputs['A'])
    nt.links.new(mx.outputs['Result'], bs.inputs['Base Color'])

def build_source_keys():
    src = D.objects['KID_SRC']
    for o in src.children_recursive:
        if o.name == 'Object_36' and not (o.data.shape_keys and 'JawOpen' in o.data.shape_keys.key_blocks):
            head_keys(o.data)
        if o.name == 'Object_28' and not (o.data.shape_keys and 'BrowsUp' in o.data.shape_keys.key_blocks):
            brow_keys(o.data)

def copy_face(root_name):
    """give one kid its own head + brow meshes so its expression keys are independent"""
    out = {}
    for part in FACE_PARTS:
        o = D.objects.get(f'{root_name}_{part}')
        if not o: continue
        if o.data.users > 1 or not o.data.name.startswith(root_name):
            m = o.data.copy(); m.name = f'{root_name}_{part}_me'; o.data = m
        out[part] = o
    return out

def set_face(root_name, frame=None, **vals):
    """set_face('KID_W1a', 520, JawOpen=0.6, BrowsUp=1.0)  - keys every named value at frame"""
    for part in FACE_PARTS:
        o = D.objects.get(f'{root_name}_{part}')
        if not o or not o.data.shape_keys: continue
        for k, v in vals.items():
            kb = o.data.shape_keys.key_blocks.get(k)
            if kb is None: continue
            kb.value = v
            if frame is not None: kb.keyframe_insert('value', frame=frame)

build_source_keys()
skin_mouth_shader()
print('faces ready')
