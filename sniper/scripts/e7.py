s = open("v2_mid.py", encoding="utf8").read()
def R(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:80]); s = s.replace(a, b)
# S05: same staging turned 180 degrees, so we look away from the sun into blue sky
R("line5 = lambda x: V((X5 + x, 0, Z5 + SL5 * x))", "RT5 = lambda v: V((2 * X5 + L5 - v.x, -v.y, v.z)); RD5 = lambda v: V((-v.x, -v.y, v.z)); line5_ = lambda x: V((X5 + x, 0, Z5 + SL5 * x)); line5 = lambda x: RT5(line5_(x))")
R("rslope5 = lambda x: V((1, 0, SL5 - 2 * G5 * x / L5 ** 2)).normalized()", "rslope5 = lambda x: RD5(V((1, 0, SL5 - 2 * G5 * x / L5 ** 2))).normalized()")
R("mid = line5(x) - V((0, 0, gap5(x) * .55)); w = sm(.35, 1, q); T_ = mid.lerp(V((X5 + 100, 0, 112)), w)", "mid = line5(x) - V((0, 0, gap5(x) * .52)); w = cl((D_ - 1.95) / 440) ** 1.15; T_ = mid.lerp(RT5(V((X5 + 100, 0, 112))), w)")
R("c = T_ + V((D_ * math.cos(az), D_ * math.sin(az), D_ * lp(.04, .0, q)))", "c = T_ + RD5(V((D_ * math.cos(az), D_ * math.sin(az), D_ * lp(.04, .0, q))))")
R("return line5(x), V((1, 0, SL5)).normalized(), s", "return line5(x), RD5(V((1, 0, SL5))).normalized(), s")
# S06: bullet placed on screen while we chase it, then it is taken by the wind
R("X6 = {510: -110, 526: -96, 577: -50, 598: -27, 612: -16, 634: -9.5, 660: -5}", "X6 = {510: -95, 526: -84, 577: -48, 598: -24, 612: -10, 622: -5, 634: -3.2, 660: -2}")
R("C6 = {510: (-111.3, .30, 1.90), 526: (-97.35, .30, 1.90), 577: (-51.5, .34, 1.98), 590: (-43.5, 1.3, 4.6), 606: (-37.6, 3.3, 9.0), 620: (-35.6, 4.2, 10.6), 650: (-34.6, 4.4, 11.0)}", "C6 = {510: (-96.2, .20, 1.80), 526: (-85.2, .20, 1.80), 577: (-49.2, .24, 1.90), 590: (-41.0, 1.3, 4.3), 606: (-35.6, 3.6, 8.2), 620: (-33.8, 4.5, 9.6), 650: (-32.6, 4.7, 9.9)}")
R("def s06(f): return kf({526: 3, 577: 3, 596: 11, 612: 19, 640: 20}, f)", "def s06(f): return kf({526: 3, 580: 3, 598: 15, 614: 27, 640: 28}, f)\nB6 = {510: (.675, .525, .98, .50, .375, 40), 577: (.675, .525, .98, .50, .375, 40), 600: (.60, .50, 1.1, .50, .375, 44)}\ndef b06(f):\n    c, d, l, _, _, _ = cam06(f); a, da = camspace(c, d, l, *kf(B6, f)); w = sm(580, 595, f); v_ = p06(f + .5) - p06(f - .5); db = V((v_.x, v_.y * 1.0, 0)).normalized(); db = dirlerp(db, V((.78, .62, -.04)).normalized(), .55 * sm(600, 616, f)); return a.lerp(p06(f), w ** 1.6), dirlerp(da, db, w)")
R("d1 = lk(c, lookat_screen(c, V((-3, 5.0, 0)), l, .50, .47))", "d1 = lk(c, lookat_screen(c, V((-3, 5.0, 0)), l, .50, .455))")
R("max(.8, (p06(f) - c).length) if f < 590 else 30", "lp(.98, 30, sm(578, 592, f))")
a = s.index("    if s == 525.5:"); b = s.index("    if s in (634.5, 656.5)"); s = s[:a] + "    if s == 525.5: return (*b06(f), s06(f), sp * .6)\n" + s[b:]
# S07: bigger bullet, look down while the ground falls away, nose always on the aim point
a = s.index("B7 = (.385"); b = s.index("def cam07a"); s = s[:a] + '''BE = math.radians(15.5); nT = V((.075, math.sin(BE), math.cos(BE))).normalized()
def scr(c, d, l, P):
    q = d.to_track_quat('-Z', 'Y'); v = q.inverted() @ (V(P) - c); k = 18 / l; return .5 + v.x / -v.z / (2 * k) * 16 / 9, .5 - v.y / -v.z / (2 * k)
def b7s(f):
    e = sm(634.5, 650, f); w = sm(645, 660, f); c, d, l, _, _, _ = cam07b(max(f, 656.6)); tx, ty = scr(c, d, l, E0 + nT * ER * 1.012); return (lp(.50, .33, e), lp(.50, .355, e) + wob(f, .003, 2), lp(.92, .98, e) * lp(1, 1.18, sm(656, 700, f)), lp(.86, tx, w), lp(.28, ty, w), lp(48, 60, e))
''' + s[b:]
R("pitch = math.radians(lp(6, -24, sm(0, .85, t)))", "pitch = math.radians(lp(4, -50, sm(.05, .62, t)))")
R("return c, V((math.cos(pitch), 0, math.sin(pitch))), 28, 0, 1.4, 22", "return c, V((math.cos(pitch), 0, math.sin(pitch))), 28, 0, .95, 22"); R("lp(-5, -9, sm(656, 745, f)), 1.45, 30", "lp(0, -6, sm(656, 745, f)), 1.1, 40")
R("if s in (634.5, 656.5): return (*camspace(c, d, l, *b7s(f)), 3.0, sp * .35)", "if s in (634.5, 656.5): return (*camspace(c, d, l, *b7s(f)), 3.0, .9 + sp * .12)")
open("v2_mid.py", "w", encoding="utf8").write(s)

