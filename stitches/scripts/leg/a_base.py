# Animation base for the leg reel: everything apply(f) needs. Exec inside leg_anim.blend (or while building it).
exec(open("D:/3d shorts/stitches/scripts/leg/shots.py").read()); exec(open(WS + "leg/skin_b.py").read())
ANIM_BLEND = VD + "leg_anim_v2.blend"; GM = .0105; DEPTH = .0100; OR_R = .0375 * .86; TR = .00068; HV = .0070
HOME = dict(L=dict(thigh=29., knee=13., foot=20., add=4.5, up=0.), R=POSE["R"])
def hpose(knee=0., foot=0.): pose(dict(L=dict(HOME["L"], knee=13. + knee, foot=20. + foot), R=HOME["R"]))
def npw(x): return np.array(x, float)
def foot_mat(): rg = D.objects["LEG_RIG"]; bpy.context.view_layer.update(); pb = rg.pose.bones["foot.L"]; return rg.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted()
# ---------- one continuous running suture: the thread really slides through its holes
def over2(w, st, i, hgt):
    (u0, v0), (u1, v1) = holes(i); a = skin_pt(w, st, u0, v0)[0]; b = skin_pt(w, st, u1, v1)[0]; P = [b + (0, .0002, -.0022), b + (0, .0001, -.0005)]; ts = np.array([.94, .82, .66, .5, .34, .18, .06]); ss_ = skin_pt(w, st, u0 + (u1 - u0) * ts, np.where(ts > .5, v1 * (ts - .5) * 2, v0 * (.5 - ts) * 2) + np.where(ts >= .5, 1e-6, -1e-6))
    for t, q_ in zip(ts, ss_): q = a + (b - a) * t; zb = a[2] + (b[2] - a[2]) * t; P.append(npw([q[0] - .0009 * np.sin(pi * t), q[1], max(zb, q_[2] if st["amp"] < .12 else zb) + TR * .75 + hgt * np.sin(pi * t) ** .7]))
    return P + [a + (0, -.0001, -.0005), a + (0, -.0002, -.0022)]
def exit_pt(w, st): return skin_pt(w, st, LU[-1] + .0045, .0078)[0]
def thread_path(w, st, hgt, hand, sag=0.):
    """hgt: list of NL loop heights. hand: wound-space point where the fingers hold the tail"""
    a = skin_pt(w, st, *holes(0)[1])[0]; P = [a + (-.0060, .0030, .0030), a + (-.0035, .0022, .0022), a + (-.0010, .0008, .0010)]
    for i in range(NL):
        P += over2(w, st, i, hgt[i])
        if i < NL - 1: A_, B_ = skin_pt(w, st, *holes(i)[0])[0], skin_pt(w, st, *holes(i + 1)[1])[0]
        else: A_, B_ = skin_pt(w, st, *holes(i)[0])[0], exit_pt(w, st)
        m_ = (A_ + B_) / 2; P += [npw([m_[0], (A_[1] + m_[1]) / 2, min(A_[2], B_[2]) - .0034]), npw([m_[0], m_[1], min(A_[2], B_[2]) - .0038]), npw([m_[0], (B_[1] + m_[1]) / 2, min(A_[2], B_[2]) - .0034])]
    e = exit_pt(w, st); P += [e + (0, -.0010, -.0030), e + (0, -.0003, -.0010), e + (0, .0002, .0005)]; d = hand - e
    for t in (.03, .12, .3, .5, .7, .88, 1.): P.append(e + d * t + npw([sag + .0035, 0, (sag + .0035) * .3 + .0012 * exp(-t / .05)]) * np.sin(pi * t))
    dn = d / np.linalg.norm(d); P += [hand + dn * .010 + npw([.001, 0, 0]), hand + dn * .022 + npw([.006, 0, -.001]), hand + dn * .030 + npw([.016, 0, -.003]), hand + dn * .033 + npw([.028, 0, -.004])]          # the loose end hangs below the fingers
    return npw(crom(P, 7))
