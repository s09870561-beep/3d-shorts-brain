# Meteor reel - BLOCKING PASS for Gate 2 (timing, camera, staging) on all 26 shots of SHOT_TABLE_v1.
# Real: camera moves, kids (sit / run / duck), shards, city. Stand-ins (prefix BK_): rock, burst, dome, light line,
# dots, hero shard, teacher (tall kid rig). HUD clock / pops / captions are burned in by mux_playblast.py, not 3D yet.
import bpy, bmesh, math, random
from mathutils import Vector, Euler, Matrix, Quaternion, noise
D = bpy.data; sc = bpy.context.scene
sc.frame_set(400)
exec(open(r"D:\3d shorts\meteor\scripts\m12_kids.py", encoding='utf-8').read())
exec(open(r"D:\3d shorts\meteor\scripts\m16_wardrobe.py", encoding='utf-8').read())
FX = D.collections['06_FX']; V = Vector; random.seed(30)
for o in [o for o in D.objects if o.name.startswith('BK_')]: D.objects.remove(o, do_unlink=True)

def fcs(idb):
    if not (idb.animation_data and idb.animation_data.action): return []
    return [fc for l in idb.animation_data.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
def vis(o, *ranges):
    for fr, hid in [(1, True)] + [k for a, b in ranges for k in ((a, False), (b + 1, True))]:
        o.hide_render = hid; o.hide_viewport = hid
        o.keyframe_insert('hide_render', frame=fr); o.keyframe_insert('hide_viewport', frame=fr)
def clear_vis(o):
    for fc in fcs(o):
        if fc.data_path in ('hide_render', 'hide_viewport'):
            for l in o.animation_data.action.layers:
                for s in l.strips:
                    for cb in s.channelbags:
                        if fc in list(cb.fcurves): cb.fcurves.remove(fc)
def vis_tree(root, *ranges):
    for o in [root] + list(root.children_recursive):
        if o.type == 'MESH': clear_vis(o); vis(o, *ranges)
def kloc(o, keys, interp='BEZIER', path='location'):
    for fr, v in keys: setattr(o, path, v); o.keyframe_insert(path, frame=fr)
    for fc in fcs(o):
        if fc.data_path == path:
            for k in fc.keyframe_points: k.interpolation = interp
def emis(name, rgb, st, alpha=1.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = (*rgb, 1); e.inputs[1].default_value = st
    if alpha < 1:
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = alpha
        nt.links.new(t.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
        m.surface_render_method = 'BLENDED'
    else: nt.links.new(e.outputs[0], out.inputs[0])
    return m
def mesh_ob(name, build, mat):
    me = D.meshes.get(name) or D.meshes.new(name); me.clear_geometry(); me.materials.clear()
    bm = bmesh.new(); build(bm); bm.to_mesh(me); bm.free(); me.materials.append(mat)
    o = D.objects.new(name, me); FX.objects.link(o); o.visible_shadow = False; return o

# ------------------------------------------------------------------ camera
rig = D.objects['CAM_RIG_MASTER']; cam = D.objects['CAM_Main']; cd = cam.data
KEEP = [(1, 83), (448, 535), (665, 697)]
for idb in (rig, cd):
    for fc in fcs(idb):
        for k in reversed(list(fc.keyframe_points)):
            if not any(a <= round(k.co.x) <= b for a, b in KEEP): fc.keyframe_points.remove(k)
SEG = {}
def shot(keys, ease='BEZIER', direct='AUTO'):
    """keys: (frame, eye, target, lens). The last key holds (CONSTANT) unless the next shot continues from it."""
    prev = None
    for fr, eye, tgt, lens in keys:
        e = (V(tgt) - V(eye)).to_track_quat('-Z', 'Y').to_euler('XYZ', prev) if prev else (V(tgt) - V(eye)).to_track_quat('-Z', 'Y').to_euler('XYZ')
        prev = e; rig.location = eye; rig.rotation_euler = e; cd.lens = lens
        rig.keyframe_insert('location', frame=fr); rig.keyframe_insert('rotation_euler', frame=fr); cd.keyframe_insert('lens', frame=fr)
        SEG[fr] = (ease, direct)
    SEG[keys[-1][0]] = ('CONSTANT', 'AUTO')
EYE = (0.45, -2.025, 1.25); up8 = math.tan(math.radians(8))
def win(y, z=1.25): return ((0.45, y, z), (0.45, y + 10, z + 10 * up8))
C = V((0, -9000, 13000)); C2 = C + V((0, -500, 0)); BURST = V((-213, 1365, 340)); SCH = V((0, 0, 3))
# S01C dolly back, overshoot, settle  -> S02A rush through the glass and up
shot([(84, *win(-2.025), 35), (104, (0.42, -6.75, 1.80), (0.40, 1.0, 0.95), 24), (112, (0.42, -6.55, 1.76), (0.40, 1.0, 0.97), 24),
      (118, (0.42, -6.54, 1.76), (0.40, 1.0, 0.98), 24), (124, (0.45, 0.1, 1.75), (-1.5, 30, 8), 24), (130, (-30, 190, 75), (-120, 760, 260), 30)])
shot([(131, C + V((-70, -26, 14)), C, 30), (138, C + V((-20, -46, 5)), C + V((0, 0, 1)), 35), (157, C + V((2, -52, 2)), C + V((3, 0, 1)), 40)], 'CUBIC', 'EASE_OUT')
shot([(158, C + V((-40, -50, 12)), C, 35), (164, C + V((-72, -30, 24)), C + V((6, 0, 0)), 35), (189, C + V((-68, -33, 23)), C + V((8, 0, 0)), 35)], 'CUBIC', 'EASE_OUT')
shot([(190, C2 + V((-0.9, -0.9, 0.35)), C2 + V((0.6, 0, 0)), 85), (196, C2 + V((-0.22, -0.62, 0.07)), C2, 85), (207, C2 + V((-0.18, -0.62, 0.06)), C2, 85),
      (212, C2 + V((-0.18, -0.62, 0.06)), C2 + V((0.15, 0.1, 0.02)), 70), (219, C2 + V((-0.10, -0.60, 0.06)), C2 + V((8, 3, 0.4)), 50)], 'CUBIC', 'EASE_OUT')
shot([(220, (6, 11, -5.8), (-14, 120, 2), 20), (282, (5.5, 11, -5.8), (-14, 120, 17), 20)], 'SINE', 'EASE_IN_OUT')
shot([(283, (24, 4, 7.5), (-190, 1380, 190), 85), (349, (24.6, 4, 7.5), (-200, 1380, 193), 85)], 'LINEAR')
shot([(350, (20, -40, 18), (-20, 260, 60), 24), (370, (-110, -230, 190), (0, 170, 0), 24), (402, (-60, -255, 195), (0, 170, 0), 24)], 'CUBIC', 'EASE_OUT')
shot([(403, (-60, -255, 195), (0, 170, 0), 24), (440, (36, 30, 4), (-60, 700, 40), 33), (447, (36, 31, 3.6), (-60, 700, 42), 35)], 'SINE', 'EASE_IN_OUT')
shot([(536, (-0.75, -2.85, 1.42), (0.35, 0, 1.30), 35), (553, (-0.70, -2.80, 1.42), (0.45, 0, 1.30), 35), (565, (-0.62, -2.75, 1.40), (2.85, -1.75, 1.25), 50),
      (594, (-0.45, -2.68, 1.40), (2.85, -1.75, 1.22), 50), (597, (-0.45, -2.68, 1.44), (2.85, -1.75, 1.24), 50)])
shot([(598, (2.55, -5.15, 1.34), (0.5, -2.2, 0.95), 28), (612, (2.50, -5.10, 0.30), (0.6, -3.0, 0.46), 28), (620, (2.50, -5.10, 0.35), (0.6, -3.0, 0.45), 28),
      (635, (2.46, -5.08, 0.35), (0.6, -3.0, 0.45), 28)])
shot([(636, (-2.28, -3.06, 0.40), (-2.34, 0, 1.12), 26), (664, (-2.28, -2.91, 0.41), (-2.34, 0, 1.16), 26)], 'LINEAR')
TGT = min((o for o in D.objects if o.name.startswith('CITY_P')), key=lambda o: (o.location - V((-20, 330, -7))).length).location.copy()
shot([(698, (0.45, -1.6, 1.5), (0.45, -5.5, 0.9), 24), (710, (0.8, 15, 3.0), (0, 0, 0.5), 24), (718, (34, 24, 34), (0, 45, -4), 24), (726, (38, -30, 88), (-6, 240, -7), 24),
      (740, (32, -75, 138), (-12, 310, -7), 24), (753, (26, -95, 165), (-16, 330, -7), 24), (809, (-95, -20, 330), (-25, 400, -7), 24)], 'SINE', 'EASE_IN_OUT')
shot([(810, (-95, -20, 330), (-25, 400, -7), 24), (818, (-92, -14, 322), (-25, 395, -7), 24), (853, TGT + V((22, -78, 44)), TGT + V((0, 0, 6)), 35)], 'SINE', 'EASE_IN')
SH = V((0.20, -3.02, 0.889))
shot([(854, SH + V((-0.62, -0.80, 0.42)), SH + V((0, 0, 0.15)), 55), (878, SH + V((0.02, -0.92, 0.30)), SH + V((0, 0, 0.07)), 70),
      (894, SH + V((0.12, -0.90, 0.28)), SH + V((0, 0, 0.03)), 78)], 'SINE', 'EASE_IN_OUT')
shot([(895, (-0.35, -3.55, 1.30), (2.75, -2.0, 1.22), 70), (924, (-0.18, -3.46, 1.30), (2.75, -2.0, 1.22), 70), (936, (-0.17, -3.46, 1.30), (2.75, -2.0, 1.22), 70)], 'LINEAR')
shot([(937, (-1.75, -4.36, 0.30), (-1.30, -3.80, 0.34), 24), (954, (1.08, -4.40, 0.29), (1.30, -3.82, 0.34), 24), (960, (1.14, -4.40, 0.29), (1.33, -3.82, 0.35), 24),
      (997, (1.18, -4.36, 0.30), (1.33, -3.82, 0.37), 26)], 'SINE', 'EASE_OUT')
shot([(998, (1.18, -4.36, 0.32), (1.2, -3.2, 0.6), 26), (1005, (0.85, -4.0, 1.35), (0.6, 2, 1.8), 24), (1012, (0.45, -2.0, 1.5), (0.0, 12, 3.5), 24), (1030, (-2, 34, 13), (-60, 420, 70), 24), (1060, (-3, 41, 15), (-64, 420, 78), 24)], 'SINE', 'EASE_IN_OUT')
shot([(1061, *win(-2.35), 35), (1095, *win(-2.12), 35)], 'LINEAR')
whip = math.radians(112); P = V((0.45, -2.12, 1.25)); dirw = V((math.sin(whip), math.cos(whip), -0.10))
shot([(1096, P, P + V((0, 10, 10 * up8)), 35), (1102, P + V((0, -0.05, 0)), P + dirw * 5, 32), (1112, P + V((0.02, -0.1, 0)), P + dirw * 5, 30),
      (1115, P + V((0.02, -0.1, 0.05)), P + dirw * 5 + V((0, 0, 0.2)), 30), (1124, V((0.62, -2.3, 0.33)), V((3.2, -3.4, 0.55)), 28), (1128, V((0.62, -2.3, 0.37)), V((3.2, -3.4, 0.55)), 28)])
shot([(1129, V((0.62, -2.3, 0.37)), V((3.2, -3.4, 0.55)), 28), (1135, V((0.62, -2.3, 0.37)), V((3.2, -3.4, 0.60)), 28)], 'LINEAR')
# loop lock: copy the exact frame-1 values
sc.frame_set(1); l1, r1, n1 = rig.location.copy(), rig.rotation_euler.copy(), cd.lens
for f in (1136, 1143):
    rig.location = l1; rig.rotation_euler = r1; cd.lens = n1
    rig.keyframe_insert('location', frame=f); rig.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
for idb in (rig, cd):
    for fc in fcs(idb):
        fc.update()
        for k in fc.keyframe_points:
            f = round(k.co.x)
            if f in SEG: k.interpolation, k.easing = SEG[f]
            if f in (83, 535, 697, 1136): k.interpolation = 'CONSTANT'
            if fc.data_path == 'lens' and f == 1: k.interpolation = 'CONSTANT'

# ------------------------------------------------------------------ space set (S02)
rk = mesh_ob('BK_Rock', lambda bm: bmesh.ops.create_icosphere(bm, subdivisions=5, radius=9.0), D.materials.get('M_RockStandin') or D.materials.new('M_RockStandin'))
for v in rk.data.vertices:
    n_ = v.co.normalized(); f = noise.fractal(n_ * 1.6, 1.0, 2.0, 5) * .22 - max(0, noise.noise(n_ * 3.1) - .25) * .35
    v.co = n_ * 9.0 * (1 + f); v.co.x *= 1.15
rk.data.polygons.foreach_set('use_smooth', [True] * len(rk.data.polygons))
rm = rk.data.materials[0]; rm.use_nodes = True; b = next(n for n in rm.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
b.inputs['Base Color'].default_value = (0.11, 0.085, 0.07, 1); b.inputs['Roughness'].default_value = 0.85
halo = mesh_ob('BK_Plasma', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=12.5), emis('M_BK_Plasma', (1.0, 0.55, 0.22), 1.6, 0.06))
halo.data.polygons.foreach_set('use_smooth', [True] * len(halo.data.polygons))
def cone(bm): bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=26, radius2=8.0, depth=260, matrix=Matrix.Translation((-133, 0, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'Y'))
tail = mesh_ob('BK_Tail', cone, emis('M_BK_Tail', (1.0, 0.50, 0.20), 1.8, 0.14))
for o in (halo, tail): o.parent = rk
rk.rotation_euler = (0, 0, 0)
kloc(rk, [(1, C), (207, C), (208, C2 + V((-60, 34, 5))), (211, C2 + V((45, 34, 6))), (219, C2 + V((420, 34, 12)))], 'LINEAR')
for fc in fcs(rk):
    for k in fc.keyframe_points:
        if round(k.co.x) == 207: k.interpolation = 'CONSTANT'
for o in (rk, halo, tail): vis(o, (131, 219))
def streaks(bm):
    r = random.Random(2)
    for _ in range(110):
        a = r.uniform(0, 6.283); d = r.uniform(22, 90); x = r.uniform(-500, 900); L_ = r.uniform(12, 45); w = r.uniform(.05, .16)
        m = Matrix.Translation((x, math.cos(a) * d, math.sin(a) * d)) @ Matrix.Diagonal((L_, w, w, 1)); bmesh.ops.create_cube(bm, size=1, matrix=m)
st = mesh_ob('BK_Streaks', streaks, emis('M_BK_Streak', (1.0, 0.82, 0.6), 4.0)); st.location = C
kloc(st, [(119, C + V((350, 0, 0))), (176, C + V((-100, 0, 0))), (219, C + V((-800, 0, 0)))], 'LINEAR'); vis(st, (131, 189))
def block(bm): bmesh.ops.create_cube(bm, size=1, matrix=Matrix.Diagonal((34, 11, 18, 1)))
gb = mesh_ob('BK_GhostBlock', block, D.materials['M_Ghost']); gb.location = C + V((8, 26, 0)); vis(gb, (138, 157))
kloc(gb, [(138, (1, 1, .01)), (148, (1, 1, 1))], 'SINE', 'scale')
if not D.objects.get('BULLET'):
    with D.libraries.load(r"D:\3d shorts\sniper\sniper_v2_FINAL_LOCK.blend", link=False) as (a, t): t.objects = ['BULLET']
bl = D.objects['BULLET']
for c in list(bl.users_collection): c.objects.unlink(bl)
FX.objects.link(bl); bl.animation_data_clear(); bl.parent = None; bl.constraints.clear(); bl.modifiers.clear(); bl.hide_set(False)
mx = max(range(3), key=lambda i: bl.data and (max(v.co[i] for v in bl.data.vertices) - min(v.co[i] for v in bl.data.vertices)))
ext = max(v.co[mx] for v in bl.data.vertices) - min(v.co[mx] for v in bl.data.vertices)
bl.rotation_mode = 'XYZ'; bl.scale = [0.17 / ext] * 3
base = {0: (0, 0, 0), 1: (0, 0, -math.pi / 2), 2: (0, math.pi / 2, 0)}[mx]
kloc(bl, [(190, C2), (207, C2), (219, C2 + V((0.05, 0.10, 0.02)))]); kloc(bl, [(207, base), (219, (base[0] + 1.0, base[1] + .5, base[2] + .9))], 'SINE', 'rotation_euler')
vis(bl, (190, 219))

# ------------------------------------------------------------------ flash, dome, light line, dots
bu = mesh_ob('BK_Burst', lambda bm: bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1), emis('M_BK_Burst', (1.0, 0.86, 0.66), 60.0))
bu.location = BURST; vis(bu, (220, 282), (1075, 1136))
kloc(bu, [(220, [18] * 3), (223, [26] * 3), (230, [150] * 3), (242, [70] * 3), (248, [115] * 3), (282, [12] * 3), (1074, [1] * 3), (1086, [50] * 3), (1136, [190] * 3)], 'SINE', 'scale')
for n, rr in (('METEOR_Head', (1, 157)), ('METEOR_Corona', (1, 157)), ('METEOR_SkyGlow', (1, 157)), ('METEOR_Streak', (1, 157))):
    o = D.objects.get(n)
    if o: clear_vis(o); vis(o, rr)
def dome_(bm): bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1)
dm = mesh_ob('BK_Dome', dome_, D.materials['M_Ghost']); dm.location = (BURST.x, BURST.y + 900, -7)
kloc(dm, [(380, [900] * 3), (433, [1500] * 3), (447, [1750] * 3)], 'SINE', 'scale'); vis(dm, (403, 447))
cu = D.curves.get('BK_Line') or D.curves.new('BK_Line', 'CURVE'); cu.splines.clear(); cu.dimensions = '3D'; cu.bevel_depth = 1.1
sp = cu.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (*BURST, 1); sp.points[1].co = (*SCH, 1)
cu.materials.clear(); cu.materials.append(emis('M_BK_Line', (1, 0.95, 0.85), 12.0))
ln = D.objects.new('BK_Line', cu); FX.objects.link(ln); vis(ln, (356, 402))
for f, e in ((356, 0.0), (358, 1.0)): cu.bevel_factor_end = e; cu.keyframe_insert('bevel_factor_end', frame=f)
tiles = sorted([o for o in D.objects if o.name.startswith('CITY_P') and o.instance_type == 'COLLECTION'], key=lambda o: (o.location - V((-213, 500, 0))).length)
pale = emis('M_BK_Dot', (0.65, 0.85, 1.0), 6.0); peach = emis('M_BK_DotPeach', (0.91, 0.48, 0.25), 7.0); glint = emis('M_BK_Glint', (1, 1, 1), 25.0)
def group(name, locs, mat, rad, *rng):
    def bld(bm):
        for p in locs: bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad, matrix=Matrix.Translation(p))
    o = mesh_ob(name, bld, mat); vis(o, *rng); return o
