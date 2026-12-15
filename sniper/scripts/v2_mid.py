# cameras and bullet paths for S02-S09 and S14 (exec inside v2_anim.py, before the bake)
MSEG = [(129.5, 186.5), (186.5, 265.5), (265.5, 423.5), (423.5, 525.5), (525.5, 634.5), (634.5, 656.5), (656.5, 745.5), (745.5, 867.5), (867.5, 986.5), (1122.5, 1185.5)]
lk = lambda c, t: (V(t) - V(c)).normalized(); TER = D.objects["TERRAIN"]
def tz(x, y):
    h = TER.ray_cast(V((x, y, 900)), V((0, 0, -1))); return h[1].z if h[0] else 0.0
def camspace(c, d, l, sx, sy, z, tx, ty, ang):
    """bullet position and direction from screen placement"""
    q = d.to_track_quat('-Z', 'Y'); k = 18 / l; ray = V(((sx - .5) * 2 * k * z * 9 / 16, (.5 - sy) * 2 * k * z, -z)); u = V(((tx - sx) * 9 / 16, -(ty - sy), 0)).normalized(); a = math.radians(abs(ang))
    v = u * math.sin(a) + V((0, 0, -math.cos(a) if ang > 0 else math.cos(a))); return c + q @ ray, (q @ (V((0, 0, -1)).rotation_difference(ray.normalized()) @ v)).normalized()
def dirlerp(a, b, t):
    q = a.rotation_difference(b); return Quaternion().slerp(q, t) @ a

# ---------------- S02 launch from the boot to the sniper
C129 = None
def cam02(f):
    global C129
    if C129 is None: C129 = cam(129.5, (64.5, 129.5))
    c0, d0, l0, _, fo0, _ = C129; t = cl((f - 129.5) / 45.5); A_, B_ = t ** 2.4, (1 - t) ** 2.4; q = A_ / (A_ + B_); hold = sm(168, 187, f)
    c1 = V((SX + 2.55 - .10 * hold, -1.45, H + .50)); SNT = V((SX + .0, 0, H + .25)); x = lp(c0.x, c1.x, q); s = c0.x - x; r = x - c1.x
    y = c0.y + .36 * sm(0, .7, s) - lp(0, c0.y + .36 - c1.y, sm(.35, 1, q))
    z = c0.z + .25 * sm(.2, 3, s) + 3.2 * sm(2, 60, s) + 14 * sm(40, 500, s); z = max(z, lp(0, 47, sm(330, 70, r))); z = lp(z, c1.z, 1 - (1 - sm(80, 0, r)) ** .8) if r < 80 else z; z = max(z, c1.z + min(7.0, r * .42)) if r < 80 else z
    c = V((x, y, z)); l = lp(24, 40, sm(.9, 1, q)); d1 = lk(c, lookat_screen(c, SNT, l, .50, .44)); dm = V((-1, -.004, -.055 * sm(60, 400, s))).normalized(); d = dirlerp(d0, dm, sm(.02, .25, q)); d = dirlerp(d, d1, sm(.80, .97, q))
    return c, d, l, 0, kf({129.5: fo0, 132: 2, 135: 40, 160: 60, 170: (c1 - V((SX - .1, 0, H + .3))).length, 187: (c1 - V((SX - .1, 0, H + .3))).length}, f), lp(5.6, 8, sm(130, 136, f))
B02 = {146: (.52, .43, 16, .40, .60, -14), 148: (.51, .435, 7, .34, .62, -18), 150: (.46, .46, 1.5, .10, .70, -30), 151.5: (.1, .55, .42, -.8, .8, -60), 153: (-1.6, .7, .25, -3, .9, -85)}

# ---------------- S03 the shot from the side, then the glide beside the bullet
X3 = {189.5: 0, 191: .30, 194: 1.3, 198: 5.5, 204: 24.0, 212: 62.0, 230: 155.0, 265: 330.0, 290: 450.0}
p03 = lambda f: V((SX + .78 + kf(X3, f), 0, H + .24 + .004 * kf(X3, f)))
def cam03(f):
    P = p03(f); t = sm(190.2, 203, f); tt = sm(190.0, 194.5, f); u = sm(204, 262, f); rel = V((lp(.22, .66, u), lp(-1.40, -1.18, u), lp(.10, .13, u))); c0 = V((SX + .30 + .05 * sm(187, 189, f), -5.2, H + .50)); k = math.exp(-(f - 189) / 3.2) * cl((f - 188.6) / .6) if f > 188.6 else 0
    c = c0.lerp(P + rel, t); c.x = lp(c0.x, (P + rel).x, sm(190.2, 197, f)); c = c + V((math.sin(f * 3.7) * .012, 0, math.sin(f * 2.9 + 1) * .030)) * k; l = lp(50, 65, t)
    T_ = V((SX + .31, 0, H + .27)).lerp(P + V((-.01, 0, 0)), tt); d = lk(c, lookat_screen(c, T_, l, lp(.50, .47, t), lp(.45, .43, t)))
    return c, d, l, math.sin(f * 2.3) * 1.1 * k, (T_ - c).length, lp(8, 22, t)

