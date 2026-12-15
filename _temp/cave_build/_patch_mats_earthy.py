p = r'D:/3d shorts/_temp/cave_build/cv_mats.py'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b)
rep('''    GREY = clampa(tuple(c * 1.85 for c in srgb("616365"))); DARKL = clampa(tuple(c * 1.85 for c in srgb("464849")))
    PALE = clampa(tuple(c * 1.80 for c in srgb("7A7A75"))); BUFF = clampa(tuple(c * 1.75 for c in srgb("7F7A70")))
    CREV = clampa(tuple(c * 1.5 for c in srgb("27292B")))''',
'''    # Gate 4 earthy overhaul: warm brown-ochre mountain rock (#6E4E34 .. #4A3422), crevices #1B130D
    GREY = clampa(tuple(c * 1.45 for c in srgb("6E4E34"))); DARKL = clampa(tuple(c * 1.45 for c in srgb("4A3422")))
    PALE = clampa(tuple(c * 1.40 for c in srgb("86613F"))); BUFF = clampa(tuple(c * 1.40 for c in srgb("7E5B36")))
    CREV = clampa(tuple(c * 1.3 for c in srgb("1B130D"))); UMBER = clampa(tuple(c * 1.4 for c in srgb("3A2416")))
    MOSS0 = clampa(tuple(c * 1.35 for c in srgb("3E4B22"))); MOSS1 = clampa(tuple(c * 1.35 for c in srgb("5B692F")))
    DAMP = clampa(tuple(c * 1.35 for c in srgb("3B3D22")))''')
rep('''    col = g.mix(g.math("MULTIPLY", inner, 0.30), col, (0.14, 0.145, 0.15))''',
'''    col = g.mix(g.math("MULTIPLY", inner, 0.30), col, (0.11, 0.08, 0.055))
    col = g.mix(g.maprange(z, -0.3, -3.0, 0.0, 0.6), col, UMBER)              # deep umber cutaway bedrock below the cave
    floorish = g.math("MULTIPLY", g.math("MULTIPLY", g.maprange(gs.outputs[2], 0.75, 0.9, 0, 1), inner), g.maprange(z, 0.30, 0.12, 0, 1))
    col = g.mix(g.math("MULTIPLY", floorish, g.maprange(brk.outputs[0], 0.3, 0.7, 0.55, 0.9)), col, DAMP)   # damp mossy stone floor''')
rep('''    col = g.mix(snow, col, (0.74, 0.78, 0.82))''',
'''    moss = g.mix(g.maprange(tn.outputs[0], 0.35, 0.65, 0.0, 1.0), MOSS0, MOSS1)
    col = g.mix(snow, col, moss)                                                # exterior ledges / mouth ground = moss
    fr = g.n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="frost")   # scene["frost"] (S10-S12 only)
    col = g.mix(g.math("MULTIPLY", snow, fr.outputs["Fac"]), col, (0.62, 0.66, 0.70))''')
rep('''    pmask = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", pmask, inner), g.math("MULTIPLY", wallish, behind_arch)),
                   g.math("MULTIPLY", above_floor, below_ceil))
    pl = clampa(srgb("E6D8C3"))''',
'''    inner_solid = g.math("MULTIPLY", g.math("MINIMUM", g.math("MULTIPLY", interior, 4.0), 1.0), not_sec)   # no rock blotches through plaster
    pmask = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", pmask, inner_solid), g.math("MULTIPLY", wallish, behind_arch)),
                   g.math("MULTIPLY", above_floor, below_ceil))
    pl = clampa(srgb("D4B48C"))                                                # warm golden-sandstone clay plaster''')
rep('''    wet = g.math("MULTIPLY", g.math("MULTIPLY", veins, seep), g.math("MULTIPLY", inner, g.math("MINIMUM", wv.outputs[0], 1.0)))   # interior walls only, never the cut face''',
'''    wfac = g.math("MINIMUM", wv.outputs[0], 1.0)
    # veins on WALLS only (on the floor the sine shear printed diagonal zebra stripes); floor gets soft damp patches
    wet = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", veins, seep), wallish), g.math("MULTIPLY", inner, wfac))
    wet = g.math("MAXIMUM", wet, g.math("MULTIPLY", g.math("MULTIPLY", floorish, wfac), g.maprange(brk.outputs[0], 0.35, 0.65, 0.25, 0.7)))''')
