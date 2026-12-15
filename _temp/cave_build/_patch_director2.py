B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

patch('cv_campath.py', [
 # hook: forest corner on the left, the lit cut-away cave on the RIGHT
 ('''    "hook": ((-3.0, 2.2, 1.6), 40, 8, 10.5, 30.0),
    "s01m": ((-1.5, 1.7, 1.6), 22, 7, 10.2, 31.0),                      # mid-sweep around the cliff corner''',
  '''    "hook": ((-1.6, 1.2, 1.7), 40, 8, 11.5, 30.0),
    "s01m": ((-0.8, 1.2, 1.7), 22, 7, 10.8, 31.0),                      # mid-sweep around the cliff corner'''),
 # S04: low frontal trench + peach rim beat (fitted), THEN the glide above/beside the channel toward the mouth
 ('''    "s04g0": ((-1.3, 2.6, 0.30), -62, 12, 4.6, 26.0),
    "s04g1": ((-2.9, 1.7, 0.05), -119, 8, 2.6, 24.0),
    "s04g2": ((-4.2, 1.25, -0.15), -112, 7, 3.0, 24.0),''',
  '''    "s04g0": ((-1.6, 2.8, 0.00), -8, 16, 6.5, 28.0),
    "s04g0b": ((-1.65, 2.75, 0.00), -11, 15, 6.3, 28.0),
    "s04g1": ((-3.3, 1.5, -0.10), -122, 18, 3.0, 24.0),
    "s04g2": ((-4.6, 1.15, -0.20), -115, 22, 2.9, 24.0),'''),
 ('''    "s05x": ((-2.7, 1.3, 1.1), 80, 9, 7.2, 30.0),
    "s05x2": ((-2.65, 1.3, 1.1), 77, 9, 6.8, 30.0),''',
  '''    "s05x": ((-2.7, 1.3, 1.1), 80, 9, 8.4, 30.0),
    "s05x2": ((-2.65, 1.3, 1.1), 77, 9, 8.0, 30.0),'''),
 ('''MANUAL = {"hook", "s01m", "s04g0", "s04g1", "s04g2", "s05x", "s05x2", "s05x3", "s05x4"}''',
  '''MANUAL = {"hook", "s01m", "s04g1", "s04g2", "s05x", "s05x2", "s05x3", "s05x4"}'''),
 ('''           (425, "s04a"), (462, "s04g0"), (492, "s04g1"), (548, "s04g2"), (612, "s04d"),''',
  '''           (425, "s04a"), (468, "s04g0"), (506, "s04g0b"), (535, "s04g1"), (578, "s04g2"), (618, "s04d"),'''),
 ('''(1176, "s07c"), (1212, "s07c2"), (1241, "s07d"),''', '''(1176, "s07c"), (1203, "s07c2"), (1248, "s07d"),'''),
 ('''(1248, "s07d"), (1255, "s07d2"),''', '''(1248, "s07d"), (1262, "s07d2"),'''),
 ('''FITS = [''', '''FITS = [("s04g0", 490, ["FXA_Peach_DrainTrench"], None), ("s04g0b", 500, ["FXA_Peach_DrainTrench"], None), '''),
 ('''(806, 835, ["WINDOW_Frame"])''', '''(806, 824, ["WINDOW_Frame"])'''),
])
patch('cv_anim.py', [
 # drain arrows start ahead of the gliding camera (at the trench bend), never through the lens
 ('''apts = [p + Vector((0, 0, 0.32)) for p in wpts if p.x > -4.35]''',
  '''apts = [p + Vector((0, 0, 0.30)) for p in wpts if p.x > -4.35][3:]'''),
 # wind into the window: start closer so arrows are born inside the exterior frame
 ('''    pts = [tuple(c_ + n_out * 2.4 + Vector((0, 0, 0.15))), tuple(c_ + n_out * 1.1 + Vector((0, 0, 0.04))), tuple(c_),''',
  '''    pts = [tuple(c_ + n_out * 1.7 + Vector((0, 0, 0.12))), tuple(c_ + n_out * 0.8 + Vector((0, 0, 0.03))), tuple(c_),'''),
 # CO pools denser under the sealed ceiling
 ('''Kco(1090, 1.0, 1.45, 2.0); Kco(1101, 1.0, 1.45, 2.0); Kco(1180, 0.9, 1.6, 2.2);''',
  '''Kco(1090, 1.45, 1.45, 2.0); Kco(1101, 1.45, 1.45, 2.0); Kco(1180, 1.1, 1.6, 2.2);'''),
 # west fill sun (shadowed, so it never leaks into the sealed room) lifts the cliff's west face
 ('''WN = sc.world.node_tree''',
  '''import cv_light as LT_
if O("SUN_Fill_West") is None:
    LT_.light("SUN_Fill_West", "SUN", (-14, 4, 10), 1.5, 6800, size=6.0, direction=(0.80, -0.15, -0.58))
for f, e in ((1, 1.5), (1700, 1.5), (1760, 1.2)): Kl("SUN_Fill_West", f, e)
WN = sc.world.node_tree'''),
])
# camera: automatic subtle drift when two consecutive keys converged to the same framing (no dead holds)
patch('cv_anim.py', [
 ('''rig, cam = CM.rig()
for f, pn in CAMKEYS:''',
  '''prev = None; DRIFT = {}
for f, pn in CAMKEYS:
    t, yaw, pitch, dist, lens = P[pn]
    if prev is not None and not (1090 <= f <= 1101):
        pt, py_, pp, pd, pl = prev
        if (Vector(t) - Vector(pt)).length < 0.03 and abs(yaw - py_) < 0.8 and abs(dist - pd) < 0.08:
            DRIFT[f] = (t, yaw + 2.0, pitch, dist * 0.965, lens)              # silky push-in drift instead of a hold
    prev = DRIFT.get(f, (t, yaw, pitch, dist, lens))
rig, cam = CM.rig()
for f, pn in CAMKEYS:'''),
 ('''    t, yaw, pitch, dist, lens = P[pn]
    Kvec(rig, "location", f, t);''', '''    t, yaw, pitch, dist, lens = DRIFT.get(f, P[pn])
    Kvec(rig, "location", f, t);'''),
])
print("ok")
