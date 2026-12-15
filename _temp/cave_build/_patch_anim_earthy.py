p = r'D:/3d shorts/_temp/cave_build/cv_anim.py'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, a[:90]; s = s.replace(a, b)

# --- materials rebuilt each run
rep('''for m_ in [m for m in bpy.data.materials if m.name in ("M_OVL_Peach", "M_Water", "M_DustPuff", "M_Steam") or m.name.startswith("M_Arrow_")]:''',
    '''for m_ in [m for m in bpy.data.materials if m.name in ("M_OVL_Peach", "M_Water", "M_DustPuff", "M_Steam", "M_Ripple", "M_Wind") or m.name.startswith(("M_Arrow_", "M_DustPuff"))]:''')
# --- glossy dark reflective water
rep('''    b.inputs["Base Color"].default_value = (0.03, 0.045, 0.06, 1); b.inputs["Roughness"].default_value = 0.03
    b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = 0.7
    b.inputs["Emission Color"].default_value = (0.10, 0.30, 0.60, 1); b.inputs["Emission Strength"].default_value = 0.08''',
'''    b.inputs["Base Color"].default_value = (0.012, 0.016, 0.018, 1); b.inputs["Roughness"].default_value = 0.015
    b.inputs["IOR"].default_value = 1.33; b.inputs["Specular IOR Level"].default_value = 1.0     # dark glossy reflective water
    b.inputs["Coat Weight"].default_value = 0.6; b.inputs["Coat Roughness"].default_value = 0.02''')
# --- dust puffs: warm earthy colour per call (shared materials per colour)
rep('''def puff_mat():
    m = bpy.data.materials.get("M_DustPuff")
    if m: return m
    m = bpy.data.materials.new("M_DustPuff"); m.use_nodes = True; nt = m.node_tree''',
'''def puff_mat(col=(0.50, 0.42, 0.33)):
    nm = "M_DustPuff_%02d%02d%02d" % tuple(int(c * 99) for c in col)
    m = bpy.data.materials.get(nm)
    if m: return m
    m = bpy.data.materials.new(nm); m.use_nodes = True; nt = m.node_tree''')
rep('''    pv = g.n("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (0.62, 0.58, 0.52, 1); pv.inputs["Anisotropy"].default_value = 0.25''',
    '''    pv = g.n("ShaderNodeVolumePrincipled"); pv.inputs["Color"].default_value = (*col, 1); pv.inputs["Anisotropy"].default_value = 0.25''')
rep('''def puff(f0, loc, s0=0.5, s1=1.6, dur=26, peak=1.0, name=None):''', '''def puff(f0, loc, s0=0.5, s1=1.6, dur=26, peak=1.0, name=None, col=(0.50, 0.42, 0.33)):''')
rep('''    o = mesh_obj(name or f"FXA_Puff_{len(PUFFS):02d}", bm, puff_mat()); o.visible_shadow = False''',
    '''    o = mesh_obj(name or f"FXA_Puff_{len(PUFFS):02d}", bm, puff_mat(col)); o.visible_shadow = False''')

# --- snow blankets OFF for the whole show (frost/squall are keyed scene properties instead)
rep('''for n in ("SOIL_Plateau", "SNOW_Plateau"):
    vis(O(f"BAKE_{n}_base"), [(1, 1174)]); vis(O(f"BAKE_{n}_flue"), [(1175, N)])''',
'''vis(O("BAKE_SOIL_Plateau_base"), [(1, 1174)]); vis(O("BAKE_SOIL_Plateau_flue"), [(1175, N)])
for n in ("BAKE_SNOW_Plateau_base", "BAKE_SNOW_Plateau_flue", "SNOW_Terrain"): vis(O(n), [])       # no white blankets
for kk, ff in (("frost", ((1, 0.0), (1704, 0.0), (1762, 0.75))), ("squall", ((1, 0.0), (1700, 0.0), (1714, 1.0)))):
    for f_, v_ in ff: K(sc, f'["{kk}"]', f_, v_)''')

