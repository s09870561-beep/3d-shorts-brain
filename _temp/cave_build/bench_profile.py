"""Warm-process cost breakdown of one production frame (payoff f1831 @1080x1920/24spp). Never saves.
blender -b cave.blend --python bench_profile.py"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM

sc = bpy.context.scene; ee = sc.eevee; r = sc.render
ST.apply("cozy_payoff"); CM.set_pose("cozy_payoff")
r.filepath = "D:/3d shorts/_temp/bench/prof.png"; r.use_overwrite = True
fr = [1830]


def go(label):
    fr[0] += 1; sc.frame_set(fr[0])
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    print(f"PROF {label:34s} {dt:7.2f}s", flush=True); return dt


def toggle(label, setter, restore):
    setter(); go(label); restore()


go("warmup (compile)")
base = go("BASELINE")
bliz = bpy.data.objects.get("FX_Blizzard")
inst = 0
try:
    dg = bpy.context.evaluated_depsgraph_get(); inst = sum(1 for i in dg.object_instances if i.is_instance and i.parent and i.parent.name == "FX_Blizzard")
except Exception as e: print("inst err", e)
print("PROF blizzard instances", inst, "| lights", sum(1 for o in bpy.data.objects if o.type == "LIGHT" and not o.hide_render),
      "| volumes", [o.name for o in bpy.data.objects if o.name.startswith("VOL_") and not o.hide_render], flush=True)
spp = ee.taa_render_samples
toggle("taa 1 (fixed per-frame overhead)", lambda: setattr(ee, "taa_render_samples", 1), lambda: setattr(ee, "taa_render_samples", spp))
toggle("motion blur OFF", lambda: setattr(r, "use_motion_blur", False), lambda: setattr(r, "use_motion_blur", True))
vols = [o for o in bpy.data.objects if o.name.startswith("VOL_") and not o.hide_render]
toggle("volume objects hidden", lambda: [setattr(o, "hide_render", True) for o in vols], lambda: [setattr(o, "hide_render", False) for o in vols])
toggle("raytracing OFF", lambda: setattr(ee, "use_raytracing", False), lambda: setattr(ee, "use_raytracing", True))
toggle("blizzard hidden", lambda: setattr(bliz, "hide_render", True), lambda: setattr(bliz, "hide_render", False))
vs = ee.volumetric_samples
toggle("volumetric samples 32", lambda: setattr(ee, "volumetric_samples", 32), lambda: setattr(ee, "volumetric_samples", vs))
pines = [o for o in bpy.data.objects if o.name.startswith("PINE_")]
toggle("pines hidden", lambda: [setattr(o, "hide_render", True) for o in pines], lambda: [setattr(o, "hide_render", False) for o in pines])
lts = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.use_shadow and o.data.type != "SUN"]
toggle("non-sun light shadows OFF", lambda: [setattr(o.data, "use_shadow", False) for o in lts], lambda: [setattr(o.data, "use_shadow", True) for o in lts])
go("BASELINE again")
