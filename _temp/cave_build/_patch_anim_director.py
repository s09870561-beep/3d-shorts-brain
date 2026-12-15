B = 'D:/3d shorts/_temp/cave_build/'
p = B + 'cv_anim.py'; s = open(p, encoding='utf-8').read()
def rep(a, b):
    global s
    assert a in s, a[:90]; s = s.replace(a, b)
def cut(a_marker, b_marker, new):
    global s
    a = s.index(a_marker); b = s.index(b_marker)
    s = s[:a] + new + s[b:]

# 1. shelves carved open under the C7 work (plugs retreat), not popped in at S10
rep('("M_flue", 1175), ("N_cozy", 1697)]', '("M_flue", 1175), ("N_cozy", 1578)]')
# 2. wind: open-mouth airflow (clear of the arch piers) until the wall rises, then squeezing through the door /
#    window gaps; EVERY arrow and ribbon gone by f788 (door latches 783-791) - nothing ever crosses the door or arch
cut('WPATHS = []', 'COURSE = {0: 719',
'''Mw_, Lw_ = S.wall_matrix(); R3 = Mw_.to_3x3(); n_out = -(R3 @ Vector((1, 0, 0))).normalized()
def wall_pt(t_, s_, z_): return Mw_ @ Vector((t_, s_, z_))
WIND_END = 788
def wind_flow(tag, pts, spawns, travel, end_frame, ribbons=2):
    arr = arrows_along(tag, pts, wind_a, spawns, travel, size=1.15)
    for a_, f0 in zip(arr, spawns): vis(a_, [(f0, min(f0 + travel, end_frame))])
    for k in range(ribbons):
        wav = [(x, y, z + 0.05 * math.sin(i * 1.7 + k)) for i, (x, y, z) in enumerate(pts)]
        rb = tube_curve(f"FXA_WindRibbon_{tag}_{k}", wav, wind_r, radius=0.010)
        rb.data.bevel_factor_mapping_start = "SPLINE"; rb.data.bevel_factor_mapping_end = "SPLINE"
        ph = spawns[0] + 7 * k
        K(rb.data, "bevel_factor_end", ph, 0.0, interp="LINEAR"); K(rb.data, "bevel_factor_end", ph + 20, 1.0, interp="LINEAR")
        K(rb.data, "bevel_factor_start", ph + 8, 0.0, interp="LINEAR"); K(rb.data, "bevel_factor_start", ph + 28, 1.0, interp="LINEAR")
        for fc in fcurves(rb.data): fc.modifiers.new("CYCLES")
        vis(rb, [(ph, end_frame - 2)])
# phase A (636-716): through the open mouth, y >= 1.45 so the paths clear the front arch's left pier (y 0.73-1.17)
for j, (yb, zb) in enumerate(((1.5, 0.8), (1.95, 1.35), (2.35, 0.95), (1.75, 1.85))):
    pts = [(-4.6, yb - 0.2, zb + 0.12), (-3.6, yb - 0.05, zb + 0.04), (-2.6, yb + 0.08, zb), (-1.6, yb + 0.25, zb - 0.06), (-0.7, yb + 0.45, zb - 0.1)]
    wind_flow(f"WindA{j}", pts, list(range(638 + 3 * j, 699, 10)), 18, 716)
# phase B (719-788): only the door and window gaps are left open -> wind squeezes through them, then cuts off
for tag, (sm_, zm_), last in (("Door", ((DS := S.DOOR_S)[0] + DS[1]) / 2, 1.05), 765), ("Win", ((S.WIN_S[0] + S.WIN_S[1]) / 2, (S.WIN_Z[0] + S.WIN_Z[1]) / 2), 768)):
    pass
for tag, (sm_, zm_, last) in (("Door", ((S.DOOR_S[0] + S.DOOR_S[1]) / 2, 1.05, 762)), ("Win", ((S.WIN_S[0] + S.WIN_S[1]) / 2, (S.WIN_Z[0] + S.WIN_Z[1]) / 2, 768))):
    c_ = wall_pt(0.0, sm_, zm_)
    pts = [tuple(c_ + n_out * 2.4 + Vector((0, 0, 0.15))), tuple(c_ + n_out * 1.1 + Vector((0, 0, 0.04))), tuple(c_),
           tuple(c_ - n_out * 1.0 - Vector((0, 0, 0.05))), tuple(c_ - n_out * 1.9 - Vector((0, 0, 0.08)))]
    wind_flow(f"Wind{tag}", pts, list(range(721, last, 9)), 18, WIND_END if tag == "Win" else 781, ribbons=1)
''')
s = s.replace('''for tag, (sm_, zm_), last in (("Door", ((DS := S.DOOR_S)[0] + DS[1]) / 2, 1.05), 765), ("Win", ((S.WIN_S[0] + S.WIN_S[1]) / 2, (S.WIN_Z[0] + S.WIN_Z[1]) / 2), 768)):
    pass
''', '')
# 3. exterior runoff: water lies IN the carved damp-earth channel (not a tube on the grass)
rep('''for x, y in ((-3.0, 1.62), (-3.55, 1.42), (-4.0, 1.28), (-4.6, 1.12), (-5.3, 0.98), (-6.1, 0.84)):
    zz = -0.2 if x > S.xc(y) - 0.35 else S.tz(x, y) + 0.05
    wpts.append(Vector((x, y, zz)))''',
'''wpts.append(Vector((-3.0, 1.62, -0.20)))
for x, y in S.RUNOFF:
    zz = -0.22 if x > S.xc(y) - 0.35 else S.tz(x, y) - 0.10     # channel bed (cut 0.13 into the topsoil)
    wpts.append(Vector((x, y, zz)))''')
