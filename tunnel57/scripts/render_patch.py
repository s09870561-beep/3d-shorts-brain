# FINAL render -> PNG frames (resumable). Optimised: no raytracing, 16 samples, cheaper shadows,
# city hidden in deep-underground shots, particle disk cache, motion blur kept.
import bpy, sys, os, json
sc = bpy.context.scene
exec(bpy.data.texts["t57_handlers.py"].as_string())          # live 145 m counter
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
e = sc.eevee
e.taa_render_samples = 16
for a, v in (("use_raytracing", True), ("ray_tracing_method", "PROBE"), ("use_fast_gi", True), ("fast_gi_method", "AMBIENT_OCCLUSION_ONLY"),
             ("fast_gi_resolution", "2"), ("fast_gi_ray_count", 2), ("fast_gi_step_count", 8), ("fast_gi_distance", 1.5),
             ("shadow_resolution_scale", 0.5), ("shadow_ray_count", 1), ("shadow_step_count", 4)):
    try: setattr(e, a, v)
    except Exception: pass
sc.render.use_motion_blur = True
try:
    sc.render.motion_blur_shutter = 0.25; e.motion_blur_steps = 1
except Exception:
    pass
# hide the city while the camera is deep underground (read straight from the camera rig curve)
rig = bpy.data.objects["CamRig"]
def _fcs(idb):
    act = idb.animation_data.action
    try: return list(act.fcurves)
    except Exception:
        out = []
        for lay in act.layers:
            for st in lay.strips:
                for cb in st.channelbags: out += list(cb.fcurves)
        return out
RZ = next(fc for fc in _fcs(rig) if fc.data_path == "location" and fc.array_index == 2)
COLS = [c for c in (bpy.data.collections.get(n) for n in ("Skyline", "Buildings", "WorldLife")) if c]
def t57_hide_city(scene, depsgraph=None):
    d = RZ.evaluate(scene.frame_current) < -6.0
    for c in COLS:
        if c.hide_render != d: c.hide_render = d
bpy.app.handlers.frame_change_pre.append(t57_hide_city)
e.ray_tracing_options.resolution_scale = '2'; e.ray_tracing_options.trace_max_roughness = 0.0
sc.render.use_overwrite = False; sc.render.use_placeholder = False
ims = sc.render.image_settings; ims.media_type = 'IMAGE'; ims.file_format = 'PNG'; ims.color_mode = 'RGB'; ims.compression = 15
out = r"D:\3d shorts\tunnel57\renders\final_frames"; os.makedirs(out, exist_ok=True)
sc.render.filepath = os.path.join(out, "f_")

import json
CUTS = {88, 491, 526, 746, 771, 777, 806, 1075, 1076, 1096, 1150, 1154, 1265, 1328}
FR = sorted(set(range(293, 356)) | set(range(446, 526)) | CUTS)
sc.render.use_overwrite = True
for f in FR:
    sc.render.use_motion_blur = f not in CUTS
    sc.frame_set(f); sc.render.filepath = os.path.join(out, "f_%04d.png" % f)
    bpy.ops.render.render(write_still=True)
print("PATCH DONE", len(FR), flush=True)
