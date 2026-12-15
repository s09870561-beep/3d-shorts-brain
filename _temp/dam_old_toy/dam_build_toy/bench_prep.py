"""Frame-2 benchmark at LOCKED production settings (1080x1920 @100 %, 24 spp, motion blur), state/pose via env.
blender -b dam.blend --python bench_prep.py -s 1 -e 2 -a   (frame 1 = shader compile, frame 2 = pure per-frame cost)"""
import bpy, sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dm_states as ST, dm_cam as CM
T0 = time.time(); sc = bpy.context.scene
st = os.environ.get("BENCH_STATE", "payoff"); ST.apply(st); CM.set_pose(os.environ.get("BENCH_POSE", st))
sc.render.filepath = "D:/3d shorts/_temp/dam_build/bench/bench_####"; sc.render.use_overwrite = True
for kv in filter(None, os.environ.get("BENCH_OPT", "").split(",")):
    k, _, v = kv.partition("=")
    if k == "rt": sc.eevee.use_raytracing = v == "1"
    if k == "nocomp": sc.render.use_compositing = False
    if k == "nomb": sc.render.use_motion_blur = False
    if k == "lt": sc.eevee.light_threshold = float(v)
    if k == "shadowres":
        for o in bpy.data.objects:
            if o.type == "LIGHT": o.data.shadow_resolution_limit = float(v)
r = sc.render
print(f"BENCH state {st} | {r.resolution_x}x{r.resolution_y}@{r.resolution_percentage}% taa {sc.eevee.taa_render_samples} rt {sc.eevee.use_raytracing} "
      f"mb {r.use_motion_blur} {r.motion_blur_shutter} comp {r.use_compositing} persist {r.use_persistent_data} lt {sc.eevee.light_threshold}", flush=True)
_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a): print(f"BENCH f{s.frame_current} pure_frame_s {time.time()-_t.get(s.frame_current, T0):.2f}", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_write.append(post)
