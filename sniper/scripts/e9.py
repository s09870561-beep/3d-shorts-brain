exec(open("e8.py", encoding="utf8").read().split('P("v2_mid.py"')[0])
P("v2_mid.py", [
 ("rel = V((lp(-.16, .60, u), lp(-1.42, -1.20, u), lp(.10, .13, u)))", "rel = V((lp(.22, .66, u), lp(-1.40, -1.18, u), lp(.10, .13, u)))"),
 ("440: 4.8, 456: 10.2, 466: 15.5, 476: 32,", "440: 4.4, 456: 8.8, 466: 14.5, 476: 32,"), ("RT5(V((X5 + 100, 0, 112)))", "RT5(V((X5 + 100, 0, 124)))"), ("lp(.43, .5, w))); return c, d, l, 0, D_", "lp(.45, .5, w))); return c, d, l, 0, D_"),
 ("598: 24, 612: 42, 640: 43}", "598: 32, 612: 57, 640: 58}"),
 ("lookat_screen(c, C_, l, lp(.50, .50, q), lp(.46, .43, q))", "lookat_screen(c, C_, l, .50 - .075 * math.sin(math.pi * cl((q - .08) / .84)) ** 1.5, lp(.46, .43, q))"),
 ("def b14s(f):\n    return kf({1150: (.515, .452, 1.60, .50, .60, -12), 1158: (.512, .450, 1.55, .45, .62, -14), 1166: (.50, .448, 1.32, .33, .65, -21),", "def b14s(f):\n    c, d, l, _, _, _ = cam14(1157); mx, my = scr(c, d, l, V((SX + .80, 0, H + .24))); return kf({1150: (mx, my, 1.50, .50, .66, -8), 1157: (mx, my, 1.50, .50, .66, -8), 1160: (lp(mx, .50, .22), lp(my, .448, .22), 1.44, .42, .66, -13), 1168: (.505, .448, 1.26, .31, .655, -22),"),
])
P("v2_midfx.py", [
 ("enumerate((197, 205, 213, 221)):\n", "enumerate((203, 209, 215, 221)):\n"), (".0052 * (f - f0) ** 1.75", ".0048 * (f - f0) ** 1.75"),
 ("(1, .85, .66), lambda f: max(.8, (bp_(f) - camp(f)).length) / 1.0)", "(1, .85, .66), lambda f: max(.8, (bp_(f) - camp(f)).length) / 1.0, lambda f: lp(1, 4.5, sm(580, 594, f)))"),
 ("def cardD(name, rng, off, size, e, color, sc0):", "def cardD(name, rng, off, size, e, color, sc0, mul=lambda f: 1):"), ("[e * sc0(f) ** 2 for f in fs]", "[e * mul(f) * sc0(f) ** 2 for f in fs]"),
 ("U(.007, .024) * (1 if x > -34 else .35)", "U(.012, .038) * (1 if x > -32 else .35)"), ("((-30, 11, 571, .085), (-15, 10, 574, .10), (-1, 10, 578, .11))", "((-30, 11, 570, .15), (-15, 10, 573, .18), (-1, 10, 576, .20))"),
 ("P_.x - .030 * s06(f)", "P_.x - .032 * s06(f)"), ("gr6(x, y); r6", "gr6(x, y); r6") if 0 else ("r6(f), r6(f) * 1.3", "r6(f), r6(f) * 1.25"), ("(xm6, 8.7, .10), lambda f: 1 - (1 - cl((f - 594) / 14)) ** 3, lambda f: .042", "(xm6, 8.7, .10), lambda f: 1 - (1 - cl((f - 594) / 14)) ** 3, lambda f: .058"), ("(xm6 + .9, y, .10), lambda f: 1, lambda f: .042", "(xm6 + .9, y, .10), lambda f: 1, lambda f: .058"),
 ("bp_(f)), 1.0, 17, (1, .90, .78), [bu])", "bp_(f)), 2.1, 62, (1, .90, .78), [bu])"), ("bp_(f)), .8, 7, (1, .78, .58), [bu])", "bp_(f)), 1.9, 38, (1, .78, .58), [bu])"),
 ("cs_(f, -.5, .6, .55), bp_(f)), .8, 7, (1, .83, .62), [bu])", "cs_(f, -.5, .6, .55), bp_(f)), 1.2, 20, (1, .83, .62), [bu])"),
 ("math.radians(9.5) * (1", "math.radians(8.0) * (1"), ("bow = up * L_ * .030 * e", "bow = up * 0"),
 ('cardk("FILL_S14", (1123, 1185), lambda f: ((SX + 3, -1.6, H + 1.4), (SX, 0, H + .3)), 1.2, 60, (1, .88, .74), SM)', 'o = cardk("FILL_S14", (1123, 1185), lambda f: ((SX + 3, -1.6, H + 1.4), (SX, 0, H + .3)), 1.2, 60, (1, .88, .74), SM); key(o.data, "energy", [1123, 1157, 1168, 1182], [170, 170, 110, 60])'),
 ("SX - 4 < o.location.x < SX + 30 and -1 < o.location.y < 24:", "(SX - 4 < o.location.x < SX + 30 and -1 < o.location.y < 24 or SX - 25 < o.location.x < SX + 60 and 4 < o.location.y < 90):"),
 ("fp + 2: 1, fp + 9: 0}", "fp + 1: .9, fp + 5: 0}"),
])
s = open("v2_midfx.py", encoding="utf8").read(); a = s.index("def end9(f)"); b = s.index('beam("TR9"')
s = s[:a] + '''def bm9(f):
    """control points are placed on screen and spread geometrically in depth, so the bend reads as one clean arc in perspective"""
    b = bp_(f); a = b + mbul(f, (867.5, 986.5))[1] * .118; c, q, l = CAMAT[round(f, 3)]; k = 18 / l; dep = lambda P_: -(q.inverted() @ (P_ - c)).z; at_ = lambda sx, sy, z: c + q @ V(((sx - .5) * 2 * k * z * 9 / 16, (.5 - sy) * 2 * k * z, -z))
    s0, ch, z0, zE = proj(f, a), proj(f, CH9), dep(a), dep(CH9); g = max(.02, sm(869, 884, f)); dx = -.15 * snap(f, 913) - .11 * snap(f, 940); dy = .060 * snap(f, 895) + .012 * snap(f, 913); ms = (ch[0] + dx, ch[1] + dy); r = (zE / z0) ** g
    L2 = lambda t, o_: (lp(s0[0], ch[0], t * g) + dx * o_ * g, lp(s0[1], ch[1], t * g) - dy * .25 * g * (1 - o_)); e_ = (lp(s0[0], ms[0], g), lp(s0[1], ms[1], g)); return a, at_(*L2(.36, 0), z0 * r ** (1 / 3)), at_(*L2(.80, .22), z0 * r ** (2 / 3)), at_(*e_, z0 * r), .0013, .0016 * z0 * r * 36 / l
''' + s[b:]
open("v2_midfx.py", "w", encoding="utf8").write(s)
P("v2_render.py", [("((130, 174), (190, 206))", "((130, 174), (190, 206), (894, 904), (912, 922), (939, 949))")])
