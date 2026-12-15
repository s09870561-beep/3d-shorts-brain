"""Dam lookdev: every material in the set (bpy.data only). Hero meshes are built at identity transforms, so
Object coords == world coords (waterline staining, depth tint and strata read real heights).
Global keyable controls are View-Layer attributes (scene custom props):
  lvl_res  reservoir level upstream of x=dam (-10 = no reservoir)    riv_off  river depth over bed (0.5)
  night    0..1 blue-hour (window/lamp/copper glow)                    flow     water animation phase (= frame/30)"""
import bpy, math, os
import dm_common as C
from dm_common import NB, new_mat, img
import dm_layout as L

T = C.TEX


def hx(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def tp(tid, kind):
    d = os.path.join(T, tid)
    for f in sorted(os.listdir(d)):
        if f"_{kind}_" in f: return os.path.join(d, f)
    raise FileNotFoundError(f"{tid} {kind}")


def has(tid, kind):
    try: tp(tid, kind); return True
    except (FileNotFoundError, OSError): return False


class G(NB):
    """NB + texture-set helpers."""
    def vat(self, name):
        return self.n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name=name).outputs["Fac"]

    def attr(self, name, kind="GEOMETRY"):
        return self.n("ShaderNodeAttribute", attribute_type=kind, attribute_name=name)

    def sep(self, v):
        s = self.n("ShaderNodeSeparateXYZ"); self.l(v, s.inputs[0]); return s.outputs

    def sepc(self, c):
        s = self.n("ShaderNodeSeparateColor"); self.l(c, s.inputs[0]); return s.outputs

    def scale(self, vec, s, off=(0, 0, 0), rot=(0, 0, 0)):
        m = self.n("ShaderNodeMapping"); self.l(vec, m.inputs[0])
        m.inputs["Scale"].default_value = (s, s, s) if isinstance(s, (int, float)) else s
        m.inputs["Location"].default_value = off; m.inputs["Rotation"].default_value = rot
        return m.outputs[0]

    def set(self, tid, vec, maps=("diff", "nor_gl", "rough"), blend=0.2):
        out = {}
        for k in maps:
            if has(tid, k):
                out[k] = self.tex(tp(tid, k), vec, noncolor=(k != "diff"), blend=blend).outputs[0]
        return out

    def noise(self, vec, scale, detail=3.0, rough=0.5, w=None, dims="3D"):
        n = self.n("ShaderNodeTexNoise", noise_dimensions=dims if w is None else "4D")
        self.l(vec, n.inputs["Vector"]); n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail; n.inputs["Roughness"].default_value = rough
        if w is not None:
            if isinstance(w, (int, float)): n.inputs["W"].default_value = w
            else: self.l(w, n.inputs["W"])
        return n

    def hsv(self, col, h=0.5, s=1.0, v=1.0):
        n = self.n("ShaderNodeHueSaturation"); self.l(col, n.inputs["Color"])
        n.inputs["Hue"].default_value, n.inputs["Saturation"].default_value, n.inputs["Value"].default_value = h, s, v
        return n.outputs[0]

    def mul(self, a, b): return self.math("MULTIPLY", a, b)

    def add(self, a, b): return self.math("ADD", a, b)

    def sm(self, v, a, b):
        m = self.n("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP"); self.l(v, m.inputs[0])
        m.inputs[1].default_value, m.inputs[2].default_value = a, b; return m.outputs[0]

    def vmix(self, fac, a, b):
        m = self.n("ShaderNodeMix", data_type="VECTOR")
        for sock, v in ((m.inputs[0], fac), (m.inputs[4], a), (m.inputs[5], b)):
            if isinstance(v, (int, float)): sock.default_value = v
            elif isinstance(v, tuple): sock.default_value = v
            else: self.l(v, sock)
        return m.outputs[1]

    def bump(self, h, strength=0.3, dist=0.02, normal=None):
        b = self.n("ShaderNodeBump"); self.l(h, b.inputs["Height"])
        b.inputs["Strength"].default_value = strength; b.inputs["Distance"].default_value = dist
        if normal is not None: self.l(normal, b.inputs["Normal"])
        return b.outputs[0]

    def ao(self, col, dist=0.4, fac=0.35):
        a = self.n("ShaderNodeAmbientOcclusion", samples=8); a.inputs["Distance"].default_value = dist
        aof = self.maprange(a.outputs["AO"], 0, 1, 1 - fac, 1)
        return self.mix(1.0, col, self.ramp(aof, [(0, (0, 0, 0)), (1, (1, 1, 1))]), "MULTIPLY")

    def clampcol(self, col, lo=0.03, hi=0.80):
        """keep albedo inside 0.03-0.80 (PBR rule)"""
        a = self.mix(1.0, col, (hi, hi, hi), "DARKEN")
        return self.mix(1.0, a, (lo, lo, lo), "LIGHTEN")


def mat(name):
    m, nt, b = new_mat(name); return m, nt, b, G(nt)


def obj_vec(g, obj=None):
    tc = g.n("ShaderNodeTexCoord")
    if obj is not None: tc.object = obj
    return tc.outputs["Object"]


def water_level_socket(g, pos):
    """zw(x): reservoir level upstream of the dam line, free river elsewhere (shader mirror of dm_layout)."""
    x, y, z = g.sep(pos)
    zr = g.add(g.add(g.mul(x, -0.035), -0.62), g.vat("riv_off"))
    up = g.math("LESS_THAN", x, 0.02)
    res = g.add(g.mul(up, g.add(g.vat("lvl_res"), 10.0)), -10.0)
    return g.math("MAXIMUM", zr, res), z