rep('''    col = g.mix(g.math("MULTIPLY", wet, 0.55), col, (0.03, 0.035, 0.04))''', '''    col = g.mix(g.math("MULTIPLY", wet, 0.55), col, (0.03, 0.03, 0.025))''')
a = s.index('    # Gate 4 thermal battery: warm amber glow'); b = s.index('    mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.35)')
s = s[:a] + '''    # Gate 4 thermal battery: warm EMBER glow organically INSIDE the 10 ft of bedrock directly above the heated room
    # (section face only, follows the strata; outer hillside stays dark) - THERMAL_FAC pulses
    tv_ = g.n("ShaderNodeValue"); tv_.name = tv_.label = "THERMAL_FAC"; tv_.outputs[0].default_value = 0.0
    qx = g.math("DIVIDE", g.math("ADD", xo, 0.15), 2.15); qx2 = g.math("MULTIPLY", qx, qx)
    xmask = g.maprange(g.math("MULTIPLY", qx2, qx2), 0.35, 1.0, 1.0, 0.0)
    zmask = g.math("MULTIPLY", g.maprange(z, 2.70, 3.05, 0.0, 1.0), g.maprange(z, 3.3, 5.5, 1.0, 0.0))
    sec = g.math("SUBTRACT", 1.0, not_sec)
    seam = g.math("MULTIPLY", g.maprange(layer, 0.38, 0.62, 0.35, 1.0), g.maprange(brk.outputs[0], 0.25, 0.75, 0.2, 1.0))
    glow = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", xmask, zmask), g.math("MULTIPLY", sec, seam)), tv_.outputs[0])
    b.inputs["Emission Color"].default_value = (1.0, 0.246, 0.030, 1.0)          # #FF8830
    g.l(g.math("MULTIPLY", glow, 1.8), b.inputs["Emission Strength"])
''' + s[b:]
rep('''    r = g.mixf(snow, r, 0.62); r = g.mixf(pmask, r, 0.86); r = g.mixf(wet, r, 0.22)''', '''    r = g.mixf(snow, r, 0.85); r = g.mixf(pmask, r, 0.86); r = g.mixf(wet, r, 0.18)''')
a = s.index('def soil_mat(block):'); b = s.index('def snow_mat():')
s = s[:a] + '''def soil_mat(block):
    """Gate 4: dark crumbly chocolate topsoil (#2C1B10) on the cut face with thin roots tucked flush in the section,
    rich mossy olive forest floor (#3E4B22..#5B692F) on top, scene['frost'] dusting only for S10-S12."""
    m, nt, b = new_mat("M_FrozenSoil"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); tc.object = block; obj = tc.outputs["Object"]
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(obj, sep.inputs[0])
    base = clampa(tuple(c * 1.5 for c in srgb("2C1B10")))
    vo = g.n("ShaderNodeTexVoronoi", feature="F1", Scale=7.0); g.l(obj, vo.inputs["Vector"])
    pebble = g.maprange(vo.outputs["Distance"], 0.18, 0.08, 0.0, 1.0)
    nz = g.n("ShaderNodeTexNoise", Scale=4.0); nz.inputs["Detail"].default_value = 4; g.l(obj, nz.inputs["Vector"])
    pm = g.math("MULTIPLY", pebble, g.maprange(nz.outputs[0], 0.45, 0.6, 0, 1))
    col = g.mix(pm, base, clampa(tuple(c * 1.5 for c in srgb("4A3A2C"))))
    col = g.mix(g.maprange(nz.outputs[0], 0.3, 0.7, 0.0, 0.35), col, (0.035, 0.022, 0.014))
    # roots: thin wavy hanging strands, sparse, tucked flush in the section face
    rw = g.math("ADD", g.math("MULTIPLY", sep.outputs[0], 11.0), g.math("MULTIPLY", nz.outputs[0], 9.0))
    roots = g.math("MULTIPLY", g.maprange(g.math("ABSOLUTE", g.math("SINE", rw)), 0.965, 0.995, 0.0, 1.0), g.maprange(nz.outputs[0], 0.52, 0.62, 0.0, 1.0))
    col = g.mix(roots, col, clampa(tuple(c * 1.5 for c in srgb("5A3A22"))))
    geo = g.n("ShaderNodeNewGeometry"); gs = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs["Normal"], gs.inputs[0])
    up = g.maprange(gs.outputs[2], 0.45, 0.75, 0.0, 1.0)
    mn = g.n("ShaderNodeTexNoise", Scale=1.3); mn.inputs["Detail"].default_value = 3; g.l(obj, mn.inputs["Vector"])
    moss = g.mix(g.maprange(mn.outputs[0], 0.35, 0.65, 0.0, 1.0), clampa(tuple(c * 1.35 for c in srgb("3E4B22"))), clampa(tuple(c * 1.35 for c in srgb("5B692F"))))
    moss = g.mix(g.math("MULTIPLY", pebble, 0.35), moss, clampa(tuple(c * 1.3 for c in srgb("2C3316"))))   # dark mossy litter
    col = g.mix(up, col, moss)
    fr = g.n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="frost")
    col = g.mix(g.math("MULTIPLY", up, fr.outputs["Fac"]), col, (0.62, 0.66, 0.70))
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    bump = g.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.6; bump.inputs["Distance"].default_value = 0.03
    g.l(g.math("ADD", pebble, nz.outputs[0]), bump.inputs["Height"]); g.l(bump.outputs[0], b.inputs["Normal"])
    return m


''' + s[b:]
open(p, 'w', encoding='utf-8').write(s); print("ok")
