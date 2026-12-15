# v2 animation part 1: soldier, camera, bullet. blender -b sniper_v2_base.blend --python v2_anim.py -> sniper_v2.blend
# covers the hook (1-129) and the step/miss (987-1122); v2_fx.py adds dust, grains, lights, glint
import bpy
SCR = "D:\\3d shorts\\sniper\\scripts\\"
for fn in ("v2_lib.py", "v2_rig.py"):
    exec(compile(open(SCR + fn, encoding="utf8").read(), fn, "exec"), globals())
EPS = .05   # Blender merges keys closer than 0.01 frame
# cut points sit on half frames, so motion blur never smears across a cut
SEG = [(.5, 30.5), (30.5, 64.5), (64.5, 129.5), (986.5, 1023.5), (1023.5, 1056.5), (1056.5, 1088.5), (1088.5, 1122.5)]
for o in list(D.objects):
    if o.animation_data: o.animation_data_clear()

def key(id_, path, frames, vals, interp="LINEAR", const=()):
    frames = list(frames); vals = np.asarray(vals, float).reshape(len(frames), -1)
    id_.animation_data_create(); ad = id_.animation_data
    if not ad.action: ad.action = D.actions.new(id_.name + "_act")
    arr = np.full(len(frames), {"CONSTANT": 0, "LINEAR": 1}[interp], np.int32)
    for j in const: arr[j] = 0
    prop = id_.path_resolve(path); single = not hasattr(prop, "__len__")
    for i in range(vals.shape[1]):
        fc = ad.action.fcurve_ensure_for_datablock(id_, path) if single else ad.action.fcurve_ensure_for_datablock(id_, path, index=i)
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(frames))
        fc.keyframe_points.foreach_set("co", np.stack([np.asarray(frames, float), vals[:, i]], -1).ravel())
        fc.keyframe_points.foreach_set("interpolation", arr); fc.update()

def times(segs, step=.5):
    F_, C_, S_ = [], [], []
    for a, b in segs:
        n = int(round((b - a) / step)); t = [a + step * i for i in range(n)] + [b - EPS]
        F_ += t; S_ += [(a, b)] * len(t); C_.append(len(F_) - 1)
    return F_, C_, S_

def vis(o, ranges):
    """ranges of whole frames; switches happen on the half frame"""
    d = {0.0: 1}
    for a, b in ranges:
        d[a - .5] = 0; d.setdefault(b + .5, 1)
    fr = sorted(d)
    for o_ in [o] + list(o.children_recursive):
        key(o_, "hide_render", fr, [d[f] for f in fr], "CONSTANT"); key(o_, "hide_viewport", fr, [d[f] for f in fr], "CONSTANT")

MSEG = [(129.5, 186.5), (186.5, 265.5), (265.5, 423.5), (423.5, 525.5), (525.5, 634.5), (634.5, 656.5), (656.5, 745.5), (745.5, 867.5), (867.5, 986.5), (1122.5, 1185.5)]
SEG = sorted(SEG + MSEG); YSEG = [s for s in SEG if s[0] in (30.5, 64.5, 129.5, 265.5, 525.5, 634.5, 867.5) or 986 < s[0] < 1100]   # segments where the target is on screen
wob = lambda f, a, s: a * (math.sin(f * .071 + s) + .6 * math.sin(f * .163 + s * 2.1) + .3 * math.sin(f * .31 + s * 3.7))

