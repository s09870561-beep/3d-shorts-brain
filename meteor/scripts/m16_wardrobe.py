# Meteor reel - per-kid identity: hair style (fringe / ponytail / long bob), hair + skin + shirt + trouser
# colours read from OBJECT custom props by Attribute nodes (one shared material each), facial keys (m15).
# Run after m12_kids.py and m15_faces.py.
import bpy, bmesh, math
import numpy as np
from mathutils import Matrix, Vector
D = bpy.data
exec(open(r"D:\3d shorts\meteor\scripts\m15_faces.py").read())

HAIR_PARTS = ('Object_33', 'Object_34', 'Object_6.001')

# ---------------- shader: colour from object props ----------------
def objattr(nt, name, kind='OBJECT'):
    a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_type = kind; a.attribute_name = name; return a

def install_tint(mat, prop, mode, lo=0.0, hi=0.6, out_lo=0.55, out_hi=1.25):
    """mode 'recolor': colour = prop_rgb * texture detail;  'multiply': colour = texture * prop_rgb"""
    nt = mat.node_tree
    if nt.nodes.get('TINT_' + prop): return
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    # where the colour currently enters the BSDF (or the mouth mix A input for skin)
    tgt = bs.inputs['Base Color']
    mouth = nt.nodes.get('MOUTH_DARK')
    if mouth:
        mx0 = tgt.links[0].from_node; tgt = mx0.inputs['A']
    src = tgt.links[0].from_socket
    col = objattr(nt, prop); on = objattr(nt, prop + '_on')
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'TINT_' + prop
    if mode == 'recolor':
        tex = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
        bw = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(tex.outputs['Color'], bw.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.clamp = True
        mr.inputs['From Min'].default_value = lo; mr.inputs['From Max'].default_value = hi
        mr.inputs['To Min'].default_value = out_lo; mr.inputs['To Max'].default_value = out_hi
        nt.links.new(bw.outputs[0], mr.inputs['Value'])
        mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'
        nt.links.new(col.outputs['Color'], mul.inputs[0]); nt.links.new(mr.outputs[0], mul.inputs['Scale'])
        rec = mul.outputs[0]
    else:
        mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'
        nt.links.new(src, mul.inputs[0]); nt.links.new(col.outputs['Color'], mul.inputs[1])
        rec = mul.outputs[0]
    nt.links.new(on.outputs['Fac'], mx.inputs['Factor'])
    nt.links.new(src, mx.inputs['A']); nt.links.new(rec, mx.inputs['B'])
    nt.links.new(mx.outputs['Result'], tgt)

def install_all():
    install_tint(D.materials['mat0mat'], 'hair_rgb', 'recolor', 0.0, 0.45, 0.45, 1.30)
    install_tint(D.materials['mat7mat'], 'shirt_rgb', 'recolor', 0.0, 0.8, 0.82, 1.08)
    install_tint(D.materials['mat6mat'], 'pants_rgb', 'recolor', 0.0, 0.6, 0.75, 1.15)
    install_tint(D.materials['mat8mat'], 'skin_rgb', 'multiply')
    pm = D.materials.get('ponytail01')
    if pm: install_tint(pm, 'hair_rgb', 'recolor', 0.0, 0.45, 0.45, 1.30)

# ---------------- hair: long-bob key on the hair meshes ----------------
def hair_keys():
    src = {o.name: o for o in D.objects['KID_SRC'].children_recursive}
    for p in HAIR_PARTS:
        o = src[p]; me = o.data
        if me.shape_keys and 'Long' in me.shape_keys.key_blocks: continue
        co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        x, y, z = co[:, 0], co[:, 1], co[:, 2]
        below = np.clip(1.105 - z, 0, None)                 # metres below the temple line
        back = smooth(-0.060, -0.010, y)                     # sides + back get long; the fringe stays
        dz = -below * 2.4 * back
        r = np.sqrt(x ** 2 + (y - 0.005) ** 2) + 1e-6
        push = below * 0.55 * back                           # flare out over the shoulders/neck
        lg = co.copy()
        lg[:, 2] += dz
        lg[:, 0] += x / r * push; lg[:, 1] += (y - 0.005) / r * push
        if not me.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
        kb = o.shape_key_add(name='Long', from_mix=False); kb.data.foreach_set('co', lg.ravel())

# ---------------- ponytail: add to the SOURCE hierarchy, bone-parented to the head ----------------
def bone_frame(rig, bname):
    """world matrix Blender uses for a BONE parent: pose matrix moved to the bone tail"""
    re = rig.evaluated_get(bpy.context.evaluated_depsgraph_get())
    pb = re.pose.bones[bname]
    return re.matrix_world @ pb.matrix @ Matrix.Translation((0, pb.bone.length, 0))

def pony_fit_world():
    """the ponytail fitted on a 1.40 m kid at (300,0,0), yaw 0, frame 520 (KID_idle)"""
    kit = {o.data.materials[0].name: o for o in D.collections['_KIT'].all_objects if o.type == 'MESH'}
    ph = kit['ponytail01']
    ka = Vector((0, -0.044, 1.358)); kd = Vector((300.004, -0.0155, 1.432))
    M = Matrix.Translation(kd) @ Matrix.Scale(1.15, 4) @ Matrix.Translation(-ka)
    M = Matrix.Translation((0, 0.012, 0)) @ Matrix.Translation(kd) @ Matrix.Scale(1.08, 4) @ Matrix.Translation(-kd) @ M
    return M @ ph.matrix_world, ph

def build_pony_source(test_rig):
    """test_rig: armature of a kid made with make_kid(name,(300,0,0),0,1.40,'KID_idle') at frame 520"""
    W, ph = pony_fit_world()
    bpy.context.view_layer.update()
    rel = bone_frame(test_rig, bone(test_rig, 'Head')).inverted() @ W
    o = D.objects.get('HAIR_Pony_SRC')
    if not o:
        # keep only the tie + tail: the cap in front of the ears is covered by the fringe hair
        me = ph.data.copy(); me.name = 'HAIR_Pony_me'
        bm = bmesh.new(); bm.from_mesh(me)
        kill = [v for v in bm.verts if (W @ v.co).y < 0.012]
        bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free()
        o = D.objects.new('HAIR_Pony_SRC', me)
        for c in D.objects['KID_SRC'].users_collection: c.objects.link(o)
    srig = D.objects['KID_SRC_Rig']
    o.parent = srig; o.parent_type = 'BONE'; o.parent_bone = bone(srig, 'Head')
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.matrix_basis = rel                       # local to the bone frame == same on every copy
    o.hide_render = True; o.hide_viewport = True
    return rel

def kid_parts(name):
    return {o.name[len(name) + 1:]: o for o in D.objects[name].children_recursive}

def style_kid(name, hair='fringe', hair_rgb=(0.10, 0.06, 0.035), skin=(1, 1, 1), shirt=(0.3, 0.3, 0.3),
              pants=(0.08, 0.08, 0.10), hair_scale=1.0):
    P = kid_parts(name)
    for p in HAIR_PARTS:
        o = P[p]
        if o.data.users > 1 or not o.data.name.startswith(name):
            m = o.data.copy(); m.name = f'{name}_{p}_me'; o.data = m
        if o.data.shape_keys:
            o.data.shape_keys.key_blocks['Long'].value = 1.0 if hair in ('long',) else 0.0
        o['hair_rgb'] = hair_rgb; o['hair_rgb_on'] = 1.0
    pony = P.get('HAIR_Pony_SRC')
    if pony:
        if hair == 'pony':
            pony.hide_render = False; pony.hide_viewport = False
            pony['hair_rgb'] = hair_rgb; pony['hair_rgb_on'] = 1.0
        else:
            D.objects.remove(pony, do_unlink=True)     # no hidden ponytail left to be un-hidden by visibility keys
            P.pop('HAIR_Pony_SRC')
    for k, o in P.items():
        if o.type != 'MESH': continue
        mn = o.data.materials[0].name if o.data.materials else ''
        if mn == 'mat8mat': o['skin_rgb'] = skin; o['skin_rgb_on'] = 1.0
        if mn == 'mat7mat': o['shirt_rgb'] = shirt; o['shirt_rgb_on'] = 1.0
        if mn in ('mat6mat', 'M_Shin'): o['pants_rgb'] = pants; o['pants_rgb_on'] = 1.0
    copy_face(name)

# identity per kid: hair style, hair rgb, skin multiplier, shirt rgb, trousers rgb, face keys
KID_LOOKS = {
    'KID_W1a': ('pony',   (0.55, 0.38, 0.18), (1.00, 0.97, 0.95), (0.50, 0.07, 0.09), (0.08, 0.08, 0.10), dict(JawOpen=1.0, BrowsUp=1.0)),
    'KID_W1b': ('fringe', (0.03, 0.025, 0.02), (0.92, 0.84, 0.76), (0.07, 0.10, 0.24), (0.10, 0.10, 0.11), dict(BrowsUp=0.9, JawOpen=1.0)),
    'KID_W1c': ('long',   (0.09, 0.05, 0.03), (1.00, 0.95, 0.92), (0.50, 0.50, 0.52), (0.12, 0.10, 0.09), dict(JawOpen=0.45, BrowsUp=0.8)),
    'KID_W1d': ('fringe', (0.32, 0.10, 0.03), (1.03, 0.96, 0.93), (0.14, 0.30, 0.17), (0.09, 0.09, 0.12), dict(JawOpen=1.0, BrowsUp=1.0)),
    'KID_W1e': ('fringe', (0.22, 0.13, 0.07), (0.95, 0.88, 0.80), (0.55, 0.40, 0.12), (0.10, 0.12, 0.20), dict(JawOpen=0.3, BrowsUp=0.5)),
    'KID_W0a': ('long',   (0.40, 0.27, 0.12), (1.00, 0.95, 0.92), (0.15, 0.28, 0.50), (0.08, 0.08, 0.10), dict(JawOpen=0.5, BrowsUp=0.9)),
    'KID_W2a': ('fringe', (0.03, 0.025, 0.02), (0.85, 0.74, 0.64), (0.35, 0.06, 0.08), (0.10, 0.10, 0.11), dict(JawOpen=0.6, BrowsUp=0.7)),
}

# one cast list for the window kids (S06) AND their ghosts (S09A): name, x, y, height, lean, hands
# hands: 'L'/'R' = that palm flat on the glass, other on the sill; 'sill' = both on the sill; None = back row
WINDOW_CAST = [
    ('KID_W1a',  0.25, -0.40, 1.36, 9, 'L'),
    ('KID_W1b',  0.61, -0.42, 1.42, 9, 'R'),
    ('KID_W1c',  0.17, -0.82, 1.53, 5, None),
    ('KID_W1d', -0.26, -0.80, 1.40, 4, None),
    ('KID_W1e', -0.52, -0.40, 1.38, 9, 'sill'),
    ('KID_W0a', -2.40, -0.40, 1.38, 9, 'sill'),
    ('KID_W2a',  2.30, -0.40, 1.35, 9, 'sill'),
]
def pose_at_window(name, rig, x, hands, look):
    if hands is None:          # back row: crane to look, arms hang relaxed (the raw idle crosses them behind the back)
        sl, sr = (rig.matrix_world @ rig.pose.bones[bone(rig, k)].head for k in ('LeftArm', 'RightArm'))
        out = (sl - sr).normalized()
        window_pose(name, rig, sl + out * 0.07 + Vector((0, 0.05, -0.36)), sr - out * 0.07 + Vector((0, 0.05, -0.36)), look + Vector((x, 0, 0)), head_inf=0.8)
        flat_hands(rig, curl=0.3)
        return
    z = (rig.matrix_world @ rig.pose.bones[bone(rig, 'Head')].head).z
    hl = (x - 0.135, 0.030, z - 0.06) if hands == 'L' else (x - 0.17, -0.05, 0.92)
    hr = (x + 0.135, 0.030, z - 0.06) if hands == 'R' else (x + 0.17, -0.07, 0.92)
    window_pose(name, rig, hl, hr, look + Vector((x, 0, 0)), head_inf=0.8)
    flat_hands(rig, curl=0.05)
    side = {'L': 'Left', 'R': 'Right'}.get(hands)
    if side:                   # fingers (+Y) up and slightly outward, palm (+Z) flat against the pane
        hb = rig.pose.bones[bone(rig, side + 'Hand')]; w = Vector(hl if hands == 'L' else hr)
        sg = -1 if hands == 'L' else 1
        a = D.objects.new(f'{name}_TFing', None); n = D.objects.new(f'{name}_TPalm', None)
        for e in (a, n): KC.objects.link(e)
        a.location = w + Vector((sg * 0.6, 0.0, 3.0)); n.location = w + Vector((0, 10.0, 0))
        c = hb.constraints.new('DAMPED_TRACK'); c.target = a; c.track_axis = 'TRACK_Y'
        c = hb.constraints.new('LOCKED_TRACK'); c.target = n; c.track_axis = 'TRACK_Z'; c.lock_axis = 'LOCK_Y'

def install_shin():
    """the base kid wears 3/4 trousers (bare shins = summer). February in Chelyabinsk: the shin mesh (Object_30)
    gets a trouser material = mat6mat's tint chain fed by the texture's average colour + fabric noise"""
    if D.materials.get('M_Shin'): return
    import numpy as np
    src = D.materials['mat6mat']; m = src.copy(); m.name = 'M_Shin'; nt = m.node_tree
    img = next(n for n in nt.nodes if n.type == 'TEX_IMAGE')
    px = np.empty(len(img.image.pixels), dtype=np.float32); img.image.pixels.foreach_get(px)
    px = px.reshape(-1, 4); px = px[px[:, 3] > 0.5]
    avg = np.median(px[:, :3], axis=0)
    rgb = nt.nodes.new('ShaderNodeRGB'); rgb.outputs[0].default_value = (*avg, 1)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 6
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.85; mr.inputs['To Max'].default_value = 1.08
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mu = nt.nodes.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs['Factor'].default_value = 1.0
    nt.links.new(rgb.outputs[0], mu.inputs['A']); nt.links.new(mr.outputs[0], mu.inputs['B'])
    for l in list(img.outputs['Color'].links):
        to = l.to_socket; nt.links.remove(l); nt.links.new(mu.outputs['Result'], to)
    nt.nodes.remove(img)
    bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])
    D.objects['Object_30'].data.materials[0] = m
    print('shin trousers: avg', avg)

install_all()
install_shin()
hair_keys()
if not D.objects.get('HAIR_Pony_SRC'):
    print('call build_pony_source(rig) with a test kid')
print('wardrobe ready')
