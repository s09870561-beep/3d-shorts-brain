# full-size stills, then leave leg.blend parked on the medium framing
exec(open("D:/3d shorts/stitches/scripts/leg/shots.py").read())
w = load_w(); exec(open(WS + 'leg/look_l.py').read()); exec(open(WS + 'leg/relook.py').read()); setup_scene()
for c in list(D.collections):
    if c.name not in COLLS and not c.objects: D.collections.remove(c)
for n in ("wide", "close", "med"): shot(n, w); print(n, still(VD + "stills/leg_%s_v1.png" % n, 100, 64), "s")
D.objects["BODY_LO"].hide_viewport = True; D.materials['Suture'].use_fake_user = True; D.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=LEG_BLEND)
