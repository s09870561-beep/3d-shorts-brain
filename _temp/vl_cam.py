# ---- 1. 3/4 camera depth: orbit every Gate-5 pose around its subject, crane exterior/wide shots, solve framing so the
#         soil base under the deepest element is only ~15-20 % of the 9:16 frame. Timings/starts/eases unchanged.
rig, tgt, cam = OB["CAM_RIG_MASTER"], OB["CAM_TARGET"], OB["Camera_Main"]
for o in (rig, tgt): o.animation_data_clear()
cam.data.animation_data_clear()
cam.data.dof.aperture_fstop = 9.0
AR = 1080 / 1920
def aim(c, s, lens, sx, sy):
    c, s = Vector(c), Vector(s); d = s - c
    vf = 2 * math.atan(18 / lens); hf = 2 * math.atan(18 * AR / lens)
    yaw = math.atan2(d.x, d.y); pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    yaw -= math.atan((sx - 0.5) * 2 * math.tan(hf / 2)); pitch -= math.atan((0.5 - sy) * 2 * math.tan(vf / 2))
    return tuple(c + d.length * Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), math.sin(pitch))))
def proj(c, t, lens, p):
    c, t, p = Vector(c), Vector(t), Vector(p); fw = (t - c).normalized()
    rt = fw.cross(Vector((0, 0, 1))).normalized(); up = rt.cross(fw); v = p - c; z = v.dot(fw)
    vf = 2 * math.atan(18 / lens); hf = 2 * math.atan(18 * AR / lens)
    return 0.5 + 0.5 * (v.dot(rt) / z) / math.tan(hf / 2), 0.5 - 0.5 * (v.dot(up) / z) / math.tan(vf / 2)
def orbit(c, s, yaw_deg, crane_deg):
    c, s = Vector(c), Vector(s); d = Matrix.Rotation(math.radians(yaw_deg), 3, "Z") @ (c - s)
    L = d.length; el = math.atan2(d.z, math.hypot(d.x, d.y)) + math.radians(crane_deg)
    hd = Vector((d.x, d.y, 0)).normalized()
    return s + hd * L * math.cos(el) + Vector((0, 0, L * math.sin(el)))