# ====================================================== SOLDIER
LEGK = [k for k in STAND if "Leg" in k or "Foot" in k]
PX = {1024: 0, 1028: -.018, 1032: .045, 1036: .185, 1042: .43, 1046: .555, 1050: .645, 1057: .725, 1068: .760, 1080: .778, 1095: .79, 1122: .79}
PY = {1023: 0, 1029: -.052, 1036: -.045, 1042: .015, 1048: .080, 1057: .098, 1080: .098, 1090: .03, 1100: .0}
PZ = {1023: -.012, 1028: -.032, 1034: -.016, 1039: -.022, 1043: -.050, 1047: -.068, 1053: -.034, 1060: -.016, 1080: -.012, 1105: -.012, 1108: -.034, 1114: -.016, 1122: -.012}
LEAN = {1023: 0, 1028: -1.5, 1033: 3, 1042: 4, 1046: 9, 1053: 4.5, 1062: 2.5, 1080: 1, 1095: 0}
LSW = (1030, 1042)                     # left foot swing; heel strikes on "step."
RSW = (1052, 1088); R1 = (.70, -.125, -9)
HEEL_ = {91: 0, 94: .6, 101: 9.2, 106: 9.8, 109: 8.6, 114: .7, 116: 0}   # the almost-step on "tiny"

def feet_at(f):
    L0, R0, L1 = VG.FOOT["L0"], VG.FOOT["R0"], VG.FOOT["L1"]
    if f < LSW[0]:
        L_ = planted("Left", *L0, kf({1024: 0, 1030: 30}, f)); ly = L0[2]
    elif f < LSW[1]:
        a, b = planted("Left", *L0, 30), planted("Left", *L1, -21); t = (f - LSW[0]) / (LSW[1] - LSW[0])
        e = t * t * (3 - 2 * t) * .55 + t * .45; ly = lp(L0[2], L1[2], e); A_ = a[0].lerp(b[0], e)
        A_.z += .105 * math.sin(math.pi * t ** .8) * (1 - .25 * t); p = kf({0: 30, 18: 40, 55: 4, 85: -20, 100: -21}, t * 100)
        toe = kf({0: 0, 25: 30, 60: 4, 100: -21}, t * 100); L_ = (A_, Rz(ly) @ Ry(p), Rz(ly) @ Ry(toe))
    else:
        L_ = planted("Left", *L1, kf({1042: -21, 1045: 0}, f)); ly = L1[2]
    if f < 900:
        R_ = planted("Right", *R0, kf(HEEL_, f)); ry = R0[2]
    elif f < RSW[0]:
        R_ = planted("Right", *R0, kf({1035: 0, 1042: 16, 1048: 38, 1052: 50}, f)); ry = R0[2]
    else:
        a, b = planted("Right", *R0, 50), planted("Right", *R1, 0); t = kf({1052: 0, 1057: .34, 1060: .44, 1080: .60, 1088: 1}, f); ry = lp(R0[2], R1[2], t)
        if t >= .9999: R_ = planted("Right", *R1, 0)
        else:
            A_ = a[0].lerp(b[0], t); A_.z += .055 * math.sin(math.pi * t); p = kf({0: 50, 30: 54, 62: 30, 100: 0}, t * 100)
            toe = kf({0: 0, 25: 38, 62: 22, 100: 0}, t * 100); R_ = (A_, Rz(ry) @ Ry(p), Rz(ry) @ Ry(toe))
    return {"Left": (*L_, ly), "Right": (*R_, ry)}

def state(f, seg):
    s0 = seg[0]; late = f > 986; br = math.sin(2 * math.pi * f / 96); d = {k: v for k, v in STAND.items() if k not in LEGK}
    ln = kf(LEAN, f) if late else 0; lag = kf(LEAN, f - 3) if late else 0
    sw = kf({1024: 0, 1034: .55, 1044: 1, 1056: .55, 1070: .30, 1095: 0}, f) if late else 0
    fl = kf({1104: 0, 1106: 1, 1110: .65, 1120: .1}, f) if f > 1088.4 else 0            # flinch with the bang
    tn = kf({1109.5: 0, 1115: 1.0, 1118: 1.07, 1122: 1.0}, f) if f > 1088.4 else 0      # then the turn
    d["Hips"] = Rz(4) @ Rx(2) @ Ry(ln * .4); d["Spine"] = Rz(2) @ Ry(2 + ln * .6)
    d["Spine1"] = Rz(5 * tn) @ Ry(3 + lag * .8 + .45 * br); d["Spine2"] = Rz(-3 + 14 * tn) @ Ry(4 + lag + .75 * br)
    arms(d, (13 + 3 * fl, -1 - 17 * sw - .6 * br, 3 + 1 * sw + 9 * fl, 4), (14 + 3 * fl, 2 + 15 * sw - .6 * br, 5 + 5 * sw + 9 * fl, 5))
    if s0 < 980: hy, ny = -10, -3
    elif s0 < 1023: hy, ny = -44 + 4 * math.sin(f * .03), -20
    else: hy, ny = -4, -1
    d["Neck"] = Rz(ny + 38 * tn) @ Ry(7 + .6 * br + 7 * fl); d["Head"] = Rz(hy + 76 * tn) @ Ry(3 + .3 * br + 6 * fl - 2 * tn)
    if fl: d["LeftShoulder"] = Rx(9 * fl); d["RightShoulder"] = Rx(-9 * fl)
    P = (.004 * math.sin(f * .041) + (kf(PX, f) if late else 0), .006 * math.sin(f * .037 + 1) + (kf(PY, f) if late else 0), (kf(PZ, f) if late else -.012) + .0015 * br)
    return d, P, feet_at(f)

