"""2-frame per-frame benchmark prep: payoff state + pose, locked production settings untouched (1080x1920 @100 %,
24 spp, motion blur), writes to _temp/bench, timestamps every render phase so startup/compile is separated from
pure per-frame time. Used as: blender -b cave.blend --python bench_prep.py -s 1830 -e 1831 -a"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM

T0 = time.time()
sc = bpy.context.scene
BST = os.environ.get("BENCH_STATE", "cozy_payoff"); ST.apply(BST); CM.set_pose(BST)
sc.render.filepath = "D:/3d shorts/_temp/bench/bench_####"
sc.render.use_overwrite = True
if os.environ.get("BENCH_PERSIST") == "1": sc.render.use_persistent_data = True
for kv in filter(None, os.environ.get("BENCH_OPT", "").split(",")):
    if kv == "pineshadow":
        for o in bpy.data.objects:
            if o.name.startswith("fir_sapling_medium"): o.visible_shadow = False
    if kv == "minorshadows":
        KEEP = {"SUN_Key", "SUN_Rim_Cool", "POINT_Fire_A", "SPOT_Flue_Rim"}
        for o in bpy.data.objects:
            if o.type == "LIGHT":
                if o.name not in KEEP: o.data.use_shadow = False
                o.hide_render = o.data.energy <= 0.0
r = sc.render
print(f"BENCH persist {sc.render.use_persistent_data} opt {os.environ.get('BENCH_OPT', '')} | settings {r.resolution_x}x{r.resolution_y}@{r.resolution_percentage}% taa {sc.eevee.taa_render_samples} "
      f"vol {sc.eevee.volumetric_samples} mb {r.use_motion_blur} {r.motion_blur_shutter} rt {sc.eevee.ray_tracing_options.resolution_scale}", flush=True)
_t = {}


def pre(s, *a):
    _t[s.frame_current] = time.time(); print(f"BENCH render_pre f{s.frame_current} t+{time.time()-T0:.2f}s", flush=True)


def post(s, *a):
    f = s.frame_current; print(f"BENCH render_write f{f} t+{time.time()-T0:.2f}s pure_frame_s {time.time()-_t.get(f, T0):.2f}", flush=True)


bpy.app.handlers.render_pre.append(pre)
bpy.app.handlers.render_write.append(post)
print(f"BENCH prep done t+{time.time()-T0:.2f}s", flush=True)
