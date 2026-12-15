p = r'D:/3d shorts/_temp/cave_build/cv_campath.py'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, a[:90]; s = s.replace(a, b)
rep('''    zs = S.ztop(0.0) + S.snow_t(hx, 0.0) + 0.12''', '''    zs = S.ztop(0.0, hx) + 0.15                    # mossy forest floor (no snow blanket)''')
# new low trench-run poses (outside the mouth, looking up the channel as water drains toward camera)
rep('''    "s04b": ((-1.45, 2.80, 0.00), -12, 30, 8.6, 34.0),    # trench seen THROUGH the front arch from the right''',
    '''    "s04b": ((-2.20, 2.40, 0.05), 38, 14, 5.6, 30.0),     # low + close OUTSIDE the mouth, looking up the trench''')
rep('''    "s04b2": ((-1.50, 2.70, 0.00), -13, 29, 8.4, 34.0),''', '''    "s04b2": ((-2.25, 2.30, 0.05), 40, 13, 5.4, 30.0),''')
rep('''    "s04c": ((-2.80, 1.50, 0.00), 6, 22, 9.0, 34.0),     # water pours out of the mouth onto the slope''',
    '''    "s04c": ((-3.30, 1.60, -0.15), 42, 12, 5.0, 30.0),   # glossy water rushing out of the mouth toward camera''')
rep('''    "s04d": ((-2.40, 1.80, 0.40), 10, 22, 9.6, 34.0),''', '''    "s04d": ((-2.40, 1.70, 0.60), 22, 14, 7.2, 32.0),''')
rep('''def hero_points(name, cap_top):
    H = S.HX; Z0 = S.ZTOP0
    D = {''', '''NOSCALE = {"s04b", "s04b2", "s04c", "s04d"}        # hand-built close poses: not part of the 0.8x push-in
PUSH = 0.80                                          # Gate 4 intimacy pass: ~20 % closer everywhere else


def hero_points(name, cap_top):
    H = S.HX; Z0 = S.ZTOP0
    D = {
        "@core": [(-1.4, 0, 0.2), (1.3, 0, 0.2), (-1.4, 0, 2.7), (1.3, 0, 2.7)],
        "@trench_end": [(-2.1, 1.95, -0.1), (-3.3, 1.55, -0.2)],
        "@mouth": [(-3.3, 0.2, 0.2), (-2.0, 2.4, 0.2), (-3.0, 0.8, 2.2), (-2.2, 2.2, 2.2)],
        "@ceiling_core": [(-1.2, 1.0, 2.9), (1.2, 1.0, 2.9), (-1.2, 1.0, 2.3), (1.2, 1.0, 2.3)],
        "@co_core": [(-1.5, 0.5, 1.4), (1.5, 0.5, 1.4), (-1.5, 0.5, 2.9), (1.5, 0.5, 2.9)],
        "@thermal_core": [(-1.5, 0, 2.8), (1.3, 0, 2.8), (-1.5, 0, 5.2), (1.3, 0, 5.2)],
        "@floor_core": [(-1.5, 0.4, 0), (1.3, 0.4, 0), (-1.2, 3.2, 0), (1.0, 3.2, 0)],
        "@cliff_core": [(-1.5, 0, Z0), (2.0, 0, Z0), (-1.5, 0, Z0 - 1.0), (2.0, 0, Z0 - 1.0)],''')
a = s.index('FITS = ['); b = s.index('PAYOFF = [')
s = s[:a] + '''FITS = [("hook", 15, ["SLAB_", "@core"], None), ("s01", 70, ["SLAB_", "@core"], None),
        ("s02a", 100, ["SLAB_"], None), ("s02b", 140, ["SLAB_"], None), ("s02c", 178, ["SLAB_"], None),
        ("s03", 270, ["ARCH_"], None), ("s03b", 300, ["ARCH_"], None),
        ("s04a", 420, ["@puddle"], None), ("s04b", 490, ["@trench", "FXA_Peach_DrainTrench"], None),
        ("s04b2", 498, ["@trench", "FXA_Peach_DrainTrench"], None), ("s04c", 562, ["@outlet", "@trench_end"], None),
        ("s04d", 620, ["@outlet"], None), ("s05a", 680, ["@mouth"], None),
        ("s05b", 835, ["WALL_C"], None), ("s05b2", 835, ["WALL_C"], None), ("s05c", 800, ["DOOR_Oak", "DOOR_Frame"], None),
        ("s05d", 820, ["WINDOW_Frame"], None), ("s05e", 835, ["WALL_C"], None),
        ("s05f", 900, ["HEARTH_Stone", "FIREWOOD_Alcove"], None),
        ("s06a", 900, ["HEARTH_Stone", "FX_Flames", "FIREWOOD_Alcove"], None),
        ("s06a2", 931, ["HEARTH_Stone", "FX_Flames", "FIREWOOD_Alcove"], None),
        ("s06b", 945, ["HEARTH_Mantel", "@ceiling_core"], None), ("s06c", 1089, ["HEARTH_Mantel", "@co_core"], None),
        ("s07a", 1101, ["HEARTH_Mantel", "@co_core"], None),
        ("s07b", 1140, ["@flue_low"], None), ("s07c", 1190, ["@flue", "@flue_top"], None), ("s07c2", 1205, ["@flue", "@flue_top"], None),
        ("s07d", 1245, ["HEARTH_Grate", "HEARTH_Hatch"], None), ("s07d2", 1255, ["HEARTH_Grate", "HEARTH_Hatch"], None),
        ("s07e", 1300, ["@flue", "@draft_top"], None),
        ("s08", 1345, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap"], None),
        ("s08b", 1480, ["CHIMNEY_Cap", "@thermal_core"], None),
        ("s09a", 1572, ["@floor_core"], None), ("s09a2", 1572, ["@floor_core"], None),
        ("s09b", 1615, ["FXA_Peach_LimePlaster"], None), ("s09b2", 1615, ["FXA_Peach_LimePlaster"], None),
        ("s09c", 1695, ["RUG_Wool"], None), ("s09c2", 1702, ["RUG_Wool"], None),
        ("s10", 1745, ["CHIMNEY_Cap", "@cliff_core"], None), ("s10b", 1789, ["CHIMNEY_Cap", "@cliff_core"], None),
        ("s11", 1830, PAYOFF_SET, None), ("s11b", 1880, PAYOFF_SET, None), ("s11c", 1939, PAYOFF_SET, None)]

''' + s[b:]
a = s.index('PAYOFF = ['); b = len(s)
s = s[:a] + '''PAYOFF = [(5, 79, ["SLAB_", "@core"]), (100, 120, ["SLAB_"]), (128, 165, ["SLAB_"]), (258, 290, ["ARCH_"]), (400, 440, ["@puddle"]),
          (465, 508, ["@trench"]), (741, 760, ["WALL_C"]), (784, 800, ["DOOR_Oak", "DOOR_Frame"]), (806, 835, ["WINDOW_Frame"]),
          (872, 930, ["HEARTH_Stone", "FX_Flames"]), (1090, 1101, ["HEARTH_Mantel"]), (1161, 1190, ["@flue"]),
          (1238, 1250, ["HEARTH_Grate", "HEARTH_Hatch"]), (1331, 1390, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap"]),
          (1537, 1562, ["@floor_core"]), (1609, 1638, ["FXA_Peach_LimePlaster"]), (1688, 1700, ["RUG_Wool"]),
          (1830, 1939, PAYOFF_SET), (1990, 1999, ["SLAB_", "@core"])]
'''
open(p, 'w', encoding='utf-8').write(s); print("ok")