# --- masonry: grow course-by-course from the ground (no detached falling block)
rep('''def place(o, f_land, off=(0, 0, 0.30), dur=5, settle=0.008):''',
'''def grow(o, f_land, dur=4):
    """build-on from the ground: z-scale 0.04 -> 1.02 -> 1 with the bottom face pinned (affine keys, same easing)."""
    b = o.location.copy(); lo = min((o.matrix_world @ Vector(c)).z for c in o.bound_box); hz = b.z - lo
    for f, sz in ((f_land - dur, 0.04), (f_land, 1.02), (f_land + 2, 1.0)):
        Kvec(o, "scale", f, (1.0, 1.0, sz)); Kvec(o, "location", f, (b.x, b.y, lo + hz * sz))
    for p in [o] + list(o.children): vis(p, [(f_land - dur, N)])


def place(o, f_land, off=(0, 0, 0.30), dur=5, settle=0.008):''')
rep('''        k = int(o.name[6:]); place(o, COURSE.get(k, 778 + 4 * (k - 9)), off=(0, 0, 0.28), dur=5)
place(O("WALL_Lintel_Sill"), 735, dur=4); place(O("WALL_Lintel_Win"), 761, dur=4); place(O("WALL_Lintel_Door"), 769, dur=4)
place(O("DOOR_Frame"), 744, off=(0, 0, 0.4), dur=5)''',
'''        k = int(o.name[6:]); grow(o, COURSE.get(k, 778 + 4 * (k - 9)), dur=4)
grow(O("WALL_Lintel_Sill"), 735, dur=3); grow(O("WALL_Lintel_Win"), 761, dur=3); grow(O("WALL_Lintel_Door"), 769, dur=3)
grow(O("DOOR_Frame"), 744, dur=4)''')
# --- door: explicit closed clamp after the latch
rep('''Kvec(door, "rotation_euler", 793, (r0.x, r0.y, r0.z))''',
'''Kvec(door, "rotation_euler", 793, (r0.x, r0.y, r0.z))
Kvec(door, "rotation_euler", 795, (r0.x, r0.y, r0.z), interp="CONSTANT"); Kvec(door, "rotation_euler", N, (r0.x, r0.y, r0.z), interp="CONSTANT")''')

# --- wind: no white dashes; translucent icy-blue arrows + streaming ribbons through the mouth, cut at the seal
rep('''vis(O("FX_WindStreaks"), [(636, 811)])''',
'''vis(O("FX_WindStreaks"), [])
def alpha_glow(name, col, strength, alpha):
    m = bpy.data.materials.get(name)
    if m: return m
    m, nt, b = C.new_mat(name); g = C.NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (*col, 1); em.inputs["Strength"].default_value = strength
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader"); mx.inputs[0].default_value = alpha
    g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2]); nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
    return m
wind_a = alpha_glow("M_Arrow_Wind", (0.30, 0.62, 1.0), 2.4, 0.78)
wind_r = alpha_glow("M_Wind", (0.55, 0.78, 1.0), 1.4, 0.45)
WPATHS = []
for j, (yb, zb) in enumerate(((0.75, 0.7), (1.35, 1.25), (1.9, 1.8), (1.1, 2.2), (2.2, 0.9))):
    WPATHS.append([(-6.6, yb - 0.45, zb + 0.25), (-4.8, yb - 0.15, zb + 0.08), (-3.2, yb, zb), (-1.7, yb + 0.25, zb - 0.08),
                   (-0.2, yb + 0.6, zb - 0.12), (1.0, yb + 1.05, zb - 0.02)])
SEAL = 811
for j, pts in enumerate(WPATHS):
    st_ = [f for f in range(638 + 3 * j, 800, 11)]
    arr = arrows_along(f"Wind{j}", pts, wind_a, st_, 24, size=1.15)
    for a_, f0 in zip(arr, st_): vis(a_, [(f0, min(f0 + 24, SEAL))])     # hard cut the instant the wall seals
    for k in range(3):                                                 # wispy ribbon streaks riding the same airflow
        wav = [(x, y, z + 0.05 * math.sin(i * 1.7 + k)) for i, (x, y, z) in enumerate(pts)]
        rb = tube_curve(f"FXA_WindRibbon_{j}_{k}", wav, wind_r, radius=0.010)
        rb.data.bevel_factor_mapping_start = "SPLINE"; rb.data.bevel_factor_mapping_end = "SPLINE"
        ph = 640 + 7 * k + 2 * j
        K(rb.data, "bevel_factor_end", ph, 0.0, interp="LINEAR"); K(rb.data, "bevel_factor_end", ph + 22, 1.0, interp="LINEAR")
        K(rb.data, "bevel_factor_start", ph + 8, 0.0, interp="LINEAR"); K(rb.data, "bevel_factor_start", ph + 30, 1.0, interp="LINEAR")
        for fc in fcurves(rb.data): fc.modifiers.new("CYCLES")
        vis(rb, [(ph, SEAL)])''')

