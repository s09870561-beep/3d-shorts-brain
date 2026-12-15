import bpy
sc = bpy.context.scene; e = sc.eevee
for f, v in ((1, 0.03), (1531, 0.03), (1532, 0.01), (1839, 0.01), (1840, 0.03)):
    e.light_threshold = v; ok = e.keyframe_insert("light_threshold", frame=f)
ad = sc.animation_data
print("LT| keyed", ok, "action", ad.action.name if ad and ad.action else None)
for f in (100, 1531, 1532, 1640, 1839, 1840, 2150): sc.frame_set(f); print("LT| f", f, round(e.light_threshold, 3))
