import re
B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

# thermal: organic ember falloff + strata seams (no rectangle); moss toned down to true olive
if False: patch('cv_mats.py', [
 ('''    qx = g.math("DIVIDE", g.math("ADD", xo, 0.15), 2.15); qx2 = g.math("MULTIPLY", qx, qx)
    xmask = g.maprange(g.math("MULTIPLY", qx2, qx2), 0.35, 1.0, 1.0, 0.0)
    zmask = g.math("MULTIPLY", g.maprange(z, 2.70, 3.05, 0.0, 1.0), g.maprange(z, 3.3, 5.5, 1.0, 0.0))
    sec = g.math("SUBTRACT", 1.0, not_sec)
    seam = g.math("MULTIPLY", g.maprange(layer, 0.38, 0.62, 0.35, 1.0), g.maprange(brk.outputs[0], 0.25, 0.75, 0.2, 1.0))
    glow = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", xmask, zmask), g.math("MULTIPLY", sec, seam)), tv_.outputs[0])''',
  '''    # soft elliptical heat core sitting on the crown, broken by the strata into glowing ember seams (no hard edges)
    ex_ = g.math("DIVIDE", g.math("ADD", xo, 0.15), 1.9); ez_ = g.math("DIVIDE", g.math("SUBTRACT", z, 3.0), 1.45)
    d_ = g.math("ADD", g.math("MULTIPLY", ex_, ex_), g.math("MULTIPLY", ez_, ez_))
    fall = g.maprange(d_, 0.05, 1.0, 1.0, 0.0); fall = g.math("MULTIPLY", fall, fall)
    above = g.maprange(z, 2.75, 3.0, 0.0, 1.0)
    sec = g.math("SUBTRACT", 1.0, not_sec)
    seam = g.math("MULTIPLY", g.maprange(layer, 0.40, 0.60, 0.15, 1.0), g.maprange(brk.outputs[0], 0.3, 0.7, 0.35, 1.0))
    glow = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", fall, above), g.math("MULTIPLY", sec, seam)), tv_.outputs[0])'''),
 ('''    MOSS0 = clampa(tuple(c * 1.35 for c in srgb("3E4B22"))); MOSS1 = clampa(tuple(c * 1.35 for c in srgb("5B692F")))''',
  '''    MOSS0 = clampa(tuple(c * 1.0 for c in srgb("3E4B22"))); MOSS1 = clampa(tuple(c * 1.0 for c in srgb("5B692F")))'''),
 ('''    moss = g.mix(g.maprange(mn.outputs[0], 0.35, 0.65, 0.0, 1.0), clampa(tuple(c * 1.35 for c in srgb("3E4B22"))), clampa(tuple(c * 1.35 for c in srgb("5B692F"))))''',
  '''    moss = g.mix(g.maprange(mn.outputs[0], 0.35, 0.65, 0.0, 1.0), clampa(srgb("34401C")), clampa(srgb("56632C")))'''),
])
if False: patch('cv_look.py', [
 ('''        g.l(g.ramp(nz.outputs[0], [(0.3, tuple(c * 1.3 for c in _srgb("3E4B22"))), (0.7, tuple(c * 1.3 for c in _srgb("6B7A35")))]), b.inputs["Base Color"])''',
  '''        g.l(g.ramp(nz.outputs[0], [(0.3, _srgb("2E3A18")), (0.7, _srgb("4E5C28"))]), b.inputs["Base Color"])'''),
])
# camera: channel-aligned trench shots; floor-to-cliff-top span framing for hook / loop / thermal
patch('cv_campath.py', [
 ('''    "s04b": ((-2.20, 2.40, 0.05), 38, 14, 5.6, 30.0),     # low + close OUTSIDE the mouth, looking up the trench''',
  '''    "s04b": ((-1.80, 2.60, 0.00), 0, 18, 4.8, 26.0),      # low + close, looking straight DOWN the chiselled channel'''),
 ('''    "s04b2": ((-2.25, 2.30, 0.05), 40, 13, 5.4, 30.0),''', '''    "s04b2": ((-1.85, 2.55, 0.00), 2, 17, 4.6, 26.0),'''),
 ('''    "s04c": ((-3.30, 1.60, -0.15), 42, 12, 5.0, 30.0),   # glossy water rushing out of the mouth toward camera''',
  '''    "s04c": ((-2.60, 1.80, 0.00), 10, 16, 4.6, 26.0),     # follow the water out of the mouth'''),
 ('''        "@core": [(-1.4, 0, 0.2), (1.3, 0, 0.2), (-1.4, 0, 2.7), (1.3, 0, 2.7)],''',
  '''        "@core": [(-1.4, 0, 0.2), (1.3, 0, 0.2), (-1.4, 0, 2.7), (1.3, 0, 2.7)],
        "@vspan": [(-1.6, 0, -0.25), (1.6, 0, -0.25), (-1.6, 0, Z0 + 0.35), (1.6, 0, Z0 + 0.35)],'''),
 ('''FITS = [("hook", 15, ["SLAB_", "@core"], None), ("s01", 70, ["SLAB_", "@core"], None),''',
  '''FITS = [("hook", 15, ["@vspan"], 0.96), ("s01", 70, ["SLAB_", "@core"], None),'''),
 ('''        ("s08", 1345, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap"], None),
        ("s08b", 1480, ["CHIMNEY_Cap", "@thermal_core"], None),''',
  '''        ("s08", 1345, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap", "@vspan"], 0.97),
        ("s08b", 1480, ["CHIMNEY_Cap", "@thermal_core", "@vspan"], 0.96),'''),
 ('''("s04b", 490, ["@trench", "FXA_Peach_DrainTrench"], None),
        ("s04b2", 498, ["@trench", "FXA_Peach_DrainTrench"], None), ("s04c", 562, ["@outlet", "@trench_end"], None),''',
  '''("s04b", 490, ["FXA_Peach_DrainTrench"], None),
        ("s04b2", 498, ["FXA_Peach_DrainTrench"], None), ("s04c", 562, ["@trench_end"], None),'''),
 ('''HEAT = (((-3.05, 1.35), (-2.05, 1.35)), ((-1.1, 3.75), (-1.0, 2.85)), ((0.9, 3.75), (0.85, 2.85)), ((2.75, 1.35), (1.85, 1.35)))''',
  '''HEAT = (((-2.65, 1.35), (-1.90, 1.35)), ((-1.1, 3.75), (-1.0, 2.85)), ((0.9, 3.75), (0.85, 2.85)), ((2.35, 1.35), (1.65, 1.35)))'''),
 ('''          (465, 508, ["@trench"]),''', '''          (481, 508, ["FXA_Peach_DrainTrench"]),'''),
 ('''(1990, 1999, ["SLAB_", "@core"])]''', '''(1990, 1999, ["@core"])]'''),
 ('''PAYOFF = [(5, 79, ["SLAB_", "@core"]),''', '''PAYOFF = [(5, 79, ["@core"]),'''),
])
# wind arrows born/dying inside frame, bluer; fuller glossy water stream
patch('cv_anim.py', [
 ('''    WPATHS.append([(-6.6, yb - 0.45, zb + 0.25), (-4.8, yb - 0.15, zb + 0.08), (-3.2, yb, zb), (-1.7, yb + 0.25, zb - 0.08),
                   (-0.2, yb + 0.6, zb - 0.12), (1.0, yb + 1.05, zb - 0.02)])''',
  '''    WPATHS.append([(-4.6, yb - 0.2, zb + 0.12), (-3.6, yb - 0.05, zb + 0.04), (-2.6, yb + 0.08, zb), (-1.5, yb + 0.28, zb - 0.08),
                   (-0.4, yb + 0.55, zb - 0.1)])'''),
 ('''wind_a = alpha_glow("M_Arrow_Wind", (0.30, 0.62, 1.0), 2.4, 0.78)
wind_r = alpha_glow("M_Wind", (0.55, 0.78, 1.0), 1.4, 0.45)''',
  '''wind_a = alpha_glow("M_Arrow_Wind", (0.16, 0.50, 1.0), 2.2, 0.80)            # icy blue, translucent
wind_r = alpha_glow("M_Wind", (0.35, 0.65, 1.0), 1.3, 0.42)'''),
 ('''    arr = arrows_along(f"Wind{j}", pts, wind_a, st_, 24, size=1.15)''', '''    arr = arrows_along(f"Wind{j}", pts, wind_a, st_, 18, size=1.15)'''),
 ('''    for a_, f0 in zip(arr, st_): vis(a_, [(f0, min(f0 + 24, SEAL))])     # hard cut the instant the wall seals''',
  '''    for a_, f0 in zip(arr, st_): vis(a_, [(f0, min(f0 + 18, SEAL))])     # hard cut the instant the wall seals'''),
 ('''wat = tube_curve("FXA_Water_Trench", wpts, water_mat(), radius=0.065)''',
  '''wpts = [p + Vector((0, 0, 0.05)) for p in wpts]
wat = tube_curve("FXA_Water_Trench", wpts, water_mat(), radius=0.10)'''),
 ('''    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.02''',
  '''    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.02
    b.inputs["Emission Color"].default_value = (0.06, 0.20, 0.32, 1); b.inputs["Emission Strength"].default_value = 0.12   # faint sheen reads on mobile'''),
])
print("ok")
