"""Warm-process A/B of extra knobs on top of opt1 (pine src no shadow-cast, minor-light shadows off, persistent data)."""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM

sc = bpy.context.scene; ee = sc.eevee; r = sc.render
ST.apply("cozy_payoff"); CM.set_pose("cozy_payoff")
r.filepath = "D:/3d shorts/_temp/bench/opt2.png"; r.use_overwrite = True; r.use_persistent_data = True
for o in bpy.data.objects:
    if o.name.startswith("fir_sapling_medium"): o.visible_shadow = False
KEEP = {"SUN_Key", "SUN_Rim_Cool", "POINT_Fire_A", "SPOT_Flue_Rim"}
for o in bpy.data.objects:
    if o.type == "LIGHT":
        if o.name not in KEEP: o.data.use_shadow = False
        o.hide_render = o.data.energy <= 0.0
fr = [1830]


def go(label):
    fr[0] += 1; sc.frame_set(fr[0])
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    print(f"OPT2 {label:44s} {dt:7.2f}s", flush=True); return dt


sun = bpy.data.objects["SUN_Key"].data; rim = bpy.data.objects["SUN_Rim_Cool"].data
go("warmup"); go("opt1 baseline (warm)")
print("OPT2 vol shadow samples", getattr(ee, "volumetric_shadow_samples", None), "sun res limit", sun.shadow_resolution_limit, flush=True)
v0 = ee.volumetric_shadow_samples
ee.volumetric_shadow_samples = 8; go("vol shadow samples 8"); ee.volumetric_shadow_samples = v0
rim.use_shadow = False; go("rim sun shadow off"); rim.use_shadow = True
for L in (sun, rim): L.shadow_resolution_limit = 0.02
go("sun res limit 0.02")
ee.volumetric_shadow_samples = 8; rim.use_shadow = False
go("ALL: sunres 0.02 + volshadow 8 + rim noshadow")
r.filepath = "D:/3d shorts/_temp/bench/opt2_all.png"; go("ALL (written)")