tops = [t.location + V((random.uniform(-12, 12), -8, random.uniform(14, 26))) for t in tiles]
for g in range(8):
    sel = tops[g * len(tops) // 8:(g + 1) * len(tops) // 8]
    group(f'BK_Glint{g}', [p + V((0, random.uniform(-5, 5), -8)) for p in sel], glint, 2.2, (722 + g * 4, 728 + g * 4))
    group(f'BK_Dots{g}', sel, pale, 3.2, (728 + g * 8, 853))
group('BK_DotsKids', [TGT + V((random.gauss(0, 18), random.gauss(-9, 3), random.uniform(2, 27))) for _ in range(26)], peach, 1.5, (818, 853))
# whiteout card glued to the lens
wm = emis('M_BK_White', (1.0, 0.97, 0.92), 3.0, 0.5)
wc = mesh_ob('BK_White', lambda bm: bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.2), wm); wc.parent = cam; wc.location = (0, 0, -0.04)
mixn = next(n for n in wm.node_tree.nodes if n.type == 'MIX_SHADER')
for f, a in ((1, .22), (10, 0), (222, 0), (227, 1), (236, .85), (262, 0), (1074, 0), (1090, .02), (1120, .05), (1129, .45), (1135, 1), (1137, 1), (1143, .22)):
    mixn.inputs[0].default_value = a; mixn.inputs[0].keyframe_insert('default_value', frame=f)
