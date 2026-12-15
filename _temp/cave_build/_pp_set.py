B = 'D:/3d shorts/_temp/cave_build/'
def patch(fn, pairs):
    s = open(B + fn, encoding='utf-8').read()
    for a, b in pairs:
        assert a in s, (fn, a[:90]); s = s.replace(a, b)
    open(B + fn, 'w', encoding='utf-8').write(s)

patch('cv_set.py', [
 # 1. runoff: shallow rounded muddy groove flush with the slope (was a 0.38 m vertical-walled box)
 ('''        n = max(2, int(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 / 0.25))''',
  '''        n = max(2, int(((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5 / 0.12))'''),
 ('''        rings.append([bm.verts.new(p + nrm * sx * 0.19 + Vector((0, 0, zs + dz))) for sx, dz in ((-1, -0.13), (1, -0.13), (1, 0.6), (-1, 0.6))])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(4): bm.faces.new((r0[i], r0[(i + 1) % 4], r1[(i + 1) % 4], r1[i]))''',
  '''        # rounded shallow groove: soft lips at ground level, 6.5 cm deep, ~0.36 m wide (no vertical box walls)
        prof = [(-0.30, 0.6), (-0.21, 0.012), (-0.15, -0.030), (-0.08, -0.058), (0.0, -0.065),
                (0.08, -0.058), (0.15, -0.030), (0.21, 0.012), (0.30, 0.6)]
        rings.append([bm.verts.new(p + nrm * sx + Vector((0, 0, zs + dz))) for sx, dz in prof])
    nr = len(rings[0])
    for r0, r1 in zip(rings, rings[1:]):
        for i in range(nr): bm.faces.new((r0[i], r0[(i + 1) % nr], r1[(i + 1) % nr], r1[i]))'''),
 # 2. FINAL polish: 5 THICK jagged sandstone boulders (hero slab dead-centre), real PH rocks split into single pieces
 ('''    slabs = []; rocks = [A[k] for k in ("boulder_01",) if k in A]; rnd = random.Random(4)
    # Gate 4: four ceiling slabs only (z is re-seated flush against the baked ceiling by cv_anim via raycast)
    for k, (x, y, z) in enumerate(((-0.95, 1.25, 2.6), (0.55, 0.95, 2.6), (-0.20, 2.15, 2.6), (-1.55, 2.75, 2.6))):
        if not rocks: break
        a = rocks[0]; sz, mn = asset_size(a); s = rnd.uniform(0.75, 1.05) / max(sz.x, sz.y, 1e-3)
        slabs.append(inst(a, f"SLAB_{k}", "04_Props", (x, y, z), 0, (s, s, s * 0.32),
                          rot=(rnd.uniform(-0.10, 0.10), rnd.uniform(-0.12, 0.12), rnd.uniform(0, 6.28))))
    out["slabs"] = slabs''',
  '''    slabs = []; rnd = random.Random(4)
    pieces = split_asset(A, "namaqualand_rocks_01")
    # (x, y, width m, thickness m, piece) -- SLAB_0 = hero slab, dead-centre and nearest the cut face
    for k, (x, y, w, th, pi) in enumerate(((-0.30, 0.95, 1.20, 0.50, 0), (-1.30, 1.55, 0.82, 0.40, 3), (0.80, 1.30, 0.86, 0.40, 1),
                                             (-0.80, 2.35, 0.74, 0.36, 2), (0.30, 2.30, 0.68, 0.34, 3))):
        if not pieces: break
        a = pieces[pi % len(pieces)]; sz, mn = asset_size(a); s = w / max(sz.x, sz.y, 1e-3)
        slabs.append(inst(a, f"SLAB_{k}", "04_Props", (x, y, 2.6), 0, (s, s, th / max(sz.z, 1e-3)),
                          rot=(rnd.uniform(-0.08, 0.08), rnd.uniform(-0.08, 0.08), rnd.uniform(0, 6.28))))
    out["slabs"] = slabs
    out["splinter_src"] = pieces'''),
 ('''def asset_size(ast):''',
  '''def split_asset(A, key):
    """single-rock collections (origin = piece bbox centre) from a multi-rock PH set, with size/min like cv_assets."""
    src = A.get(key); out = []
    if not src: return out
    for so in sorted([o for o in src.all_objects if o.type == "MESH"], key=lambda o: o.name):
        cn = "ASTP_" + so.name; c = bpy.data.collections.get(cn) or bpy.data.collections.new(cn)
        if so.name not in c.objects: c.objects.link(so)
        vs = [so.matrix_world @ v.co for v in so.data.vertices]
        lo = Vector([min(v[i] for v in vs) for i in range(3)]); hi = Vector([max(v[i] for v in vs) for i in range(3)])
        c.instance_offset = (lo + hi) / 2; c["size"] = tuple(hi - lo); c["min"] = tuple(lo - (lo + hi) / 2)
        c.use_fake_user = True; out.append(c)
    return out


def asset_size(ast):'''),
 # 3. background pines + mossy rocks behind the exterior ridge (f585 sees a forest hillside, not grey void)
 ('''    if "stone_01" in A:
        st = A["stone_01"]; sz, mn = asset_size(st)''',
  '''    for k, (x, y, h) in enumerate(((-8.6, 0.9, 6.8), (-10.2, 2.3, 7.6), (-9.3, 3.9, 6.2), (-11.4, 1.0, 8.0))):
        if not trees: break
        t = trees[k % len(trees)]; sz, mn = asset_size(t); s = h / max(sz.z, 1e-3)
        inst(t, f"PINE_BG_{k}", "05_Foliage", (x, y, tz(x, y) - mn.z * s - 0.08), rnd.uniform(0, 6.28), s)
    for k, (x, y, w) in enumerate(((-6.9, 0.55, 0.9), (-7.7, 1.9, 1.1), (-8.4, 0.35, 0.8))):
        rk = split_asset(A, "rock_moss_set_02")
        if not rk: break
        a = rk[k % len(rk)]; sz, mn = asset_size(a); s = w / max(sz.x, sz.y, 1e-3)
        inst(a, f"ROCK_BG_{k}", "05_Foliage", (x, y, tz(x, y) - mn.z * s * 0.55), rnd.uniform(0, 6.28), s)
    if "stone_01" in A:
        st = A["stone_01"]; sz, mn = asset_size(st)'''),
 # 4. front wall + door tucked INSIDE the mouth recess (flush with the cliff, no detached wing)
 ('''    p0 = MOUTH_P0 + Vector((d.y, -d.x)) * 0.22''', '''    p0 = MOUTH_P0 + Vector((d.y, -d.x)) * 0.50'''),
 # 5. thicker exterior topsoil skin (no razor-thin sheet at the f1995 lip)
 ('''TERR_SOIL_T = 0.18 ''', '''TERR_SOIL_T = 0.32 '''),
])
print("ok")