# =========================================================================== TERRAIN
def terrain():
    m, nt, b, g = mat("M_Terrain")
    pos = obj_vec(g)
    A = g.attr("mA").outputs["Color"]; B = g.attr("mB").outputs["Color"]
    sa =g.n("ShaderNodeSeparateColor"); g.l(A, sa.inputs[0])
    rock, grav, soil = sa.outputs[0], sa.outputs[1], sa.outputs[2]
    aA = g.attr("mA").outputs["Alpha"]; path = aA
    sb = g.n("ShaderNodeSeparateColor"); g.l(B, sb.inputs[0])
    wet, mvar, strata = sb.outputs[0], sb.outputs[1], sb.outputs[2]
    snow = g.attr("mB").outputs["Alpha"]
    brk = g.noise(pos, 1.3, 6, 0.6).outputs[0]                  # breakup for every boundary
    brk2 = g.noise(pos, 9.0, 4, 0.55).outputs[0]
    def edge(mask, amt=0.45, lo=0.42, hi=0.58):
        v = g.add(mask, g.mul(g.add(brk, -0.5), amt)); v = g.add(v, g.mul(g.add(brk2, -0.5), amt * 0.5))
        return g.sm(v, lo, hi)
    # --- meadow: two grass sets at two scales, colour-graded by a slow variation field
    v1 = g.scale(pos, 1 / 2.6); v2 = g.scale(pos, 1 / 0.9, off=(0.37, 0.11, 0))
    gA = g.set("aerial_grass_rock", v1, blend=0.45); gB = g.set("leafy_grass", v2, blend=0.45); gC = g.set("sparse_grass", g.scale(pos, 1 / 1.4, off=(0.2, 0.6, 0)), blend=0.45)
    gm = g.sm(g.noise(pos, 0.45, 3).outputs[0], 0.38, 0.62)
    gcol = g.mix(gm, gB["diff"], gA["diff"])
    gcol = g.mix(g.sm(g.noise(pos, 0.8, 4).outputs[0], 0.55, 0.75), gcol, gC["diff"])
    tint = g.ramp(mvar, [(0.0, hx("#557A2A")), (0.45, hx("#6E9634")), (0.75, hx("#88A440")), (1.0, hx("#A3A552"))])   # sunlit alpine meadow
    gcol = g.mix(1.0, g.hsv(gcol, 0.5, 0.7, 1.0), tint, "MULTIPLY"); gcol = g.mix(1.0, gcol, (3.1, 3.1, 3.1), "MULTIPLY")
    gnor = g.vmix(gm, g.normal_map(gB["nor_gl"], 0.9), g.normal_map(gA["nor_gl"], 0.9))
    grgh = g.maprange(gA.get("rough", brk), 0, 1, 0.72, 0.95)
    # --- rock: granite outcrops (rock_face_03 + lichen granite), cool grey
    r1 = g.set("rock_face_03", g.scale(pos, 1 / 2.2), blend=0.45); r2 = g.set("lichen_rock", g.scale(pos, 1 / 1.6, off=(0.5, 0.2, 0)), blend=0.45)
    rm = g.sm(g.noise(pos, 0.35, 4).outputs[0], 0.4, 0.6)
    rcol = g.mix(rm, r1["diff"], r2["diff"])
    # cool granite grey (no strata colour banding): slow large-scale value drift only
    gvar = g.maprange(g.noise(pos, 0.18, 3).outputs[0], 0.3, 0.7, 2.0, 2.6)
    rcol = g.mix(1.0, g.hsv(rcol, 0.5, 0.3, 1.0), hx("#A09E98"), "MULTIPLY")
    vs = g.n("ShaderNodeVectorMath", operation="SCALE"); g.l(rcol, vs.inputs[0]); g.l(gvar, vs.inputs["Scale"]); rcol = vs.outputs[0]
    rnor = g.vmix(rm, g.normal_map(r1["nor_gl"], 1.4), g.normal_map(r2["nor_gl"], 1.4))
    rrgh = g.maprange(r1.get("rough", brk), 0, 1, 0.62, 0.9)
    # --- river gravel / cobbles (dry grey-beige; darkens wet)
    p1 = g.set("river_small_rocks", g.scale(pos, 1 / 0.9)); p2 = g.set("ganges_river_pebbles", g.scale(pos, 1 / 1.2, off=(0.3, 0.7, 0)))
    pm = g.sm(g.noise(pos, 0.6, 3).outputs[0], 0.42, 0.58)
    pcol = g.mix(pm, p1["diff"], p2["diff"]); pcol = g.hsv(pcol, 0.5, 0.8, 1.05)
    pnor = g.vmix(pm, g.normal_map(p1["nor_gl"], 1.3), g.normal_map(p2["nor_gl"], 1.3))
    # --- soil / forest floor, dirt path
    s1 = g.set("forest_ground_04", g.scale(pos, 1 / 1.3), ("diff", "nor_gl"))
    d1 = g.set("stony_dirt_path", g.scale(pos, 1 / 1.1), ("diff", "nor_gl"))
    scol = g.hsv(s1["diff"], 0.5, 0.85, 0.95); dcol = g.hsv(d1["diff"], 0.5, 0.9, 1.05)
    # --- layer stack
    col, nor, rgh = gcol, gnor, grgh
    mS = edge(soil, 0.5, 0.45, 0.6); col = g.mix(mS, col, scol); nor = g.vmix(mS, nor, g.normal_map(s1["nor_gl"], 1.0)); rgh = g.mixf(mS, rgh, 0.9)
    mP = edge(path, 0.25, 0.4, 0.6); col = g.mix(mP, col, dcol); nor = g.vmix(mP, nor, g.normal_map(d1["nor_gl"], 1.0)); rgh = g.mixf(mP, rgh, 0.88)
    mG = edge(grav, 0.35, 0.4, 0.6); col = g.mix(mG, col, pcol); nor = g.vmix(mG, nor, pnor); rgh = g.mixf(mG, rgh, 0.82)
    mR = edge(rock, 0.5, 0.45, 0.58); col = g.mix(mR, col, rcol); nor = g.vmix(mR, nor, rnor); rgh = g.mixf(mR, rgh, rrgh)
    # moss in rock crevices facing up (mossy outcrops)
    geo = g.n("ShaderNodeNewGeometry"); nz = g.sep(geo.outputs["Normal"])[2]
    moss = g.mul(g.mul(mR, g.sm(nz, 0.55, 0.85)), g.sm(g.noise(pos, 2.5, 5).outputs[0], 0.5, 0.62))
    col = g.mix(moss, col, g.mix(0.5, hx("#3F5223"), gcol))
    # snow caps on far peaks
    mN = g.mul(edge(snow, 0.3, 0.45, 0.55), g.sm(nz, 0.45, 0.75)); col = g.mix(mN, col, hx("#D8DCE0")); rgh = g.mixf(mN, rgh, 0.55)
    # wet waterline band: darker, glossier
    wt = g.sm(g.add(wet, g.mul(g.add(brk2, -0.5), 0.3)), 0.3, 0.7)
    col = g.mix(g.mul(wt, 0.55), col, g.mix(1.0, col, (0.45, 0.42, 0.38), "MULTIPLY")); rgh = g.mixf(g.mul(wt, 0.7), rgh, 0.28)
    # underwater: depth absorption (turquoise -> emerald-teal) + soft caustic web
    zw, z = water_level_socket(g, pos)
    depth = g.math("SUBTRACT", zw, z)
    uw = g.sm(depth, 0.0, 0.03)
    absorb = g.ramp(g.maprange(depth, 0.0, 3.2, 0.0, 1.0), [(0.0, (1, 1, 1)), (0.12, hx("#B8E6DC")), (0.45, hx("#4FA59A")), (1.0, hx("#14504E"))])
    vor = g.n("ShaderNodeTexVoronoi", voronoi_dimensions="4D", feature="SMOOTH_F1"); vor.inputs["Scale"].default_value = 3.2
    g.l(g.scale(pos, 1.0), vor.inputs["Vector"]); g.l(g.mul(g.vat("flow"), 0.6), vor.inputs["W"])
    caus = g.mul(g.sm(vor.outputs["Distance"], 0.32, 0.05), g.mul(uw, g.maprange(depth, 0.0, 1.6, 0.55, 0.0)))
    col = g.mix(uw, col, g.mix(1.0, col, absorb, "MULTIPLY"))
    col = g.mix(1.0, col, g.mix(caus, (0, 0, 0), hx("#CFEFE6")), "ADD")
    rgh = g.mixf(uw, rgh, 0.35)
    col = g.ao(col, 0.45, 0.35)
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(rgh, b.inputs["Roughness"])
    g.l(g.bump(brk2, 0.12, 0.01, nor), b.inputs["Normal"])
    return m