# 4. peach CHIMNEY FLUE rails clamped to the carved bore (stop at the cliff-top ground on the section)
rep('''pk = TS["peach_terms"][2]; z_lo = 2.93; z_hi = cap_top + 0.05''', '''pk = TS["peach_terms"][2]; z_lo = 2.93; z_hi = S.ZTOP0 - 0.04          # never into the sky''')
# 5. shelf bays carved open (plugs retreat into the wall), props ease in before the plaster; kettle grows off the crane hook
rep('''puff(1697, (S.SHELF_X, S.back_wall_y(S.SHELF_X, 1.3) - 0.3, 1.3), 0.4, 1.4, 20)''',
'''puff(1578, (S.SHELF_X, S.back_wall_y(S.SHELF_X, 1.3) - 0.3, 1.3), 0.35, 1.2, 18)
for pl_ in [o for o in bpy.data.objects if o.name.startswith("NICHE_Plug_")]:
    vis(pl_, [(1578, 1593)]); Kvec(pl_, "scale", 1578, (1, 1, 1), easing="EASE_IN_OUT"); Kvec(pl_, "scale", 1592, (1, 0.02, 1))''')
rep('''    f = 1700 + i; s0 = tuple(o.scale)''', '''    f = 1594 + i; s0 = tuple(o.scale)''')
rep('''ket = O("PROP_Kettle"); kl = ket.location.copy(); vis(ket, [(1712, N)])
Kvec(ket, "location", 1712, kl + Vector((0, 0, 0.5))); Kvec(ket, "location", 1719, kl + Vector((0, 0, -0.01))); Kvec(ket, "location", 1722, kl)''',
'''ket = O("PROP_Kettle"); set_origin(ket, (S.HX, S.HY + 0.115, 1.02)); vis(ket, [(1712, N)])     # pivot = crane hook
Kvec(ket, "scale", 1712, (0.02, 0.02, 0.02), easing="EASE_OUT"); Kvec(ket, "scale", 1724, (1.0, 1.0, 1.0))''')
# 6. steam: delicate translucent wisps born AT the spout tip, curling up into the hearth opening (no mantel puff)
rep('''spout = Vector((S.HX - 0.25, S.HY + 0.115, 0.70))
for k in range(5):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(v) for v in ((-0.08, 0, 0), (0.08, 0, 0), (0.17, 0, 0.75), (-0.17, 0, 0.75))]''',
'''spout = Vector((S.HX - 0.26, S.HY + 0.115, 0.715))                      # spout tip of the hanging kettle
for k in range(6):
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(v) for v in ((-0.02, 0, 0), (0.02, 0, 0), (0.06, 0, 0.26), (-0.06, 0, 0.26))]''')
rep('''    ph = 1790 + k * 8
    for f, z, s, a, rz in ((ph, 0.0, 0.7, 0.0, -10), (ph + 6, 0.06, 0.95, 1.0, 0), (ph + 26, 0.38, 1.3, 0.9, 12), (ph + 40, 0.62, 1.7, 0.0, 24)):
        Kvec(st, "location", f, spout + Vector((-0.03 * k + 0.04 * math.sin(f * 0.2), 0, z)), interp="LINEAR"); Kvec(st, "scale", f, (s, s, s), interp="LINEAR")''',
'''    ph = 1790 + k * 6
    for f, z, s, a, rz in ((ph, 0.0, 0.6, 0.0, -10), (ph + 5, 0.03, 0.85, 1.0, 0), (ph + 22, 0.16, 1.15, 0.8, 14), (ph + 36, 0.30, 1.5, 0.0, 26)):
        Kvec(st, "location", f, spout + Vector((-0.04 * z / 0.3 + 0.025 * math.sin(f * 0.25 + k), 0, z)), interp="LINEAR"); Kvec(st, "scale", f, (s, s, s), interp="LINEAR")''')
rep('''    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.80, 0.78, 0.74, 1); em.inputs["Strength"].default_value = 2.6''',
    '''    em = g.n("ShaderNodeEmission"); em.inputs["Color"].default_value = (0.80, 0.78, 0.74, 1); em.inputs["Strength"].default_value = 1.8''')
rep('''    g.l(g.math("MULTIPLY", a_, 0.9), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])''',
    '''    g.l(g.math("MULTIPLY", a_, 0.7), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])''')
# 7. lighting: bright overcast daylight f1-1700, gentle LIT cool storm-dusk for S10-S12 (never night)
rep('''for f, v in ((1, 0.0), (836, 0.0), (900, 1.0)): K(WN, 'nodes["NIGHT_FAC"].outputs[0].default_value', f, v)
for f, v in ((1, 0.20), (836, 0.20), (900, 0.06)): K(WN, 'nodes["ENV_LIGHT"].inputs[1].default_value', f, v)
for f, e in ((1, 2.2), (836, 2.2), (900, 0.45)): Kl("SUN_Key", f, e)
for f, e in ((1, 0.9), (836, 0.9), (900, 0.35)): Kl("SUN_Rim_Cool", f, e)''',
'''for f, v in ((1, 0.0), (1700, 0.0), (1760, 1.0)): K(WN, 'nodes["NIGHT_FAC"].outputs[0].default_value', f, v)
for f, v in ((1, 0.32), (1700, 0.32), (1760, 0.26)): K(WN, 'nodes["ENV_LIGHT"].inputs[1].default_value', f, v)
for f, e in ((1, 3.8), (1700, 3.8), (1760, 2.6)): Kl("SUN_Key", f, e)
for f, e in ((1, 1.1), (1700, 1.1), (1760, 0.9)): Kl("SUN_Rim_Cool", f, e)''')
open(p, 'w', encoding='utf-8').write(s); print("ok")
