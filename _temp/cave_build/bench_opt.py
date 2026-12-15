"""Cumulative optimisation steps measured in one warm process (payoff, 1080x1920/24spp). Never saves."""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM

sc = bpy.context.scene; ee = sc.eevee; r = sc.render
ST.apply("cozy_payoff"); CM.set_pose("cozy_payoff")
r.filepath = "D:/3d shorts/_temp/bench/opt.png"; r.use_overwrite = True
fr = [1830]


def go(label):
    fr[0] += 1; sc.frame_set(fr[0])
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    print(f"OPT {label:46s} {dt:7.2f}s", flush=True); return dt


go("warmup")
# A: pines + other plateau dressing stop casting shadows (camera-visible, lit, just no shadow-map draws)
for o in bpy.data.objects:
    if o.name.startswith(("PINE_", "STONE_Edge_")): o.visible_shadow = False
go("A pines no shadow-cast")
# B: shadows only where they read: sun, fire A, flue rim; zero-energy lights disabled for the frame
KEEP = {"SUN_Key", "SUN_Rim_Cool", "POINT_Fire_A", "SPOT_Flue_Rim"}
for o in bpy.data.objects:
    if o.type == "LIGHT":
        if o.name not in KEEP: o.data.use_shadow = False
        o.hide_render = o.data.energy <= 0.0
go("B minor-light shadows off + 0-energy lights off")
# C: cheaper soft-shadow tracing
try:
    ee.shadow_ray_count = 1; ee.shadow_step_count = 4
except AttributeError as e: print("C n/a", e)
go("C shadow steps 4")
# D: coarser shadow maps on the local lights
for o in bpy.data.objects:
    if o.type == "LIGHT" and o.data.type != "SUN":
        try: o.data.shadow_resolution_limit = 0.05
        except AttributeError: pass
go("D local shadow res limit 0.05")
r.filepath = "D:/3d shorts/_temp/bench/opt_final.png"; go("D (written for look check)")
