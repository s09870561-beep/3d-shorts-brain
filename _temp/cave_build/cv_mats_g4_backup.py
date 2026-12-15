"""Materials v2. Limestone: unified cold fractured limestone/slate (#5A6066 base, #827B6F fossil-buff veins,
#262A2E crevice dark) with Voronoi fracture facets + PH normal/roughness only; no colour banding.
Lime plaster (#E6D8C3) only on interior walls/ceiling BEHIND the front arch rib (y > 1.2), animatable PLASTER_FAC."""
import bpy, os
import cv_common as C
from cv_common import NB, new_mat, tex_path, flat_mat, simple_tex_mat

PH_ROOT = os.path.join(C.ROOT, "assets", "polyhaven")


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def clampa(c):                                       # albedo kept within 0.03-0.80
    return tuple(min(0.80, max(0.03, x)) for x in c)


def _find(tid, kind):
    try: return tex_path(tid, kind)
    except (FileNotFoundError, OSError): pass
    for f in os.listdir(PH_ROOT):
        if f.startswith(tid) and kind.lower() in f.lower(): return os.path.join(PH_ROOT, f)
    return None


def limestone(block):
    """v3: natural layered sedimentary limestone. NO joints / Voronoi grids / vertical cuts: wavy irregular strata
    (tone + slight relief), sparse broken bedding partings, micro-chipped roughness, gentle crevice AO.
    Neutral cold slate-grey (albedo lifted so the lit cut face displays ~#5F6265)."""
    m, nt, b = new_mat("M_Limestone"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); tc.object = block; obj = tc.outputs["Object"]
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(obj, sep.inputs[0]); y, z = sep.outputs[1], sep.outputs[2]
    GREY = clampa(tuple(c * 1.85 for c in srgb("616365"))); DARKL = clampa(tuple(c * 1.85 for c in srgb("464849")))
    PALE = clampa(tuple(c * 1.80 for c in srgb("7A7A75"))); BUFF = clampa(tuple(c * 1.75 for c in srgb("7F7A70")))
    CREV = clampa(tuple(c * 1.5 for c in srgb("27292B")))
    # gentle large warp, strongest in z -> strata wander and pinch organically
    wn = g.n("ShaderNodeTexNoise", Scale=0.30); wn.inputs["Detail"].default_value = 3; g.l(obj, wn.inputs["Vector"])
    warp = g.n("ShaderNodeVectorMath", operation="MULTIPLY_ADD"); g.l(wn.outputs["Color"], warp.inputs[0])
    warp.inputs[1].default_value = (0.25, 0.25, 0.55); g.l(obj, warp.inputs[2])
    # strata coordinate: squash x/y hard so tone varies (almost) only with height -> horizontal layers
    sq = g.n("ShaderNodeVectorMath", operation="MULTIPLY"); g.l(warp.outputs[0], sq.inputs[0]); sq.inputs[1].default_value = (0.07, 0.07, 1.35)
    st = g.n("ShaderNodeTexNoise", Scale=1.0); st.inputs["Detail"].default_value = 3; st.inputs["Roughness"].default_value = 0.55
    g.l(sq.outputs[0], st.inputs["Vector"])
    st2 = g.n("ShaderNodeTexNoise", Scale=3.1); st2.inputs["Detail"].default_value = 2; g.l(sq.outputs[0], st2.inputs["Vector"])
    layer = g.math("ADD", g.math("MULTIPLY", st.outputs[0], 0.7), g.math("MULTIPLY", st2.outputs[0], 0.3))
    col = g.ramp(layer, [(0.36, DARKL), (0.46, GREY), (0.55, GREY), (0.64, PALE)])
    # thin bedding partings: wavy, broken, low contrast (never a grid)
    bed = g.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z"); bed.inputs["Scale"].default_value = 0.42
    bed.inputs["Distortion"].default_value = 4.0; bed.inputs["Detail"].default_value = 3; bed.inputs["Detail Scale"].default_value = 0.6
    g.l(warp.outputs[0], bed.inputs["Vector"])
    bedline = g.maprange(bed.outputs["Fac"], 0.0, 0.022, 1.0, 0.0)
    brk = g.n("ShaderNodeTexNoise", Scale=0.7); brk.inputs["Detail"].default_value = 4; g.l(obj, brk.inputs["Vector"])
    bedline = g.math("MULTIPLY", bedline, g.maprange(brk.outputs[0], 0.47, 0.62, 0.0, 0.55))
    # fossil-buff staining + broad tonal drift + grain
    vn = g.n("ShaderNodeTexNoise", Scale=0.9); vn.inputs["Detail"].default_value = 6; vn.inputs["Distortion"].default_value = 1.2
    g.l(sq.outputs[0], vn.inputs["Vector"])
    col = g.mix(g.maprange(vn.outputs[0], 0.60, 0.75, 0.0, 0.40), col, BUFF)
    tn = g.n("ShaderNodeTexNoise", Scale=0.22); tn.inputs["Detail"].default_value = 3; g.l(obj, tn.inputs["Vector"])
    trc = g.n("ShaderNodeCombineXYZ"); tv = g.maprange(tn.outputs[0], 0.35, 0.65, 0.90, 1.08); [g.l(tv, trc.inputs[i]) for i in range(3)]
    col = g.mix(1.0, col, trc.outputs[0], "MULTIPLY")
    gn = g.n("ShaderNodeTexNoise", Scale=11.0); gn.inputs["Detail"].default_value = 10; g.l(obj, gn.inputs["Vector"])
    gr = g.maprange(gn.outputs[0], 0.35, 0.65, 0.90, 1.07); grc = g.n("ShaderNodeCombineXYZ"); [g.l(gr, grc.inputs[i]) for i in range(3)]
    col = g.mix(1.0, col, grc.outputs[0], "MULTIPLY")
    # micro-chips: derived from the grit noise already computed (a 3D smooth-Voronoi here cost ~3 s/frame because
    # the bump node evaluates the height network 3x per pixel); bump/roughness only
    chip = g.maprange(gn.outputs[0], 0.50, 0.72, 0.0, 1.0)
    col = g.mix(g.math("MULTIPLY", bedline, 0.55), col, CREV)
    at = g.n("ShaderNodeAttribute", attribute_name="interior"); interior = at.outputs["Fac"]
    geo = g.n("ShaderNodeNewGeometry"); gs = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs["Normal"], gs.inputs[0])
    not_sec = g.maprange(gs.outputs[1], -0.97, -0.90, 0, 1)
    inner = g.math("MULTIPLY", interior, not_sec)
    col = g.mix(g.math("MULTIPLY", inner, 0.30), col, (0.14, 0.145, 0.15))
    ao = g.n("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.40; ao.samples = 8
    g.l(col, ao.inputs["Color"]); col = g.mix(0.32, col, ao.outputs["Color"], "MULTIPLY")
    sn = g.n("ShaderNodeTexNoise", Scale=3.0); sn.inputs["Detail"].default_value = 4; g.l(obj, sn.inputs["Vector"])
    up = g.math("ADD", gs.outputs[2], g.math("MULTIPLY", g.math("SUBTRACT", sn.outputs[0], 0.5), 0.6))
    # exterior snow: anything tagged even slightly interior (boolean-interpolated trench lips) stays bare rock
    ext = g.maprange(interior, 0.02, 0.10, 1.0, 0.0)
    snow = g.math("MULTIPLY", g.math("MULTIPLY", g.maprange(up, 0.45, 0.72, 0, 1), ext), not_sec)
    col = g.mix(snow, col, (0.74, 0.78, 0.82))
    pv = g.n("ShaderNodeValue"); pv.name = pv.label = "PLASTER_FAC"; pv.outputs[0].default_value = 0.0
    pn = g.n("ShaderNodeTexNoise", Scale=1.6); pn.inputs["Detail"].default_value = 5; g.l(obj, pn.inputs["Vector"])
    # directional sweep (Gate 4): the plaster front travels left -> right across the vault as PLASTER_FAC goes 0 -> 1
    xo = sep.outputs[0]
    front = g.math("SUBTRACT", g.math("MULTIPLY", pv.outputs[0], 7.6), 4.1)
    pmask = g.maprange(g.math("ADD", g.math("SUBTRACT", front, xo), g.math("MULTIPLY", g.math("SUBTRACT", pn.outputs[0], 0.5), 0.45)), 0.0, 0.10, 0, 1)
    behind_arch = g.maprange(y, 1.12, 1.30, 0, 1)
    wallish = g.maprange(gs.outputs[2], 0.75, 0.55, 0, 1)
    above_floor = g.maprange(z, 0.04, 0.10, 0, 1)
    below_ceil = g.maprange(z, 3.05, 2.98, 0, 1)                   # flue bore above the crown stays carved rock
    pmask = g.math("MULTIPLY", g.math("MULTIPLY", g.math("MULTIPLY", pmask, inner), g.math("MULTIPLY", wallish, behind_arch)),
                   g.math("MULTIPLY", above_floor, below_ceil))
    pl = clampa(srgb("E6D8C3"))
    pnz = g.n("ShaderNodeTexNoise", Scale=14.0); g.l(obj, pnz.inputs["Vector"])
    plv = g.maprange(pnz.outputs[0], 0.3, 0.7, 0.94, 1.02); plc = g.n("ShaderNodeCombineXYZ"); [g.l(plv, plc.inputs[i]) for i in range(3)]
    col = g.mix(pmask, col, g.mix(1.0, pl, plc.outputs[0], "MULTIPLY"))
    # Gate 4 groundwater: dark wet veins seep DOWN the interior walls (front descends as WET_FAC 0 -> 1)
    wv = g.n("ShaderNodeValue"); wv.name = wv.label = "WET_FAC"; wv.outputs[0].default_value = 0.0
    # veins from a sine shear of noise the shader ALREADY computes (a new 3D noise here cost ~1.5 s/frame at 1080p)
    sh = g.math("ADD", g.math("ADD", g.math("MULTIPLY", xo, 6.3), g.math("MULTIPLY", y, 5.1)), g.math("MULTIPLY", tn.outputs[0], 7.0))
    veins = g.maprange(g.math("ABSOLUTE", g.math("SINE", sh)), 0.80, 0.97, 0.0, 1.0)
    level = g.math("SUBTRACT", 3.1, g.math("MULTIPLY", wv.outputs[0], 3.3))
    seep = g.maprange(g.math("SUBTRACT", z, level), -0.25, 0.05, 0.0, 1.0)
    wet = g.math("MULTIPLY", g.math("MULTIPLY", veins, seep), g.math("MULTIPLY", inner, g.math("MINIMUM", wv.outputs[0], 1.0)))   # interior walls only, never the cut face
    wet = g.math("MULTIPLY", wet, g.math("SUBTRACT", 1.0, pmask))
    col = g.mix(g.math("MULTIPLY", wet, 0.55), col, (0.03, 0.035, 0.04))
    g.l(col, b.inputs["Base Color"])
    # Gate 4 thermal battery: warm amber glow in the bedrock ring around the room (THERMAL_FAC pulses)
    tv_ = g.n("ShaderNodeValue"); tv_.name = tv_.label = "THERMAL_FAC"; tv_.outputs[0].default_value = 0.0
    # warm band hugging the room's real opening on the SECTION face only: superellipse (p=4, same family as the
    # chamber lobes) fitted to the opening; band = 1.0..1.9 in q4 (~35 cm), never the whole face, never a halo
    qx = g.math("DIVIDE", g.math("ADD", xo, 0.15), 2.20); qz = g.math("DIVIDE", g.math("SUBTRACT", z, 1.45), 1.60)
    qx2 = g.math("MULTIPLY", qx, qx); qz2 = g.math("MULTIPLY", qz, qz)
    q = g.math("ADD", g.math("MULTIPLY", qx2, qx2), g.math("MULTIPLY", qz2, qz2))
    sec = g.math("SUBTRACT", 1.0, not_sec)
    ring = g.math("MULTIPLY", g.maprange(q, 1.0, 1.9, 1.0, 0.0), sec)
    glow = g.math("MULTIPLY", g.math("MULTIPLY", ring, g.maprange(brk.outputs[0], 0.3, 0.7, 0.15, 1.0)), tv_.outputs[0])   # reuses bedding-break noise
    glow = g.math("MULTIPLY", g.math("MULTIPLY", glow, g.math("SUBTRACT", 1.0, snow)), g.math("SUBTRACT", 1.0, g.math("MULTIPLY", inner, 0.7)))
    b.inputs["Emission Color"].default_value = (1.0, 0.42, 0.12, 1.0)
    g.l(g.math("MULTIPLY", glow, 1.1), b.inputs["Emission Strength"])
    mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.35, 0.35, 0.35); g.l(obj, mp.inputs[0])
    rg = g.tex(_find("rock_face_03", "rough") or _find("cliff_side", "Rough"), mp.outputs[0]).outputs[0]
    r = g.maprange(rg, 0, 1, 0.64, 0.92)
    r = g.math("ADD", r, g.math("MULTIPLY", g.math("SUBTRACT", chip, 0.5), 0.10))
    damp = g.math("MULTIPLY", inner, g.maprange(z, 0.9, 0.2, 0, 1))
    r = g.mixf(g.math("MULTIPLY", damp, 0.8), r, 0.45)
    r = g.mixf(snow, r, 0.62); r = g.mixf(pmask, r, 0.86); r = g.mixf(wet, r, 0.22)
    g.l(r, b.inputs["Roughness"])
    nmap = g.normal_map(g.tex(_find("rock_face_03", "nor_gl") or _find("cliff_side", "nor_gl"), mp.outputs[0]).outputs[0], 0.45)
    # relief: layered ledges (strata) + recessed partings + chips + micro grit
    height = g.math("ADD", g.math("MULTIPLY", layer, 2.2), g.math("MULTIPLY", bedline, -0.6))
    height = g.math("ADD", height, g.math("MULTIPLY", chip, 0.18))
    height = g.math("ADD", height, g.math("MULTIPLY", gn.outputs[0], 0.22))
    bump = g.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.55; bump.inputs["Distance"].default_value = 0.04
    g.l(height, bump.inputs["Height"]); g.l(nmap, bump.inputs["Normal"])
    pbump = g.n("ShaderNodeBump"); pbump.inputs["Strength"].default_value = 0.08; g.l(pnz.outputs[0], pbump.inputs["Height"])
    nm = g.n("ShaderNodeMix", data_type="VECTOR")
    g.l(g.math("MAXIMUM", pmask, g.math("MULTIPLY", snow, 0.7)), nm.inputs[0]); g.l(bump.outputs[0], nm.inputs[4]); g.l(pbump.outputs[0], nm.inputs[5])
    g.l(nm.outputs[1], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def soil_mat(block):
    m, nt, b = new_mat("M_FrozenSoil"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); tc.object = block; obj = tc.outputs["Object"]
    base = clampa(tuple(c * 1.8 for c in srgb("2A2019")))
    vo = g.n("ShaderNodeTexVoronoi", feature="F1", Scale=7.0); g.l(obj, vo.inputs["Vector"])
    pebble = g.maprange(vo.outputs["Distance"], 0.18, 0.08, 0.0, 1.0)
    nz = g.n("ShaderNodeTexNoise", Scale=4.0); nz.inputs["Detail"].default_value = 8; g.l(obj, nz.inputs["Vector"])
    pmask = g.math("MULTIPLY", pebble, g.maprange(nz.outputs[0], 0.45, 0.6, 0, 1))
    col = g.mix(pmask, base, (0.16, 0.16, 0.155))
    col = g.mix(g.maprange(nz.outputs[0], 0.3, 0.7, 0.0, 0.35), col, (0.06, 0.045, 0.032))
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.88
    bump = g.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.5; bump.inputs["Distance"].default_value = 0.03
    g.l(g.math("ADD", pebble, nz.outputs[0]), bump.inputs["Height"]); g.l(bump.outputs[0], b.inputs["Normal"])
    return m


def snow_mat():
    m, nt, b = new_mat("M_Snow"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5)
    g.l(tc.outputs["Object"], mp.inputs[0])
    b.inputs["Base Color"].default_value = (*clampa(srgb("E8EFF5")), 1)
    rp = _find("snow_02", "rough")
    if rp: g.l(g.maprange(g.tex(rp, mp.outputs[0]).outputs[0], 0, 1, 0.50, 0.72), b.inputs["Roughness"])
    npth = _find("snow_02", "nor_gl")
    if npth: g.l(g.normal_map(g.tex(npth, mp.outputs[0]).outputs[0], 0.45), b.inputs["Normal"])
    b.inputs["Subsurface Weight"].default_value = 0.25
    b.inputs["Subsurface Radius"].default_value = (0.45, 0.65, 1.0)
    b.inputs["Subsurface Scale"].default_value = 0.05
    return m


def rug_mat():
    """Woven wool rug: rust field, cream border bands + stepped diamond medallions; PH wool normal."""
    m, nt, b = new_mat("M_RugWoven"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["Generated"], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    RUST, CREAM, DARK = (0.30, 0.075, 0.035), (0.62, 0.52, 0.38), (0.06, 0.035, 0.03)
    du = g.math("MINIMUM", u, g.math("SUBTRACT", 1.0, u)); dv = g.math("MINIMUM", v, g.math("SUBTRACT", 1.0, v))
    border = g.math("MINIMUM", du, g.math("MULTIPLY", dv, 2.0))
    band1 = g.maprange(border, 0.035, 0.04, 1, 0)
    band2 = g.math("MULTIPLY", g.maprange(border, 0.075, 0.08, 0, 1), g.maprange(border, 0.10, 0.105, 1, 0))
    col = g.mix(g.math("MAXIMUM", band1, band2), RUST, CREAM)
    fu = g.math("FRACT", g.math("MULTIPLY", u, 3.0))
    d = g.math("ADD", g.math("ABSOLUTE", g.math("SUBTRACT", fu, 0.5)), g.math("MULTIPLY", g.math("ABSOLUTE", g.math("SUBTRACT", v, 0.5)), 0.55))
    dq = g.math("SNAP", d, 0.06)
    inner = g.maprange(border, 0.12, 0.125, 0, 1)
    dia = g.math("MULTIPLY", g.maprange(g.math("PINGPONG", dq, 0.12), 0.05, 0.07, 0, 1), inner)
    dia = g.math("MULTIPLY", dia, g.maprange(d, 0.34, 0.32, 0, 1))
    col = g.mix(dia, col, CREAM)
    col = g.mix(g.math("MULTIPLY", g.maprange(d, 0.08, 0.06, 0, 1), inner), col, DARK)
    mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (2.2, 2.2, 2.2); g.l(tc.outputs["Object"], mp.inputs[0])
    try: g.l(g.normal_map(g.tex(tex_path("poly_wool_herringbone", "nor_gl"), mp.outputs[0]).outputs[0], 0.9), b.inputs["Normal"])
    except FileNotFoundError: pass
    g.l(col, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.92
    b.inputs["Sheen Weight"].default_value = 0.6
    return m


def flame_card_mat():
    m, nt, b = new_mat("M_FlameCard"); g = NB(nt)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    tc = g.n("ShaderNodeTexCoord"); sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs[0], sep.outputs[1]
    nz = g.n("ShaderNodeTexNoise", noise_dimensions="4D", Scale=3.2); nz.name = "FLAME_NOISE"; nz.inputs["Detail"].default_value = 4
    g.l(tc.outputs["Object"], nz.inputs["Vector"])
    wob = g.math("MULTIPLY", g.math("SUBTRACT", nz.outputs[0], 0.5), g.math("MULTIPLY", v, 0.5))
    width = g.math("MULTIPLY", g.math("SUBTRACT", 1.0, v), 0.5)
    du = g.math("ABSOLUTE", g.math("SUBTRACT", g.math("ADD", u, wob), 0.5))
    shape = g.maprange(g.math("DIVIDE", du, g.math("MAXIMUM", width, 0.001)), 1.0, 0.35, 0.0, 1.0)
    shape = g.math("MULTIPLY", shape, g.maprange(v, 0.0, 0.08, 0.0, 1.0))
    col = g.ramp(v, [(0.0, (1.0, 0.78, 0.35)), (0.25, (1.0, 0.45, 0.08)), (0.65, (0.85, 0.16, 0.02)), (1.0, (0.35, 0.04, 0.0))])
    em = g.n("ShaderNodeEmission"); g.l(col, em.inputs["Color"]); g.l(g.maprange(v, 0, 1, 5.0, 1.5), em.inputs["Strength"])
    tr = g.n("ShaderNodeBsdfTransparent")
    mx = g.n("ShaderNodeMixShader"); g.l(g.math("MULTIPLY", shape, 0.85), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])
    nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
    m.use_backface_culling = False
    return m


def ember_mat():
    m, nt, b = new_mat("M_EmberBed"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); vo = g.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", Scale=26.0); g.l(tc.outputs["Object"], vo.inputs["Vector"])
    nz = g.n("ShaderNodeTexNoise", Scale=11.0); g.l(tc.outputs["Object"], nz.inputs["Vector"])
    glow = g.math("MULTIPLY", g.maprange(vo.outputs["Distance"], 0.0, 0.08, 1.0, 0.0), g.maprange(nz.outputs[0], 0.35, 0.65, 0.3, 1.0))
    b.inputs["Base Color"].default_value = (0.03, 0.025, 0.022, 1); b.inputs["Roughness"].default_value = 0.95
    g.l(g.ramp(glow, [(0.0, (0.25, 0.02, 0.0)), (0.5, (1.0, 0.18, 0.02)), (1.0, (1.0, 0.45, 0.08))]), b.inputs["Emission Color"])
    g.l(g.maprange(glow, 0, 1, 0.3, 6.0), b.inputs["Emission Strength"])
    return m


def char_mat():
    m, nt, b = new_mat("M_CharLog"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); vo = g.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", Scale=18.0); g.l(tc.outputs["Object"], vo.inputs["Vector"])
    crack = g.maprange(vo.outputs["Distance"], 0.0, 0.05, 1.0, 0.0)
    b.inputs["Base Color"].default_value = (0.03, 0.028, 0.026, 1); b.inputs["Roughness"].default_value = 0.9
    b.inputs["Emission Color"].default_value = (1.0, 0.25, 0.03, 1); g.l(g.math("MULTIPLY", crack, 3.5), b.inputs["Emission Strength"])
    bump = g.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.8; g.l(vo.outputs["Distance"], bump.inputs["Height"]); g.l(bump.outputs[0], b.inputs["Normal"])
    return m


def cast_iron():
    m, nt, b = new_mat("M_CastIron"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); nz = g.n("ShaderNodeTexNoise", Scale=40.0); nz.inputs["Detail"].default_value = 8; g.l(tc.outputs["Object"], nz.inputs["Vector"])
    b.inputs["Base Color"].default_value = (0.045, 0.043, 0.042, 1); b.inputs["Metallic"].default_value = 0.75
    g.l(g.maprange(nz.outputs[0], 0.3, 0.7, 0.42, 0.72), b.inputs["Roughness"])
    bump = g.n("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.25; g.l(nz.outputs[0], bump.inputs["Height"]); g.l(bump.outputs[0], b.inputs["Normal"])
    return m


def all_materials(block):
    M = {}
    M["rock"] = limestone(block)
    M["soil"] = soil_mat(block)
    M["snow"] = snow_mat()
    M["stone_wall"] = simple_tex_mat("M_StoneWall", "stacked_stone_wall", scale=0.9, tint=(0.92, 0.92, 0.92))
    M["arch"] = simple_tex_mat("M_ArchStone", "old_stone_wall", scale=1.1, tint=(0.90, 0.88, 0.84))
    M["hearth"] = simple_tex_mat("M_HearthStone", "rustic_stone_wall", scale=1.0, tint=(0.80, 0.80, 0.84))
    M["lintel"] = simple_tex_mat("M_Lintel", "old_stone_wall", scale=2.0, tint=(0.88, 0.85, 0.8))
    M["oak"] = simple_tex_mat("M_Oak", "oak_wood_planks", scale=0.8, rough=(0.55, 0.85))
    M["boards"] = simple_tex_mat("M_HoneyOak", "oak_wood_planks", scale=0.45, rough=(0.45, 0.70), tint=(1.25, 0.95, 0.62))
    M["rug"] = rug_mat()
    M["iron"] = cast_iron()
    M["glass"] = flat_mat("M_FrostGlass", (0.70, 0.74, 0.78), rough=0.32)
    gb = next(n for n in M["glass"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Transmission Weight"].default_value = 0.85; gb.inputs["IOR"].default_value = 1.5
    M["flame"] = flame_card_mat(); M["ember"] = ember_mat(); M["char"] = char_mat()
    M["ovl_yellow"] = flat_mat("M_OVL_Yellow", (1.0, 0.745, 0.133), rough=0.35, emit=(1.0, 0.745, 0.133), estr=1.6)
    M["ovl_dark"] = flat_mat("M_OVL_Outline", (0.03, 0.03, 0.035), rough=0.6)
    return M
