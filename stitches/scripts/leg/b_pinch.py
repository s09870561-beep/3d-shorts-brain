# close the index finger on the (boneless) thumb, find the true pinch point, test look. Saves the pose into leg_anim_v2.blend
exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read())
rg = D.objects["GHAND_RIG"]; gh = D.objects["GHAND"]; pb = rg.pose.bones
def ev():
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ob = gh.evaluated_get(dg); me = ob.to_mesh(); T = rg.matrix_world.inverted() @ ob.matrix_world; co = co_of(me) @ npw(T.to_3x3()).T + npw(T.translation); n = np.empty(len(co) * 3); me.vertices.foreach_get("normal", n); ob.to_mesh_clear(); return co, n.reshape(-1, 3) @ npw(T.to_3x3()).T
print([m.type for m in gh.modifiers], [g.name for g in gh.vertex_groups]); c0, n0 = ev()
for b in pb:
    if b.name.startswith("index"): b.rotation_euler = (b.rotation_euler[0] + .25, 0, 0)
c1, _ = ev(); mv = np.linalg.norm(c1 - c0, axis=1)
for b in pb:
    if b.name.startswith("index"): b.rotation_euler = (b.rotation_euler[0] - .25, 0, 0)
idx = mv > .0004
for k in ("middle1", "ring1", "little1"): pb[k].rotation_euler[0] += .2
c2, _ = ev(); oth = np.linalg.norm(c2 - c0, axis=1) > .0004
for k in ("middle1", "ring1", "little1"): pb[k].rotation_euler[0] -= .2
fa, wr = npw(HB[5]), npw(HB[4]); ax = (wr - fa) / np.linalg.norm(wr - fa); st_ = ~(idx | oth); t = (c0 - wr) @ ax
th = np.nonzero(st_ & (t > np.sort(t[st_])[-400]))[0]; tip = c0[th].mean(0); print("thumb verts", len(th), "thumb tip", tip, "index tip", pb["index3"].tail)
near = np.nonzero(st_ & (np.linalg.norm(c0 - tip, axis=1) < .024))[0]; itip = npw(pb["index3"].tail); cen = c0[near].mean(0); to = (itip - cen) / np.linalg.norm(itip - cen)
pad = near[np.argsort(-(n0[near] @ to))[:60]]; PAD = c0[pad].mean(0); PN = n0[pad].mean(0); PN /= np.linalg.norm(PN); print("pad", PAD, "normal", PN)
iv = np.nonzero(idx & (np.linalg.norm(c0 - itip, axis=1) < .016))[0]
def cost(a, full=False):
    pb["index1"].rotation_euler = (a[0], 0, a[1]); pb["index2"].rotation_euler = (a[2], 0, 0); pb["index3"].rotation_euler = (a[3], 0, 0); c, n = ev(); q = c[iv]; d = (q - PAD); h = d @ PN; lat = np.linalg.norm(d - np.outer(h, PN), axis=1); m = lat < .006
    gap = h[m].min() if m.any() else .05; cc = q.mean(0); nn = n[iv]; k = nn @ -PN; face = q[np.argsort(-k)[:30]].mean(0); e = 1e6 * ((np.linalg.norm(face - PAD - 0 * PN) ** 2) * 1. + 30 * min(0, gap + .0012) ** 2) + .6 * (a[3] + .45) ** 2 + .5 * (a[2] + .75) ** 2 + 1.2 * a[1] ** 2
    return (e, gap, face) if full else e
a = np.array([-.572, 0., -.716, -.501]); S = np.array([.25, .15, .25, .2]); b = cost(a)
for it in range(60):
    imp = False
    for i in range(4):
        for s_ in (1, -1):
            q = a.copy(); q[i] += s_ * S[i]; e = cost(q)
            if e < b: a, b, imp = q, e, True; break
    if not imp: S *= .5
    if S.max() < .01: break
print("solved", a, "cost", b, cost(a, True)[1:]); f = cost(a, True)[2]; P = (f + PAD) / 2; print("PINCH", P, "gap mm", np.linalg.norm(f - PAD) * 1000)
for k, d_ in (("middle", .12), ("ring", .20), ("little", .28)): pb[k + "1"].rotation_euler[0] -= d_
sc["PINCH2"] = list(map(float, P)); sc["PINCHN"] = list(map(float, PN))
# clean orange: the undented peel saved with the arm scene
with D.libraries.load(VD + "stitches.blend") as (x, y): y.meshes = ["Object_1.002"]
print("orange meshes", [(m.name, len(m.vertices), np.ptp(co_of(m), axis=0)) for m in D.meshes if "Object_1" in m.name or "ORANGE" in m.name])
D.objects["ORANGE"]; bpy.ops.wm.save_as_mainfile(filepath=VD + "leg_anim_v2.blend")
PINCH = V(P); hand_set(w, H0, (-.5, -.8, .3), 330.); pw = H0
for i, d in enumerate(((1, .13, .1), (.6, -.8, .2), (.5, .2, .9))):
    d = V(d).normalized(); cam(pw + d * .35, pw + V((0, .03, 0)), 60, 0); still("D:/3d shorts/_temp/leg_v2/hand%d.png" % i, 45, 8)
ob = D.objects["ORANGE"]; o_ = ob.location.copy()
for i, d in enumerate(((1, .2, .1), (.2, -1, -.5), (-.5, .2, -.9))): d = V(d).normalized(); cam(o_ + d * .35, o_, 60, 0); still("D:/3d shorts/_temp/leg_v2/or%d.png" % i, 35, 8)