def apply(f, seg):
    d, P, fe = state(f, seg); loc = solve(d, P, fe); pose(d); yr.location = loc; return loc

bones = list(you.pose.bones); TF, TC, TS = times(YSEG); Qs = {pb.name: [] for pb in bones}; LO = []
for pb in bones: pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
for f, s in zip(TF, TS):
    LO.append(apply(f, s)[:])
    for pb in bones:
        q = pb.rotation_quaternion.copy()
        if Qs[pb.name] and Quaternion(Qs[pb.name][-1]).dot(q) < 0: q = -q
        Qs[pb.name].append(tuple(q))
print("leg stretch max", round(MAXS[0], 4))

# things that depend on one pose: ghost shell, head positions, shoulder dust sources
def headpos(): return you.matrix_world @ next(p for p in you.pose.bones if short(p.name) == "Head").head
apply(1023.0, (1023.5, 0)); bpy.context.view_layer.update(); GH = ghost()
apply(1000.0, (986.5, 0)); bpy.context.view_layer.update(); HEAD1000 = headpos()
apply(1105.0, (1088.5, 0)); bpy.context.view_layer.update(); HEAD1105 = headpos(); dg = bpy.context.evaluated_depsgraph_get(); SH = []
for n in ("YOU_torso", "YOU_helmet", "YOU_pack"):
    e = D.objects[n].evaluated_get(dg); m = e.to_mesh(); R3 = e.matrix_world.to_3x3()
    for p in m.polygons:
        c = e.matrix_world @ p.center; nn = (R3 @ p.normal).normalized()
        if nn.z > .55 and c.z > 1.38: SH.append((c.copy(), nn.copy()))
    e.to_mesh_clear()
print("shoulder sources", len(SH), "heads", [round(x, 3) for x in HEAD1000], [round(x, 3) for x in HEAD1105])
for n, q in Qs.items(): key(you, f'pose.bones["{n}"].rotation_quaternion', TF, q, const=TC)
key(yr, "location", TF, LO, const=TC); vis(yr, [(31, 148), (266, 366), (526, 645), (868, 1122)])
key(D.objects["YOU_head"].data.shape_keys, 'key_blocks["blink"].value', [987, 1003, 1006, 1008, 1013, 1023], [0, 0, 1, 1, 0, 0])
key(D.objects["FINE"].data.shape_keys, 'key_blocks["land"].value', [986, 1042, 1045], [0, 0, 1])

