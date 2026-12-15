B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

patch('cv_mats.py', [
 ('''    GREY = clampa(tuple(c * 1.45 for c in srgb("6E4E34"))); DARKL = clampa(tuple(c * 1.45 for c in srgb("4A3422")))
    PALE = clampa(tuple(c * 1.40 for c in srgb("86613F"))); BUFF = clampa(tuple(c * 1.40 for c in srgb("7E5B36")))
    CREV = clampa(tuple(c * 1.3 for c in srgb("1B130D"))); UMBER = clampa(tuple(c * 1.4 for c in srgb("3A2416")))
    MOSS0 = clampa(tuple(c * 1.0 for c in srgb("3E4B22"))); MOSS1 = clampa(tuple(c * 1.0 for c in srgb("5B692F")))''',
  '''    # director pass: bright tactile warm tan-ochre sandstone (#8A6848 .. #634932 on screen), crisp crevices #2A1E15
    GREY = clampa(tuple(c * 1.30 for c in srgb("8A6848"))); DARKL = clampa(tuple(c * 1.30 for c in srgb("634932")))
    PALE = clampa(tuple(c * 1.25 for c in srgb("A47F58"))); BUFF = clampa(tuple(c * 1.25 for c in srgb("967049")))
    CREV = clampa(tuple(c * 1.15 for c in srgb("2A1E15"))); UMBER = clampa(tuple(c * 1.3 for c in srgb("4A3220")))
    MOSS0 = clampa(srgb("3F4B22")); MOSS1 = clampa(srgb("586631"))'''),
 ('''    pl = clampa(srgb("D4B48C"))                                                # warm golden-sandstone clay plaster''',
  '''    pl = clampa(srgb("DCBE96"))                                                # warm toasted honey-sand lime plaster'''),
 ('''    pmask = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", pmask, inner_solid), g.math("MULTIPLY", wallish, behind_arch)),''',
  '''    # plaster EVERY interior face above the floor (horizontal niche ledges/ceilings too: they showed as dark rock bars)
    wallish = g.math("MAXIMUM", wallish, g.maprange(z, 0.20, 0.30, 0, 1))
    pmask = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", pmask, inner_solid), g.math("MULTIPLY", wallish, behind_arch)),'''),
 ('''    ex_ = g.math("DIVIDE", g.math("ADD", xo, 0.15), 1.9); ez_ = g.math("DIVIDE", g.math("SUBTRACT", z, 3.0), 1.45)''',
  '''    ex_ = g.math("DIVIDE", g.math("SUBTRACT", xo, 0.75), 2.0); ez_ = g.math("DIVIDE", g.math("SUBTRACT", z, 3.0), 1.5)   # centred ON the flue: symmetric'''),
 ('''    base = clampa(tuple(c * 1.5 for c in srgb("2C1B10")))''', '''    base = clampa(tuple(c * 1.4 for c in srgb("332216")))'''),
 ('''    moss = g.mix(g.maprange(mn.outputs[0], 0.35, 0.65, 0.0, 1.0), clampa(srgb("34401C")), clampa(srgb("56632C")))''',
  '''    moss = g.mix(g.maprange(mn.outputs[0], 0.35, 0.65, 0.0, 1.0), clampa(srgb("3F4B22")), clampa(srgb("586631")))'''),
])
patch('cv_light.py', [
 ('''    day = g.ramp(hh, [(0.0, (0.055, 0.075, 0.095)), (0.35, (0.040, 0.056, 0.073)), (1.0, (0.020, 0.028, 0.040))])
    night = g.ramp(hh, [(0.0, (0.0116, 0.0185, 0.0331)), (0.5, (0.0080, 0.0110, 0.0190)), (1.0, (0.0060, 0.0090, 0.0150))])''',
  '''    # director pass: soft cool-neutral overcast daylight (#8594A1); NIGHT_FAC now means a LIT cool storm-dusk (S10-S12)
    day = g.ramp(hh, [(0.0, (0.30, 0.36, 0.42)), (0.35, (0.235, 0.302, 0.356)), (1.0, (0.15, 0.19, 0.24))])
    night = g.ramp(hh, [(0.0, (0.15, 0.18, 0.23)), (0.5, (0.105, 0.13, 0.17)), (1.0, (0.07, 0.085, 0.115))])'''),
 ('''    cam_bg = g.n("ShaderNodeBackground"); cam_bg.inputs[1].default_value = 1.6; g.l(sky, cam_bg.inputs[0])''',
  '''    cam_bg = g.n("ShaderNodeBackground"); cam_bg.inputs[1].default_value = 1.0; g.l(sky, cam_bg.inputs[0])'''),
])
patch('cv_look.py', [
 ('''            _luma_remap(m, _srgb("0F2412"), _srgb("2C4F28"), gain=1.25)       # deep emerald needles''',
  '''            _luma_remap(m, _srgb("13281A"), _srgb("2F5A2E"), gain=1.2)        # lush deep-green pines (#224424)'''),
 ('''        g.l(g.ramp(nz.outputs[0], [(0.3, _srgb("2E3A18")), (0.7, _srgb("4E5C28"))]), b.inputs["Base Color"])''',
  '''        g.l(g.ramp(nz.outputs[0], [(0.3, _srgb("3F4B22")), (0.7, _srgb("586631"))]), b.inputs["Base Color"])'''),
])
print("ok")
