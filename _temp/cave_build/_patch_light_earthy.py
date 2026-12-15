p = r'D:/3d shorts/_temp/cave_build/cv_light.py'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, a[:80]; s = s.replace(a, b)
rep('''    light_bg = g.n("ShaderNodeBackground"); light_bg.inputs[1].default_value = 0.20; g.l(tint, light_bg.inputs[0])''',
'''    light_bg = g.n("ShaderNodeBackground"); light_bg.inputs[1].default_value = 0.20; g.l(tint, light_bg.inputs[0])
    light_bg.name = "ENV_LIGHT"                                    # strength keyed: overcast 0.20 -> night 0.06''')
rep('''    sky = g.ramp(g.maprange(h, -0.05, 0.75, 0, 1), [(0.0, (0.50, 0.56, 0.64)), (0.3, (0.33, 0.39, 0.49)), (0.75, (0.15, 0.19, 0.27)), (1.0, (0.08, 0.10, 0.16))])''',
'''    # Gate 4 earthy: moody overcast slate storm (#38444F) -> deep twilight/night forest (#121821..#1C2633), NIGHT_FAC keyed
    hh = g.maprange(h, -0.05, 0.75, 0, 1)
    day = g.ramp(hh, [(0.0, (0.055, 0.075, 0.095)), (0.35, (0.040, 0.056, 0.073)), (1.0, (0.020, 0.028, 0.040))])
    night = g.ramp(hh, [(0.0, (0.0116, 0.0185, 0.0331)), (0.5, (0.0080, 0.0110, 0.0190)), (1.0, (0.0060, 0.0090, 0.0150))])
    nf = g.n("ShaderNodeValue"); nf.name = nf.label = "NIGHT_FAC"; nf.outputs[0].default_value = 0.0
    sky = g.mix(nf.outputs[0], day, night)''')
rep('''    cam_bg = g.n("ShaderNodeBackground"); cam_bg.inputs[1].default_value = 1.0; g.l(sky, cam_bg.inputs[0])''',
'''    cam_bg = g.n("ShaderNodeBackground"); cam_bg.inputs[1].default_value = 1.6; g.l(sky, cam_bg.inputs[0])''')
# sleet streaks (thin, blue-grey) -> S10 squall snow (scene['squall'])
rep('''    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.011; ico.inputs["Subdivisions"].default_value = 1
    al = N.new("FunctionNodeAlignRotationToVector"); al.axis = "Z"; al.inputs["Vector"].default_value = wind''',
'''    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.0075; ico.inputs["Subdivisions"].default_value = 1
    al = N.new("FunctionNodeAlignRotationToVector"); al.axis = "Z"; al.inputs["Vector"].default_value = wind''')
rep('''    mz = N.new("ShaderNodeMath"); mz.operation = "MULTIPLY"; Lk(rszo, mz.inputs[0]); mz.inputs[1].default_value = 3.2''',
'''    mz = N.new("ShaderNodeMath"); mz.operation = "MULTIPLY"; Lk(rszo, mz.inputs[0]); mz.inputs[1].default_value = 6.0   # long fine sleet streaks''')
rep('''    mat = bpy.data.materials.get("M_SnowFlake") or C.flat_mat("M_SnowFlake", (0.80, 0.82, 0.86), rough=0.6, emit=(0.85, 0.9, 1.0), estr=0.6)''',
'''    mat = sleet_mat()''')
rep('''def blizzard():''', '''def sleet_mat():
    """Storm streaks: translucent blue-grey sleet f1-1700, white squall snow once scene['squall'] rises (S10)."""
    m = bpy.data.materials.get("M_SnowFlake")
    if m: bpy.data.materials.remove(m)
    m, nt, b = new_mat("M_SnowFlake"); g = NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    sq = g.n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="squall")
    col = g.mix(sq.outputs["Fac"], (0.30, 0.36, 0.42), (0.80, 0.83, 0.87))
    em = g.n("ShaderNodeEmission"); g.l(col, em.inputs["Color"]); g.l(g.maprange(sq.outputs["Fac"], 0, 1, 0.35, 0.7), em.inputs["Strength"])
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(g.maprange(sq.outputs["Fac"], 0, 1, 0.45, 0.9), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])
    nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
    return m


def blizzard():''')
open(p, 'w', encoding='utf-8').write(s); print("ok")