# --- groundwater: drips into a dark glossy puddle with expanding ripple rings
rep('''vis(pud, [(397, 548)])''',
'''vis(pud, [(397, 548)])
rip_m = bpy.data.materials.get("M_Ripple")
if rip_m is None:
    rip_m, nt_, b_ = C.new_mat("M_Ripple"); g_ = C.NB(nt_); out_ = next(n for n in nt_.nodes if n.type == "OUTPUT_MATERIAL")
    at_ = g_.n("ShaderNodeAttribute", attribute_type="OBJECT", attribute_name="fade")
    em_ = g_.n("ShaderNodeEmission"); em_.inputs["Color"].default_value = (0.55, 0.65, 0.72, 1); em_.inputs["Strength"].default_value = 0.9
    tr_ = g_.n("ShaderNodeBsdfTransparent"); mx_ = g_.n("ShaderNodeMixShader")
    g_.l(at_.outputs["Fac"], mx_.inputs[0]); g_.l(tr_.outputs[0], mx_.inputs[1]); g_.l(em_.outputs[0], mx_.inputs[2])
    nt_.nodes.remove(b_); g_.l(mx_.outputs[0], out_.inputs[0])
    try: rip_m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
rd = random.Random(55)
for i, fhit in enumerate(range(410, 522, 14)):
    px, py = -0.75 + rd.uniform(-0.45, 0.45), 2.75 + rd.uniform(-0.3, 0.3)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.016)
    dr = mesh_obj(f"FXA_Drip_{i:02d}", bm, water_mat()); dr.scale = (1, 1, 1.8); dr.visible_shadow = False
    ztop_ = 2.75; nf_ = int(math.sqrt(2 * (ztop_ - 0.02) / 9.81) * 30)
    for k in range(nf_ + 1):
        t = k / 30.0; Kvec(dr, "location", fhit - nf_ + k, (px, py, max(0.02, ztop_ - 0.5 * 9.81 * t * t)), interp="LINEAR")
    vis(dr, [(fhit - nf_, fhit)])
    for rr_, dl in ((0, 0), (1, 4)):
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=False, segments=32, radius=1.0)
        rg_ = mesh_obj(f"FXA_Ripple_{i:02d}_{rr_}", bm, rip_m); rg_.visible_shadow = False
        sol = rg_.modifiers.new("w", "SOLIDIFY"); sol.thickness = 0.02
        rg_.location = (px, py, 0.012); rg_["fade"] = 0.0
        Kvec(rg_, "scale", fhit + dl, (0.02, 0.02, 1)); Kvec(rg_, "scale", fhit + dl + 22, (0.42, 0.42, 1), easing="EASE_OUT")
        K(rg_, '["fade"]', fhit + dl, 0.85); K(rg_, '["fade"]', fhit + dl + 22, 0.0)
        vis(rg_, [(fhit + dl, fhit + dl + 22)])''')

# --- CO: eerie smoky olive-grey, concentrated in the UPPER HALF of the sealed room
rep('''Kco(1, 0.0, 2.85, 3.0); Kco(931, 0.0, 2.85, 3.0); Kco(944, 0.55, 2.55, 2.95); Kco(1010, 0.75, 1.40, 2.45)''',
    '''Kco(1, 0.0, 2.85, 3.0); Kco(931, 0.0, 2.85, 3.0); Kco(944, 0.6, 2.6, 2.95); Kco(1010, 0.85, 1.95, 2.6)''')