# =========================================================================== CUTAWAY SECTION
def cutaway():
    """Museum cross-section: dark organic topsoil + rootlets / warm-brown gravelly subsoil with pebbles / irregular
    fractured grey limestone. Every texture lookup is noise-warped and two-scale blended -> no visible tiling."""
    m, nt, b, g = mat("M_Cutaway")
    pos = obj_vec(g)
    a = g.attr("cA"); sc = g.n("ShaderNodeSeparateColor"); g.l(a.outputs["Color"], sc.inputs[0])
    dtop, subd, alluv = sc.outputs[0], sc.outputs[1], sc.outputs[2]; root = a.outputs["Alpha"]
    x, y, z = g.sep(pos)
    n1 = g.noise(pos, 1.1, 5, 0.6).outputs[0]; n2 = g.noise(pos, 6.0, 4).outputs[0]
    def warp(vec, sc_, amt):
        nc = g.noise(vec, sc_, 3, 0.5).outputs["Color"]
        off = g.n("ShaderNodeVectorMath", operation="MULTIPLY_ADD"); g.l(nc, off.inputs[0])
        off.inputs[1].default_value = (amt, amt, amt); off.inputs[2].default_value = (-amt / 2, -amt / 2, -amt / 2)
        v = g.n("ShaderNodeVectorMath", operation="ADD"); g.l(vec, v.inputs[0]); g.l(off.outputs[0], v.inputs[1]); return v.outputs[0]
    W1 = warp(pos, 0.45, 0.9); W2 = warp(g.scale(pos, 1.0, rot=(0.0, 0.0, 0.0), off=(1.7, 0.0, 0.9)), 0.3, 1.3)
    mix2 = g.sm(g.noise(pos, 0.55, 3).outputs[0], 0.4, 0.6)
    def tset(tid, s1, s2, maps=("diff", "nor_gl", "rough")):
        A = g.set(tid, g.scale(W1, 1 / s1), maps, blend=0.3); B = g.set(tid, g.scale(W2, 1 / s2, rot=(0.0, 0.9, 0.0)), maps, blend=0.3)
        out = {}
        for k in A:
            out[k] = g.mix(mix2, A[k], B[k]) if k == "diff" else (g.vmix(mix2, A[k], B[k]) if k == "nor_gl" else g.mixf(mix2, A[k], B[k]))
        return out
    # topsoil: dark organic loam with fibrous rootlets
    t1 = tset("excavated_soil_wall", 1.5, 2.3, ("diff", "nor_gl"))
    top_c = g.mix(1.0, g.hsv(t1["diff"], 0.5, 0.55, 1.0), hx("#4A3727"), "MULTIPLY"); top_c = g.mix(1.0, top_c, (2.1, 2.1, 2.1), "MULTIPLY")
    wave = g.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="Z"); wave.inputs["Scale"].default_value = 26
    wave.inputs["Distortion"].default_value = 14; wave.inputs["Detail"].default_value = 4; g.l(pos, wave.inputs["Vector"])
    rootlets = g.mul(g.sm(wave.outputs["Fac"], 0.93, 0.99), root)
    top_c = g.mix(rootlets, top_c, hx("#6A4C34"))
    # subsoil: warm brown gravelly clay + embedded rounded pebbles (cell colours grey/ochre, dark contact rims)
    s1 = tset("brown_mud_rocks_01", 1.3, 1.9)
    sub_c = g.mix(1.0, g.hsv(s1["diff"], 0.5, 0.55, 1.0), hx("#977352"), "MULTIPLY"); sub_c = g.mix(1.0, sub_c, (1.75, 1.75, 1.75), "MULTIPLY")
    pv = g.n("ShaderNodeTexVoronoi", feature="F1"); pv.inputs["Scale"].default_value = 11.0; pv.inputs["Randomness"].default_value = 1.0
    g.l(warp(g.scale(pos, (1.0, 1.0, 1.35)), 2.0, 0.08), pv.inputs["Vector"])
    pdist = pv.outputs["Distance"]; prnd = g.sepc(pv.outputs["Color"])
    pmask = g.mul(g.sm(pdist, 0.30, 0.18), g.sm(prnd[0], 0.35, 0.55))           # ~half the cells hold a pebble
    pcol = g.ramp(prnd[1], [(0.0, hx("#7E7A72")), (0.4, hx("#9A9184")), (0.7, hx("#A88A64")), (1.0, hx("#6E6A64"))])
    sub_c = g.mix(g.mul(g.sm(pdist, 0.36, 0.28), g.sm(prnd[0], 0.35, 0.55)), sub_c, g.mix(1.0, sub_c, (0.6, 0.55, 0.5), "MULTIPLY"))
    sub_c = g.mix(pmask, sub_c, pcol)
    # alluvium under the river: grey-blue rounded cobbles
    a1 = tset("river_small_rocks", 0.8, 1.15)
    al_c = g.hsv(a1["diff"], 0.5, 0.7, 0.85)
    # bedrock: irregular fractured limestone blocks (two fracture scales, per-block value drift, faint bedding)
    q1 = tset("quarry_wall", 1.8, 2.7); q2 = g.set("rock_wall_08", g.scale(W2, 1 / 1.5, off=(0.4, 0, 0.2)), ("nor_gl",), blend=0.3)
    rock_c = g.mix(1.0, g.hsv(q1["diff"], 0.5, 0.25, 1.0), hx("#A5A196"), "MULTIPLY"); rock_c = g.mix(1.0, rock_c, (2.2, 2.2, 2.2), "MULTIPLY")
    fv = g.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); fv.inputs["Scale"].default_value = 1.6
    g.l(warp(g.scale(pos, (1.0, 1.0, 1.8)), 1.2, 0.35), fv.inputs["Vector"])
    fc = g.n("ShaderNodeTexVoronoi", feature="F1"); fc.inputs["Scale"].default_value = 1.6
    g.l(warp(g.scale(pos, (1.0, 1.0, 1.8)), 1.2, 0.35), fc.inputs["Vector"])
    fv2 = g.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE"); fv2.inputs["Scale"].default_value = 4.8
    g.l(warp(pos, 3.0, 0.2), fv2.inputs["Vector"])
    crack = g.math("MAXIMUM", g.sm(fv.outputs["Distance"], 0.03, 0.0), g.mul(g.sm(fv2.outputs["Distance"], 0.018, 0.0), 0.6))
    blockv = g.maprange(g.sepc(fc.outputs["Color"])[0], 0, 1, 0.86, 1.1)
    vs = g.n("ShaderNodeVectorMath", operation="SCALE"); g.l(rock_c, vs.inputs[0]); g.l(blockv, vs.inputs["Scale"]); rock_c = vs.outputs[0]
    bed = g.noise(g.scale(pos, (0.25, 0.25, 3.2)), 1.0, 3, 0.5).outputs[0]          # faint, wavy, low-contrast bedding
    rock_c = g.mix(g.mul(g.sm(bed, 0.45, 0.65), 0.12), rock_c, hx("#6E6C66"))
    rock_c = g.mix(g.mul(crack, 0.75), rock_c, hx("#2B2A28"))
    # layer masks with ragged boundaries
    wob = g.mul(g.add(n1, -0.5), 0.16)
    isrock = g.sm(g.add(g.math("SUBTRACT", dtop, subd), wob), -0.03, 0.06)
    t_soil = g.add(0.30, g.mul(g.add(n2, -0.5), 0.10))
    issoil = g.sm(g.add(g.math("SUBTRACT", t_soil, dtop), wob), -0.02, 0.03)
    col = g.mix(issoil, sub_c, top_c)
    col = g.mix(g.mul(alluv, g.sm(g.math("SUBTRACT", g.add(t_soil, 0.35), dtop), -0.02, 0.05)), col, al_c)
    col = g.mix(isrock, col, rock_c)
    nor_s = g.vmix(issoil, g.normal_map(s1["nor_gl"], 1.4), g.normal_map(t1["nor_gl"], 1.4))
    nor_r = g.vmix(0.5, g.normal_map(q1["nor_gl"], 1.6), g.normal_map(q2["nor_gl"], 1.6))
    nor = g.vmix(isrock, nor_s, nor_r)
    rgh = g.mixf(isrock, g.mixf(issoil, 0.86, 0.93), g.maprange(q1.get("rough", n2), 0, 1, 0.6, 0.85))
    col = g.ao(col, 0.3, 0.3)
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(rgh, b.inputs["Roughness"])
    h = g.add(g.mul(crack, -1.0), g.add(g.mul(n2, 0.4), g.mul(g.mul(pmask, g.math("SUBTRACT", 1.0, isrock)), 0.5)))
    g.l(g.bump(h, 0.3, 0.012, nor), b.inputs["Normal"])
    return m