vis(wc, (1, 10), (222, 262), (1074, 1143))
# hero shard (S10C)
def shard(bm):
    pts = [(-.10, -.03), (-.02, -.11), (.09, -.05), (.12, .05), (.01, .13), (-.07, .07)]
    f = bm.faces.new([bm.verts.new((x * .75, y * .75, 0)) for x, y in pts]); r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, .005), verts=[v for v in r['geom'] if isinstance(v, bmesh.types.BMVert)])
hs = mesh_ob('BK_HeroShard', shard, D.materials['M_ShardEdge'])
kloc(hs, [(854, SH + V((0, 0, .34))), (872, SH + V((0, 0, .16))), (878, SH), (881, SH + V((.01, 0, .012))), (885, SH + V((.015, 0, 0)))], 'QUAD')
for fc in fcs(hs):
    for k in fc.keyframe_points: k.easing = 'EASE_IN' if round(k.co.x) == 854 else 'AUTO'
kloc(hs, [(854, (1.1, .5, 0)), (878, (6.45, .1, 2.2)), (885, (6.283, 0, 2.35))], 'LINEAR', 'rotation_euler'); vis(hs, (854, 997))

# ------------------------------------------------------------------ kids
WHO = list(KID_LOOKS.items())
# S01C: class of eight at their desks, all staring at the glow
for i, (r, c) in enumerate(((0, 2), (0, 3), (1, 2), (1, 3), (2, 2), (2, 3), (0, 1), (1, 1))):
    ch = D.objects[f'CHAIR_{r}{c}'].location; nm = f'KID_S{i}'
    root, rg = make_kid(nm, (ch.x, ch.y, 0), 90 + random.uniform(-6, 6), random.uniform(1.32, 1.42), 'KID_sit', offset=random.randint(0, 80))
    lk = WHO[(i * 3 + 1) % 7][1]; style_kid(nm, lk[0], lk[1], lk[2], WHO[(i * 2 + 3) % 7][1][3], lk[4]); bpy.context.view_layer.update()
    hip = (rg.matrix_world @ rg.pose.bones[bone(rg, 'Hips')].head); root.location += V((ch.x - hip.x, ch.y - hip.y, 0.54 - hip.z))
    t = D.objects.new(nm + '_TLook', None); KC.objects.link(t); t.location = (0.2, 8, 3)
    for k, inf in (('Head', .75), ('Neck', .4)):
        con = rg.pose.bones[bone(rg, k)].constraints.new('DAMPED_TRACK'); con.target = t; con.track_axis = 'TRACK_Z'; con.influence = inf
    vis_tree(root, (84, 130))
