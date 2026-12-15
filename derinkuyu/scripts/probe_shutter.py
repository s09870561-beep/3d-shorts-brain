import bpy
sc = bpy.context.scene
ad = sc.animation_data
print("SCENE anim:", bool(ad and ad.action))
if ad and ad.action:
    a = ad.action
    try: fcs = list(a.fcurves)
    except AttributeError: fcs = [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if "shutter" in fc.data_path: print("FC", fc.data_path, [(int(k.co[0]), round(k.co[1], 2)) for k in fc.keyframe_points])
for f in (1200, 1325, 1355):
    sc.frame_set(f); print("SHUTTER at", f, round(sc.render.motion_blur_shutter, 3), "| dof", sc.camera.data.dof.use_dof, round(sc.camera.data.dof.aperture_fstop, 1))
