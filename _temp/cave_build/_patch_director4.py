B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

patch('cv_anim.py', [
 ('''        kp.interpolation = "BEZIER"; kp.handle_left_type = "AUTO"; kp.handle_right_type = "AUTO"   # no flat micro-holds''',
  '''        kp.interpolation = "BEZIER"; kp.handle_left_type = "AUTO_CLAMPED"; kp.handle_right_type = "AUTO_CLAMPED"   # never overshoots'''),
])
patch('cv_campath.py', [
 ('''    "s04g1": ((-3.3, 1.5, -0.10), -122, 18, 3.0, 24.0),''', '''    "s04g1": ((-3.3, 1.5, -0.10), -115, 18, 2.7, 24.0),            # clear of the rear arch pier'''),
 ('''    "s04g2": ((-4.6, 1.15, -0.20), -115, 22, 2.9, 24.0),''', '''    "s04g2": ((-4.3, 1.35, -0.20), -112, 22, 2.9, 24.0),           # clear of the left wall'''),
 ('''(556, "s04g1"), (592, "s04g2"), (624, "s04d"),''', '''(556, "s04g1"), (588, "s04g2"), (632, "s04d"),'''),
 ('''           (668, "s05x"),''', '''           (674, "s05x"),'''),
])
# monotonic dolly through the S11 hold keys (a clamped extremum on every channel = a dead stop)
s = open(B + 'cv_campath.py', encoding='utf-8').read()
s = s.replace('''MANUAL = {''', '''for _k, _d in (("s11b", 0.975), ("s11c", 0.95)):
    if _k in P: P[_k] = (P[_k][0], P[_k][1], P[_k][2], P["s11"][3] * _d, P[_k][4])
MANUAL = {''', 1)
open(B + 'cv_campath.py', 'w', encoding='utf-8').write(s)
print("ok")