# ---------------- S04 the scope, then the empty sky
C4 = V((-60, 0, 5.0)); SY4 = lambda f: lp(.43, .36, sm(330, 368, f))
def cam04(f):
    l = math.exp(lp(math.log(330), math.log(38), sm(324, 369, f))); q = sm(326, 366, f); am = lp(.0016, .0030, q); br = .0011 * math.sin(2 * math.pi * f / 92) * (1 - .6 * q)
    el = lp(math.atan2(1.12 - C4.z, 60), math.radians(14), q) + math.radians(.75) * math.sin(math.pi * cl((f - 366) / 13)) + br + wob(f, am * .35, 4); yaw = wob(f, am * .42, 1.3); pitch = el - math.atan((.5 - SY4(f)) * 36 / l)
    return C4, V((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))), l, 0, 60 if f < 340 else 400, 64

# ---------------- S05 gravity: one bullet flies straight, the real one sinks
X5, Z5, L5, G5 = -805.0, 200.0, 205.0, 195.0; SL5 = math.tan(math.radians(12))
X5T = {410: -5, 424: 0, 440: 4.4, 456: 8.8, 466: 14.5, 476: 32, 490: 105, 504: 184, 514: 203, 520: 205, 540: 205.0}
gx = lambda f: kf(X5T, f); gap5 = lambda x: G5 * (x / L5) ** 2; RT5 = lambda v: V((2 * X5 + L5 - v.x, -v.y, v.z)); RD5 = lambda v: V((-v.x, -v.y, v.z)); line5_ = lambda x: V((X5 + x, 0, Z5 + SL5 * x)); line5 = lambda x: RT5(line5_(x)); real5 = lambda x: line5(x) - V((0, 0, gap5(x))); rslope5 = lambda x: RD5(V((1, 0, SL5 - 2 * G5 * x / L5 ** 2))).normalized()
def dist5(f): return math.exp(lp(math.log(1.95), math.log(470), sm(451, 497, f))) * (1 - .02 * sm(498, 526, f))
def cam05(f):
    x = gx(f); D_ = dist5(f); q = sm(451, 497, f); mid = line5(x) - V((0, 0, gap5(x) * .52)); w = cl((D_ - 1.95) / 455) ** 1.5; T_ = mid.lerp(RT5(V((X5 + 100, 0, 124))), w); az = lp(math.radians(-72), math.radians(-90), sm(424, 490, f))
    c = T_ + RD5(V((D_ * math.cos(az), D_ * math.sin(az), D_ * lp(.04, .0, q)))); l = lp(65, 35, q); d = lk(c, lookat_screen(c, T_, l, .5, lp(.45, .5, w))); return c, d, l, 0, D_, lp(16, 64, sm(440, 460, f))
def b05(f): x = gx(f); s = 3 * (dist5(f) / 1.95) ** .865; return real5(x), rslope5(x), s
def b05g(f): x = gx(f); s = 3 * (dist5(f) / 1.95) ** .865; return line5(x), RD5(V((1, 0, SL5))).normalized(), s

# ---------------- S06 wind
X6 = {510: -95, 526: -84, 577: -48, 590: -31, 600: -14.5, 608: -5.5, 616: -3.1, 634: -2.8, 660: -2.6}; y6x = lambda x: 10 * (max(0, x + 48) / 45.2) ** 2
p06 = lambda f: V((kf(X6, f), y6x(kf(X6, f)), 1.62 + .05 * math.sin(f * .2) * sm(556, 575, f)))
C6 = {510: (-96.2, .20, 1.80), 526: (-85.2, .20, 1.80), 577: (-49.2, .24, 1.90), 590: (-41.0, 1.3, 4.3), 606: (-35.6, 3.6, 8.2), 620: (-33.8, 4.5, 9.6), 650: (-32.6, 4.7, 9.9)}
def s06(f): return kf({526: 3, 580: 3, 598: 32, 612: 57, 640: 58}, f)
B6 = {500: (.575, .482, 1.85, .50, .375, 36), 526: (.600, .492, 1.55, .50, .375, 37), 556: (.655, .515, 1.10, .50, .375, 40), 577: (.690, .530, .90, .50, .375, 42), 600: (.62, .505, 1.0, .50, .375, 44)}
def b6s(f):
    a, b, z, tx, ty, an = kf(B6, f); t = sm(554, 566, f) * (1 - .6 * sm(578, 590, f)); return a - t * (.012 + .009 * math.sin(f * .52) + .005 * math.sin(f * 1.13 + 1)), b + t * .005 * math.sin(f * .71 + 2), z, tx - t * .03 * math.sin(f * .52 + .5), ty, an