s = open("v2_midfx.py", encoding="utf8").read()
# S05
R("def bm5(f): x1 = max(.02, gx(f) - tail5(f)); a, b = real5(0), real5(x1); m_ = x1 / 3; return a, a + V((m_, 0, m_ * SL5)), b - V((m_, 0, m_ * (SL5 - 2 * G5 * x1 / L5 ** 2))), b,", "def bm5(f): x1 = max(.02, gx(f) - tail5(f)); a, b = real5(0), real5(x1); m_ = x1 / 3; return a, a + RD5(V((m_, 0, m_ * SL5))), b - RD5(V((m_, 0, m_ * (SL5 - 2 * G5 * x1 / L5 ** 2)))), b,")
R("xm = X5 + L5 - 20; zt, zb", "xm = line5(L5 - 20).x; zt, zb"); s = s.replace("(xm, -2, zt)", "(xm, 2, zt)").replace("(xm, -2, zb)", "(xm, 2, zb)").replace("(xm - 9, -2, z), (xm + 9, -2, z)", "(xm - 9, 2, z), (xm + 9, 2, z)").replace("(xm, -2, (zt + zb) / 2)", "(xm, 2, (zt + zb) / 2)")
# S06
R('(-.5, .6, .6), .8, 7, (1, .85, .66), lambda f: max(.8, (bp_(f) - camp(f)).length) / 1.35)', '(-.5, .6, .6), .9, 12, (1, .85, .66), lambda f: max(.8, (bp_(f) - camp(f)).length) / 1.0)')
R("U(.003, .011) * (1 if x > -38 else .55), .12, 0, None", "U(.007, .024) * (1 if x > -34 else .35), .12, 0, None"); R("for _ in range(3600):", "for _ in range(5200):")
R("((-36, 13, 570, .34), (-19, 12, 573, .30), (-4, 11, 577, .26))", "((-30, 11, 571, .085), (-15, 10, 574, .10), (-1, 10, 578, .11))"); R("{t0: (sx_, 9, 1.7), t0 + 34: (sx_, 15, 3.0)}", "{t0: (sx_, 10, 1.3), t0 + 34: (sx_, 18, 2.2)}")
R("xm6 = -8.0;", 'y6 = torus("YOU6", 1.15, .055, E_W, (0, 0, 1)); y6.location = (0, 0, .12); fs = F2(584, 600); key(y6, "scale", fs, [(pop(f, 586, 11),) * 3 for f in fs]); alpha(y6, {584: .9}); vis(y6, [(586, 634)])\nxm6 = -2.2;')
R("(xm6, .25, .10), (xm6, 9.7, .10), lambda", "(xm6, 1.25, .10), (xm6, 9.3, .10), lambda"); R('("a", .25, 594), ("b", 9.7, 605)', '("a", 1.25, 594), ("b", 9.3, 605)')
R("b = V((P_.x - .05 * s06(f) * .9, P_.y, tz(P_.x, P_.y) + .07))", "b = V((P_.x - .02 * s06(f), P_.y - .012 * s06(f), tz(P_.x, P_.y) + .07))")
# S07
R('cardk("KEY_07", (635, 745), lambda f: (cs_(f, -.55, .65, .7), bp_(f)), .8, 8, (1, .90, .78), [bu]); cardk("KEY_072", (635, 745), lambda f: (cs_(f, .5, -.7, 1.3), bp_(f)), .7, 3, (.5, .72, 1), [bu])', 'cardk("KEY_07", (635, 745), lambda f: (cs_(f, -.15, .85, .75), bp_(f)), 1.0, 17, (1, .90, .78), [bu]); cardk("KEY_072", (635, 745), lambda f: (cs_(f, .55, -.65, .75), bp_(f)), 1.0, 8, (.45, .70, 1), [bu]); cardk("KEY_073", (635, 745), lambda f: (cs_(f, -.9, -.2, .25), bp_(f)), .8, 7, (1, .78, .58), [bu])')
R("BE = math.radians(21); nT = V((math.sin(math.radians(3)), math.sin(BE), math.cos(BE))).normalized(); no0", "no0")
R("return a, a + dr * L_ * .20 * e, p1 + (up * .35 + (a - AIM7).normalized() * .25) * L_ * .5 * e, p1, .0022, .0020 * L_ * e + .001", "bow = up * L_ * .030 * e; return a, a.lerp(p1, .33) + bow, a.lerp(p1, .67) + bow, p1, .0016, .0019 * L_ * e + .0005")
R('key(w_, \'nodes["SPACE"]', 'key(D.objects["SUN"].data, "use_shadow", [1, 656.5, 745.5], [1, 0, 1], "CONSTANT")\nkey(w_, \'nodes["SPACE"]')
# S08 / S03 boulders, light
R("vis(o, [(1, 30), (145, 186), (746, 867), (1123, 1185)])", "vis(o, [(1, 30), (145, 186), (1123, 1185)])"); R("(SX - .3, 0, H + .3)), 1.3, 62, (1, .88, .76), SM)", "(SX - .3, 0, H + .3)), 1.3, 100, (1, .88, .76), SM)")
# S09
R("(0, 2.4 * snap(f, 913) - 2.6 * snap(f, 940), 3.4 * snap(f, 895))", "(0, -1.1 * snap(f, 913) + 1.0 * snap(f, 940), 1.5 * snap(f, 895))"); R("return a, a + (dr * .30 + u_ * .03) * min(L_, 8) * .35 * g, a.lerp(e2, .62) + bend9(f) * g, e2,", "return a, a + dr * .12 + u_ * L_ * .22 * g, a.lerp(e2, .64) - (e - CH9) * .55 * g + bend9(f) * g, e2,")
# S14 flash
R("k = .62 if side else .52", "k = .62 if side else .25"); R("[0, 190, 120, 35, 0]", "[0, 190 if f0 < 999 else 55, 120 if f0 < 999 else 34, 35 if f0 < 999 else 10, 0]")
# S04 dust in front of the whole base
R("x = 900 - 165 + abs(y) * .55 - rp_.uniform(0, 25)", "x = 900 - 172 - rp_.uniform(0, 25)")
open("v2_midfx.py", "w", encoding="utf8").write(s)
s = open("v2_anim.py", encoding="utf8").read()
R('e.volumetric_samples = 96;', 'e.volumetric_samples = 96; e.shadow_pool_size = "1024";')
open("v2_anim.py", "w", encoding="utf8").write(s)
