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
LABEL = {1830: "warm (compile)", 1831: "opt1", 1832: "+ volumetric shadow samples 8", 1833: "+ rim sun no shadow",
         1834: "+ sun shadow max res coarser", 1835: "repeat (same as 1834)"}


def knobs(s, *a):
    f = s.frame_current
    if f == 1832: ee.volumetric_shadow_samples = 8
    if f == 1833: rim.use_shadow = False
    if f == 1834:
        for L in (sun, rim):
            if hasattr(L, "shadow_maximum_resolution"): L.shadow_maximum_resolution = 0.02
            elif hasattr(L, "shadow_resolution_limit"): L.shadow_resolution_limit = 0.02


_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a):
    f = s.frame_current; print(f"AB f{f} {LABEL.get(f, ''):34s} {time.time()-_t.get(f, time.time()):7.2f}s", flush=True)


bpy.app.handlers.frame_change_pre.append(knobs)
bpy.app.handlers.render_pre.append(pre)
bpy.app.handlers.render_write.append(post)
