# ---- SURGICAL: backfill grows UP from the trench floor (never above grade); radon-vent outline fades out by f1856
for n in ("Backfill_L", "Backfill_R", "Backfill_Back"):
    o = OB[n]; rest = (o.location.x, o.location.y, -2.35)                 # origin already at the trench floor
    drop_fc(o, "location"); drop_fc(o, "scale"); o.location = rest
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 879, (0, 0, 0), ip="CONSTANT")
    K(o, "scale", 880, (1, 1, 0.001), ip="QUAD", ease="EASE_OUT"); K(o, "scale", 900, (1, 1, 1), ip="CONSTANT")
for n in ("Lawn_Backfill_L", "Lawn_Backfill_R", "Lawn_Backfill_Back"):
    o = OB[n]; rest = (o.location.x, o.location.y, 0.0)                   # origin at grade, slab 0..0.06
    drop_fc(o, "location"); drop_fc(o, "scale"); o.location = rest
    K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 898, (0, 0, 0), ip="CONSTANT")
    K(o, "scale", 899, (1, 1, 0.02), ip="SINE", ease="EASE_OUT"); K(o, "scale", 905, (1, 1, 1), ip="CONSTANT")
apply_interp()
sc.frame_set(885); bb_top = max((OB[n].matrix_world @ Vector(c)).z for n in ("Backfill_L", "Backfill_R", "Backfill_Back") for c in OB[n].bound_box)
sc.frame_set(950); bb_rest = [round(min((OB[n].matrix_world @ Vector(c)).z for c in OB[n].bound_box), 3) for n in ("Backfill_L", "Lawn_Backfill_L")]
log("backfill: grows up f880-900 (lawn cap f899-905); top at f885 = %.2f m (grade = 0) | rest bottoms %s" % (bb_top, bb_rest))
o = OB["OUT_RadonVent"]; m0 = o.data.materials[0]
if not m0.name.startswith("Mat_Highlight_Peach_Radon"):
    m = m0.copy(); m.name = "Mat_Highlight_Peach_Radon"; o.data.materials[0] = m
m = o.data.materials[0]; p = principled(m); path = 'nodes["%s"].inputs["Alpha"].default_value' % p.name
K(m.node_tree, path, 1, 1.0, ip="CONSTANT"); K(m.node_tree, path, 1848, 1.0, ip="SINE", ease="EASE_IN_OUT"); K(m.node_tree, path, 1856, 0.0, ip="CONSTANT")
drop_fc(o, "scale"); K(o, "scale", 1, (0, 0, 0), ip="CONSTANT"); K(o, "scale", 1829, (1, 1, 1), ip="CONSTANT"); K(o, "scale", 1857, (0, 0, 0), ip="CONSTANT")
apply_interp()
vis = []
for f in (1840, 1847, 1850, 1852, 1855, 1856, 1857, 1865):
    sc.frame_set(f); vis.append((f, round(p.inputs["Alpha"].default_value, 2), round(o.scale.x, 2)))
log("radon outline (own material copy, DITHERED alpha) frame/alpha/scale:", vis)
