# Arm look v4: look_s.py with the leg's calibrated skin colour, Zack-matched sky, open shadows and a red (not orange) wound interior.
# Needs common_s, rig_s (__name__="lib") and wound loaded first. Call look_v4().
_s = open("D:/3d shorts/stitches/scripts/look_s.py").read(); _g = open("D:/3d shorts/stitches/scripts/leg/look_l.py").read()
for a, b in (
    ('lin("#D29472"), lin("#C66E54"), lin("#E3B18C"), lin("#AB6B4A")', 'lin("#C98C66"), lin("#BC6C4C"), lin("#DAA884"), lin("#A06843")'),
    ("    # --- wound: angry margin", '    lw = s.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5; fa = lw.outputs["Facing"]; c = s.mix(s.mr(fa, .34, .72, 0., .60, True), c, lin("#B9693A"))      # warm edge light\n    # --- wound: angry margin'),
    ('s.mr(n2, .35, .7, .10, .42)), c, lin("#CF6F5C")', 's.mr(n2, .35, .7, .08, .34)), c, lin("#CB7560")'),
    ('"#E39A3A"', '"#A8402B"'), ('"#F0BE5E"', '"#C8683F"'), ('"#E9BDAE"', '"#DB9484"'), ('"#CF6A60"', '"#B8433C"'), ("coat=.55, coatr=wet", "coat=1., coatr=wet")):
    assert a in _s, a
    _s = _s.replace(a, b)
exec(_s[:_s.index("def look_all")]); exec(_g[_g.index("def s2l"):_g.index("def lights")])
LK = dict(dome=.95)
SUN = dict(az=-82., el=31., e=13.2, soft=1.2, k=5600); KEYS = dict(FILL=((.55, -.80, .12), 0.), RIM=((.66, .40, .30), 14.), KICK=((-.70, .42, -.10), 2.))
def look_v4():
    skin_material(); t = tissue_material(); wi = D.objects["WOUND_IN"].data; wi.materials.clear(); wi.materials.append(t); sky_world(); studio_lights(); clean_orange()
