# Puts leg.blend into one of the three Zack-matched framings. shot("med"|"close"|"wide")
exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read()); pose()
exec(open(WS + "leg/wound_l.py").read()); exec(open(WS + "hair_s.py").read().split("def hair_build")[1].join(["", ""]) if False else "")
def load_w():
    """re-attach to the wound saved in the file without rebuilding it"""
    w = Wound(); w.m, w.bvh = wound_frame(); w.hm = height_map(w.m, w.bvh); w.Mn = np.array(w.m); me = D.objects["LEG"].data; co = np.empty(len(me.vertices) * 3, np.float32); me.attributes["rest_co"].data.foreach_get("vector", co); co = co.reshape(-1, 3).astype(float); Mi = np.array(w.m.inverted()); loc = co @ Mi[:3, :3].T + Mi[:3, 3]; sd = np.empty(len(co), np.float32); me.attributes["wside"].data.foreach_get("value", sd)
    reg = np.nonzero((np.abs(loc[:, 0]) < .086) & (np.abs(loc[:, 1]) < REACH + .006) & (loc[:, 2] > -.03))[0]; w.sk = dict(co=co, reg=reg, loc=loc[reg], side=sd[reg]); w.lob = relief()[0]; w.mrel = bundles(); return w
def to_world(w, p): return np.array(shin_rest().inverted() @ w.m @ V(p))
def from_world(w, p): return np.array((shin_rest().inverted() @ w.m).inverted() @ V(p))
def along(cam_, w, px, start, lift):
    """free thread drawn on the picture plane: pixel path, lifting toward the lens by lift[i] metres from the start point's depth"""
    s0 = V(to_world(w, start)); out = []
    for (x, y), l in zip(px, lift): o, d = pix_ray(cam_, x, y); f = (sc.camera.matrix_world.to_3x3() @ V((0, 0, -1))); z = (s0 - o).dot(f) - l; out.append(from_world(w, o + d * (z / d.dot(f))))
    return out
def shot(n, w):
    mt = D.materials.get("Suture") or thread_material(); nd = D.objects["SUT_NEEDLE"]; nd.hide_render = nd.hide_viewport = True
    P = dict(med=dict(amp=1., rag=.8), close=dict(amp=.72, rag=.8), wide=dict(amp=0., rag=0.))[n]; st = dict(front=HL, ridge=0., **P); wound_set(w, st); hl_ = n == "wide"; sc["w_open"] = 0. if hl_ else 1.; sc["w_red"] = 1. if hl_ else .55; sc["w_white"] = 0. if hl_ else .15; sc["w_holes"] = 0. if hl_ else 1.; D.objects["LEG"].update_tag()
    if n == "close":
        suture(w, st, NL, None, mt); hole_attr(w, NL); e = skin_pt(w, st, *holes(NL - 1)[1])[0]
        I = shin_rest(); o, d = pix_ray(n, 524, 1053); ex = np.array(w.m.inverted() @ w.bvh.ray_cast(I @ o, I.to_3x3() @ d)[0])          # comes back out on the right and runs off taut
        carry(tube("SUT_T_tail", crom([ex + (-.0012, -.0026, -.0024), ex + (-.0002, -.0005, -.0004)] + along(n, w, [(534, 1053), (620, 1054), (720, 1055.5), (840, 1057)], ex, (.0007, .004, .009, .016))), mt), w)
    else:
        k = 3; suture(w, st, 2, "under", mt); hole_attr(w, k); a = skin_pt(w, st, *holes(0)[0])[0]
        if n == "med": carry(tube("SUT_T_tail", crom([a + (0, .0001, -.0022), a + (0, 0, .0001)] + along(n, w, [(350, 562), (335, 592), (300, 620), (235, 640), (130, 653), (0, 660), (-60, 663)], a, (.004, .014, .032, .056, .080, .098, .108))), mt), w)
        b = skin_pt(w, st, *holes(2)[1])[0]; nd.hide_render = nd.hide_viewport = n != "med"
        if n == "med": needle(w, nd, b, mt)
    global FOC; FOC = V(to_world(w, (0., 0., hsamp(w.hm, np.zeros(1), np.zeros(1))[0]))); setcam(n); hide = n == "wide"
    for o in D.objects:
        if o.name.startswith("SUT_T"): o.hide_render = hide
def needle(w, nd, b, mt):
    """curved steel needle just drawn out of the third hole, thread following it"""
    nd.hide_render = nd.hide_viewport = True; t = np.linspace(0, 1, 40); a = np.radians(168 - 150 * t); rr = .0068
    arc = np.stack([b[0] + .0030 * t, b[1] + .0030 + rr + rr * np.cos(a), b[2] + .0006 + rr * .95 * np.sin(a)], 1); st_ = D.objects["SUT_NEEDLE"].data.materials[0]
    carry(tube("SUT_T_needle", arc, st_, .00055, 16, .0001, ([0, .04, .7, 1.], [.9, 1., 1., .06])), w)
    carry(tube("SUT_T_tail2", crom([b + (0, -.0003, -.0022), b + (0, .0002, .0002), np.array(b) * .5 + np.array(arc[0]) * .5 + (0, 0, .0005), np.array(arc[0])]), mt), w)
