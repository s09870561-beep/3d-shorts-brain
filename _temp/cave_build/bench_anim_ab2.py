"""A/B inside ONE real animation render (-s 1830 -e 1835 -a, persistent data): one knob change per frame via
frame_change_pre, per-frame wall time from render_pre -> render_write. Never saves the blend.
f1830 warm | f1831 opt1 | f1832 +volshadow 8 | f1833 +rim sun no shadow | f1834 +sun max-res coarser | f1835 repeat"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM

sc = bpy.context.scene; ee = sc.eevee; r = sc.render
ST.apply("cozy_payoff"); CM.set_pose("cozy_payoff")
r.filepath = "D:/3d shorts/_temp/bench/ab_####"; r.use_overwrite = True; r.use_persistent_data = True
for o in bpy.data.objects:
    if o.name.startswith("fir_sapling_medium"): o.visible_shadow = False
KEEP = {"SUN_Key", "SUN_Rim_Cool", "POINT_Fire_A", "SPOT_Flue_Rim"}
for o in bpy.data.objects:
    if o.type == "LIGHT":
        if o.name not in KEEP: o.data.use_shadow = False
        o.hide_render = o.data.energy <= 0.0
sun = bpy.data.objects["SUN_Key"].data; rim = bpy.data.objects["SUN_Rim_Cool"].data
print("AB sun shadow attrs", [a for a in dir(sun) if "shadow" in a], "volshadow", ee.volumetric_shadow_samples, flush=True)
rim.use_shadow = False
for L in (sun, rim): L.shadow_maximum_resolution = 0.02
pines = [o for o in bpy.data.objects if o.name.startswith("PINE_")]
vols = [o for o in bpy.data.objects if o.name.startswith("VOL_") and not o.hide_render]
bliz = bpy.data.objects["FX_Blizzard"]; spp = ee.taa_render_samples
LABEL = {1830: "warm", 1831: "opt2 base", 1832: "pines hidden", 1833: "blizzard hidden", 1834: "volumes hidden",
         1835: "motion blur off", 1836: "taa 12 (per-sample cost)", 1837: "raytracing off", 1838: "opt2 base again"}


def knobs(s, *a):
    f = s.frame_current
    for o in pines: o.hide_render = (f == 1832)
    bliz.hide_render = (f == 1833)
    for o in vols: o.hide_render = (f == 1834)
    r.use_motion_blur = (f != 1835)
    ee.taa_render_samples = 12 if f == 1836 else spp
    ee.use_raytracing = (f != 1837)


_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a):
    f = s.frame_current; print(f"AB f{f} {LABEL.get(f, ''):34s} {time.time()-_t.get(f, time.time()):7.2f}s", flush=True)


bpy.app.handlers.frame_change_pre.append(knobs)
bpy.app.handlers.render_pre.append(pre)
bpy.app.handlers.render_write.append(post)