rep('''Kco(1090, 0.95, 0.30, 1.10); Kco(1101, 0.95, 0.28, 1.08); Kco(1180, 0.85, 0.45, 1.30); Kco(1240, 0.70, 0.70, 1.60); Kco(1290, 0.35, 1.9, 2.7); Kco(1320, 0.0, 2.85, 3.0)''',
    '''Kco(1090, 1.0, 1.45, 2.0); Kco(1101, 1.0, 1.45, 2.0); Kco(1180, 0.9, 1.6, 2.2); Kco(1240, 0.75, 1.9, 2.5); Kco(1290, 0.35, 2.5, 2.9); Kco(1320, 0.0, 2.85, 3.0)''')
rep('''pvc.inputs["Color"].default_value = (0.30, 0.27, 0.23, 1); pvc.inputs["Absorption Color"].default_value = (0.32, 0.27, 0.20, 1)''',
    '''pvc.inputs["Color"].default_value = (0.22, 0.24, 0.15, 1); pvc.inputs["Absorption Color"].default_value = (0.30, 0.33, 0.18, 1)''')
# --- earthy rock-dust eruption at breakthrough; cyan intake arrows
rep('''puff(1175, (S.HX, 1.2, S.ZTOP0 + 0.55), 0.5, 2.4, 34, peak=1.3)''', '''puff(1175, (S.HX, 1.2, S.ZTOP0 + 0.55), 0.5, 2.4, 34, peak=1.4, col=(0.32, 0.21, 0.12))   # earthy rock dust''')
rep('''arrows_along("Intake", ipts, blue, [1246, 1253, 1260, 1267, 1274, 1281, 1288, 1295], 20, size=0.8)''',
    '''cyan = glow_mat("M_Arrow_Cyan", (0.107, 0.672, 1.0), 3.0)                      # #5CD6FF
arrows_along("Intake", ipts, cyan, [1240, 1247, 1254, 1261, 1268, 1275, 1282, 1289, 1296], 20, size=1.1)''')
# --- thermal arrows: bold icy-blue bounce + amber-orange radiate
rep('''icy = glow_mat("M_Arrow_Cold", (0.40, 0.72, 1.0), 2.0)
amber = glow_mat("M_Arrow_Heat", (1.0, 0.42, 0.10), 1.5)''',
'''icy = glow_mat("M_Arrow_Cold", (0.138, 0.565, 1.0), 3.0)                         # #68C6FF
amber = glow_mat("M_Arrow_Heat", (1.0, 0.392, 0.073), 3.0)                       # #FFA84C''')
rep('''    arrows_along(f"Cold{j}", CP.cold_path(hx), icy, [1340 + j * 5, 1374 + j * 5, 1408 + j * 5, 1442 + j * 5], 30, size=1.1)''',
    '''    arrows_along(f"Cold{j}", CP.cold_path(hx), icy, [1340 + j * 5, 1374 + j * 5, 1408 + j * 5, 1442 + j * 5], 30, size=1.4)''')
rep('''amber, [1348 + j * 2, 1396 + j * 2, 1430 + j * 2, 1464 + j * 2], 20, size=1.0)''', '''amber, [1348 + j * 2, 1396 + j * 2, 1430 + j * 2, 1464 + j * 2], 20, size=1.35)''')
# --- S10 squall: sleet thin f1-1700, thick white squall from S10
rep('''for f, v in ((1, 0.75), (1704, 0.75), (1752, 1.0), (1940, 1.0), (N, 0.75)): K(bz, f'modifiers["blizzard"].properties.inputs.{ds}.value', f, v)''',
    '''for f, v in ((1, 0.45), (1702, 0.45), (1740, 1.0), (N, 1.0)): K(bz, f'modifiers["blizzard"].properties.inputs.{ds}.value', f, v)''')
