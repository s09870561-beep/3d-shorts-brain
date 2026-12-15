B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

patch('cv_set.py', [
 ('''    bm = bmesh.new()
    for (ax, ay), (bx, by) in zip(RUNOFF, RUNOFF[1:]):
        a = Vector((ax, ay, tz(ax, ay))); b = Vector((bx, by, tz(bx, by))); dv = b - a
        mm = Matrix.Translation((a + b) / 2) @ Vector((dv.x, dv.y, 0)).to_track_quat("Y", "Z").to_matrix().to_4x4()
        box_bm(bm, -0.19, 0.19, -dv.length / 2 - 0.15, dv.length / 2 + 0.15, -0.13, 0.6, matrix=mm)
    return obj_from_bm("CUT_Runoff", bm, "02_Cutters", None)''',
  '''    # ONE continuous swept channel (a chain of overlapping boxes left internal walls = 'ladder rungs')
    pts = []
    for (ax, ay), (bx, by) in zip(RUNOFF, RUNOFF[1:]):
        n = max(2, int(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 / 0.25))
        for i in range(n): pts.append(Vector((ax + (bx - ax) * i / n, ay + (by - ay) * i / n, 0)))
    pts.append(Vector((RUNOFF[-1][0], RUNOFF[-1][1], 0)))
    pts.insert(0, pts[0] + (pts[0] - pts[1]).normalized() * 0.4)          # start inside the cliff foot
    bm = bmesh.new(); rings = []
    for i, p in enumerate(pts):
        d = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized(); nrm = Vector((-d.y, d.x, 0))
        zs = tz(p.x, p.y)
        rings.append([bm.verts.new(p + nrm * sx * 0.19 + Vector((0, 0, zs + dz))) for sx, dz in ((-1, -0.13), (1, -0.13), (1, 0.6), (-1, 0.6))])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(4): bm.faces.new((r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm("CUT_Runoff", bm, "02_Cutters", None)'''),
])
patch('cv_look.py', [
 ('''    kill = [f for f in bm.faces if abs(f.calc_center_median().x - S.HX) < 0.7 and f.calc_center_median().y < S.FLUE_XY.y + 0.7]''',
  '''    def near_runoff(c):
        for (ax, ay), (bx, by) in zip(S.RUNOFF, S.RUNOFF[1:]):
            a = Vector((ax, ay)); b = Vector((bx, by)); v = Vector((c.x, c.y)); t = max(0.0, min(1.0, (v - a).dot(b - a) / max((b - a).length_squared, 1e-6)))
            if (v - (a + (b - a) * t)).length < 0.5: return True
        return False
    kill = [f for f in bm.faces if (abs(f.calc_center_median().x - S.HX) < 0.7 and f.calc_center_median().y < S.FLUE_XY.y + 0.7)
            or near_runoff(f.calc_center_median())]                     # no tufts floating over the carved runoff channel'''),
])
print("ok")
