B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

patch('cv_campath.py', [
 ('''    "s04g1": ((-3.3, 1.5, -0.10), -122, 18, 3.0, 24.0),''',
  '''    "s04w1": ((-2.4, 2.0, 0.10), -31.6, 15.5, 3.17, 26.0),             # low, just in front of the opening
    "s04w2": ((-2.8, 1.6, 0.00), -90, 22, 2.38, 25.0),                  # just inside, past the front arch (through its opening)
    "s04g1": ((-3.3, 1.5, -0.10), -122, 18, 3.0, 24.0),'''),
 ('''    "s05x": ((-2.7, 1.3, 1.1), 80, 9, 8.4, 30.0),
    "s05x2": ((-2.65, 1.3, 1.1), 77, 9, 8.0, 30.0),''',
  '''    "s05x": ((-2.7, 1.3, 1.1), 80, 9, 9.8, 30.0),
    "s05x2": ((-2.65, 1.3, 1.1), 77, 9, 9.4, 30.0),'''),
 ('''MANUAL = {"hook", "s01m", "s04g1", "s04g2", "s05x", "s05x2", "s05x3", "s05x4"}''',
  '''MANUAL = {"hook", "s01m", "s04w1", "s04w2", "s04g1", "s04g2", "s05x", "s05x2", "s05x3", "s05x4"}'''),
 ('''(506, "s04g0b"), (535, "s04g1"), (578, "s04g2"), (618, "s04d"),''',
  '''(506, "s04g0b"), (524, "s04w1"), (538, "s04w2"), (556, "s04g1"), (592, "s04g2"), (624, "s04d"),'''),
])
patch('cv_anim.py', [
 ('''arrows_along("Draft", dpts, grey, [1256, 1264, 1272, 1280, 1288], 34)''',
  '''arrows_along("Draft", dpts, grey, [1272, 1280, 1288, 1296, 1304], 34)       # camera is back up the flue by then'''),
 ('''        kp.interpolation = "BEZIER"; kp.handle_left_type = "AUTO_CLAMPED"; kp.handle_right_type = "AUTO_CLAMPED"''',
  '''        kp.interpolation = "BEZIER"; kp.handle_left_type = "AUTO"; kp.handle_right_type = "AUTO"   # no flat micro-holds'''),
])
print("ok")