# cloth: a breath of wind always, a ripple after the bullet, a jolt with the sound
tx_ = D.textures.new("T_Cloth", "CLOUDS"); tx_.noise_scale = .11; tx_.noise_depth = 1
we = D.objects.new("ANCHOR_wind", None); col("08_Asset_Anchors").objects.link(we); key(we, "location", [1, 1122], [(0, 0, 0), (0, 1122 * .035, 1122 * .012)])
CLOTH = {1: .003, 1071: .003, 1077: .010, 1082: .030, 1086: .020, 1089: .010, 1096: .004, 1104: .003, 1106: .016, 1112: .005, 1122: .003}
for n, k in (("YOU_torso", 1.0), ("YOU_limbs", 1.0), ("YOU_pack", .45)):
    o = D.objects[n]; m = o.modifiers.new("cloth", "DISPLACE"); m.texture = tx_; m.texture_coords = "OBJECT"; m.texture_coords_object = we; m.mid_level = .5
    s_ = 1 / o.matrix_world.median_scale; fr = sorted(CLOTH); key(o, 'modifiers["cloth"].strength', fr, [CLOTH[f] * k * s_ for f in fr])

# ====================================================== CAMERA + BULLET
azel = lambda v: (math.atan2(v.y, v.x), math.asin(v.normalized().z)); fromae = lambda a, e: V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)))
SN = V((SX + .1, 0, H + .22)); CHEST = V((0, 0, .95))
# bullet in camera space: screen x, screen y, distance, nose points toward screen (x, y), angle off the view axis
BA = {1: (.45, .455, .86, .20, .66, -30), 12: (.445, .46, .66, .19, .665, -28.5), 20: (.42, .47, .46, .15, .68, -28), 24: (.37, .485, .315, .02, .70, -33), 27: (.02, .53, .205, -.6, .76, -56), 29: (-1.2, .60, .17, -2.0, .82, -80), 30.5: (-2.4, .66, .17, -3.2, .86, -88)}
BB = {30.5: (2.6, 1.15, .42, 1.2, .60, 64), 33: (1.25, .80, .66, .50, .40, 52), 36: (.92, .62, 1.10, .38, .35, 43), 40: (.775, .532, 1.58, .36, .34, 38), 47: (.742, .515, 1.75, .36, .34, 36.5), 55: (.735, .512, 1.80, .36, .34, 36), 64.5: (.728, .508, 1.88, .36, .34, 35.5)}
# bullet along +X in the miss: slow motion 1060-1080, then time snaps back
BX = {1056.5: -3.2, 1058: -1.5, 1060: -.66, 1063: -.30, 1066: -.135, 1068: -.07, 1074: .05, 1080: .19, 1081: .85, 1082: 2.4, 1083: 4.2, 1084: 6.0, 1089: 15.0}

def camA(f):
    c = V((SX + 6.6 + .54 * (f - 1), -.22, H + .72)); return c, (lookat_screen(c, SN, 85, kf({1: .70, 26: .63}, f), kf({1: .27, 26: .345}, f)) - c).normalized()
def camB(f):
    c = V((-27.4 + .16 * (f - 55), .2 + wob(f, .0015, 1), 1.75 + wob(f, .0015, 2))); return c, (lookat_screen(c, CHEST, 135, .36, .40) - c).normalized()

