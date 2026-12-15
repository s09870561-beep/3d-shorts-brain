"""Materials for the cave set. Limestone: strata ColorRamp (Object coords of Earth_Cutaway_Block) + PH normal/roughness only,
AO cavity dirt, exterior snow on up-facing normals, interior damp tint, animatable lime-plaster coat (PLASTER_FAC)."""
import bpy, os
import cv_common as C
from cv_common import NB, new_mat, tex_path, flat_mat, simple_tex_mat

PH_ROOT = os.path.join(C.ROOT, "assets", "polyhaven")


def _find(tid, kind):
    try: return tex_path(tid, kind)
    except (FileNotFoundError, OSError): pass
    for f in os.listdir(PH_ROOT):                  # fall back to the older 2k cliff_side set
        if f.startswith(tid) and kind.lower() in f.lower(): return os.path.join(PH_ROOT, f)
    return None


def limestone(block):
    m, nt, b = new_mat("M_Limestone"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); tc.object = block
    obj = tc.outputs["Object"]
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(obj, sep.inputs[0])
    x, y, z = sep.outputs[0], sep.outputs[1], sep.outputs[2]
    # --- strata: warped Z bands
    wn = g.n("ShaderNodeTexNoise", Scale=0.35); wn.inputs["Detail"].default_value = 3; g.l(obj, wn.inputs["Vector"])
    zz = g.math("ADD", z, g.math("MULTIPLY", g.math("SUBTRACT", wn.outputs[0], 0.5), 0.9))
    f = g.maprange(zz, -6.0, 12.0, 0.0, 1.0)
    cream, grey, blue, buff, seam = (0.50, 0.44, 0.33), (0.36, 0.35, 0.33), (0.17, 0.20, 0.24), (0.46, 0.34, 0.20), (0.07, 0.07, 0.08)
    stops = [(0.00, seam), (0.04, blue), (0.10, grey), (0.14, seam), (0.155, cream), (0.21, buff), (0.25, grey), (0.285, seam),
             (0.30, blue), (0.335, cream), (0.37, grey), (0.395, seam), (0.41, cream), (0.46, buff), (0.50, grey), (0.53, seam),
             (0.545, blue), (0.58, cream), (0.62, grey), (0.645, buff), (0.67, seam), (0.69, cream), (0.74, grey), (0.80, buff),
             (0.86, grey), (1.0, cream)]
    col = g.ramp(f, stops)
    # fine laminations
    wv = g.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z"); wv.inputs["Scale"].default_value = 2.2
    wv.inputs["Distortion"].default_value = 6.0; wv.inputs["Detail"].default_value = 3; g.l(obj, wv.inputs["Vector"])
    lam = g.maprange(wv.outputs[1], 0, 1, 0.80, 1.05)
    col = g.mix(1.0, col, g.n("ShaderNodeCombineColor").outputs[0], "MIX") if False else col
    col = g.mix(0.6, col, (0.5, 0.5, 0.5), "MIX") if False else col
    lamc = g.n("ShaderNodeCombineXYZ"); [g.l(lam, lamc.inputs[i]) for i in range(3)]
    col = g.mix(1.0, col, lamc.outputs[0], "MULTIPLY")
    bn = g.n("ShaderNodeTexNoise", Scale=1.3); bn.inputs["Detail"].default_value = 6; bn.inputs["Roughness"].default_value = 0.6
    g.l(obj, bn.inputs["Vector"])
    bk = g.maprange(bn.outputs[0], 0.3, 0.7, 0.80, 1.12); bkc = g.n("ShaderNodeCombineXYZ"); [g.l(bk, bkc.inputs[i]) for i in range(3)]
    col = g.mix(1.0, col, bkc.outputs[0], "MULTIPLY")
    # topsoil band under the plateau snow (section face), only right of the cliff foot
    top_band = g.math("MULTIPLY", g.maprange(z, 5.45, 5.60, 0, 1), g.maprange(z, 5.92, 6.05, 1, 0))
    top_band = g.math("MULTIPLY", top_band, g.maprange(x, -3.2, -2.8, 0, 1))
    col = g.mix(top_band, col, (0.085, 0.065, 0.05))
    # --- textures (normal + roughness only, box projected)
    mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.30, 0.30, 0.30); g.l(obj, mp.inputs[0])
    nrm_p = _find("rock_face_03", "nor_gl") or _find("cliff_side", "nor_gl")
    rgh_p = _find("rock_face_03", "rough") or _find("cliff_side", "Rough")
    rg = g.tex(rgh_p, mp.outputs[0]).outputs[0]
    nmap = g.normal_map(g.tex(nrm_p, mp.outputs[0]).outputs[0], 0.75)
    # attributes / masks
    at = g.n("ShaderNodeAttribute", attribute_name="interior"); interior = at.outputs["Fac"]
    geo = g.n("ShaderNodeNewGeometry"); gs = g.n("ShaderNodeSeparateXYZ"); g.l(geo.outputs["Normal"], gs.inputs[0])
    section = g.maprange(gs.outputs[1], -0.97, -0.90, 1, 0)                 # flat cut face at Y=0
    not_sec = g.math("SUBTRACT", 1.0, section)
    inner = g.math("MULTIPLY", interior, not_sec)
    # interior damp cool tint (raw cave)
    col = g.mix(g.math("MULTIPLY", inner, 0.55), col, g.math("MULTIPLY", 1.0, 1.0) if False else (0.30, 0.34, 0.38), "MIX")
    # AO cavity dirt
    ao = g.n("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.45; ao.samples = 8
    g.l(col, ao.inputs["Color"])
    col = g.mix(0.38, col, ao.outputs["Color"], "MULTIPLY")
    # snow on exterior up-facing faces
    sn = g.n("ShaderNodeTexNoise", Scale=3.0); sn.inputs["Detail"].default_value = 4; g.l(obj, sn.inputs["Vector"])
    up = g.math("ADD", gs.outputs[2], g.math("MULTIPLY", g.math("SUBTRACT", sn.outputs[0], 0.5), 0.6))
    snow = g.math("MULTIPLY", g.maprange(up, 0.45, 0.72, 0, 1), g.math("SUBTRACT", 1.0, interior))
    snow = g.math("MULTIPLY", snow, not_sec)
    col = g.mix(snow, col, (0.78, 0.80, 0.84))
    # lime plaster coat (animatable): interior walls/ceiling, not floor
    pv = g.n("ShaderNodeValue"); pv.name = pv.label = "PLASTER_FAC"; pv.outputs[0].default_value = 0.0
    pn = g.n("ShaderNodeTexNoise", Scale=1.6); pn.inputs["Detail"].default_value = 5; g.l(obj, pn.inputs["Vector"])
    reveal = g.math("SUBTRACT", g.math("MULTIPLY", pv.outputs[0], 1.25), pn.outputs[0])
    pmask = g.maprange(reveal, -0.02, 0.04, 0, 1)
    wallish = g.maprange(gs.outputs[2], 0.75, 0.55, 0, 1)                     # not up-facing floor
    pmask = g.math("MULTIPLY", g.math("MULTIPLY", pmask, inner), wallish)
    pl_col = g.mix(0.45, (0.66, 0.60, 0.49), ao.outputs["Color"], "MULTIPLY")
    col = g.mix(pmask, col, pl_col)
    g.l(col, b.inputs["Base Color"])
    # roughness: map range 0.55-0.92 ; damp lower interior 0.42 ; snow 0.62 ; plaster 0.88
    r = g.maprange(rg, 0, 1, 0.55, 0.92)
    damp = g.math("MULTIPLY", inner, g.maprange(z, 0.9, 0.2, 0, 1))
    r = g.mixf(g.math("MULTIPLY", damp, 0.8), r, 0.42)
    r = g.mixf(snow, r, 0.62)
    r = g.mixf(pmask, r, 0.88)
    g.l(r, b.inputs["Roughness"])
    # normal: rock normal, flattened under plaster and snow
    flat = g.n("ShaderNodeNormalMap"); flat.inputs[0].default_value = 0.0
    nm = g.n("ShaderNodeMix", data_type="VECTOR")
    g.l(g.math("MAXIMUM", pmask, g.math("MULTIPLY", snow, 0.7)), nm.inputs[0]); g.l(nmap, nm.inputs[4]); g.l(flat.outputs[0], nm.inputs[5])
    g.l(nm.outputs[1], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def snow_mat():
    m, nt, b = new_mat("M_Snow"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); mp = g.n("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (0.6, 0.6, 0.6)
    g.l(tc.outputs["Object"], mp.inputs[0])
    d = _find("snow_02", "diff")
    if d:
        t = g.tex(d, mp.outputs[0], noncolor=False).outputs[0]
        g.l(g.mix(1.0, t, (0.98, 1.0, 1.06), "MULTIPLY"), b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = (0.78, 0.80, 0.84, 1)
    rp = _find("snow_02", "rough")
    if rp: g.l(g.maprange(g.tex(rp, mp.outputs[0]).outputs[0], 0, 1, 0.55, 0.75), b.inputs["Roughness"])
    npth = _find("snow_02", "nor_gl")
    if npth: g.l(g.normal_map(g.tex(npth, mp.outputs[0]).outputs[0], 0.8), b.inputs["Normal"])
    b.inputs["Subsurface Weight"].default_value = 0.15
    b.inputs["Subsurface Radius"].default_value = (0.6, 0.75, 1.0)
    b.inputs["Subsurface Scale"].default_value = 0.03
    return m


def all_materials(block):
    M = {}
    M["rock"] = limestone(block)
    M["snow"] = snow_mat()
    M["stone_wall"] = simple_tex_mat("M_StoneWall", "stacked_stone_wall", scale=0.9, tint=(0.95, 0.93, 0.9))
    M["arch"] = simple_tex_mat("M_ArchStone", "old_stone_wall", scale=1.1, tint=(0.95, 0.92, 0.86))
    M["hearth"] = simple_tex_mat("M_HearthStone", "rustic_stone_wall", scale=1.0, tint=(0.78, 0.80, 0.86))
    M["lintel"] = simple_tex_mat("M_Lintel", "old_stone_wall", scale=2.0, tint=(0.9, 0.86, 0.8))
    M["oak"] = simple_tex_mat("M_Oak", "oak_wood_planks", scale=0.8, rough=(0.55, 0.85))
    M["boards"] = simple_tex_mat("M_Boards", "dark_wooden_planks", scale=0.5, rough=(0.55, 0.85), tint=(1.15, 1.05, 0.95))
    M["gravel"] = simple_tex_mat("M_Gravel", "gravel_floor", scale=1.2)
    M["rug"] = simple_tex_mat("M_Rug", "poly_wool_herringbone", scale=1.6, tint=(0.95, 0.55, 0.42), rough=(0.8, 0.95))
    M["iron"] = flat_mat("M_Iron", (0.05, 0.048, 0.045), rough=0.6, metal=0.85)
    M["glass"] = flat_mat("M_Glass", (0.75, 0.78, 0.8), rough=0.04)
    gb = next(n for n in M["glass"].node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    gb.inputs["Transmission Weight"].default_value = 1.0; gb.inputs["IOR"].default_value = 1.5
    M["water"] = flat_mat("M_Water", (0.06, 0.07, 0.08), rough=0.05)
    # flames: emissive gradient by height + noise holdout (alpha)
    m, nt, b = new_mat("M_Flame"); g = NB(nt)
    tc = g.n("ShaderNodeTexCoord"); sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["Object"], sep.inputs[0])
    h = g.maprange(sep.outputs[2], 0.33, 0.85, 0, 1)
    c = g.ramp(h, [(0.0, (1.0, 0.55, 0.12)), (0.3, (1.0, 0.30, 0.04)), (0.75, (0.75, 0.10, 0.01)), (1.0, (0.25, 0.03, 0.0))])
    b.inputs["Base Color"].default_value = (0.05, 0.03, 0.02, 1)
    g.l(c, b.inputs["Emission Color"]); g.l(g.maprange(h, 0, 1, 4.5, 1.5), b.inputs["Emission Strength"])
    nz = g.n("ShaderNodeTexNoise", Scale=7.0); g.l(tc.outputs["Object"], nz.inputs["Vector"])
    g.l(g.maprange(g.math("ADD", nz.outputs[0], g.math("MULTIPLY", h, 0.5)), 0.62, 0.9, 1, 0), b.inputs["Alpha"])
    M["flame"] = m
    M["ember"] = flat_mat("M_Ember", (0.05, 0.03, 0.02), rough=0.9, emit=(1.0, 0.22, 0.03), estr=4.0)
    M["co"] = None
    return M