rep('''for f, v in ((1, 1.0), (1704, 1.0), (1752, 1.8), (1940, 1.8), (N, 1.0)): K(BV, 'nodes["DENSITY_SCALE"].outputs[0].default_value', f, v)''',
    '''for f, v in ((1, 0.45), (1702, 0.45), (1745, 1.8), (N, 1.8)): K(BV, 'nodes["DENSITY_SCALE"].outputs[0].default_value', f, v)''')
# --- steam: unmistakable soft curling wisps from the spout, f1790 -> end
rep('''    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.78, 0.76, 0.72, 1); em.inputs["Strength"].default_value = 0.7''',
    '''    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.80, 0.74, 0.64, 1); em.inputs["Strength"].default_value = 1.5''')
rep('''    g.l(g.math("MULTIPLY", a_, 0.55), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])''',
    '''    g.l(g.math("MULTIPLY", a_, 0.9), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])''')
rep('''for k in range(3):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(v) for v in ((-0.07, 0, 0), (0.07, 0, 0), (0.09, 0, 0.36), (-0.09, 0, 0.36))]''',
'''for k in range(5):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(v) for v in ((-0.09, 0, 0), (0.09, 0, 0), (0.14, 0, 0.55), (-0.14, 0, 0.55))]''')
rep('''    st.rotation_euler = (0, 0, math.radians(-6 + 8 * k))
    ph = 1745 + k * 12
    for f, z, s, a in ((ph, 0.0, 0.8, 0.0), (ph + 8, 0.06, 1.0, 1.0), (ph + 26, 0.22, 1.35, 0.8), (ph + 36, 0.30, 1.6, 0.0)):
        Kvec(st, "location", f, spout + Vector((-0.02 * k, 0, z)), interp="LINEAR"); Kvec(st, "scale", f, (s, s, s), interp="LINEAR")
        K(st, '["fade"]', f, a, interp="LINEAR")
    for fc in fcurves(st):
        if fc.data_path in ("location", "scale", '["fade"]'): fc.modifiers.new("CYCLES")''',
'''    ph = 1790 + k * 8
    for f, z, s, a, rz in ((ph, 0.0, 0.7, 0.0, -10), (ph + 8, 0.05, 0.95, 1.0, 0), (ph + 24, 0.20, 1.3, 0.85, 12), (ph + 40, 0.36, 1.7, 0.0, 24)):
        Kvec(st, "location", f, spout + Vector((-0.03 * k + 0.04 * math.sin(f * 0.2), 0, z)), interp="LINEAR"); Kvec(st, "scale", f, (s, s, s), interp="LINEAR")
        Kvec(st, "rotation_euler", f, (0, math.radians(rz * 0.6), math.radians(-12 + 6 * k + rz)), interp="LINEAR")   # soft curl
        K(st, '["fade"]', f, a, interp="LINEAR")
    for fc in fcurves(st):
        if fc.data_path in ("location", "scale", "rotation_euler", '["fade"]'): fc.modifiers.new("CYCLES")''')
# --- moody overcast -> night: world + key light dim after the hearth ignites
rep('''for f, e in ((1, 55.0), (790, 55.0), (813, 0.0)): Kl("AREA_Mouth_Cool", f, e)''',
'''WN = sc.world.node_tree
for f, v in ((1, 0.0), (836, 0.0), (900, 1.0)): K(WN, 'nodes["NIGHT_FAC"].outputs[0].default_value', f, v)
for f, v in ((1, 0.20), (836, 0.20), (900, 0.06)): K(WN, 'nodes["ENV_LIGHT"].inputs[1].default_value', f, v)
for f, e in ((1, 2.2), (836, 2.2), (900, 0.45)): Kl("SUN_Key", f, e)
for f, e in ((1, 0.9), (836, 0.9), (900, 0.35)): Kl("SUN_Rim_Cool", f, e)
for f, e in ((1, 55.0), (790, 55.0), (813, 0.0)): Kl("AREA_Mouth_Cool", f, e)''')
open(p, 'w', encoding='utf-8').write(s); print("ok")
