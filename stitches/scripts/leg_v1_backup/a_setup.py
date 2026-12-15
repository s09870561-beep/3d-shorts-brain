# leg.blend + props -> leg_anim.blend (baked skin, orange, gloved hand, sleeve)
exec(open("D:/3d shorts/stitches/scripts/leg/a_base.py").read()); setup_scene(); w = load_w()
for o in [o for o in D.objects if o.name.startswith("SUT_")]: D.objects.remove(o, do_unlink=True)
obs = append(VD + "stitches.blend", ["ORANGE", "ORANGE_STEM", "GHAND", "GHAND_RIG"])
for o in obs:
    if not o.users_collection: link(o, "05_Props")
    o.hide_render = o.hide_viewport = False
skin_uv(); skin_material_b("leg"); skin_material_b("far"); hole_attr(w, NL)
co, tip, kn, lk, wr, fa = hand_prep(); sc["HB"] = [list(map(float, x)) for x in (tip, kn, lk, wr, fa)]
# surgeon's sleeve: cotton tube from the glove cuff back along the forearm (hand-rig space)
fd = (V(fa) - V(wr)).normalized(); x = fd.cross(V((0, 0, 1))).normalized(); y = fd.cross(x); n_, m_ = 90, 72; rg = np.random.default_rng(3); ph = rg.uniform(0, 6.28, 6); vs = []
for i in range(n_):
    t = i / (n_ - 1); c = V(fa) - fd * .052 + fd * .46 * t; base = .047 + .016 * t
    for j in range(m_):
        a = j / m_ * 2 * pi; wr_ = .0022 * sin(9 * t * 6.28 * .6 + 2 * sin(a + ph[0]) + ph[1]) + .0016 * sin(3 * a + 11 * t + ph[2]) + .0012 * sin(5 * a - 23 * t + ph[3]); r_ = base + wr_ * min(1, t * 8) + (.0022 if t < .05 else 0); vs.append(c + (x * cos(a) + y * sin(a)) * r_)
s = NT("ScrubSleeve"); P = s.tc("Object"); wv_ = s.f("ADD", s.f("SINE", s.f("MULTIPLY", s.sep(P)[0], 5200.)), s.f("SINE", s.f("MULTIPLY", s.sep(P)[2], 5200.))); m = s.fin(s.bsdf(col=s.mix(s.mr(s.noise(P, 30., 4), .35, .7), lin("#3E9C93"), lin("#4FB3A8")), rough=.88, nrm=s.bump(s.f("ADD", wv_, s.f("MULTIPLY", s.noise(P, 40., 4), 6.)), .4, .0006), spec=.2))
o = mesh("SLEEVE", vs, [(i * m_ + j, i * m_ + (j + 1) % m_, (i + 1) * m_ + (j + 1) % m_, (i + 1) * m_ + j) for i in range(n_ - 1) for j in range(m_)], m, "05_Props"); o.modifiers.new("s", "SOLIDIFY").thickness = -.0015; o.parent = D.objects["GHAND_RIG"]; o.matrix_parent_inverse = M.Identity(4)
hpose(); b = orange_local(); fm = foot_mat(); sc["OR_LOCAL"] = list(fm.inverted() @ b); print("orange rest (foot space)", sc["OR_LOCAL"][:])
D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=ANIM_BLEND); print("saved")