def thread_set(w, path, s0=0., hide=False):
    """rebuild the visible thread: the part of the path past arclength s0"""
    o = D.objects.get("SUT_T_run")
    if o: me = o.data; D.objects.remove(o, do_unlink=True); D.meshes.remove(me)
    if hide: return 0.
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]
    if s0 >= L[-1] - .004: return L[-1]
    i = np.searchsorted(L, s0, "right"); p0 = [np.interp(s0, L, path[:, k]) for k in range(3)]; o = tube("SUT_T_run", np.vstack([p0, path[i:]]), D.materials["Suture"], TR, 10, .00045); c = co_of(o.data); attrf(o.data, "wu", c[:, 0] * 1000); attrf(o.data, "dep", (c[:, 2] - hsamp(w.hm, c[:, 0], c[:, 1])) * 1000); carry(o, w); return L[-1]
# ---------- calf bulge when the muscle fires
def calf_prep(w):
    me = D.objects["LEG"].data; co = w.sk["co"]; n = np.empty(len(co) * 3); me.vertices.foreach_get("normal", n); n = n.reshape(-1, 3); c = npw(KNEE[1].lerp(ANK[1], .30) + V((.02, .035, 0))); w.bul = n * np.exp(-(((co - c) / (.07, .06, .085)) ** 2).sum(1))[:, None] * .0055; flex_prep(w)
def flex_prep(w):
    """bulge sampled on the wound chart, so the skin, the inside of the cut and the thread all ride the same muscle"""
    nr = w.Mn[:3, 2]; L = w.sk["loc"]; B = w.bul[w.sk["reg"]] @ nr; from mathutils import kdtree; kd = kdtree.KDTree(len(L)); [kd.insert((a[0], a[1], 0.), i_) for i_, a in enumerate(L)]; kd.balance(); us, vs, H = w.hm; G = np.zeros_like(H)
    for i_, a in enumerate(us[::4]):
        for j_, b in enumerate(vs[::4]): q = kd.find_n((a, b, 0.), 4); G[i_ * 4:i_ * 4 + 4, j_ * 4:j_ * 4 + 4] = np.mean([B[x[1]] for x in q])
    for _ in range(12): G[1:-1, 1:-1] = (G[1:-1, 1:-1] * 4 + G[:-2, 1:-1] + G[2:, 1:-1] + G[1:-1, :-2] + G[1:-1, 2:]) / 8
    w.Bg = G; c = np.clip((.026 - np.abs(L[:, 1])) / .016, 0, 1) * np.clip((.076 - np.abs(L[:, 0])) / .016, 0, 1); c = c * c * (3 - 2 * c); w.addv = w.bul.copy(); w.addv[w.sk["reg"]] = w.bul[w.sk["reg"]] * (1 - c[:, None]) + np.outer(hsamp((us, vs, G), L[:, 0], L[:, 1]) * c, nr)
FLEX = 0.; _deform0 = deform
def deform(u, v, side, st, hm, w_=None):
    p = _deform0(u, v, side, st, hm, w_)
    if FLEX: p[:, 2] += FLEX * hsamp((hm[0], hm[1], w.Bg), np.asarray(u, float), np.asarray(v, float))
    return p
_wound_set0 = wound_set
def wound_set(w, st, flex=0.):
    """skin gets the bulge as a vector field, everything inside the cut gets it through deform()"""
    global FLEX; FLEX = 0.; c0 = w.sk["co"]; L = w.sk["loc"]; new = deform(L[:, 0], L[:, 1], w.sk["side"], st, w.hm, L[:, 2]); fade = (np.clip((.085 - np.abs(L[:, 0])) / .02, 0, 1))[:, None]; new = L * (1 - fade) + new * fade
    co = c0 + w.addv * flex; co[w.sk["reg"]] = to_rest(w, new) + w.addv[w.sk["reg"]] * flex; FLEX = flex; _wound_set0(w, st); me = D.objects["LEG"].data; me.vertices.foreach_set("co", co.ravel()); me.update()
