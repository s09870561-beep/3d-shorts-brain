import shutil
B = 'D:/3d shorts/_temp/cave_build/'
shutil.copyfile(B + 'cam_overrides.json', B + 'cam_base_director.json')
p = B + 'cv_campath.py'; s = open(p, encoding='utf-8').read()
a = s.index('CAMKEYS = ['); b = s.index('COLD_X = ')
s = s[:a] + '''# ---- DIRECTOR pass: start from the approved fitted framings, then the new 3D orbital choreography
import json as _json, os as _os
_base = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "cam_base_director.json")
if _os.path.exists(_base):
    for _k, _v in _json.load(open(_base)).items(): P[_k] = (tuple(_v[0]), _v[1], _v[2], _v[3], _v[4])
_W = S.wall_matrix()[0]; _N = -(_W.to_3x3() @ Vector((1, 0, 0))).normalized()
_DOOR = _W @ Vector((0.0, (S.DOOR_S[0] + S.DOOR_S[1]) / 2, 1.0)); _WIN = _W @ Vector((0.0, (S.WIN_S[0] + S.WIN_S[1]) / 2, 1.3))
P.update({
    # S01 hook: OUTSIDE, bold ~40 deg 3/4 across mossy ground + pines to the cliff corner, cut-away cave on the right
    "hook": ((-3.0, 2.2, 1.6), 40, 8, 10.5, 30.0),
    "s01m": ((-1.5, 1.7, 1.6), 22, 7, 10.2, 31.0),                      # mid-sweep around the cliff corner
    # S03 silky 3/4 arc
    "s03": (P["s03"][0], 6, P["s03"][2], P["s03"][3], P["s03"][4]),
    "s03b": (P["s03b"][0], -10, P["s03b"][2], P["s03b"][3], P["s03b"][4]),
    # S04 signature: drop low INTO the cave and glide along the drain channel toward the open mouth
    "s04g0": ((-1.3, 2.6, 0.30), -62, 12, 4.6, 26.0),
    "s04g1": ((-2.9, 1.7, 0.05), -119, 8, 2.6, 24.0),
    "s04g2": ((-4.2, 1.25, -0.15), -112, 7, 3.0, 24.0),
    # S05 exterior 3/4 wall orbit (camera on the forest side of the mouth wall, ~35 deg off its normal)
    "s05x": ((-2.7, 1.3, 1.1), 80, 9, 7.2, 30.0),
    "s05x2": ((-2.65, 1.3, 1.1), 77, 9, 6.8, 30.0),
    "s05x3": ((_DOOR.x, _DOOR.y, 1.0), 81.6, 6, 5.2, 30.0),
    "s05x4": ((_WIN.x, _WIN.y, 1.3), 78, 6, 5.4, 30.0),
    # S09 low tactile floor glide
    "s09a": (P["s09a"][0], P["s09a"][1], 11, P["s09a"][3], P["s09a"][4]),
    "s09a2": (P["s09a2"][0], P["s09a2"][1] + 4, 10, P["s09a2"][3], P["s09a2"][4]),
})
MANUAL = {"hook", "s01m", "s04g0", "s04g1", "s04g2", "s05x", "s05x2", "s05x3", "s05x4"}
CAMKEYS = [(1, "hook"), (38, "s01m"), (76, "s01"), (100, "s02a"), (132, "s02b"), (178, "s02c"), (260, "s03"), (300, "s03b"),
           (425, "s04a"), (462, "s04g0"), (492, "s04g1"), (548, "s04g2"), (612, "s04d"),
           (668, "s05x"), (741, "s05x2"), (791, "s05x3"), (812, "s05x4"), (860, "s05f"),
           (889, "s06a"), (931, "s06a2"), (962, "s06b"), (1089, "s06c"), (1101, "s07a"),
           (1140, "s07b"), (1176, "s07c"), (1212, "s07c2"), (1241, "s07d"), (1255, "s07d2"), (1292, "s07e"),
           (1331, "s08"), (1480, "s08b"), (1530, "s09a"), (1572, "s09a2"), (1609, "s09b"), (1650, "s09b2"),
           (1688, "s09c"), (1702, "s09c2"), (1745, "s10"), (1789, "s10b"), (1830, "s11"), (1880, "s11b"), (1939, "s11c"), (1999, "hook")]

''' + s[b:]
# FITS: drop the manual/exterior keys; PAYOFF windows for the audit follow the new choreography
a = s.index('FITS = ['); b = s.index('PAYOFF = [')
fits = s[a:b]
for k in ('("hook", 15, ["@vspan"], 0.96), ', '("s04b", 490, ["FXA_Peach_DrainTrench"], None),', '("s04b2", 498, ["FXA_Peach_DrainTrench"], None), ',
          '("s04c", 562, ["@trench_end"], None),', '("s05a", 680, ["@mouth"], None),',
          '("s05b", 835, ["WALL_C"], None), ("s05b2", 835, ["WALL_C"], None), ("s05c", 800, ["DOOR_Oak", "DOOR_Frame"], None),',
          '("s05d", 820, ["WINDOW_Frame", "DOOR_Frame"], None), ("s05e", 835, ["WALL_C"], None),'):
    assert k in fits, k; fits = fits.replace(k, '')
s = s[:a] + fits + s[b:]
a = s.index('PAYOFF = [');
s = s[:a] + '''PAYOFF = [(1, 30, ["@mouth"]), (100, 120, ["SLAB_"]), (128, 165, ["SLAB_"]), (258, 290, ["ARCH_"]), (400, 440, ["@puddle"]),
          (481, 508, ["FXA_Peach_DrainTrench"]), (741, 760, ["WALL_C"]), (784, 800, ["DOOR_Oak"]), (806, 835, ["WINDOW_Frame"]),
          (872, 930, ["HEARTH_Stone", "FX_Flames"]), (1090, 1101, ["HEARTH_Mantel"]), (1161, 1190, ["@flue"]),
          (1238, 1250, ["HEARTH_Grate", "HEARTH_Hatch"]), (1331, 1390, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap"]),
          (1537, 1562, ["@floor_core"]), (1609, 1638, ["FXA_Peach_LimePlaster"]), (1688, 1700, ["RUG_Wool"]),
          (1830, 1939, PAYOFF_SET), (1990, 1999, ["@mouth"])]
'''
open(p, 'w', encoding='utf-8').write(s)
# cam_fit: base = CP.P (already the approved fitted framings), no further push; manual keys never refitted
q = B + 'cam_fit.py'; t = open(q, encoding='utf-8').read()
old = '''    base = OLD.get(key)
    t, yaw, pitch, dist, lens = (tuple(base[0]), base[1], base[2], base[3], base[4]) if (base and key not in CP.NOSCALE) else CP.P[key]
    T = Vector(t); D = dist * (CP.PUSH if key not in CP.NOSCALE else 1.0)'''
assert old in t
t = t.replace(old, '''    if key in CP.MANUAL: continue
    t, yaw, pitch, dist, lens = CP.P[key]                     # director pass: base = approved fitted framing
    T = Vector(t); D = dist''')
open(q, 'w', encoding='utf-8').write(t)
print("ok")
