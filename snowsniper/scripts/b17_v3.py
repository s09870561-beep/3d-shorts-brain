"""v3 scene fixes from the 15-agent review panel (reviews/00_DIRECTOR_SUMMARY.md). Re-runnable.
Run after b7_fx.py (new FX objects) and b12_ice.py:
  blender -b snowsniper.blend --python run_bg.py -- --pre b7_fx.py,b12_ice.py,b17_v3.py --save
- RIFLE_E_EYE: 7.5 cm behind his scope's eyepiece (PU eye relief). It sat between objective and eyepiece, so his
  eye floated under the tube and his chin rested on the receiver (#11).
- ENEMY_USHANKA: the fur hat from the already-imported 'Russian soldier' (Chernov-Egor, CC BY) on his head bone; the
  recoloured copy of Simo's hood (ENEMY_HAT) is hidden (#21: the second character needs his own silhouette).
- SCOPE_BERM: a snow crest only the enemy-scope views show (s_shots toggles it), so your hood is hidden and the only
  giveaways are the cloud, the puff and the flash (#10).
- Lights: FILL_SNOWBOUNCE (S13/S17 POV), RIM_ENEMY (S16), EYE_CATCH + CHIN_BOUNCE (S01/S22 face), MOON (S18 night).
- Hospital: window 900 W, warm ceiling fill, calendar key, bulb/shade emission down (#15).
- MAT_SNOWSUIT: the Wave 'weave' bump is removed (moire at ~2.4 px period, #20). Strap/belt cut edges smoothed in
  rest space before the armature (staircase edges).
- Rifle stock: less orange lacquer (Hue/Sat on 'Main').
"""
import bpy, bmesh, math, sys
from mathutils import Vector, Matrix
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import importlib, layout, pose_lib as P, simo_pose
for _m in (layout, P, simo_pose):
    importlib.reload(_m)

O = bpy.data.objects
C = {c.name: c for c in bpy.data.collections}


def world(o):
    if o.parent is None:
        return o.matrix_basis.copy()
    return world(o.parent) @ o.matrix_parent_inverse @ o.matrix_basis


def kelvin(t):
    """Approximate blackbody RGB (good enough for light colours)."""
    tab = {2700: (1.0, 0.66, 0.37), 3000: (1.0, 0.71, 0.42), 4500: (1.0, 0.84, 0.68), 5500: (1.0, 0.93, 0.86),
           6500: (1.0, 0.98, 0.98), 9000: (0.80, 0.87, 1.0), 11000: (0.74, 0.83, 1.0)}
    return tab[t]


def light(name, kind, energy, temp, size=0.1, col='06_Lights'):
    ob = O.get(name)
    if ob is None:
        ld = bpy.data.lights.new(name, kind)
        ob = bpy.data.objects.new(name, ld)
        C[col].objects.link(ob)
    ob.data.color = kelvin(temp)
    ob.data.energy = energy
    if kind == 'AREA':
        ob.data.size = size
    elif kind in ('POINT', 'SPOT'):
        ob.data.shadow_soft_size = size
    elif kind == 'SUN':
        ob.data.angle = math.radians(0.6)
    return ob


# ---------------- enemy eye on his scope ----------------
re_ = O['RIFLE_E']
Rw = world(re_)
fwdE = (Rw.to_3x3() @ Vector((0, 1, 0))).normalized()          # toward his muzzle
ep = O['RIFLE_E_SCOPE_EYEPIECE'].matrix_world.translation.copy()
eye_t = ep - fwdE * 0.075
eo = O['RIFLE_E_EYE']
loc = Rw.inverted() @ eye_t
eo.matrix_basis = eo.matrix_parent_inverse.inverted() @ Matrix.Translation(loc)
bpy.context.view_layer.update()
erig, eroot = O['ENEMY_RIG'], O['ENEMY_ROOT']
E = layout.ENEMY.copy()
E.z = layout.ground_z(E.x, E.y) + 0.17
simo_pose.pose(erig, eroot, re_, facing=math.pi, base_loc=E, chest_yaw=-4.0)
bpy.context.view_layer.update()
print('b17 enemy eye', tuple(round(v, 3) for v in P.head(erig, 'eye_r_013')), 'eyepiece', tuple(round(v, 3) for v in ep))