P = lambda f, lens, c, s, sx=0.5, sy=0.42, start=None, dur=36, ip="EXPO", ease="EASE_OUT": dict(f=f, lens=lens, c=c, s=s, sx=sx, sy=sy, start=start, dur=dur, ip=ip, ease=ease)
POSES = [
 P(-20, 35, (0.6, -15.6, 2.05), (0.55, 2.0, 0.75), sy=0.5, start=-20, dur=1),
 P(24, 35, (0.3, -10.5, 2.9), (0.0, 2.6, -1.2), sy=0.38),
 P(45, 35, (0.0, -10.9, 3.1), (0.0, 2.6, -1.4), sx=0.62, sy=0.64),
 P(83, 35, (0.1, -10.0, 2.9), (0.0, 2.6, -1.4), sy=0.40),
 P(108, 65, (0.0, -26.5, -0.3), (0.0, 0.0, -1.45), sy=0.38, start=97, dur=34),
 P(161, 65, (0.0, -26.5, -0.45), (0.0, 0.0, -1.75), sy=0.38),
 P(206, 65, (0.0, -26.5, -0.15), (0.0, 0.0, -1.2), sy=0.38),
 P(270, 70, (1.3, -24.5, -0.6), (1.7, 0.0, -1.6), sy=0.40),
 P(371, 75, (2.0, -21.5, -1.7), (3.1, 0.0, -2.75), sx=0.62, sy=0.66),
 P(409, 75, (2.1, -20.4, -1.75), (3.1, 0.0, -2.75), sx=0.60, sy=0.66),
 P(436, 35, (2.3, -6.6, -0.5), (3.1, 0.0, -1.3), sy=0.42, start=425, dur=26),
 P(494, 35, (2.3, -6.85, -0.45), (3.1, 0.0, -1.3), sy=0.42, start=491, dur=3, ip="SINE", ease="EASE_IN_OUT"),
 P(501, 35, (2.35, -5.7, -0.6), (3.1, 0.0, -1.3), sy=0.42, start=494, dur=16),
 P(545, 75, (2.6, -15.5, -0.9), (3.1, 0.0, -1.3), sy=0.38, start=533, dur=30),
 P(653, 75, (3.5, -15.5, -0.9), (3.35, 0.0, -1.3), sx=0.45, sy=0.38, start=625, dur=34),
 P(690, 75, (3.7, -16.0, -2.0), (3.9, 0.0, -2.55), sy=0.65, start=676, dur=30),
 P(742, 75, (3.7, -16.0, -1.92), (3.9, 0.0, -2.48), sy=0.65, start=735, dur=30),
 P(796, 75, (3.6, -14.6, -2.05), (3.71, 0.0, -2.7), sy=0.64),
 P(826, 75, (3.6, -14.0, -2.05), (3.71, 0.0, -2.7), sy=0.64),
 P(861, 75, (3.6, -13.2, -2.05), (3.71, 0.0, -2.7), sy=0.64),
 P(923, 75, (2.9, -14.2, -2.15), (2.8, 0.0, -2.75), sy=0.64),
 P(965, 50, (2.45, -5.8, -2.15), (2.45, 0.1, -2.85), sy=0.38, start=940, dur=34),
 P(992, 50, (2.45, -5.55, -2.15), (2.45, 0.1, -2.85), sy=0.38),
 P(1024, 50, (2.75, -5.8, -1.85), (2.55, 0.0, -2.7), sy=0.36, start=1012, dur=30),
 P(1076, 50, (2.6, -5.3, -2.05), (2.45, 0.1, -2.8), sy=0.38),
 P(1103, 50, (2.6, -5.75, -2.05), (2.45, 0.1, -2.8), sy=0.38),
 P(1171, 50, (2.0, -5.3, -1.95), (2.05, 0.2, -2.5), sy=0.40, start=1150, dur=30),
 P(1207, 50, (2.0, -5.3, -2.05), (2.05, 0.2, -2.55), sy=0.40, start=1203, dur=4, ip="SINE", ease="EASE_IN_OUT"),
 P(1211, 35, (0.45, -15.2, 1.4), (0.3, 2.6, 1.6), sy=0.33, start=1207, dur=30),
 P(1255, 75, (3.1, -14.5, 1.0), (3.5, 1.0, 1.6), sy=0.38, start=1240, dur=34),
 P(1337, 70, (0.5, -17.0, -0.9), (0.3, 2.5, -1.15), sy=0.40, start=1309, dur=34),
 P(1375, 70, (0.5, -16.4, -0.9), (0.3, 2.5, -1.15), sy=0.40),
 P(1417, 50, (-0.35, -7.0, -0.5), (-0.4, 2.2, -0.75), sy=0.30, start=1389, dur=34),
 P(1442, 50, (-0.45, -7.0, -0.75), (-1.1, 4.5, -1.3), sy=0.40),
 P(1481, 75, (3.3, -14.5, -0.1), (3.45, 1.0, 0.45), sy=0.40, start=1461, dur=40),
 P(1515, 75, (3.3, -14.0, -0.05), (3.45, 1.0, 0.45), sy=0.40),
 P(1560, 75, (0.8, -15.5, -1.3), (1.0, 1.5, -2.35), sy=0.64, start=1532, dur=34),
 P(1627, 75, (1.8, -15.0, -1.25), (1.3, 1.5, -1.9), sy=0.44, start=1600, dur=40),
 P(1690, 75, (2.6, -14.7, -1.2), (1.6, 1.5, -1.9), sy=0.44, start=1660, dur=38, ip="SINE", ease="EASE_IN_OUT"),
 P(1721, 75, (3.2, -14.2, 0.8), (3.5, 1.0, 1.6), sy=0.40, start=1700, dur=30),
 P(1790, 75, (3.2, -14.2, 4.2), (3.5, 1.0, 4.9), sy=0.36, start=1752, dur=46, ip="SINE", ease="EASE_IN_OUT"),
 P(1832, 75, (3.2, -13.4, 3.4), (3.5, 1.0, 3.6), sy=0.40, start=1820, dur=28),
 P(1861, 35, (0.5, -15.8, 2.5), (0.3, 2.6, 2.2), sy=0.36, start=1847, dur=30),
 P(1915, 35, (0.45, -14.4, 1.3), (0.3, 2.6, 0.1), sy=0.44, start=1898, dur=36, ip="SINE", ease="EASE_IN_OUT"),
 P(1968, 50, (-0.2, -12.5, -0.85), (-0.4, 2.4, -1.85), sy=0.34, start=1947, dur=30),
 P(2009, 50, (0.5, -12.5, -0.85), (0.7, 2.8, -1.75), sy=0.34, start=1995, dur=30),
 P(2040, 50, (0.3, -12.0, -0.9), (0.3, 2.2, -1.95), sy=0.36, start=2028, dur=30),
]
# f: (yaw deg [+ = camera swings to +x], crane deg, bottom anchor (point, screen-y frac) or None, top anchor or None)
SUMP_B = ((2.45, 0.0, -3.5), 0.86)
FOOT_B, DRAIN_B, ROOM_B, GAS_B = ((3.1, 0.0, -3.15), 0.86), ((3.7, 0.0, -3.2), 0.88), ((-0.4, 0.0, -3.05), 0.86), ((1.0, 0.0, -3.1), 0.86)
PIT_B, HOUSE_B, ROOF_T = ((0.0, 0.0, -3.35), 0.80), ((0.0, 0.0, -3.3), 0.82), ((0.0, 0.4, 4.6), 0.08)
LEAP = {-20: (14, 10, PIT_B, None), 24: (14, 0, PIT_B, None), 45: (14, -2, None, None), 83: (14, 10, PIT_B, None),
        108: (-12, 14, PIT_B, None), 161: (-12, 14, PIT_B, None), 206: (-6, 12, PIT_B, None), 270: (-6, 10, PIT_B, None),
        371: (5, 6, FOOT_B, None), 409: (5, 6, FOOT_B, None),
        436: (-14, 5, None, None), 494: (-14, 5, None, None), 501: (-14, 5, None, None),
        545: (5, 6, FOOT_B, None), 653: (5, 6, FOOT_B, None), 690: (6, 6, DRAIN_B, None), 742: (6, 6, DRAIN_B, None),
        796: (6, 6, DRAIN_B, None), 826: (6, 6, DRAIN_B, None), 861: (6, 6, DRAIN_B, None), 923: (5, 6, DRAIN_B, None),
        965: (-13, 4, SUMP_B, None), 992: (-13, 4, SUMP_B, None), 1024: (-13, 4, SUMP_B, None), 1076: (-13, 4, SUMP_B, None),
        1103: (-13, 4, SUMP_B, None), 1171: (-12, 4, SUMP_B, None), 1207: (-12, 4, SUMP_B, None),
        1211: (15, 10, HOUSE_B, ROOF_T), 1255: (5, 0, None, None), 1337: (5, 0, HOUSE_B, None), 1375: (5, 0, HOUSE_B, None),
        1417: (12, 4, ROOM_B, None), 1442: (12, 4, ROOM_B, None), 1481: (5, 0, None, None), 1515: (5, 0, None, None),
        1560: (-5, 6, GAS_B, None), 1627: (-5, 6, GAS_B, None), 1690: (-4, 6, GAS_B, None),
        1721: (5, 0, None, None), 1790: (5, 0, None, None), 1832: (5, 0, None, None),
        1861: (14, 10, HOUSE_B, ROOF_T), 1915: (14, 10, HOUSE_B, ROOF_T),
        1968: (13, 6, ROOM_B, None), 2009: (13, 6, ROOM_B, None), 2040: (13, 6, ROOM_B, None)}
