"""Production benchmark: blender -b dam.blend --python dm_bench.py -- <state> <outdir> [frames=2]
Renders N consecutive FULL 1080x1920 frames at the locked production samples in ONE process (persistent data),
printing per-frame wall time. Frame 1 includes shader compile; frame 2+ = true production s/frame."""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_states as ST, dm_cam as CM, dm_perf as PF
a = sys.argv[sys.argv.index("--") + 1:]
state, outdir = a[0], a[1]; nfr = int(a[2]) if len(a) > 2 else 2
sc = bpy.context.scene
ANIM = os.environ.get("BENCH_FRAMES")                 # "a-b": benchmark the baked Gate-4 timeline as-is (no state/pose override)
if not ANIM: ST.apply(state, flow=None); CM.set_pose(state)
if os.environ.get('PERF', '1') != '0': PF.apply(bpy.context.scene)
os.makedirs(outdir, exist_ok=True)
sc.render.resolution_percentage = 100
sc.render.use_overwrite = True; sc.render.use_persistent_data = os.environ.get('BENCH_PD', '1') != '0'
for _p in filter(None, os.environ.get('BENCH_HIDE', '').split(',')):
    for _o in sc.objects:
        if _o.name.startswith(_p): _o.hide_render = True
if os.environ.get('BENCH_MB') == '0': sc.render.use_motion_blur = False
if os.environ.get('BENCH_VT'): sc.eevee.volumetric_tile_size = os.environ['BENCH_VT']
if os.environ.get('BENCH_POOL'): sc.eevee.shadow_pool_size = os.environ['BENCH_POOL']
sc.render.filepath = os.path.join(outdir, f"{state}_####")
sc.frame_start = 300; sc.frame_end = 300 + nfr - 1
if ANIM: sc.frame_start, sc.frame_end = map(int, ANIM.split("-"))
T = {}
def pre(s, *_): T["t"] = time.time()
def post(s, *_): print(f"BENCH frame {s.frame_current} {time.time() - T['t']:.1f} s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
print(f"BENCH start {state} {sc.render.resolution_x}x{sc.render.resolution_y} spp {sc.eevee.taa_render_samples} "
      f"RT {sc.eevee.ray_tracing_options.resolution_scale}", flush=True)
bpy.ops.render.render(animation=True)