# =========================================================================== CONCRETE (board-formed)
def concrete(name="M_Concrete", age=1.0):
    m, nt, b, g = mat(name)
    pos = obj_vec(g); x, y, z = g.sep(pos)
    c1 = g.set("wood_textured_concrete", g.scale(pos, (1 / 1.2, 1 / 1.2, 1 / 0.9)))
    c2 = g.set("concrete_wall_008", g.scale(pos, 1 / 1.6, off=(0.3, 0.1, 0.5)), ("diff", "nor_gl"))
    cm = g.sm(g.noise(pos, 0.7, 3).outputs[0], 0.4, 0.62)
    col = g.mix(g.mul(cm, 0.5), c1["diff"], c2["diff"])
    col = g.mix(1.0, g.hsv(col, 0.5, 0.35, 1.0), hx("#A7A296"), "MULTIPLY"); col = g.mix(1.0, col, (1.55, 1.55, 1.55), "MULTIPLY")
    # horizontal lift joints every 0.30 m + board seams every 0.075 m
    lift = g.math("FRACT", g.mul(z, 1 / 0.30)); jl = g.math("MINIMUM", lift, g.math("SUBTRACT", 1.0, lift))
    joint = g.sm(jl, 0.025, 0.0)
    brd = g.math("FRACT", g.mul(g.add(z, g.mul(g.noise(pos, 0.5, 2).outputs[0], 0.01)), 1 / 0.075))
    bs = g.sm(g.math("MINIMUM", brd, g.math("SUBTRACT", 1.0, brd)), 0.05, 0.0)
    # tie-rod dimples on a 0.30 x 0.60 grid (on the faces), dark plugged holes
    hz = g.math("FRACT", g.add(g.mul(z, 1 / 0.30), 0.5))
    hxp = g.math("FRACT", g.mul(g.add(x, y), 1 / 0.60))
    hd = g.math("SQRT", g.add(g.math("POWER", g.mul(g.add(hz, -0.5), 0.30), 2.0), g.math("POWER", g.mul(g.add(hxp, -0.5), 0.60), 2.0)))
    tie = g.sm(hd, 0.016, 0.009)
    col = g.mix(g.mul(joint, 0.35), col, hx("#4A4740")); col = g.mix(g.mul(tie, 0.8), col, hx("#3C3A36"))
    # seepage / moss / efflorescence below the waterline band, streaking DOWN
    streak = g.noise(g.scale(pos, (6.0, 6.0, 0.35)), 1.0, 4).outputs[0]
    lvl = L.RES_LVL
    under = g.sm(g.add(g.math("SUBTRACT", lvl + 0.05, z), g.mul(g.add(streak, -0.5), 0.7)), 0.0, 0.25)
    damp = g.mul(g.sm(streak, 0.48, 0.66), g.sm(g.math("SUBTRACT", lvl + 0.3, z), 0.0, 1.4))
    # soft muted moss only near the base (ground contact, within ~0.6 m of the foot) - no white efflorescence dots
    base = g.sm(g.math("SUBTRACT", 0.25, z), -0.35, 0.45)
    moss = g.mul(g.sm(g.noise(pos, 1.6, 4).outputs[0], 0.46, 0.64), base)
    col = g.mix(g.mul(damp, 0.45 * age), col, g.mix(1.0, col, (0.6, 0.58, 0.55), "MULTIPLY"))
    col = g.mix(g.mul(under, 0.45 * age), col, g.mix(1.0, col, hx("#7A7664"), "MULTIPLY"))
    col = g.mix(g.mul(moss, 0.55 * age), col, g.mix(0.5, col, hx("#56633A")))
    col = g.ao(col, 0.35, 0.4)
    rgh = g.maprange(c1.get("rough", streak), 0, 1, 0.7, 0.92); rgh = g.mixf(g.mul(damp, 0.6), rgh, 0.45)
    nor = g.vmix(g.mul(cm, 0.5), g.normal_map(c1["nor_gl"], 1.2), g.normal_map(c2["nor_gl"], 1.2))
    h = g.add(g.mul(joint, -1.0), g.add(g.mul(bs, -0.25), g.mul(tie, -1.2)))
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(rgh, b.inputs["Roughness"]); g.l(g.bump(h, 0.6, 0.012, nor), b.inputs["Normal"])
    return m


# =========================================================================== STONE (individual stones carry 'sid' face attr)
def stone(name="M_StoneAshlar", tint="#9A8E7C", wet_line=None):
    m, nt, b, g = mat(name)
    pos = obj_vec(g); x, y, z = g.sep(pos)
    sid = g.attr("sid").outputs["Fac"]
    s1 = g.set("stone_block_wall", g.scale(pos, 1 / 1.4)); s2 = g.set("rock_face_03", g.scale(pos, 1 / 0.9, off=(0.3, 0.4, 0.1)), ("diff", "nor_gl"))
    col = g.mix(0.55, s2["diff"], s1["diff"])
    var = g.ramp(sid, [(0.0, hx("#8E8070")), (0.3, hx(tint)), (0.55, hx("#7E776C")), (0.8, hx("#A49680")), (1.0, hx("#867A68"))])
    col = g.mix(1.0, g.hsv(col, 0.5, 0.4, 1.0), var, "MULTIPLY"); col = g.mix(1.0, col, (2.0, 2.0, 2.0), "MULTIPLY")
    moss = g.sm(g.noise(pos, 2.2, 5).outputs[0], 0.55, 0.68)
    geo = g.n("ShaderNodeNewGeometry"); nz = g.sep(geo.outputs["Normal"])[2]
    col = g.mix(g.mul(moss, g.sm(nz, 0.3, 0.8)), col, hx("#4E5C2B"))
    rgh = g.maprange(s1.get("rough", moss), 0, 1, 0.62, 0.9)
    if wet_line is not None:
        wet = g.sm(g.math("SUBTRACT", wet_line, z), -0.04, 0.10)
        col = g.mix(g.mul(wet, 0.8), col, g.mix(1.0, col, (0.42, 0.42, 0.40), "MULTIPLY")); rgh = g.mixf(wet, rgh, 0.3)
    col = g.ao(col, 0.15, 0.4)
    nor = g.vmix(0.5, g.normal_map(s1["nor_gl"], 1.3), g.normal_map(s2["nor_gl"], 1.3))
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(rgh, b.inputs["Roughness"]); g.l(nor, b.inputs["Normal"])
    return m


