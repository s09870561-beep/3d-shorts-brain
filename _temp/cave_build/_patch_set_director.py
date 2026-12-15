B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

patch('cv_set.py', [
 # thin outside topsoil (no dark slab), rock top follows it
 ('''SNOW_T = 0.16''', '''SNOW_T = 0.16
TERR_SOIL_T = 0.18                                  # director pass: thin outside topsoil skin (a 0.4 m band read as a slab)
RUNOFF = [(-3.55, 1.42), (-4.0, 1.28), (-4.6, 1.12), (-5.3, 0.98), (-6.1, 0.84), (-7.0, 0.70)]   # exterior runoff channel'''),
 ('''        pts.append((x, tz(x, y) - SOIL_T, 0))
    z0 = tz(xf, y) - SOIL_T + 0.12; z1 = ztop(y) - SOIL_T - 0.09''',
  '''        pts.append((x, tz(x, y) - TERR_SOIL_T, 0))
    z0 = tz(xf, y) - TERR_SOIL_T + 0.12; z1 = ztop(y) - SOIL_T - 0.09'''),
 ('''        for x, z, _ in [p for p in row if p[2] == 0]:
            surf = z + SOIL_T
            a.append((x, yy_s, surf)); b.append((x, yy_s, z - 0.04 - 0.06 * abs(fbm(x * 1.7, y * 1.7, 3.0))))   # always under the rock: no lip gap
            c.append((x, yy_n, surf + snow_t(x, y) * 0.8)); d.append((x, yy_n, surf - 0.08))''',
  '''        terr = [p for p in row if p[2] == 0]; face0 = [p for p in row if p[2] == 1][0]
        for x, z, _ in terr:
            surf = z + TERR_SOIL_T
            a.append((x, yy_s, surf)); b.append((x, yy_s, z - 0.04 - 0.06 * abs(fbm(x * 1.7, y * 1.7, 3.0))))   # always under the rock: no lip gap
            c.append((x, yy_n, surf + snow_t(x, y) * 0.8)); d.append((x, yy_n, surf - 0.08))
        # run the soil INTO the cliff foot (end face buried in rock): no dark wedge between ground and cliff
        xe, ze = terr[-1][0], terr[-1][1] + TERR_SOIL_T
        for dx in (0.25, 0.55):
            a.append((xe + dx, yy_s, ze)); b.append((xe + dx, yy_s, face0[1] - 0.08))
            c.append((xe + dx, yy_n, ze - 0.05)); d.append((xe + dx, yy_n, ze - 0.12))'''),
 # mouth: lower, thicker roof at the cliff corner (no ragged sliver / sky leak)
 ('''    return Vector((mid.x + 0.30 * nrm.x, mid.y + 0.30 * nrm.y - 0.15, 1.0)), (1.35, L / 2 + 0.30, 1.35), ang''',
  '''    return Vector((mid.x + 0.30 * nrm.x, mid.y + 0.30 * nrm.y - 0.15, 0.95)), (1.35, L / 2 + 0.30, 1.15), ang   # roof ~2.1 m'''),
 # flush oak door: centred in the wall, full height, full-depth jambs
 ('''    H = Vector((0.04, DOOR_S[0], 0.0))
    bm = bmesh.new(); nb = 6; dw = (DOOR_S[1] - DOOR_S[0] - 0.04) / nb
    for i in range(nb):
        s_ = DOOR_S[0] + 0.02 + i * dw
        box_bm(bm, 0.02, 0.075, s_ + 0.003, s_ + dw - 0.003, 0.02, DOOR_H - 0.02)
    for zz in (0.32, 1.0, 1.66):
        box_bm(bm, 0.075, 0.105, DOOR_S[0] + 0.07, DOOR_S[1] - 0.07, zz, zz + 0.13)''',
  '''    H = Vector((0.0, DOOR_S[0], 0.0))                  # hinge on the wall's centre plane: leaf closes FLUSH in the wall
    bm = bmesh.new(); nb = 6; dw = (DOOR_S[1] - DOOR_S[0] - 0.01) / nb
    for i in range(nb):
        s_ = DOOR_S[0] + 0.005 + i * dw
        box_bm(bm, -0.045, 0.045, s_ + 0.002, s_ + dw - 0.002, 0.005, DOOR_H - 0.005)
    for zz in (0.32, 1.0, 1.66):
        box_bm(bm, 0.045, 0.07, DOOR_S[0] + 0.07, DOOR_S[1] - 0.07, zz, zz + 0.13)'''),
 ('''    for zz in (0.36, 1.04, 1.70):
        box_bm(bm, 0.105, 0.118, DOOR_S[0] + 0.05, DOOR_S[0] + 0.55, zz, zz + 0.05)
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.045, radius2=0.045, depth=0.03,
                          matrix=Matrix.Translation((0.13, DOOR_S[1] - 0.16, 1.02)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))''',
  '''    for zz in (0.36, 1.04, 1.70):
        box_bm(bm, -0.058, -0.045, DOOR_S[0] + 0.05, DOOR_S[0] + 0.55, zz, zz + 0.05)      # strap hinges on the OUTER face
    bmesh.ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.045, radius2=0.045, depth=0.03,
                          matrix=Matrix.Translation((0.085, DOOR_S[1] - 0.16, 1.02)) @ Matrix.Rotation(math.pi / 2, 4, "Y"))'''),
 ('''    for s0, s1 in ((DOOR_S[0] - 0.06, DOOR_S[0] + 0.02), (DOOR_S[1] - 0.02, DOOR_S[1] + 0.06)):
        box_bm(bm, -0.05, 0.12, s0, s1, 0.0, DOOR_H + 0.02)''',
  '''    for s0, s1 in ((DOOR_S[0] - 0.07, DOOR_S[0]), (DOOR_S[1], DOOR_S[1] + 0.07)):
        box_bm(bm, -WALL_T / 2 - 0.005, WALL_T / 2 + 0.005, s0, s1, 0.0, DOOR_H)  # full-depth jambs (5 mm proud: no z-fight)'''),
])
# rock plugs for the carved shelf bays + exterior runoff channel cutter
s = open(B + 'cv_set.py', encoding='utf-8').read()
s += '''


def niche_plugs(mat):
    """Rock plugs exactly filling each carved shelf bay (same noise as the cutters) so the bays can be CARVED OPEN
    smoothly (plug depth scales to 0 toward the back) instead of popping in with the mesh-stage swap."""
    out = []
    for k, (x, z, w) in enumerate(NICHES):
        bm = bmesh.new(); yb = back_wall_y(x, z + 0.2)
        box_bm(bm, x - w / 2, x + w / 2, yb - 0.03, yb + 0.42, z, z + NICHE_H)
        for v in bm.verts: v.co += Vector((0.015 * noise.noise(v.co * 3), 0, 0.01 * noise.noise(v.co * 3 + Vector((3, 3, 3)))))
        lay = bm.verts.layers.float.new("interior")
        for v in bm.verts: v[lay] = 1.0
        bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((0, -(yb + 0.42), 0)))
        o = obj_from_bm(f"NICHE_Plug_{k+1}", bm, "03_Build", mat); o.location = (0, yb + 0.42, 0)   # origin on the back face
        out.append(o)
    return out


def runoff_cutter():
    """Carved damp-earth channel for the water leaving the mouth (cut into the outside topsoil skin)."""
    bm = bmesh.new()
    for (ax, ay), (bx, by) in zip(RUNOFF, RUNOFF[1:]):
        a = Vector((ax, ay, tz(ax, ay))); b = Vector((bx, by, tz(bx, by))); dv = b - a
        mm = Matrix.Translation((a + b) / 2) @ Vector((dv.x, dv.y, 0)).to_track_quat("Y", "Z").to_matrix().to_4x4()
        box_bm(bm, -0.19, 0.19, -dv.length / 2 - 0.15, dv.length / 2 + 0.15, -0.13, 0.6, matrix=mm)
    return obj_from_bm("CUT_Runoff", bm, "02_Cutters", None)
'''
open(B + 'cv_set.py', 'w', encoding='utf-8').write(s)

patch('cv_build.py', [
 ('''cut = S.build_cutters(M["rock"])''',
  '''ro = S.runoff_cutter(); ro.hide_render = True
C.apply_boolean(bpy.data.objects["SOIL_Terrain"], [ro], use_self=True); log("runoff channel carved")
cut = S.build_cutters(M["rock"])'''),
 ('''S.build_kettle(M["iron"]); log("structures")''', '''S.build_kettle(M["iron"]); S.niche_plugs(M["rock"]); log("structures")'''),
])
print("ok")