def solve(p):
    yaw, crane, bot, top = LEAP[p["f"]]
    c = orbit(p["c"], p["s"], yaw, crane); s = Vector(p["s"]); sy = p["sy"]
    for _ in range(12):
        if bot:
            lo, hi = 0.05, 0.95
            for _ in range(40):
                mid = (lo + hi) / 2; t = aim(c, s, p["lens"], p["sx"], mid)
                if proj(c, t, p["lens"], bot[0])[1] < bot[1]: lo = mid
                else: hi = mid
            sy = (lo + hi) / 2
        if bot and 0.50 < sy < 0.605: sy = 0.605                 # keep the hero subject out of the 52-58 % caption band
        t = aim(c, s, p["lens"], p["sx"], sy)
        if top and proj(c, t, p["lens"], top[0])[1] < top[1]:
            c = s + (c - s) * 1.05; continue
        break
    return c, Vector(t), p["lens"], sy
CREEP = 0.03
vals = []
for p in POSES:
    c, t, L, sy = solve(p); vals.append((c, t, L))
    log("cam pose", p["f"], "yaw/crane", LEAP[p["f"]][:2], "cam", tuple(round(v, 2) for v in c), "sy", round(p["sy"], 2), "->", round(sy, 2))
starts = [p["start"] if p["start"] is not None else p["f"] - 10 for p in POSES]
def keycam(f, c, t, lens, ip, ease):
    K(rig, "location", f, tuple(c), ip=ip, ease=ease); K(tgt, "location", f, tuple(t), ip=ip, ease=ease)
    K(cam.data, "lens", f, lens, ip=ip, ease=ease)