# ---------------- the ushanka ----------------
src = O.get('lib_rus_soldier_Material.005_0')
hat = O.get('ENEMY_USHANKA')
if src is not None:
    Ms = world(src)
    if hat is None:
        me = src.data.copy()
        me.name = 'ENEMY_USHANKA'
        me.transform(Ms)                                   # bake the soldier-space transform into the mesh
        hat = bpy.data.objects.new('ENEMY_USHANKA', me)
        C['03_Characters'].objects.link(hat)
    hat.parent = None
    # soldier space: up +Z, face -Y, eyes ~(-5.005, -0.03, 1.655). Enemy head bone: X = crown, Y = back, Z = his right
    e_s = Vector((-5.005, -0.03, 1.655))
    HM = erig.matrix_world @ erig.pose.bones['head_07'].matrix
    R3 = HM.to_3x3()
    Xh, Yh, Zh = (R3.col[0].normalized(), R3.col[1].normalized(), R3.col[2].normalized())
    rot = Matrix((-Zh, Yh, Xh)).transposed().to_4x4()      # columns: soldier x, y, z in world
    el, er = P.head(erig, 'eye_l_011'), P.head(erig, 'eye_r_013')
    e_e = (el + er) / 2
    s = 0.95
    T = Matrix.Translation(e_e + Xh * 0.004) @ rot @ Matrix.Diagonal((s, s, s, 1.0)) @ Matrix.Translation(-e_s)
    hat.parent = erig
    hat.parent_type = 'BONE'
    hat.parent_bone = 'head_07'
    bpy.context.view_layer.update()
    hat.matrix_world = T
    for n in ('ENEMY_HAT', 'ENEMY_HATBAND'):
        if n in O:
            O[n].hide_render = True
            O[n].hide_set(True)
    print('b17 ushanka on', hat.parent_bone)

# ---------------- SCOPE_BERM ----------------
hood = O['SIMO_HOOD'].evaluated_get(bpy.context.evaluated_depsgraph_get())
hme = hood.to_mesh()
top = max((hood.matrix_world @ v.co).z for v in hme.vertices)
hood.to_mesh_clear()
sp = O['RIFLE_E_SCOPE_LENS'].matrix_world.translation
slope = (sp.z - top) / (sp.y - 0.0)
YB = 0.62
crest = top - 0.02 + slope * YB                         # the sight line over the hood top, minus 2 cm, at the berm
bm = bmesh.new()
nx, ny = 28, 12
X0, X1, Y0, Y1 = -0.19, 0.31, YB - 0.16, YB + 0.18
verts = []
for j in range(ny + 1):
    row = []
    for i in range(nx + 1):
        x = X0 + (X1 - X0) * i / nx
        y = Y0 + (Y1 - Y0) * j / ny
        u = (x - (X0 + X1) / 2) / ((X1 - X0) / 2)
        v = (y - YB) / ((Y1 - Y0) / 2)
        g = layout.ground_z(x, y)
        hump = max(0.0, 1 - u * u) ** 0.6 * max(0.0, 1 - v * v) ** 0.9
        from mathutils import noise
        lump = 0.018 * noise.noise(Vector((x * 14, y * 14, 2.0))) + 0.012 * noise.noise(Vector((x * 37, y * 37, 5.0)))
        z = g - 0.03 + (crest - g + 0.03) * hump + lump * hump
        row.append(bm.verts.new((x, y, z)))
    verts.append(row)
for j in range(ny):
    for i in range(nx):
        bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
me = bpy.data.meshes.get('SCOPE_BERM') or bpy.data.meshes.new('SCOPE_BERM')
bm.to_mesh(me)
bm.free()
for p_ in me.polygons:
    p_.use_smooth = True
me.materials.clear()
me.materials.append(bpy.data.materials['MAT_SNOW'])
berm = O.get('SCOPE_BERM') or bpy.data.objects.new('SCOPE_BERM', me)
if not berm.users_collection:
    C['01_Terrain'].objects.link(berm)
berm.hide_render = True
print('b17 berm crest', round(crest, 3), 'hood top', round(top, 3))