def cam(f, seg):
    """-> position, direction, lens, roll (deg), focus distance, f-stop"""
    s = seg[0]
    if s < 60:          # S01A/B: retreat from the bullet, whip 180 degrees as it passes on the left, settle behind it
        w = sm(27.0, 33.6, f); a0, e0 = azel(camA(min(f, 30))[1]); a1, e1 = azel(camB(max(f, 30))[1]); a0 %= 2 * math.pi; a1 %= 2 * math.pi
        if a1 < math.pi: a1 += 2 * math.pi
        ov = math.radians(.40) * math.sin(math.pi * cl((f - 33.6) / 4.5)) if f > 33.6 else 0
        d = fromae(lp(a0, a1, w) + ov, lp(e0, e1, w)); l = math.exp(lp(math.log(85), math.log(135), w)); first = s < 30
        foc = max(.12, kf(BA, f)[2] - .06) if first else kf({31: 2.2, 38: 2.8, 48: 3.4, 60: 6.5}, f)
        return (camA(f) if first else camB(f))[0], d, l, 0, foc, 36 if first else 64
    if s < 120:         # S01C: beside the boot
        t = .35 * sm(64, 92, f) + .65 * sm(80, 119, f); c = V((.83 - .215 * t, .205 - .015 * t + wob(f, .0006, 3), .10 + .004 * t + wob(f, .0005, 5)))
        return c, (lookat_screen(c, V((SX, 0, H + .3)), 24, .82, .47) - c).normalized(), 24, 0, .63 - .20 * t, 5.6
    if s < 1000:        # S10: "except you"
        t = sm(987, 1023, f); c = V((2.42 - .10 * t + wob(f, .0015, 1), .235 + wob(f, .0022, 2), 1.705 + wob(f, .0018, 4)))
        return c, (lookat_screen(c, HEAD1000 + V((0, .03, .07)), 112, .42, .455) - c).normalized(), 112, 0, (HEAD1000 - c).length - .06, 8.0
    if s < 1040:        # S11: the step lands toward the lens
        k = .011 * math.exp(-(f - 1042) / 2.6) * math.cos((f - 1042) * 2.3) if f >= 1042 else 0
        t = sm(1026, 1045, f); l = lp(23, 27, t); c = V((.13, lp(2.16, 1.93, t) + .03 * sm(1046, 1056, f), .135 + k)); G1 = VG.FOOT["L1"]
        T_ = V((-.02, .10, 0)).lerp(V((-G1[1], G1[0] + .04, 0)), sm(1027, 1042, f))     # feet stay above the caption line, the head is in frame until the boot comes forward
        return c, (lookat_screen(c, T_, l, lp(.52, .57, t), lp(.645, .635, t) + k * .6) - c).normalized(), l, 23 * k, lp(1.95, 1.0, sm(1028, 1042, f)), 7.0
    if s < 1060:        # S12: the miss, from behind
        t = sm(1057, 1080, f); k = math.exp(-(f - 1081) / 2.2) * cl(f - 1080.4) if f > 1080.4 else 0; a = math.radians(-2.6 * t)
        c = V((1.22 * math.cos(a) + 2.45 * math.sin(a) + math.sin(f * 3.1) * k * .010, 1.22 * math.sin(a) - 2.45 * math.cos(a), 1.80 + math.sin(f * 4.3) * k * .016))
        return c, (lookat_screen(c, V((0, .30, 1.36)), 50, .46, .415) - c).normalized(), 50, math.sin(f * 2.7) * k * .5, (c - V((.02, 0, 1.36))).length, 6.3
    t = sm(1089, 1122, f); H_ = HEAD1105 + V((0, 0, .07)); az = math.radians(158); r = lp(2.45, 2.02, t)     # S13: the sound arrives
    k = .006 * math.exp(-(f - 1105) / 2.5) * math.cos((f - 1105) * 2.4) if f >= 1105 else 0
    c = H_ + V((r * math.cos(az), r * math.sin(az) + wob(f, .002, 2), .02 + k + wob(f, .0018, 3)))
    return c, (lookat_screen(c, H_, 65, .50, .40) - c).normalized(), 65, 0, (H_ - c).length - .07, 4.0

exec(compile(open(SCR + "v2_mid.py", encoding="utf8").read(), "v2_mid.py", "exec"), globals())
CF, CC, CS = times(SEG); PL, QL, LL, FO, FS, BL, BQ, BS = [], [], [], [], [], [], [], []; pq = bq = None
for f, s in zip(CF, CS):
    c, d, l, ro, fo, fs = MC[s[0]](f) if s[0] in MC else cam(f, s); q = d.to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(ro))
    if pq and pq.dot(q) < 0: q = -q
    pq = q; PL.append(c[:]); QL.append(q[:]); LL.append(l); FO.append(fo); FS.append(fs); spin = .4 + .21 * (f - 1); sca = 3.0
    if s[0] in MC: P_, dd, sca, spin = mbul(f, s)
    elif s[0] < 60:
        sx, sy, z, tx, ty, ang = kf(BA if s[0] < 30 else BB, f); k = 18 / l
        ray = V(((sx - .5) * 2 * k * z * 9 / 16, (.5 - sy) * 2 * k * z, -z)); P_ = c + q @ ray; u = V(((tx - sx) * 9 / 16, -(ty - sy), 0)).normalized(); a = math.radians(abs(ang))
        v = u * math.sin(a) + V((0, 0, -math.cos(a) if ang > 0 else math.cos(a))); dd = (q @ (V((0, 0, -1)).rotation_difference(ray.normalized()) @ v)).normalized()
    elif 1056 < s[0] < 1060:
        x = kf(BX, f); P_ = V((x, 0, 1.36 - .03 * x)); dd = V((1, 0, -.03)).normalized(); sca = 5.6; spin = .7 + .05 * (f - 1068)
    else:
        P_ = V((0, 0, -300)); dd = V((1, 0, 0))
    qb = dd.to_track_quat('X', 'Z') @ Quaternion((1, 0, 0), spin)
    if bq and bq.dot(qb) < 0: qb = -qb
    bq = qb; BL.append(P_[:]); BQ.append(qb[:]); BS.append((sca,) * 3)