# ---------- orange
def orange_local():
    """rest place of the orange in the crook of the raised foot: lowest point that touches shoe, sock and shin"""
    dg = bpy.context.evaluated_depsgraph_get(); T = []; F = []; n = 0
    for k in ("SHOE", "SOCK", "LEG"): ob = D.objects[k].evaluated_get(dg); me = ob.to_mesh(); co = co_of(me) @ npw(ob.matrix_world.to_3x3()).T + npw(ob.matrix_world.translation); me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, int); me.loop_triangles.foreach_get("vertices", t); T.append(co); F.append(t.reshape(-1, 3) + n); n += len(co)
    bv = BVHTree.FromPolygons(np.vstack(T).tolist(), np.vstack(F).tolist()); fm = foot_mat(); ank = fm @ ANK[1]; toe = fm @ TOE[1]; best = None; x0 = ank.x * .55 + toe.x * .45; print("ank", ank, "toe", toe)
    for y in np.arange(min(toe.y, ank.y), ank.y + .02, .003):
        lo, hi = ank.z - .05, ank.z + .25
        z = ank.z + .17
        if bv.find_nearest(V((x0, y, z)))[3] < OR_R: continue
        while z > lo and bv.find_nearest(V((x0, y, z)))[3] >= OR_R - .0015: z -= .001
        if best is None or z < best[2] - 1e-4: best = (x0, y, z)
        print("y", round(y, 3), "z", round(z, 4))
    return V(best)
# ---------- gloved hand
HB = None
def hand_prep():
    global HB; rg = D.objects["GHAND_RIG"]; gh = D.objects["GHAND"]; dg = bpy.context.evaluated_depsgraph_get(); ob = gh.evaluated_get(dg); me = ob.to_mesh(); co = co_of(me) @ npw((rg.matrix_world.inverted() @ ob.matrix_world).to_3x3()).T + npw((rg.matrix_world.inverted() @ ob.matrix_world).translation)
    pb = rg.pose.bones; tip = pb["index3"].tail.copy(); kn = pb["index1"].head.copy(); lk = pb["little1"].head.copy(); wr = pb["root"].tail.copy() if (pb["root"].tail - kn).length < (pb["root"].head - kn).length else pb["root"].head.copy(); fa = npw(pb["root"].head if wr == pb["root"].tail else pb["root"].tail); print("hand: tip", tip, "kn", kn, "lk", lk, "wr", wr, "fa", fa, "scale", rg.scale[:])
    return co, tip, kn, lk, wr, fa

def hand_set(w, pinch_world, fdir, roll=0., TIP=None):
    """put the pinch point at a world position, forearm pointing along fdir, rolled about it"""
    rg = D.objects["GHAND_RIG"]; co, tip, kn, lk, wr, fa = HB; f = (V(tip) - V(fa)).normalized(); s_ = (V(lk) - V(kn)); s_ = (s_ - f * s_.dot(f)).normalized(); n = f.cross(s_); L = M((f, s_, n)).transposed()
    F = V(fdir).normalized(); S = V((0, 0, -1)); S = (S - F * S.dot(F)).normalized(); S = Q(F, R(roll)) @ S; N = F.cross(S); W = M((F, S, N)).transposed(); Rm = W @ L.transposed(); rg.matrix_world = M.Translation(V(pinch_world)) @ Rm.to_4x4() @ M.Translation(-V(PINCH))
PINCH = V((.3480, -.1440, .7690))

def hole_attr2(w):
    """needle holes plus the one the free end leaves by"""
    me = D.objects["LEG"].data; hole_attr(w, NL); n = len(me.vertices); u, v, h = (np.empty(n, np.float32) for _ in range(3)); me.attributes["wu"].data.foreach_get("value", u); me.attributes["wv"].data.foreach_get("value", v); me.attributes["hole"].data.foreach_get("value", h); attrf(me, "hole", np.minimum(h, np.hypot(u - (LU[-1] + .0045) * 1000, v - 7.8)))
# ---------- the fifty-year-old wound has its own line and its own way of failing
OLDK = 0.; _wave0, _gape0 = wave, gape
def wave(u):
    if OLDK <= 0: return _wave0(u)
    x = np.clip((u + HL) / (2 * HL), 0, 1); return _wave0(u) * (1 - OLDK) + OLDK * (-.0040 * np.sin(pi * x) + .0021 * np.sin(2 * pi * x * 1.15 + .6) * np.sin(pi * x) + .0006 * np.sin(u / .0047))
def gape(u, side, st, av=0.):
    g = _gape0(u, side, st, av); k = st.get("old", 0.)
    if k: g = g * (1 - k * .30) * (1 + k * .22 * np.sin(u / .0125 + (0 if side < 0 else .9)) * np.exp(-av / .012)) * (1 - st.get("br", 0.) * np.exp(-((u - .010) / .0062) ** 2) * np.exp(-av / .02))
    return g
