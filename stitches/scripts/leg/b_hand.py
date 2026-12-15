exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read())
print("ORANGE meshes", [m.name for m in D.meshes if "ORANGE" in m.name or "Object" in m.name], len(D.objects["ORANGE"].data.vertices), [m.type for m in D.objects["ORANGE"].modifiers])
c = co_of(D.objects["ORANGE"].data); print("or bb", c.min(0), c.max(0))
apply_ext(1); rg = D.objects["GHAND_RIG"]
for b in rg.pose.bones: print(b.name, "H", [round(x, 4) for x in b.head], "T", [round(x, 4) for x in b.tail], "rot", b.rotation_mode, [round(x, 3) for x in (b.rotation_quaternion if b.rotation_mode == "QUATERNION" else b.rotation_euler)])
print("PINCH", PINCH, "scale", rg.matrix_world.to_scale()); pw = rg.matrix_world @ PINCH
for i, d in enumerate(((1, .13, .1), (.6, -.8, .2), (.5, .2, .9))):
    d = V(d).normalized(); cam(pw + d * .35, pw + V((0, .03, 0)), 60, 0); still("D:/3d shorts/_temp/leg_v2/hand%d.png" % i, 45, 8)
print("cols", [(c.name, len(c.objects)) for c in D.collections]); print("shorts", D.objects["SHORTS"].matrix_world, D.objects["SHORTS"].parent, "hair", D.objects["ARM_HAIR_S"].type, D.objects["ARM_HAIR_S"].parent)
m = w.m; print("wound frame", m); us, vs, H = w.hm; 
for uu in (-.02, -.01, 0., .01): print("H at u", uu, np.round(hsamp(w.hm, np.full(19, uu), np.linspace(-.045, .045, 19)), 4))
