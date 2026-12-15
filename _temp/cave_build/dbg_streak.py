import bpy, sys
sys.path.insert(0, r"D:\3d shorts\_temp\cave_build")
import cv_states as ST, cv_cam as CM
a = sys.argv[sys.argv.index("--") + 1:]; mode, state, frame = a[0], a[1], int(a[2])
sc = bpy.context.scene; sc.frame_set(frame); ST.apply(state); CM.set_pose(state)
if mode == "noblizz": bpy.data.objects["FX_Blizzard"].hide_render = True
if mode == "nomb": sc.render.use_motion_blur = False
if mode == "noco": bpy.data.objects["VOL_CarbonMonoxide"].hide_render = True
if mode == "nopines":
    for o in bpy.data.objects:
        if o.name.startswith(("PINE_", "SAPLING_")): o.hide_render = True
if mode == "noshadowlim":
    for o in bpy.data.objects:
        if o.type == "LIGHT": o.data.shadow_resolution_limit = 0.001
if mode == "novol":
    for o in bpy.data.objects:
        if o.name.startswith("VOL_"): o.hide_render = True
sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; sc.render.use_overwrite = True
sc.render.filepath = r"D:\3d shorts\_temp\cave_build\prev\streak_%s_%s.png" % (state, mode)
bpy.ops.render.render(write_still=True); print("OK", state, mode, flush=True)