# ---------------- lights ----------------
light('FILL_SNOWBOUNCE', 'AREA', 0.0, 9000, size=1.0)
light('RIM_ENEMY', 'AREA', 0.0, 9000, size=0.3)
light('EYE_CATCH', 'POINT', 0.0, 3000, size=0.08)
light('CHIN_BOUNCE', 'AREA', 0.0, 4500, size=0.4)
mo = light('MOON', 'SUN', 0.0, 11000)
for n in ('FILL_SNOWBOUNCE', 'RIM_ENEMY', 'EYE_CATCH', 'CHIN_BOUNCE', 'MOON'):
    O[n].data.energy = 0.0

# ---------------- hospital ----------------
O['H_LIGHT_WIN'].data.energy = 900.0
O['H_LIGHT_WIN'].data.color = kelvin(6500)
so = bpy.data.materials.get('MAT_H_SNOWOUT')
if so:
    b_ = next(n for n in so.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    b_.inputs['Emission Strength'].default_value = 6.0
shade = O['H_LAMP_SHADE'].matrix_world.translation
fc = light('H_FILL_CEIL', 'AREA', 70.0, 2700, size=0.6)
fc.location = shade + Vector((0, 0, 0.06))
fc.rotation_euler = (math.pi, 0, 0)          # area lights face -Z: flip to face +Z, the ceiling
fc.data.shape = 'DISK'
cal = O['H_CAL_BOARD'].matrix_world.translation
kc = light('H_KEY_CAL', 'SPOT', 40.0, 5500, size=0.15)
kc.location = cal + Vector((1.1, -0.9, 0.55))          # from the window side, raking across the page
kc.rotation_mode = 'QUATERNION'
kc.rotation_quaternion = (cal - kc.location).to_track_quat('-Z', 'Y')
kc.data.spot_size = math.radians(40)
kc.data.spot_blend = 0.6
for n in ('MAT_H_BULB', 'MAT_H_ENAMEL_IN'):
    m = bpy.data.materials.get(n)
    if m:
        for nd in m.node_tree.nodes:
            if nd.type == 'EMISSION':
                nd.inputs['Strength'].default_value = min(nd.inputs['Strength'].default_value, 3.0)
            if nd.type == 'BSDF_PRINCIPLED' and nd.inputs['Emission Strength'].default_value > 3.0:
                nd.inputs['Emission Strength'].default_value = 3.0

# ---------------- suit weave, strap edges ----------------
st = bpy.data.materials['MAT_SNOWSUIT']
for nd in list(st.node_tree.nodes):
    if nd.type == 'TEX_WAVE':
        st.node_tree.nodes.remove(nd)
        print('b17 weave removed')
for n in ('SIMO_STRAP', 'SIMO_BELT', 'E__SIMO_STRAP', 'E__SIMO_BELT'):
    o = O.get(n)
    if o is None or o.type != 'MESH':
        continue
    me = o.data
    bmx = bmesh.new()
    bmx.from_mesh(me)
    edge_v = {v.index for e in bmx.edges if e.is_boundary for v in e.verts}
    bmx.free()
    vg = o.vertex_groups.get('CUT_EDGE') or o.vertex_groups.new(name='CUT_EDGE')
    vg.add(list(edge_v), 1.0, 'REPLACE')
    md = o.modifiers.get('EDGE_RELAX') or o.modifiers.new('EDGE_RELAX', 'SMOOTH')
    md.factor = 1.0
    md.iterations = 12
    md.vertex_group = 'CUT_EDGE'
    i0 = o.modifiers.find('EDGE_RELAX')
    if i0 > 0:
        o.modifiers.move(i0, 0)                      # before the armature: relax the cut in rest space
    print('b17 relaxed', n, len(edge_v), [m.type for m in o.modifiers])

# ---------------- rifle stock ----------------
mm = bpy.data.materials.get('Main')
if mm and not mm.node_tree.nodes.get('V3_HUESAT'):
    bsdf = next(n for n in mm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
    lk = bsdf.inputs['Base Color'].links
    if lk:
        srcs = lk[0].from_socket
        hs = mm.node_tree.nodes.new('ShaderNodeHueSaturation')
        hs.name = 'V3_HUESAT'
        hs.inputs['Hue'].default_value = 0.49
        hs.inputs['Saturation'].default_value = 0.74
        hs.inputs['Value'].default_value = 0.85
        mm.node_tree.links.new(srcs, hs.inputs['Color'])
        mm.node_tree.links.new(hs.outputs['Color'], bsdf.inputs['Base Color'])
        print('b17 stock hue/sat')
print('b17 ok')
