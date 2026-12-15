exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read())
pose(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); o = {}
for n in ("LEG", "LEG_FAR"): e = D.objects[n].evaluated_get(dg).to_mesh(); o[n] = co_of(e)
np.savez(TMP + "pts.npz", **o)
p = bpy.context.preferences.addons.get("bl_ext.user_default.humgen3d"); print("HG", p and {k: getattr(p.preferences, k) for k in dir(p.preferences) if "path" in k.lower()})