prev = None
for i, p in enumerate(POSES):
    c, t, L = vals[i]; s = starts[i]
    nxt = starts[i + 1] if i + 1 < len(POSES) else 2101
    e = max(s + 3, min(s + p["dur"], nxt - 3))
    if prev is not None:
        pc, pt, pL = prev; keycam(s, pc, pt, pL, p["ip"], p["ease"])
    keycam(e, c, t, L, "LINEAR", "AUTO")
    if i + 1 < len(POSES):
        nc, nt, nL = vals[i + 1]; hold = max(0, starts[i + 1] - e)
        push = (t - c).normalized() * min(0.0035 * hold, 0.35)
        prev = (c + CREEP * (nc - c) + push, t + CREEP * (nt - t) + push, L + CREEP * (nL - L))
apply_interp()
F1 = (Vector([fc_of(rig, "location", k).evaluate(1) for k in range(3)]),
      Vector([fc_of(tgt, "location", k).evaluate(1) for k in range(3)]), fc_of(cam.data, "lens", 0).evaluate(1))
lc, lt_, lL = vals[-1]
pc, pt, pL = lc + 0.04 * (F1[0] - lc), lt_ + 0.04 * (F1[1] - lt_), lL + 0.04 * (F1[2] - lL)
keycam(2101, pc, pt, pL, "QUART", "EASE_OUT")
pull = (F1[1] - F1[0]).normalized() * 0.35
keycam(2150, F1[0] + pull * 1.0 + Vector((0, 0, -0.03)), F1[1], F1[2], "SINE", "EASE_OUT")
keycam(2200, F1[0], F1[1], F1[2], "LINEAR", "AUTO")
apply_interp()
for idb in (rig, tgt, cam.data):
    for fc in fcurves(idb): fc.extrapolation = "CONSTANT"
def cnoise(idb, path, idxs, f0, f1, scale, strength, blend_in=2, blend_out=10, phase=0):
    for k in idxs:
        fc = fc_of(idb, path, k); m = fc.modifiers.new("NOISE")
        m.scale, m.strength, m.phase, m.blend_type = scale, strength, phase + k * 13, "ADD"
        m.use_restricted_range = True; m.frame_start, m.frame_end = f0, f1; m.blend_in, m.blend_out = blend_in, blend_out
for f0, f1, st in ((20, 36, 0.25), (499, 517, 0.35), (1211, 1229, 0.30), (1861, 1881, 0.25)):
    cnoise(tgt, "location", (0, 2), f0, f1, 1.5, st, phase=f0)
for f0, f1 in ((940, 1190), (1389, 1460), (1947, 2100)):
    cnoise(rig, "location", (0, 2), f0, f1, 10.0, 0.015, blend_in=8, blend_out=8, phase=f0)
# safety: camera must stay in front of the Y=0 cut on every frame, loop lock exact
ymax = max(fc_of(rig, "location", 1).evaluate(f) for f in range(1, 2201))
f1v = [fc_of(rig, "location", k).evaluate(1) for k in range(3)] + [fc_of(tgt, "location", k).evaluate(1) for k in range(3)] + [fc_of(cam.data, "lens", 0).evaluate(1)]
fnv = [fc_of(rig, "location", k).evaluate(2200) for k in range(3)] + [fc_of(tgt, "location", k).evaluate(2200) for k in range(3)] + [fc_of(cam.data, "lens", 0).evaluate(2200)]
log("camera rekeyed | max cam y", round(ymax, 2), "| loop lock delta", round(max(abs(a - b) for a, b in zip(f1v, fnv)), 6))