def b06(f):
    c, d, l, _, _, _ = cam06(f); a, da = camspace(c, d, l, *b6s(f)); w = sm(580, 595, f); xx = kf(X6, f); db = V((1, 20 * max(0, xx + 48) / 45.2 ** 2, 0)).normalized(); db = dirlerp(db, V((.62, .78, -.02)).normalized(), .42 * sm(592, 610, f)); return a.lerp(p06(f), w ** 1.6), dirlerp(da, db, w)
def cam06(f):
    c = V(kf(C6, f)) + V((0, wob(f, .006, 1), wob(f, .006, 2))); w = sm(577, 612, f); l = lp(50, 42, w); d0 = lk(c, lookat_screen(c, V((0, 0, 1.2)), l, .50, .40)); d1 = lk(c, lookat_screen(c, V((-3, 5.0, 0)), l, .50, .455)); roll = -2.2 * math.sin(math.pi * cl((f - 577) / 20)) * math.exp(-max(0, f - 577) / 16)
    return c, dirlerp(d0, d1, w), l, roll, lp(b6s(f)[2], 30, sm(578, 592, f)), lp(30, 64, w)

# ---------------- S07 up until the planet curves (two halves joined inside a cloud; the bullet never leaves the frame)
BE = math.radians(15.5); nT = V((.075, math.sin(BE), math.cos(BE))).normalized()
def scr(c, d, l, P):
    q = d.to_track_quat('-Z', 'Y'); v = q.inverted() @ (V(P) - c); k = 18 / l; return .5 + v.x / -v.z / (2 * k) * 16 / 9, .5 - v.y / -v.z / (2 * k)
def b7s(f):
    e = sm(634.5, 650, f); w = sm(645, 660, f); c, d, l, _, _, _ = cam07b(max(f, 656.6)); tx, ty = scr(c, d, l, E0 + nT * ER * 1.012); return (lp(.50, .33, e), lp(.50, .355, e) + wob(f, .003, 2), lp(.92, .98, e) * lp(1, 1.18, sm(656, 700, f)), lp(.86, tx, w), lp(.28, ty, w), lp(48, 60, e))
def cam07a(f):
    t = cl((f - 634.5) / 22); z = 2.0 + 1900 * t ** 3.1 + 26 * t; c = V((-30 + 60 * t, .4, z)); pitch = math.radians(lp(4, -50, sm(.05, .62, t))); return c, V((math.cos(pitch), 0, math.sin(pitch))), 28, 0, .95, 22
E0 = V((0, 0, -1500.0)); ER = 1000.0
def d07(f): return lp(1.16, 1.86, 1 - (1 - cl((f - 656.5) / 46)) ** 3) + .05 * sm(690, 746, f)
def cam07b(f):
    dd = d07(f); c = E0 + V((0, 0, dd * ER)); limb = math.asin(min(.999, 1 / dd)); l = lp(28, 40, sm(656, 700, f)); up = math.atan((.5 - .335) * 36 / l); a = limb - up; return c, V((math.sin(math.radians(2)) * math.sin(a), math.sin(a), -math.cos(a))).normalized(), l, lp(0, -6, sm(656, 745, f)), 1.1, 40

# ---------------- S08 respect: slow orbit round the whole rifle, ending down the barrel
def cam08(f):
    q = sm(744, 846, f) * .97 + .03 * sm(746, 867, f); az = math.radians(kf({0: -74, 60: -38, 100: -7.5}, q * 100)); r = kf({0: 3.9, 50: 3.6, 100: 2.75}, q * 100); l = lp(46, 85, sm(.25, 1, q)); C_ = V((SX + lp(-.02, -.10, q), 0, H + lp(.24, .29, q)))
    c = C_ + V((r * math.cos(az) + .10 * q, r * math.sin(az), lp(.42, .13, sm(0, 1, q)) + wob(f, .0015, 3))); d = lk(c, lookat_screen(c, C_, l, .50 - .075 * math.sin(math.pi * cl((q - .08) / .84)) ** 1.5, lp(.46, .43, q))); foc = (c - V((SX - .52, 0, H + .36))).length; return c, d, l, 0, lp((c - C_).length, foc, sm(815, 845, f)), lp(9, 5.0, sm(800, 845, f))

