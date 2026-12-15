# bakes the layered tissue (colour, relief) of the section into two EXR maps: left half of the map = left side of the cut
exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read())
_t = open(WS + "leg/a_sec2.py").read(); exec(_t[:_t.index("exec(_o[:_o.index")]); i = _o.index("def sec_materials"); src = _o[i:]; k = src.index("    sh = s.bsdf(col=c, rough=s.f(\"ADD\", s.f(\"MULTIPLY\", s.f(\"SUBTRACT\", 1., wl)"); src = src[:k]
W_, H_ = 8192, 6516 // 2; nx, nz = 400, 200; vs, fs, R0, WL = [], [], [], []
for half, sd in ((0, -1), (1, 1)):
    us = np.linspace(-.22, .66, nx); zs = np.linspace(-.68, .02, nz); b = len(vs)
    for z in zs:
        for u in us: vs.append(((u + .22) / .88 * .5 + half * .5, (z + .68) / .70 * .4, 0)); R0.append((sd * max(u, 0), max(-u, 0), z)); WL.append(float(np.clip(1 - max(u, 0) / .016, 0, 1)))
    fs += [(b + j * nx + i, b + j * nx + i + 1, b + (j + 1) * nx + i + 1, b + (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]
bo = mesh("BAKE", vs, fs, [], "01_Leg"); attrf(bo.data, "rest", R0, "FLOAT_VECTOR"); attrf(bo.data, "wall", WL); attrf(bo.data, "top", np.zeros(len(vs)))
for o in D.objects: o.hide_render = o != bo
cd = D.cameras.new("bk"); cd.type = "ORTHO"; cd.sensor_fit = "HORIZONTAL"; cd.ortho_scale = 1.; c_ = D.objects.new("bk", cd); link(c_, "07_Camera"); c_.location = (.5, .2, 1.); sc.camera = c_; r.resolution_x = W_; r.resolution_y = int(W_ * .4); r.resolution_percentage = 100; sc.eevee.taa_render_samples = 8; sc.eevee.use_raytracing = False; sc.eevee.use_fast_gi = False; im = r.image_settings; im.file_format = "OPEN_EXR"; im.color_depth = "16"; im.exr_codec = "ZIP"; sc.view_settings.exposure = 0.
for k, tail in (("col", "c"), ("hgt", "s.comb(s.f('MULTIPLY', h, .1), 0., 0.)")):
    g = globals(); exec(src + "    return s, c, h\n", g); s, c, h = sec_materials(); m = s.fin(s.emis(eval(tail), 1.)); bo.data.materials.clear(); bo.data.materials.append(m); r.filepath = VD + "tex/sec_" + k + ".exr"; t0 = time.time(); bpy.ops.render.render(write_still=True); print(k, round(time.time() - t0, 1))
