"""Dam reel materials: bright stylised daylight palette, albedo clamped 0.03-0.80 (linear)."""
import bpy
import dm_common as C
from dm_common import NB, new_mat


def lin(hexstr, cap=0.80):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return tuple(min(cap, max(0.03, x)) for x in c)


def lin_raw(hexstr):
    h = hexstr.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def attr(g, name, kind="GEOMETRY"):
    a = g.n("ShaderNodeAttribute"); a.attribute_name = name; a.attribute_type = kind
    return a


def noise(g, vec, scale, detail=2.0, rough=0.5):
    n = g.n("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
    if vec is not None: g.l(vec, n.inputs["Vector"])
    return n


def bump(g, b, height, strength=0.2, dist=0.05):
    bp = g.n("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = dist
    g.l(height, bp.inputs["Height"]); g.l(bp.outputs[0], b.inputs["Normal"])


def grass_top():
    """Terrain top: lush bright valley grass, sandy/pebbly river bed, ochre carved banks on steep cuts."""
    m, nt, b = new_mat("M_TerrainTop"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); geo = g.n("ShaderNodeNewGeometry")
    pos = tc.outputs["Object"]
    n1 = noise(g, pos, 0.35, 2.0)            # broad patches
    n2 = noise(g, pos, 3.2, 2.0)             # fine mottling
    grass = g.ramp(n1.outputs[0], [(0.30, lin("#4D8C35")), (0.55, lin("#5C9A3A")), (0.72, lin("#68A842"))])
    grass = g.mix(g.maprange(n2.outputs[0], 0.35, 0.75, 0.0, 0.18), grass, lin("#7DB650"))
    # slope: steep cut banks -> subsoil ochre, very steep -> slate rock
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs["Normal"], sep.inputs[0])
    steep = g.maprange(sep.outputs[2], 0.70, 0.67, 0.0, 1.0)              # crisp carved-bank edge
    sp = g.maprange(attr(g, "spill").outputs["Fac"], 0.02, 0.06, 0.0, 1.0)  # only inside the spillway cut
    dirt = g.mix(n2.outputs[0], lin("#8C5A38"), lin("#A06C42"))
    col = g.mix(g.math("MULTIPLY", steep, sp), grass, dirt)
    hill = g.maprange(sep.outputs[2], 0.85, 0.55, 0.0, 0.22)                # steep natural hills: deeper green, never dirt
    col = g.mix(hill, col, lin("#3F7A2E"))
    # river bed: warm sand with grey pebbles
    bw = attr(g, "bedw").outputs["Fac"]
    vor = g.n("ShaderNodeTexVoronoi"); vor.inputs["Scale"].default_value = 9.0; g.l(pos, vor.inputs["Vector"])
    peb = g.maprange(vor.outputs["Distance"], 0.18, 0.32, 0.0, 1.0)
    sand = g.mix(peb, lin("#8D8478"), lin("#C2AD82"))
    bwm = g.maprange(bw, 0.35, 0.75, 0.0, 1.0)
    col = g.mix(bwm, col, sand)
    g.l(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.86
    try: b.inputs["Specular IOR Level"].default_value = 0.35
    except KeyError: pass
    bump(g, b, g.math("ADD", n2.outputs[0], g.math("MULTIPLY", peb, g.math("MULTIPLY", bwm, 1.5))), 0.18, 0.04)
    return m


def strata():
    """Cutaway faces: grass lip / chocolate topsoil / terracotta-ochre subsoil / slate bedrock with wavy crisp seams."""
    m, nt, b = new_mat("M_Strata"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); pos = tc.outputs["Object"]
    d = attr(g, "depth").outputs["Fac"]
    bw = attr(g, "bedw").outputs["Fac"]
    wob = noise(g, pos, 0.45, 2.0)
    wob2 = noise(g, pos, 2.2, 2.0)
    dd = g.math("ADD", d, g.math("MULTIPLY", g.math("SUBTRACT", wob.outputs[0], 0.5), 0.55))
    dd = g.math("ADD", dd, g.math("MULTIPLY", g.math("SUBTRACT", wob2.outputs[0], 0.5), 0.10))
    top_lip = g.mix(g.maprange(bw, 0.3, 0.7, 0, 1), lin("#4D8C35"), lin("#A8946C"))
    layers = g.ramp(dd, [(0.0, lin("#4D8C35")), (0.10, lin("#3E2A1A")), (0.48, lin("#8C5A38")), (1.62, lin("#5B6168"))], "CONSTANT")
    # value breathing inside each band + darker seam lines at band boundaries
    seam_src = g.ramp(dd, [(0.0, (1, 1, 1)), (0.085, (0.55, 0.55, 0.55)), (0.12, (1, 1, 1)), (0.445, (1, 1, 1)),
                           (0.48, (0.62, 0.62, 0.62)), (0.52, (1, 1, 1)), (1.58, (1, 1, 1)), (1.62, (0.62, 0.62, 0.62)),
                           (1.67, (1, 1, 1))])
    col = g.mix(1.0, layers, seam_src, "MULTIPLY")
    col = g.mix(g.math("LESS_THAN", d, 0.11), col, top_lip)
    # bedrock bedding planes (horizontal, wavy)
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(pos, sep.inputs[0])
    wave = g.n("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 1.1; wave.inputs["Distortion"].default_value = 2.0
    g.l(pos, wave.inputs["Vector"])
    rockmask = g.maprange(dd, 1.58, 1.68, 0, 1)
    bed_lines = g.maprange(wave.outputs["Fac"], 0.0, 1.0, 0.82, 1.0)
    col = g.mix(rockmask, col, g.mix(1.0, col, bed_lines, "MULTIPLY"))
    col = g.mix(g.maprange(wob2.outputs[0], 0.3, 0.7, 0.0, 0.14), col, (0.03, 0.03, 0.03), "MIX")
    g.l(col, b.inputs["Base Color"])
    g.l(g.maprange(dd, 0.0, 1.8, 0.88, 0.94), b.inputs["Roughness"])
    try: b.inputs["Specular IOR Level"].default_value = 0.3
    except KeyError: pass
    bump(g, b, wob2.outputs[0], 0.15, 0.05)
    return m


def water():
    """Glossy semi-translucent turquoise; attr 'wd' darkens with section depth, 'slope' = white-water on chutes."""
    m, nt, b = new_mat("M_Water"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); geo = g.n("ShaderNodeNewGeometry")
    wd = attr(g, "wd").outputs["Fac"]; slope = attr(g, "slope").outputs["Fac"]
    fl = attr(g, "flow", "VIEW_LAYER").outputs["Fac"]            # scene["flow"] scrolls the foam (Gate 4 keys it)
    pos = tc.outputs["Object"]
    mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.55, 1.6, 1.0)
    g.l(pos, mp.inputs[0])
    cx = g.n("ShaderNodeCombineXYZ"); g.l(g.math("MULTIPLY", fl, -1.0), cx.inputs[0]); g.l(cx.outputs[0], mp.inputs["Location"])
    fn = noise(g, mp.outputs[0], 2.4, 3.0, 0.55)
    foam = g.maprange(fn.outputs[0], 0.60, 0.70, 0.0, 1.0)
    sfoam = g.maprange(slope, 0.10, 0.45, 0.0, 1.0)
    foam = g.math("MAXIMUM", foam, g.math("MULTIPLY", sfoam, g.maprange(fn.outputs[0], 0.30, 0.45, 0.0, 1.0)))
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs["Normal"], sep.inputs[0])
    is_top = g.maprange(sep.outputs[2], 0.3, 0.6, 0.0, 1.0)
    foam = g.math("MULTIPLY", g.math("MULTIPLY", foam, is_top), attr(g, "foamy", "OBJECT").outputs["Fac"])
    deep = g.ramp(wd, [(0.0, lin("#0DB0C6")), (0.06, lin("#0BA6C2")), (1.8, lin("#0886AA")), (5.5, lin("#05628A"))])
    rim = g.maprange(wd, 0.0, 0.07, 1.0, 0.0)                    # crisp white surface line on the section
    col = g.mix(g.math("MULTIPLY", rim, g.math("SUBTRACT", 1.0, is_top)), deep, lin("#D9F2F5"))
    col = g.mix(foam, col, lin("#E6F4F5"))
    g.l(col, b.inputs["Base Color"])
    g.l(g.mixf(foam, 0.05, 0.35), b.inputs["Roughness"])
    try:
        b.inputs["Specular IOR Level"].default_value = 0.32
        b.inputs["IOR"].default_value = 1.33
    except KeyError: pass
    g.l(g.mixf(g.math("MAXIMUM", foam, g.math("SUBTRACT", 1.0, is_top)), 0.90, 1.0), b.inputs["Alpha"])
    rip = noise(g, mp.outputs[0], 6.0, 2.0)
    bump(g, b, g.math("ADD", rip.outputs[0], g.math("MULTIPLY", foam, 0.6)), 0.12, 0.02)
    m.surface_render_method = "DITHERED"
    try: m.use_transparent_shadow = True
    except AttributeError: pass
    return m


def foam():
    m, nt, b = new_mat("M_Foam"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); n = noise(g, tc.outputs["Object"], 7.0, 2.0)
    g.l(g.maprange(n.outputs[0], 0.35, 0.62, 0.0, 0.95), b.inputs["Alpha"])
    b.inputs["Base Color"].default_value = (*lin("#EEF8F8"), 1); b.inputs["Roughness"].default_value = 0.4
    b.inputs["Emission Color"].default_value = (0.85, 0.95, 0.97, 1); b.inputs["Emission Strength"].default_value = 0.15
    m.surface_render_method = "DITHERED"
    return m


def jet():
    """High-pressure white-water jet / leak arcs: streaky foam, slightly self-lit so it reads in any light."""
    m, nt, b = new_mat("M_Jet"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord")
    fl = attr(g, "flow", "VIEW_LAYER").outputs["Fac"]
    mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.6, 6.0, 6.0)
    cx = g.n("ShaderNodeCombineXYZ"); g.l(g.math("MULTIPLY", fl, -6.0), cx.inputs[0]); g.l(cx.outputs[0], mp.inputs["Location"])
    g.l(tc.outputs["Object"], mp.inputs[0])
    n = noise(g, mp.outputs[0], 3.0, 3.0)
    streak = g.maprange(n.outputs[0], 0.48, 0.66, 0.0, 1.0)
    col = g.mix(streak, lin("#2FC0DD"), lin("#EAF7F8"))
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.15
    g.l(col, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.22
    g.l(g.mixf(streak, 0.62, 0.95), b.inputs["Alpha"])
    m.surface_render_method = "DITHERED"
    return m


def concrete(name="M_Concrete", tint="#BDB8AD", lift=0.55, panel=1.6):
    """Clean warm concrete with formwork lift seams (every `lift` m) and faint panel joints / staining."""
    m, nt, b = new_mat(name); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); pos = tc.outputs["Object"]
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(pos, sep.inputs[0])
    fz = g.math("FRACT", g.math("DIVIDE", sep.outputs[2], lift))
    seam_z = g.math("MULTIPLY", g.maprange(fz, 0.0, 0.03, 1.0, 0.0), 1.0)
    seam_z = g.math("MAXIMUM", seam_z, g.maprange(fz, 0.985, 1.0, 0.0, 1.0))
    fy = g.math("FRACT", g.math("DIVIDE", sep.outputs[1], panel))
    seam_y = g.math("MAXIMUM", g.maprange(fy, 0.0, 0.006, 1.0, 0.0), g.maprange(fy, 0.994, 1.0, 0.0, 1.0))
    seam = g.math("MAXIMUM", seam_z, g.math("MULTIPLY", seam_y, 0.6))
    n = noise(g, pos, 1.3, 3.0); n2 = noise(g, pos, 9.0, 2.0)
    base = g.mix(g.maprange(n.outputs[0], 0.35, 0.65, 0.0, 1.0), lin(tint), lin("#A8A397"))
    base = g.mix(g.maprange(n2.outputs[0], 0.5, 0.8, 0.0, 0.12), base, lin("#8F8A80"))
    col = g.mix(g.math("MULTIPLY", seam, 0.42), base, lin("#6E6A62"))
    g.l(col, b.inputs["Base Color"])
    g.l(g.maprange(n2.outputs[0], 0.2, 0.8, 0.74, 0.88), b.inputs["Roughness"])
    bump(g, b, g.math("SUBTRACT", g.math("MULTIPLY", n2.outputs[0], 0.3), seam), 0.25, 0.02)
    return m


def stone_lining():
    """Spillway: cut-stone block lining (UV 'UVMap': u = along path metres, v = around profile metres)."""
    m, nt, b = new_mat("M_SpillStone"); g = NB(nt)
    uv = g.n("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    br = g.n("ShaderNodeTexBrick"); br.inputs["Scale"].default_value = 1.0
    br.inputs["Mortar Size"].default_value = 0.018; br.inputs["Brick Width"].default_value = 0.62
    br.inputs["Row Height"].default_value = 0.26; br.offset = 0.5
    br.inputs["Color1"].default_value = (*lin("#A39C90"), 1); br.inputs["Color2"].default_value = (*lin("#8E877B"), 1)
    br.inputs["Mortar"].default_value = (*lin("#5E5950"), 1)
    g.l(uv.outputs[0], br.inputs["Vector"])
    n = noise(g, uv.outputs[0], 4.0, 2.0)
    col = g.mix(g.maprange(n.outputs[0], 0.3, 0.7, 0.0, 0.18), br.outputs["Color"], lin("#7C756A"))
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.82
    bump(g, b, br.outputs["Fac"], 0.35, 0.02)
    return m


def clay():
    m, nt, b = new_mat("M_Clay"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); n = noise(g, tc.outputs["Object"], 5.0, 3.0)
    col = g.mix(g.maprange(n.outputs[0], 0.3, 0.7, 0.0, 1.0), lin("#B8733A"), lin("#CC8A48"))
    g.l(col, b.inputs["Base Color"])
    g.l(g.maprange(n.outputs[0], 0.3, 0.7, 0.42, 0.62), b.inputs["Roughness"])          # wet, packed
    bump(g, b, n.outputs[0], 0.35, 0.03)
    return m


def rock():
    """River boulders (Kenney low-poly): per-object warm-grey/brown variation, flat facets kept."""
    m, nt, b = new_mat("M_Boulder"); g = NB(nt)
    oi = g.n("ShaderNodeObjectInfo"); tc = g.n("ShaderNodeTexCoord")
    n = noise(g, tc.outputs["Object"], 3.0, 2.0)
    base = g.ramp(oi.outputs["Random"], [(0.0, lin("#8A7660")), (0.4, lin("#A08B6E")), (0.75, lin("#7F7A72")), (1.0, lin("#96887A"))])
    col = g.mix(g.maprange(n.outputs[0], 0.35, 0.65, 0.0, 0.2), base, lin("#5F5A52"))
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.78
    bump(g, b, n.outputs[0], 0.2, 0.02)
    return m


def arrow():
    m, nt, b = new_mat("M_PressureArrow")
    b.inputs["Base Color"].default_value = (*lin("#38C6FF"), 1)
    b.inputs["Emission Color"].default_value = (*lin_raw("#38C6FF"), 1); b.inputs["Emission Strength"].default_value = 0.9
    b.inputs["Roughness"].default_value = 0.3
    return m


def crack():
    m, nt, b = new_mat("M_CrackGlow"); g = NB(nt)
    b.inputs["Base Color"].default_value = (*lin("#7A1208"), 1); b.inputs["Roughness"].default_value = 0.5
    b.inputs["Emission Color"].default_value = (1.0, 0.035, 0.01, 1)
    em = g.n("ShaderNodeValue"); em.name = em.label = "CRACK_GLOW"; em.outputs[0].default_value = 3.5
    g.l(em.outputs[0], b.inputs["Emission Strength"])
    return m


def steel_blue():
    m, nt, b = new_mat("M_SteelBlue"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); n = noise(g, tc.outputs["Object"], 6.0, 2.0)
    g.l(g.mix(g.maprange(n.outputs[0], 0.4, 0.7, 0.0, 0.10), lin("#266DD3"), lin("#1E57A8")), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 0.35; g.l(g.maprange(n.outputs[0], 0.3, 0.7, 0.30, 0.42), b.inputs["Roughness"])
    try: b.inputs["Coat Weight"].default_value = 0.25
    except KeyError: pass
    return m


def house_wall():
    m, nt, b = new_mat("M_HouseWall"); g = NB(nt)
    oi = g.n("ShaderNodeObjectInfo")
    col = g.ramp(oi.outputs["Random"], [(0.0, lin("#EADFC6")), (0.33, lin("#F0D9A8")), (0.66, lin("#E8C8B0")), (1.0, lin("#DCE3D8"))], "CONSTANT")
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.8
    return m


def roof():
    m, nt, b = new_mat("M_Roof"); g = NB(nt)
    oi = g.n("ShaderNodeObjectInfo"); tc = g.n("ShaderNodeTexCoord")
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["Object"], sep.inputs[0])
    rows = g.math("FRACT", g.math("DIVIDE", sep.outputs[2], 0.07))
    tiles = g.maprange(rows, 0.0, 0.18, 0.72, 1.0)
    col = g.ramp(oi.outputs["Random"], [(0.0, lin("#B5452F")), (0.45, lin("#A8492E")), (0.75, lin("#4E5E73")), (1.0, lin("#9C3B2A"))], "CONSTANT")
    cmul = g.n("ShaderNodeMix"); cmul.data_type = "RGBA"; cmul.blend_type = "MULTIPLY"; cmul.inputs[0].default_value = 1.0
    g.l(col, cmul.inputs[6]); g.l(tiles, cmul.inputs[7])
    g.l(cmul.outputs[2], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.7
    bump(g, b, rows, 0.25, 0.01)
    return m


def window():
    """Warm-gold village windows: emission = 'on' (per-object custom prop, keyable) x scene-wide 'winboost'."""
    m, nt, b = new_mat("M_Window"); g = NB(nt)
    on = attr(g, "on", "OBJECT").outputs["Fac"]
    col = g.mix(on, lin("#33414F"), lin("#FFC260"))
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.2
    b.inputs["Emission Color"].default_value = (*lin_raw("#FFBF47"), 1)
    g.l(g.math("MULTIPLY", on, 14.0), b.inputs["Emission Strength"])
    return m


def all_materials():
    M = {}
    M["top"] = grass_top(); M["strata"] = strata(); M["water"] = water(); M["foam"] = foam(); M["jet"] = jet()
    M["concrete"] = concrete(); M["wallconc"] = concrete("M_ThinWallConcrete", "#B5B0A5", lift=0.45, panel=1.2)
    M["pad"] = concrete("M_PadConcrete", "#A9A49A", lift=10.0, panel=10.0)
    M["stone"] = stone_lining(); M["clay"] = clay(); M["rock"] = rock()
    M["arrow"] = arrow(); M["crack"] = crack(); M["blue"] = steel_blue()
    M["steel"] = C.flat_mat("M_SteelDark", lin("#3A3F46"), rough=0.38, metal=0.85)
    M["brass"] = C.flat_mat("M_Brass", lin("#D9AE45"), rough=0.3, metal=1.0)
    M["bucket"] = C.flat_mat("M_BucketSteel", lin("#AEB6BF"), rough=0.32, metal=0.85)
    M["copper"] = C.flat_mat("M_Copper", lin("#C9703C"), rough=0.28, metal=1.0)
    M["coilcore"] = C.flat_mat("M_CoilCore", lin("#2C3036"), rough=0.5, metal=0.6)
    M["wood"] = C.flat_mat("M_Wood", lin("#7A5634"), rough=0.75)
    M["plank"] = C.flat_mat("M_Plank", lin("#9A7048"), rough=0.7)
    M["wire"] = C.flat_mat("M_Wire", lin("#1E1E20"), rough=0.5)
    M["insul"] = C.flat_mat("M_Insulator", lin("#E6E1D4"), rough=0.25)
    M["hwall"] = house_wall(); M["roof"] = roof(); M["win"] = window()
    M["trim"] = C.flat_mat("M_Trim", lin("#F2EEE4"), rough=0.6)
    M["door"] = C.flat_mat("M_Door", lin("#6B4126"), rough=0.6)
    M["chimney"] = C.flat_mat("M_Chimney", lin("#8A5A48"), rough=0.85)
    return M
