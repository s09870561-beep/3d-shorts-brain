# leg_anim_v2.blend: undented smaller orange, nitrile glove, new skin / tissue / thread materials. Run on the file saved by b_pinch.py
exec(open("D:/3d shorts/stitches/scripts/leg/a_base.py").read()); setup_scene(); w = load_w()
with D.libraries.load(VD + "stitches.blend") as (a, b): b.meshes = ["ORANGE_BASE"]
o = D.objects["ORANGE"]; me = b.meshes[0]; c = co_of(me); rr = np.linalg.norm(c - (c.max(0) + c.min(0)) / 2, axis=1); print("base orange radius mm", (rr * 1000).min().round(1), (rr * 1000).max().round(1)); old = o.data; me.materials.clear(); [me.materials.append(m) for m in old.materials]; o.data = me; o.scale = (.86,) * 3
for n in ("leg", "far"): skin_material_b(n)
skin_material_b("leg", True); hole_attr2(w)
src = open(WS + "look_s.py").read(); i = src.index("def tissue_material"); j = src.index("def fibre_material"); t = src[i:j]
for a, b in (('mat_replace("TissueS")', 'mat_replace(TNAME)'), ('lin("#E9BDAE"), lin("#CF6A60"))', 'lin("#DFA898"), lin("#BF4E46"))'), ('lin("#F0CDBE"))\n', 'lin("#E8BBAA")); derm = s.mix(s.f("MULTIPLY", s.mr(s.noise(P, .9, 5, .7), .42, .60, 0, 1, True), .72), derm, lin("#8E1F1E"))\n'), ("sssr=.0025", 'sssr=s.f("MULTIPLY", s.prop("s_k"), .0025)'), ("coatr=wet)", 'coatr=wet, alpha=s.f("LESS_THAN", du, s.f("SUBTRACT", s.prop("s_clip"), 13.)) if CLIP else None)'), ("coat=.55", "coat=.85"), ('"#E39A3A"', '"#A8402B"'), ('"#F0BE5E"', '"#C8683F"')): assert a in t, a; t = t.replace(a, b)
exec(t); CLIP = False; TNAME = "TissueL"; m0 = tissue_material(); CLIP = True; TNAME = "TissueL_clip"; m1 = tissue_material(); m1.use_fake_user = True; wi = D.objects["WOUND_IN"].data; wi.materials.clear(); wi.materials.append(m0); D.materials["SkinB_leg_clip"].use_fake_user = True
src = open(WS + "leg/wound_l.py").read(); t = src[src.index("def thread_material"):]; t2 = t.replace('mat_replace("Suture")', 'mat_replace("Suture_clip")').replace(".00006)", ".0006)").replace("sssr=.0006", "sssr=.006").replace("coatr=.25)", 'coatr=.25, alpha=s.f("MULTIPLY", s.f("LESS_THAN", s.attr("wu"), s.prop("s_clip")), s.f("GREATER_THAN", s.attr("dep"), -.45)))')
exec(t); thread_material().use_fake_user = True; exec(t2); thread_material().use_fake_user = True
# nitrile: satin, thin, faint creases, no painted nails
gh = D.objects["GHAND"]; md = gh.modifiers.new("soft", "SMOOTH"); md.factor = .5; md.iterations = 14
s = NT(mat_replace("Nitrile")); P = s.tc("Object"); n1 = s.noise(s.mp(P, sc=(60., 220., 60.)), 1., 4, .6, dist=1.5); n2 = s.noise(P, 900., 2, .5); n3 = s.noise(P, 24., 4, .6); c = s.mix(s.mr(n3, .35, .7, 0, 1, True), lin("#2F6FB4"), lin("#4C8CCB")); lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .35; c = s.mix(s.f("MULTIPLY", s.mr(lw.outputs["Facing"], .4, 1., 0., 1., True), .35), c, lin("#8DBCE8"))
m = s.fin(s.bsdf(col=c, rough=s.mr(n3, .3, .7, .40, .54), nrm=s.bump(s.f("ADD", s.f("MULTIPLY", n1, 1.), s.f("MULTIPLY", n2, .12)), .55, .0012), sss=.25, sssr=.002, spec=.45)); gh.data.materials.clear(); gh.data.materials.append(m)
hpose(); b = orange_local(); sc["OR_LOCAL"] = list(foot_mat().inverted() @ b); print("orange rest", sc["OR_LOCAL"][:]); bpy.ops.wm.save_as_mainfile(filepath=ANIM_BLEND); print("saved v2")