def mortar():
    m, nt, b, g = mat("M_Mortar"); pos = obj_vec(g)
    s = g.set("brown_mud_02" if has("brown_mud_02", "diff") else "excavated_soil_wall", g.scale(pos, 1 / 0.6), ("diff", "nor_gl"))
    col = g.mix(1.0, g.hsv(s["diff"], 0.5, 0.2, 1.0), hx("#8A8478"), "MULTIPLY"); col = g.mix(1.0, col, (1.8, 1.8, 1.8), "MULTIPLY")
    g.l(g.clampcol(col), b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.93
    g.l(g.normal_map(s["nor_gl"], 1.0), b.inputs["Normal"]); return m


# =========================================================================== WET CLAY, BOULDERS (wet rim)
def clay():
    m, nt, b, g = mat("M_WetClay"); pos = obj_vec(g)
    s = g.set("brown_mud_02" if has("brown_mud_02", "diff") else "excavated_soil_wall", g.scale(pos, 1 / 0.7))
    n = g.noise(pos, 7.0, 6, 0.62).outputs[0]
    col = g.mix(g.sm(n, 0.3, 0.7), hx("#6E4628"), hx("#A06E40"))                      # Gate 4: read as ochre clay, not a dark log
    col = g.mix(0.35, col, s["diff"], "OVERLAY")
    smear = g.noise(g.scale(pos, (1, 1, 4)), 4.0, 3).outputs[0]
    col = g.mix(g.sm(smear, 0.55, 0.7), col, g.mix(1.0, col, (0.7, 0.62, 0.55), "MULTIPLY"))
    g.l(g.clampcol(col), b.inputs["Base Color"])
    g.l(g.maprange(n, 0.3, 0.7, 0.38, 0.55), b.inputs["Roughness"])          # damp clay (lookdev 0.35-0.55)
    b.inputs["Specular IOR Level"].default_value = 0.4
    g.l(g.bump(g.add(n, g.mul(smear, 0.5)), 0.55, 0.02, g.normal_map(s["nor_gl"], 1.0)), b.inputs["Normal"])
    return m


def wet_rim(mat_, level_attr=True, band=0.07):
    """Darken/gloss an imported rock material below the local waterline (+band)."""
    nt = mat_.node_tree; b = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if b is None or b.get("wet"): return
    g = G(nt); g.x = 0
    geo = g.n("ShaderNodeNewGeometry")
    zw, z = water_level_socket(g, geo.outputs["Position"])
    brk = g.noise(geo.outputs["Position"], 8.0, 3).outputs[0]
    wet = g.sm(g.add(g.math("SUBTRACT", g.add(zw, band), z), g.mul(g.add(brk, -0.5), 0.05)), -0.01, 0.05)
    bc = b.inputs["Base Color"]; src = bc.links[0].from_socket if bc.is_linked else tuple(bc.default_value)
    g.l(g.mix(g.mul(wet, 0.75), src, g.mix(1.0, src, (0.38, 0.37, 0.35), "MULTIPLY")), bc)
    r = b.inputs["Roughness"]; rs = r.links[0].from_socket if r.is_linked else r.default_value
    g.l(g.mixf(wet, rs, 0.22), r); b["wet"] = 1


# =========================================================================== METALS
def painted_steel(name="M_SteelPainted", paint="#253B52"):
    m, nt, b, g = mat(name); pos = obj_vec(g)
    rs = g.set("rust_coarse_01", g.scale(pos, 1 / 0.5), ("diff", "nor_gl", "rough"))
    pm = g.set("metal_plate", g.scale(pos, 1 / 0.8, off=(0.2, 0.3, 0)), ("nor_gl", "rough"))
    wear = g.sm(g.add(g.noise(pos, 6.0, 6, 0.65).outputs[0], g.mul(g.add(g.noise(pos, 40.0, 3).outputs[0], -0.5), 0.3)), 0.66, 0.72)
    rustm = g.sm(g.add(g.noise(pos, 3.5, 5, 0.6).outputs[0], g.mul(g.add(rs.get("rough", wear), -0.5), 0.4)), 0.64, 0.75)
    geo = g.n("ShaderNodeNewGeometry"); nz = g.sep(geo.outputs["Normal"])[2]
    drip = g.mul(g.sm(g.noise(g.scale(pos, (8, 8, 0.6)), 2.0, 3).outputs[0], 0.6, 0.7), g.sm(nz, 0.2, -0.6))
    rustm = g.math("MAXIMUM", rustm, g.mul(drip, 0.6))
    paintc = g.mix(g.sm(g.noise(pos, 1.5, 3).outputs[0], 0.3, 0.7), hx(paint), g.mix(1.0, hx(paint), (1.18, 1.18, 1.22), "MULTIPLY"))
    col = g.mix(wear, paintc, hx("#8D8F92")); col = g.mix(rustm, col, g.mix(1.0, rs["diff"], hx("#B07040"), "MULTIPLY"))
    metal = g.mixf(rustm, g.mixf(wear, 0.0, 1.0), 0.0)
    rgh = g.mixf(rustm, g.mixf(wear, g.maprange(pm.get("rough", wear), 0, 1, 0.38, 0.55), 0.32), 0.85)
    col = g.ao(col, 0.12, 0.4)
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(metal, b.inputs["Metallic"]); g.l(rgh, b.inputs["Roughness"])
    g.l(g.vmix(rustm, g.normal_map(pm["nor_gl"], 0.4), g.normal_map(rs["nor_gl"], 1.0)), b.inputs["Normal"])
    b.inputs["Coat Weight"].default_value = 0.15; b.inputs["Coat Roughness"].default_value = 0.3
    return m


def cast_iron():
    return painted_steel("M_CastIron", "#2C2F31")


def brushed_steel(name="M_BrushedSteel", col="#B4B7BA", rough=0.2):
    m, nt, b, g = mat(name); pos = obj_vec(g)
    br = g.noise(g.scale(pos, (1, 1, 1)), 180.0, 2).outputs[0]
    tc = g.n("ShaderNodeTexCoord")
    w = g.n("ShaderNodeTexWave", wave_type="RINGS", rings_direction="Y"); w.inputs["Scale"].default_value = 160; w.inputs["Distortion"].default_value = 2
    g.l(pos, w.inputs["Vector"])
    g.l(g.clampcol(g.mix(g.mul(w.outputs["Fac"], 0.25), hx(col), g.mix(1.0, hx(col), (0.85, 0.85, 0.85), "MULTIPLY"))), b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = 1.0
    g.l(g.maprange(w.outputs["Fac"], 0, 1, rough * 0.7, rough * 1.4), b.inputs["Roughness"])
    try: b.inputs["Anisotropic"].default_value = 0.6
    except KeyError: pass
    g.l(g.bump(w.outputs["Fac"], 0.05, 0.002), b.inputs["Normal"])
    return m


def copper():
    m, nt, b, g = mat("M_Copper"); pos = obj_vec(g)
    ox = g.sm(g.noise(pos, 5.0, 5).outputs[0], 0.58, 0.7)
    col = g.mix(ox, hx("#C77A4A"), hx("#6E4A30"))
    g.l(g.clampcol(col), b.inputs["Base Color"]); b.inputs["Metallic"].default_value = 1.0
    g.l(g.mixf(ox, 0.2, 0.45), b.inputs["Roughness"])
    b.inputs["Emission Color"].default_value = (*hx("#FF9A3C"), 1)                     # g4fix: radiant orange-gold
    g.l(g.mul(g.vat("dyn"), 4.5), b.inputs["Emission Strength"])
    g.l(g.bump(g.noise(pos, 60.0, 2).outputs[0], 0.05, 0.002), b.inputs["Normal"])
    return m


def brass():
    m, nt, b, g = mat("M_Brass"); pos = obj_vec(g)
    tar = g.sm(g.noise(pos, 4.0, 4).outputs[0], 0.55, 0.7)
    g.l(g.mix(tar, hx("#C9A24E"), hx("#6E5A30")), b.inputs["Base Color"]); b.inputs["Metallic"].default_value = 1.0
    g.l(g.mixf(tar, 0.22, 0.5), b.inputs["Roughness"]); return m


def rubber():
    m, nt, b, g = mat("M_Grease")
    b.inputs["Base Color"].default_value = (*hx("#1A1816"), 1); b.inputs["Roughness"].default_value = 0.25
    b.inputs["Metallic"].default_value = 0.3; return m


# =========================================================================== WOOD
def wood(name, tid, tint="#8A6E52", scale=1.0, rot=0.0, rough=(0.62, 0.9)):
    m, nt, b, g = mat(name); pos = obj_vec(g)
    v = g.scale(pos, 1 / scale, rot=(0, 0, rot))
    s = g.set(tid, v)
    var = g.ramp(g.attr("sid").outputs["Fac"], [(0.0, (0.82, 0.82, 0.82)), (0.5, (1, 1, 1)), (1.0, (1.12, 1.1, 1.05))])
    col = g.mix(1.0, g.mix(1.0, g.hsv(s["diff"], 0.5, 0.85, 1.0), hx(tint), "MULTIPLY"), var, "MULTIPLY")
    col = g.mix(1.0, col, (1.8, 1.8, 1.8), "MULTIPLY")
    col = g.ao(col, 0.1, 0.4)
    g.l(g.clampcol(col), b.inputs["Base Color"])
    g.l(g.maprange(s.get("rough", var), 0, 1, rough[0], rough[1]), b.inputs["Roughness"])
    g.l(g.normal_map(s["nor_gl"], 1.2), b.inputs["Normal"]); return m


# =========================================================================== VILLAGE
def stucco(name="M_Stucco", tint="#E2D4B8"):
    m, nt, b, g = mat(name); pos = obj_vec(g); x, y, z = g.sep(pos)
    s = g.set("white_stucco_02", g.scale(pos, 1 / 0.5)); s2 = g.set("beige_wall_001", g.scale(pos, 1 / 0.8, off=(0.3, 0.2, 0)), ("diff", "nor_gl"))
    col = g.mix(0.35, s["diff"], s2["diff"]); col = g.mix(1.0, g.hsv(col, 0.5, 0.4, 1.0), hx(tint), "MULTIPLY")
    col = g.mix(1.0, col, (1.25, 1.25, 1.25), "MULTIPLY")
    var = g.ramp(g.attr("hid", "OBJECT").outputs["Fac"], [(0.0, (1.0, 0.97, 0.92)), (0.5, (0.96, 0.96, 0.95)), (1.0, (1.0, 0.94, 0.86))])
    col = g.mix(1.0, col, var, "MULTIPLY")
    grime = g.mul(g.sm(g.noise(g.scale(pos, (5, 5, 0.6)), 3.0, 4).outputs[0], 0.5, 0.75), 0.55)
    col = g.mix(grime, col, g.mix(1.0, col, (0.72, 0.68, 0.6), "MULTIPLY"))
    col = g.ao(col, 0.12, 0.45)
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(g.maprange(s.get("rough", grime), 0, 1, 0.8, 0.95), b.inputs["Roughness"])
    g.l(g.normal_map(s["nor_gl"], 0.9), b.inputs["Normal"]); return m


def roof(name, tid, tint, scale=0.6):
    m, nt, b, g = mat(name); pos = obj_vec(g)
    tc = g.n("ShaderNodeTexCoord")
    uv = g.n("ShaderNodeUVMap"); v = g.scale(uv.outputs[0], 1 / scale)
    s = {}
    for k in ("diff", "nor_gl", "rough"):
        if has(tid, k):
            t = g.n("ShaderNodeTexImage"); t.image = img(tp(tid, k), k != "diff"); g.l(v, t.inputs[0]); s[k] = t.outputs[0]
    var = g.ramp(g.attr("hid", "OBJECT").outputs["Fac"], [(0.0, (0.9, 0.9, 0.9)), (0.5, (1, 1, 1)), (1.0, (1.1, 1.05, 1.0))])
    col = g.mix(1.0, g.mix(1.0, g.hsv(s["diff"], 0.5, 0.9, 1.0), hx(tint), "MULTIPLY"), var, "MULTIPLY")
    col = g.mix(1.0, col, (1.7, 1.7, 1.7), "MULTIPLY")
    lich = g.sm(g.noise(pos, 4.0, 5).outputs[0], 0.6, 0.7)
    col = g.mix(g.mul(lich, 0.6), col, hx("#6A6A3C"))
    col = g.ao(col, 0.08, 0.4)
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(g.maprange(s.get("rough", lich), 0, 1, 0.62, 0.9), b.inputs["Roughness"])
    g.l(g.normal_map(s["nor_gl"], 1.4), b.inputs["Normal"]); return m


def cobble():
    m, nt, b, g = mat("M_Cobble"); pos = obj_vec(g)
    s = g.set("cobblestone_floor_03", g.scale(pos, 1 / 0.45)); s2 = g.set("grassy_cobblestone", g.scale(pos, 1 / 0.6, off=(0.3, 0.1, 0)), ("diff", "nor_gl"))
    gm = g.sm(g.noise(pos, 1.5, 3).outputs[0], 0.5, 0.66)
    col = g.mix(gm, g.hsv(s["diff"], 0.5, 0.7, 1.0), s2["diff"]); col = g.mix(1.0, col, (1.15, 1.12, 1.05), "MULTIPLY")
    col = g.ao(col, 0.05, 0.35)
    g.l(g.clampcol(col), b.inputs["Base Color"]); g.l(g.maprange(s.get("rough", gm), 0, 1, 0.6, 0.9), b.inputs["Roughness"])
    g.l(g.vmix(gm, g.normal_map(s["nor_gl"], 1.4), g.normal_map(s2["nor_gl"], 1.2)), b.inputs["Normal"]); return m


def window_glass():
    m, nt, b, g = mat("M_WindowGlass")
    b.inputs["Base Color"].default_value = (*hx("#2A3236"), 1); b.inputs["Roughness"].default_value = 0.04
    b.inputs["Metallic"].default_value = 0.0; b.inputs["Specular IOR Level"].default_value = 0.8
    b.inputs["Transmission Weight"].default_value = 0.0
    # interior glow is a separate emissive room card behind the glass; glass stays reflective
    b.inputs["Alpha"].default_value = 0.35
    m.surface_render_method = "BLENDED" if hasattr(m, "surface_render_method") else None
    return m


def interior():
    """Warm room card (behind the glass): soft amber gradient + curtain silhouettes. Lit by scene['night']."""
    m, nt, b, g = mat("M_Interior")
    pos = obj_vec(g); x, y, z = g.sep(pos)
    hid = g.attr("hid", "OBJECT").outputs["Fac"]
    base = g.ramp(g.math("FRACT", g.mul(z, 12.0)), [(0.0, hx("#6B4A2E")), (0.7, hx("#8C6A45")), (1.0, hx("#5A3E26"))])
    g.l(base, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.9
    glow = g.mix(g.sm(g.noise(pos, 6.0, 2).outputs[0], 0.3, 0.7), hx("#FFAE34"), hx("#FF9A28"))
    b.inputs["Emission Color"].default_value = (1, 0.68, 0.2, 1); g.l(glow, b.inputs["Emission Color"])
    # sequential switch-on (Gate 4): view-layer 'vlit' sweeps past each cottage's 'hord' (0..1 order along the line)
    on = g.sm(g.math("SUBTRACT", g.vat("vlit"), g.attr("hord", "OBJECT").outputs["Fac"]), 0.0, 0.04)
    g.l(g.mul(g.add(g.mul(on, 9.0), 0.04), g.maprange(hid, 0, 1, 0.8, 1.2)), b.inputs["Emission Strength"])
    return m


def curtain():
    m, nt, b, g = mat("M_Curtain")
    b.inputs["Base Color"].default_value = (*hx("#B8483A"), 1); b.inputs["Roughness"].default_value = 0.9
    b.inputs["Subsurface Weight"].default_value = 0.0
    b.inputs["Emission Color"].default_value = (*hx("#FF7A30"), 1); g.l(g.mul(g.vat("night"), 1.6), b.inputs["Emission Strength"])
    return m


def lamp_glow(name="M_LampGlow", strength=14.0, col="#FFB060"):
    m, nt, b, g = mat(name)
    b.inputs["Base Color"].default_value = (*hx("#E8D8B0"), 1); b.inputs["Roughness"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (*hx(col), 1)
    on = g.sm(g.math("SUBTRACT", g.vat("vlit"), g.attr("hord", "OBJECT").outputs["Fac"]), 0.0, 0.04)
    g.l(g.add(g.mul(on, strength), 0.05), b.inputs["Emission Strength"]); return m


# =========================================================================== WATER
WATER_SHALLOW, WATER_MID, WATER_DEEP = "#1FC2D8", "#14A2B6", "#0D7A8A"


def _water_tint(g, depth, d_max):
    """bright shallow turquoise -> rich clear emerald-teal (director spec)."""
    return g.ramp(g.maprange(depth, 0.0, d_max, 0.0, 1.0),
                  [(0.0, hx("#7FE6E4")), (0.10, hx(WATER_SHALLOW)), (0.45, hx(WATER_MID)), (1.0, hx(WATER_DEEP))])


def _no_refract(m):
    for k, v in (("surface_render_method", "DITHERED"), ("use_raytrace_refraction", False), ("use_transparent_shadow", True)):
        try: setattr(m, k, v)
        except (AttributeError, TypeError): pass


def water_surface(name="M_WaterSurface", foam_edges=True):
    """Surface-only alpine water (no volume, no refraction): depth-tinted albedo from the per-vertex 'wd' depth
    attribute, dithered transparency in the shallows so the pebble bed shows, fine animated wave bump, Fresnel glints."""
    m, nt, b, g = mat(name)
    pos = obj_vec(g); x, y, z = g.sep(pos)
    t = g.vat("flow")
    def wv(scale, stretch, speed, det, w_off):
        p = g.n("ShaderNodeVectorMath", operation="ADD"); g.l(g.scale(pos, (stretch, 1, 1)), p.inputs[0])
        cx = g.n("ShaderNodeCombineXYZ"); g.l(g.mul(t, -speed), cx.inputs[0]); g.l(cx.outputs[0], p.inputs[1])
        return g.noise(p.outputs[0], scale, det, 0.55, w=g.add(g.mul(t, 0.25), w_off)).outputs[0]
    h = g.add(g.mul(wv(2.2, 0.45, 0.55, 3, 0.0), 0.6), g.add(g.mul(wv(8.0, 0.6, 0.9, 3, 3.0), 0.4), g.mul(wv(26.0, 0.8, 1.3, 2, 7.0), 0.18)))
    depth = g.sepc(g.attr("wd").outputs["Color"])[0]
    col = _water_tint(g, depth, 2.4)
    # sun-side sparkle lift on wave crests (subtle), keeps the turquoise luminous
    col = g.mix(g.mul(g.sm(h, 0.62, 0.9), 0.18), col, hx("#BFF2EE"))
    g.l(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.04; b.inputs["IOR"].default_value = 1.333
    b.inputs["Specular IOR Level"].default_value = 0.65
    b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.02
    rv = g.math("LESS_THAN", g.attr("s").outputs["Fac"], g.add(g.attr("rev", "OBJECT").outputs["Fac"], 0.001))
    g.l(g.mul(g.maprange(depth, 0.0, 0.55, 0.45, 0.97), rv), b.inputs["Alpha"])
    g.l(g.bump(h, 0.22, 0.02), b.inputs["Normal"])
    _no_refract(m)
    return m


def _eevee_refract(m, thick="SLAB"):
    for k, v in (("surface_render_method", "DITHERED"), ("use_raytrace_refraction", True), ("thickness_mode", thick),
                 ("use_screen_refraction", True), ("blend_method", "HASHED")):
        try: setattr(m, k, v)
        except (AttributeError, TypeError): pass


def water_section():
    """The cutaway face of the water (Y=0): a clear aquarium wall, bright turquoise at the surface deepening to
    emerald-teal, partly see-through so boulders / bed read behind it. No volume, no refraction, no light-shaft columns."""
    m, nt, b, g = mat("M_WaterSection")
    pos = obj_vec(g); x, y, z = g.sep(pos)
    lvl = g.attr("lvl", "OBJECT").outputs["Fac"]
    depth = g.math("SUBTRACT", lvl, z)
    col = _water_tint(g, depth, 3.4)
    g.l(col, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.06; b.inputs["Specular IOR Level"].default_value = 0.35
    b.inputs["Emission Color"].default_value = (*hx(WATER_SHALLOW), 1)
    pg = g.mul(g.vat("pglow"), g.maprange(depth, 0.0, 3.0, 0.05, 0.9))              # B5: pressure glow grows with depth
    g.l(g.add(g.maprange(depth, 0.0, 3.0, 0.22, 0.06), pg), b.inputs["Emission Strength"])
    # opaque (no dither grain): the section reads as a clean, luminous turquoise aquarium wall
    _no_refract(m)
    return m


def foam():
    m, nt, b, g = mat("M_Foam")
    pos = obj_vec(g); t = g.vat("flow")
    p = g.n("ShaderNodeVectorMath", operation="ADD"); g.l(pos, p.inputs[0])
    cx = g.n("ShaderNodeCombineXYZ"); g.l(g.mul(t, -0.8), cx.inputs[0]); g.l(cx.outputs[0], p.inputs[1])
    n = g.noise(p.outputs[0], 9.0, 6, 0.65, w=g.mul(t, 0.6)).outputs[0]
    vor = g.n("ShaderNodeTexVoronoi", voronoi_dimensions="4D"); vor.inputs["Scale"].default_value = 26; g.l(p.outputs[0], vor.inputs["Vector"]); g.l(t, vor.inputs["W"])
    dens = g.attr("foam").outputs["Fac"]
    a = g.sm(g.add(g.mul(n, 1.0), g.add(g.mul(vor.outputs["Distance"], -0.6), g.mul(dens, 0.9))), 0.55, 0.75)
    b.inputs["Base Color"].default_value = (*hx("#E3EEEE"), 1); b.inputs["Roughness"].default_value = 0.45
    b.inputs["Subsurface Weight"].default_value = 0.3; b.inputs["Subsurface Radius"].default_value = (0.05, 0.08, 0.09)
    b.inputs["Transmission Weight"].default_value = 0.15
    rv = g.math("LESS_THAN", g.attr("s").outputs["Fac"], g.add(g.attr("rev", "OBJECT").outputs["Fac"], 0.001))
    g.l(g.mul(a, rv), b.inputs["Alpha"]); g.l(g.bump(n, 0.4, 0.01), b.inputs["Normal"])
    try: m.surface_render_method = "DITHERED"
    except (AttributeError, TypeError): pass
    return m


def spray():
    m, nt, b, g = mat("M_Spray")
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    for n in list(nt.nodes):
        if n.type == "BSDF_PRINCIPLED": nt.nodes.remove(n)
    pv = nt.nodes.new("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*hx("#E8F2F2"), 1)
    pv.inputs["Anisotropy"].default_value = 0.55
    g = G(nt); pos = obj_vec(g)
    dens = g.attr("density").outputs["Fac"] if False else None
    n = g.noise(pos, 7.0, 4).outputs[0]
    sp = g.n("ShaderNodeTexGradient", gradient_type="SPHERICAL"); tc = g.n("ShaderNodeTexCoord"); g.l(tc.outputs["Generated"], sp.inputs[0])
    tc2 = g.n("ShaderNodeTexCoord"); gen = g.sep(tc2.outputs["Generated"])
    cen = g.n("ShaderNodeVectorMath", operation="DISTANCE"); g.l(tc2.outputs["Generated"], cen.inputs[0]); cen.inputs[1].default_value = (0.5, 0.5, 0.5)
    fall = g.sm(cen.outputs["Value"], 0.5, 0.15)
    g.l(g.mul(g.mul(fall, g.sm(n, 0.35, 0.7)), 2.2), pv.inputs["Density"])
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    return m


def jet():
    """High-pressure turbine jet: solid continuous white-water core, streaked along the flow (opaque, no refraction)."""
    m, nt, b, g = mat("M_Jet"); pos = obj_vec(g); t = g.vat("flow")
    p = g.n("ShaderNodeVectorMath", operation="ADD"); g.l(g.scale(pos, (0.18, 1, 1)), p.inputs[0])
    cx = g.n("ShaderNodeCombineXYZ"); g.l(g.mul(t, -5.0), cx.inputs[0]); g.l(cx.outputs[0], p.inputs[1])
    n = g.noise(p.outputs[0], 22.0, 6, 0.62).outputs[0]
    streak = g.sm(n, 0.38, 0.72)
    col = g.mix(streak, hx("#9FDCE0"), hx("#EEF6F4"))                                # glassy turquoise threads in white water
    g.l(col, b.inputs["Base Color"])
    g.l(g.maprange(streak, 0, 1, 0.12, 0.38), b.inputs["Roughness"])
    b.inputs["Subsurface Weight"].default_value = 0.35; b.inputs["Subsurface Radius"].default_value = (0.03, 0.05, 0.06)
    b.inputs["Specular IOR Level"].default_value = 0.6
    g.l(g.bump(n, 0.55, 0.008), b.inputs["Normal"])
    return m


# =========================================================================== OVERLAYS
def arrow_glass(name="M_ArrowCyan", col="#40E0FF", estr=1.1):     # low emission: AgX bleaches strong cyan to white
    """Bold glowing cyan glass arrows: emissive core brighter at grazing edges, glossy coat. No refraction (crisp)."""
    m, nt, b, g = mat(name)
    b.inputs["Base Color"].default_value = (*hx(col), 1); b.inputs["Roughness"].default_value = 0.08
    b.inputs["Coat Weight"].default_value = 1.0; b.inputs["Coat Roughness"].default_value = 0.02
    lw = g.n("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.4
    b.inputs["Emission Color"].default_value = (*hx(col), 1)
    g.l(g.maprange(lw.outputs["Facing"], 0, 1, estr * 0.6, estr * 1.8), b.inputs["Emission Strength"])
    b.inputs["Metallic"].default_value = 0.0; b.inputs["Specular IOR Level"].default_value = 0.4
    return m


def tri_glass(name="M_PressureTriangle", col="#40E0FF"):
    """Subtle translucent fill of the pressure triangle."""
    m, nt, b, g = mat(name)
    b.inputs["Base Color"].default_value = (*hx(col), 1); b.inputs["Roughness"].default_value = 0.2
    b.inputs["Emission Color"].default_value = (*hx(col), 1); b.inputs["Emission Strength"].default_value = 0.6
    b.inputs["Alpha"].default_value = 0.16
    _no_refract(m)
    try: m.use_transparent_shadow = True
    except AttributeError: pass
    return m


def flat_emit(name, col, estr):
    m, nt, b, g = mat(name)
    b.inputs["Base Color"].default_value = (*hx(col), 1); b.inputs["Emission Color"].default_value = (*hx(col), 1)
    b.inputs["Emission Strength"].default_value = estr; b.inputs["Roughness"].default_value = 0.4; return m


def crack_glow():
    """Thin-wall core seen through the cell gaps: dark until B5 'cracks', then red-orange fractures climb from the base
    (world z front = -1.25 + 2.4 * crack)."""
    m, nt, b, g = mat("M_CrackGlow")
    b.inputs["Base Color"].default_value = (*hx("#141210"), 1); b.inputs["Roughness"].default_value = 0.6
    z = g.sep(g.n("ShaderNodeNewGeometry").outputs["Position"])[2]; c = g.vat("crack")
    front = g.add(g.mul(c, 2.4), -1.25)
    b.inputs["Emission Color"].default_value = (*hx("#FF5A1E"), 1)
    g.l(g.mul(g.mul(c, 16.0), g.sm(g.math("SUBTRACT", front, z), -0.05, 0.30)), b.inputs["Emission Strength"])
    return m


def leak():
    """B1 high-velocity gap jets (g4fix): vivid crimson #FF1E2D CONTINUOUS streams; brightness surges race downstream (+X).
    Opaque; object 'leak' fades them in/out."""
    m, nt, b, g = mat("M_LeakRed"); pos = obj_vec(g); t = g.vat("flow")
    wv = g.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X"); wv.inputs["Scale"].default_value = 2.2
    wv.inputs["Distortion"].default_value = 2.0; g.l(pos, wv.inputs["Vector"]); g.l(g.mul(t, -16.0), wv.inputs["Phase Offset"])
    n = g.noise(g.scale(pos, (0.5, 4.0, 4.0)), 5.0, 3).outputs[0]
    d = g.add(g.mul(wv.outputs["Fac"], 0.5), g.mul(n, 0.5))
    lk = g.attr("leak", "OBJECT").outputs["Fac"]
    b.inputs["Base Color"].default_value = (*hx("#B00818"), 1); b.inputs["Emission Color"].default_value = (*hx("#FF0016"), 1)
    g.l(g.mul(g.maprange(d, 0.2, 0.8, 0.7, 1.1), lk), b.inputs["Emission Strength"]); b.inputs["Roughness"].default_value = 0.15   # AgX: keep it crimson, not pink
    g.l(g.math("MINIMUM", g.mul(lk, 1.0), 1.0), b.inputs["Alpha"])
    try: m.surface_render_method = "DITHERED"
    except (AttributeError, TypeError): pass
    return m


def crack_web():
    """B5 'cracks' (g4fix): bold jagged crimson-orange spiderweb on the wall section; grows from the impact point with
    object 'rev' against the vertex attribute 's' (0 at the centre -> 1 at the tips)."""
    m, nt, b, g = mat("M_CrackWeb")
    b.inputs["Base Color"].default_value = (*hx("#C01A06"), 1); b.inputs["Roughness"].default_value = 0.5
    b.inputs["Emission Color"].default_value = (*hx("#FF2A00"), 1)
    s_ = g.attr("s").outputs["Fac"]; rv = g.attr("rev", "OBJECT").outputs["Fac"]
    hot = g.maprange(s_, 0.0, 1.0, 2.4, 1.3)                                          # hot crimson-orange (AgX keeps the hue)
    g.l(hot, b.inputs["Emission Strength"])
    g.l(g.math("LESS_THAN", s_, g.add(rv, 0.001)), b.inputs["Alpha"])
    try: m.surface_render_method = "DITHERED"
    except (AttributeError, TypeError): pass
    return m


# =========================================================================== registry
def build_all():
    out = {}
    out["terrain"] = terrain(); out["cut"] = cutaway()
    out["concrete"] = concrete(); out["concrete_thin"] = concrete("M_ConcreteThin", age=1.0)
    out["ashlar"] = stone("M_StoneAshlar", "#9A8E7C", wet_line=L.SPILL_CREST + 0.12)
    out["ashlar_wet"] = stone("M_StoneAshlarWet", "#8A8070", wet_line=100.0)
    out["fieldstone"] = stone("M_FieldStone", "#8C8678"); out["mortar"] = mortar()
    out["clay"] = clay()
    out["steel"] = painted_steel(); out["iron"] = cast_iron(); out["bsteel"] = brushed_steel()
    out["bucket"] = brushed_steel("M_BucketSteel", "#C4C6C8", 0.12)
    out["copper"] = copper(); out["brass"] = brass(); out["grease"] = rubber()
    out["planks"] = wood("M_Planks", "weathered_planks", "#9A8468", 1.2)
    out["timber"] = wood("M_Timber", "medieval_wood", "#6E5440", 0.9)
    out["darktimber"] = wood("M_DarkTimber", "medieval_wood", "#3E2E22", 0.9)
    out["door"] = wood("M_Door", "weathered_brown_planks", "#7A5A3C", 0.5)
    out["stucco"] = stucco(); out["stucco2"] = stucco("M_StuccoStone", "#D6CCB8")
    out["terracotta"] = roof("M_RoofTerracotta", "clay_roof_tiles_03", "#C27A52", 0.55)
    out["slate"] = roof("M_RoofSlate", "roof_slates_02", "#6A6E74", 0.55)
    out["brick"] = wood("M_Brick", "red_brick_03", "#B07060", 0.45)
    out["cobble"] = cobble()
    out["shutterG"] = wood("M_ShutterGreen", "weathered_planks", "#5F8A6A", 0.4)
    out["shutterR"] = wood("M_ShutterRed", "weathered_planks", "#A0564A", 0.4)
    out["glass"] = window_glass(); out["interior"] = interior(); out["curtain"] = curtain()
    out["lamp"] = lamp_glow(); out["insulator"] = lamp_glow("M_Insulator", 0.0, "#9FC7B8")
    out["water"] = water_surface(); out["water_sec"] = water_section(); out["foam"] = foam(); out["spray"] = spray(); out["jet"] = jet()
    out["arrow"] = arrow_glass(); out["tri"] = tri_glass(); out["tick"] = flat_emit("M_TickCyan", "#BFF4FF", 2.4)
    out["crackglow"] = crack_glow(); out["crackweb"] = crack_web(); out["leak"] = leak(); out["pulse"] = flat_emit("M_Pulse", "#FFC24A", 30.0)
    out["cable"] = painted_steel("M_Cable", "#1E1E1E")
    return out