rig.rotation_mode = "QUATERNION"; bu.rotation_mode = "QUATERNION"; cd.dof.use_dof = True; cd.clip_start = .02; cd.clip_end = 9000
key(rig, "location", CF, PL, const=CC); key(rig, "rotation_quaternion", CF, QL, const=CC); key(cd, "lens", CF, LL, const=CC)
key(cd, "dof.focus_distance", CF, FO, const=CC); key(cd, "dof.aperture_fstop", CF, FS, const=CC)
key(bu, "location", CF, BL, const=CC); key(bu, "rotation_quaternion", CF, BQ, const=CC); key(bu, "scale", CF, BS, const=CC)
vis(bu, [(1, 64), (146, 152), (190, 265), (424, 745), (868, 986), (1057, 1086), (1158, 1185)]); [vis(o, [(1, 26), (1057, 1086), (1170, 1185)]) for o in shock]
CAMAT = {round(f, 3): (V(p), Quaternion(q), l) for f, p, q, l in zip(CF, PL, QL, LL)}; BUAT = {round(f, 3): V(p) for f, p in zip(CF, BL)}
fr = [986, 1056.5, 1061, 1078, 1085]; key(GH, "color", fr, [(1, 1, 1, a) for a in (0, 0, 1, 1, 0)]); vis(GH, [(1057, 1085)])

exec(compile(open(SCR + "v2_fx.py", encoding="utf8").read(), "v2_fx.py", "exec"), globals())
exec(compile(open(SCR + "v2_midfx.py", encoding="utf8").read(), "v2_midfx.py", "exec"), globals())

# sky: less neon overhead
zr = next(n for n in sc.world.node_tree.nodes if n.type == "VALTORGB"); zr.color_ramp.elements[1].color = (.52, .70, .96, 1); next(n for n in sc.world.node_tree.nodes if n.type == "HUE_SAT").inputs["Saturation"].default_value = 1.25
# ====================================================== render + sound + save
e = sc.eevee; e.volumetric_tile_size = "4"; e.volumetric_samples = 96; e.shadow_pool_size = "1024"; r = sc.render
r.use_motion_blur = True; r.motion_blur_shutter = .5; r.motion_blur_position = "CENTER"; sc.frame_start, sc.frame_end = 1, 1185; r.use_sequencer = False
se = sc.sequence_editor_create()
for s in list(se.strips): se.strips.remove(s)
se.strips.new_sound("AUDIO_SYNC", r"D:\3d shorts\sniper\sniper_vo_v3_LOCKED.wav", 1, 1)
sc.timeline_markers.clear()
for n, f in (("S01A", 1), ("S01B", 28), ("S01C", 65), ("S02", 130), ("S03", 187), ("S04", 266), ("S05", 424), ("S06", 526), ("S07", 635), ("S08", 746), ("S09", 868), ("S10", 987), ("S11", 1024), ("S12", 1057), ("S13", 1089), ("S14", 1123)): sc.timeline_markers.new(n, frame=f)
sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=r"D:\3d shorts\sniper\sniper_v2.blend", compress=True); print("ANIM SAVED", len(D.objects))