# ---------------- S09 every bend is solved, one by one
X9 = {850: -70.5, 868: -62, 895: -50.5, 913: -42.6, 940: -31.5, 957: -24.6, 986: -16.4, 1010: -10}
st9 = lambda f: sum(w * (1 - (1 - cl((f - a) / 9)) ** 3) for a, w in ((895, .27), (913, .27), (940, .31))) + .15 * sm(955, 986, f)
def cam09(f):
    q = st9(f); c = V((kf(X9, f), .16 + wob(f, .002, 1), 1.78 + wob(f, .002, 2))); l = math.exp(lp(math.log(50), math.log(104), q)); return c, lk(c, lookat_screen(c, V((0, 0, 1.12)), l, lp(.46, .44, q), .395)), l, .9 * sum(math.sin((f - a) * 1.3) * math.exp(-(f - a) / 3) for a in (895, 913, 940) if f > a), 2.2, 64
def b9s(f): q = st9(f); l = math.exp(lp(math.log(50), math.log(104), q)); pu = sum(math.sin(math.pi * cl((f - a) / 10)) for a in (895, 913, 940)); return (lp(.70, .745, q) - .03 * pu, lp(.545, .525, q) - .012 * pu, (1.62 if 0 else 1.50) * l / 100 * lp(1.12, 1.0, q) * 1.0 + .0, lp(.46, .44, q), .375, lp(40, 36, q))

# ---------------- S14 in front of the muzzle, then the new bullet chases the lens straight into frame 1
def cam14(f):
    e = cl((f - 1157) / 29); x = 2.55 - .25 * sm(1123, 1157, f) if f < 1157 else 2.30 + 4.30 * e ** 3.64; a = sm(1150, 1180, f); c1 = V((SX + 6.6, -.22, H + .72)); c = V((SX + x, lp(-.20, -.22, a), H + lp(.345, .72, sm(.0, 1, e) if f > 1157 else 0) + wob(f, .0016, 2) * (1 - a)))
    k = math.exp(-(f - 1157) / 3.0) * cl((f - 1156.6) / .5) * (1 - sm(1168, 1176, f)) if f > 1156.6 else 0; c += V((0, math.sin(f * 3.3) * .010, math.sin(f * 2.7) * .020)) * k; l = lp(50, 62, sm(1123, 1157, f)); l = lp(l, 85, sm(1157, 1180, f)); d0 = lk(c, lookat_screen(c, V((SX - .2, 0, H + .29)), l, .50, .43)); ce = camA(f - 1185)[0]; d1 = lk(c, lookat_screen(c, SN, l, kf({1: .70, 26: .63}, 1), kf({1: .27, 26: .345}, 1)))
    b = b14s(f)[2] if f > 1157 else 9; return c, dirlerp(d0, d1, sm(1157, 1184, f)), l, math.sin(f * 2.1) * .9 * k, lp((c - V((SX - .5, 0, H + .36))).length, max(.12, b - .06), sm(1157, 1162, f)), lp(6.3, 36, sm(1157, 1166, f))
def b14s(f):
    c, d, l, _, _, _ = cam14(1157); mx, my = scr(c, d, l, V((SX + .80, 0, H + .24))); return kf({1150: (mx, my, 1.50, .50, .66, -8), 1157: (mx, my, 1.50, .50, .66, -8), 1160: (lp(mx, .50, .22), lp(my, .448, .22), 1.44, .42, .66, -13), 1168: (.505, .448, 1.26, .31, .655, -22), 1176: (.465, .451, 1.04, .23, .66, -28), 1186: (.45, .455, .86, .20, .66, -30)}, f)

MC = {129.5: cam02, 186.5: cam03, 265.5: cam04, 423.5: cam05, 525.5: cam06, 634.5: cam07a, 656.5: cam07b, 745.5: cam08, 867.5: cam09, 1122.5: cam14}
def mbul(f, seg):
    """-> position, direction, scale, spin"""
    s = seg[0]; far = (V((0, 0, -300)), V((1, 0, 0)), 3.0, 0.0); c, d, l, _, _, _ = MC[s](f); sp = .21 * f
    if s == 129.5: return (*camspace(c, d, l, *kf(B02, f)), 3.0, sp) if 145 < f < 153.5 else far
    if s == 186.5: return (p03(f), V((1, 0, .004)).normalized(), 3.0, sp * .6) if f > 189.4 else far
    if s == 423.5: P, dd, sc_ = b05(f); return P, dd, sc_, sp * .5
    if s == 525.5: return (*b06(f), s06(f), sp * .6)
    if s in (634.5, 656.5): return (*camspace(c, d, l, *b7s(f)), 3.0, .9 + sp * .12)
    if s == 867.5: return (*camspace(c, d, l, *b9s(f)), 3.0, sp * .6)
    if s == 1122.5 and f > 1157: return (*camspace(c, d, l, *b14s(f)), 3.0, .4 + .21 * (f - 1186))
    return far