# window kids: stand back, run in (493-508), hit the glass; bolt for the desks on the order (598-607)
for i, (nm, x, y, h, lean, hands) in enumerate(WINDOW_CAST):
    root = D.objects[nm]; rg = D.objects[nm + '_KID_SRC_Rig']; d = random.randint(0, 5); q = root.rotation_quaternion.copy()
    back = V((x * .7 + random.uniform(-.2, .2), -2.15 - random.uniform(0, .25) + (0 if y > -.6 else -.2), 0)); home = V((x, y, 0))
    kloc(root, [(448, back), (488 + d, back), (505 + d, home + V((0, .05, 0))), (509 + d, home), (597 + d // 2, home), (607 + d // 2, home + V((.25, -2.0, -.12)))], 'SINE')
    for f, qq in ((448, q), (597 + d // 2, q), (601 + d // 2, Quaternion((0, 0, 1), math.radians(170)) @ q)):
        root.rotation_quaternion = qq; root.keyframe_insert('rotation_quaternion', frame=f)
    tr = rg.animation_data.nla_tracks.new(); tr.name = 'run'
    for a_, b_ in ((487 + d, 508 + d), (597 + d // 2, 612)):
        s_ = tr.strips.new(f'run{a_}', a_, D.actions['KID_run']); s_.action_frame_end = s_.action_frame_start + min(b_ - a_, 18); s_.repeat = max(1.0, (b_ - a_) / 18)
        s_.blend_in = 3; s_.blend_out = 4; s_.extrapolation = 'NOTHING'
    for pb in rg.pose.bones:
        for con in pb.constraints:
            full = con.influence
            for f, inf in ((448, 0 if con.type != 'DAMPED_TRACK' else full), (500 + d, 0 if con.type != 'DAMPED_TRACK' else full), (508 + d, full), (596, full), (600, 0)):
                con.influence = inf; con.keyframe_insert('influence', frame=f)
    vis_tree(root, (440, 606))
for i in range(1, 7): vis_tree(D.objects[f'KID_U{i}'], (605, 997), (1096, 1135))
# peach outline only while it is drawn (it stayed on as a dead black line)
o = D.objects['FX_PeachOutline']; clear_vis(o); vis(o, (54, 92), (508, 535))
# loop lock for the sky: everything that belongs to the fireball returns to its frame-1 state under the whiteout
for o in [o for o in D.objects if o.name.startswith(('METEOR_', 'L_Fireball'))]:
    mats = [m_.node_tree for m_ in o.data.materials if m_] if o.type == 'MESH' else []
    for idb in (o, o.data if o.data else None, *mats):
        if idb is None: continue
        for fc in fcs(idb):
            if fc.data_path.startswith('hide_') or max(k.co.x for k in fc.keyframe_points) > 1100: continue
            v1, ve = fc.evaluate(1), fc.evaluate(1135); fc.keyframe_points[-1].interpolation = 'LINEAR'
            for f, v in ((1135, ve), (1136, v1), (1143, v1)): fc.keyframe_points.insert(f, v).interpolation = 'CONSTANT'
for n in ('METEOR_Head', 'METEOR_Corona', 'METEOR_SkyGlow', 'METEOR_Streak'):
    o = D.objects.get(n)
    if o: clear_vis(o); vis(o, (1, 157), (1136, 1143))
o = D.objects['METEOR_Trail']; clear_vis(o); vis(o, (1, 1060), (1136, 1143))
# teacher stand-in: tall rig, arm up on "gives", cuts down on "order" (583)
root, rg = make_kid('KID_Teacher', (2.95, -1.75, 0), -90, 1.66, 'KID_idle'); style_kid('KID_Teacher', 'long', (.10, .05, .03), (1, .96, .93), (.20, .22, .28), (.08, .08, .10))
bpy.context.view_layer.update(); hd = rg.matrix_world @ rg.pose.bones[bone(rg, 'Head')].head
window_pose('KID_Teacher', rg, hd + V((-.10, -.28, -.62)), hd + V((-.10, .30, -.62)), hd + V((-5, -.6, -.3)), head_inf=.5)
tR = D.objects['KID_Teacher_TRight']
kloc(tR, [(553, hd + V((-.10, .30, -.62))), (572, hd + V((-.12, .30, -.60))), (579, hd + V((-.10, .22, .34))), (580, hd + V((-.08, .22, .36))), (584, hd + V((-.50, .10, -.42))), (588, hd + V((-.48, .10, -.38))), (640, hd + V((-.48, .10, -.38))), (895, hd + V((-.22, -.12, -.40)))])
tL = D.objects['KID_Teacher_TLeft']; kloc(tL, [(640, hd + V((-.10, -.28, -.62))), (895, hd + V((-.24, .02, -.46)))])
vis_tree(root, (536, 604), (895, 936))
sc.frame_start, sc.frame_end = 1, 1143
print('BLOCK ok; loop', [round(abs(a - b), 6) for a, b in zip((*l1, *r1), (*rig.location, *rig.rotation_euler))])
