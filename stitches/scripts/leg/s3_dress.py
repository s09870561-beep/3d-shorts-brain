exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read())
pose()
if D.meshes.get("LEG_BASE"):                                     # rebuild from the uncut leg
    D.objects["LEG"].data = D.meshes["LEG_BASE"].copy()
    for n in ("pelvis",): pass
exec(open(WS + "leg/wound_l.py").read()); w = wound_build(); hole_attr(w, 0)
exec(open(WS + "leg/look_l.py").read())
SHIN_Y = float(((E_ - V((0, 0, 0))).dot((V((0, -1, 0)) - (W_ - E_).normalized() * V((0, -1, 0)).dot((W_ - E_).normalized())).normalized())))
setup_scene()
for c in list(D.collections):
    if c.name not in COLLS: D.collections.remove(c)
skin_material(); fabric_material(); sock_material(); shoe_materials(); sky_world(); lights(); thread_material().use_fake_user = True
_l = open(WS + "look_s.py").read(); _t = _l[_l.index("def tissue_material"):_l.index("def fibre_material")]
for a, b in (('"#E39A3A"', '"#A8402B"'), ('"#F0BE5E"', '"#C8683F"'), ('"#E9BDAE"', '"#D98A78"'), ('"#CF6A60"', '"#B23A34"')): assert a in _t; _t = _t.replace(a, b)
for a, b in (("s.f(\"SUBTRACT\", 1., ao.outputs[\"AO\"]), .55)", "s.f(\"SUBTRACT\", 1., ao.outputs[\"AO\"]), .30)"), ("coat=.55", "coat=1."), ('"#8C1518"', '"#9A1C1A"'), ('"#CC3F38"', '"#D2483A"')): assert a in _t, a; _t = _t.replace(a, b)
exec(_t); t = tissue_material(); t_ = None; wi = D.objects["WOUND_IN"].data; wi.materials.clear(); wi.materials.append(t)
_h = open(WS + "hair_s.py").read()
for a, b in (('"ARM_BASE"', '"LEG_BASE"'), ('"SRIG"', '"LEG_RIG"'), ("N_HAIR = 5200", "N_HAIR = 3000"), ('"01_Arm"', '"01_Leg"'), ("/ .058) ** 2", "/ .066) ** 2"), ("/ .017) ** 2", "/ .012) ** 2"), ("uniform(.004, .0105", "uniform(.005, .0125"), ("REACH", ".038"), ("(.10, .30", "(.08, .26") if False else ("uniform(.10, .30", "uniform(.08, .24")):
    assert a in _h, a
    _h = _h.replace(a, b)
exec(_h); hair_build(w)
nd = D.objects.get("SUT_NEEDLE") or append(VD + "stitches.blend", ["SUT_NEEDLE"])[0]
if not nd.users_collection: link(nd, "05_Props")
co = co_of(nd.data); print("needle", co.min(0).round(4), co.max(0).round(4), nd.scale[:]); nd.hide_render = True
D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=LEG_BLEND)
