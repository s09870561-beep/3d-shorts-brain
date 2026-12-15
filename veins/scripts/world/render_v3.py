# render_v3.py (inside background Blender): renders plan jobs that are not done yet.
# blender -b veins_world.blend --python render_v3.py -- <outroot> <pct> <spp_full> <job_a> <job_b> [stride]
# job = [f, K, variant]; K moments over a 0.5-frame shutter (forward-only on the frames right after a camera-space switch)
# outputs: <outroot>/frames/f_####.png (main), <outroot>/var/{N,S}_####.png, sub moments in <outroot>/tmp/ (merged by run_v3.py)
import bpy, sys, os, time, json, math
argv = sys.argv[sys.argv.index("--") + 1:]
ROOT, pct, SPP, ja, jb = argv[0], int(argv[1]), int(argv[2]), int(argv[3]), int(argv[4])
stride = int(argv[5]) if len(argv) > 5 else 1
P = json.load(open(os.environ.get("V3_PLAN", "D:/3d shorts/veins/render_v3/plan.json")))
jobs = P["jobs"][ja:jb]
for d in ("frames", "var", "tmp"): os.makedirs(os.path.join(ROOT, d), exist_ok=True)
log = open(os.path.join(ROOT, "render.log"), "a")
FWD = {1014, 1060}           # first frame after a camera-space switch: shutter opens on the frame, never before it

def final_path(f, var):
    return os.path.join(ROOT, "frames", f"f_{f:04d}.png") if var is None else os.path.join(ROOT, "var", f"{var}_{f:04d}.png")
def moment_paths(f, K, var):
    pre = "M" if var is None else var
    return [os.path.join(ROOT, "tmp", f"{pre}_{f:04d}_{i:02d}of{K:02d}.png") for i in range(K)]
def moments(f, K, var):
    if K == 1: return [float(f)]
    lo = f if (var is None and f in FWD) or (var == "N" and f == 1060) else f - .25
    return [lo + (i + .5) / K * .5 for i in range(K)]

todo = []
for f, K, var in jobs:
    if stride > 1 and (f - 1) % stride: continue
    if os.path.exists(final_path(f, var)): continue
    if K > 1 and all(os.path.exists(p) for p in moment_paths(f, K, var)): continue
    todo.append((f, K, var))
if not todo:
    log.write(f"jobs {ja}-{jb}: nothing to do\n"); log.close(); sys.exit(0)

t0 = time.time()
g = {"__name__": "vbg"}
exec(open("D:/3d shorts/veins/scripts/world/bg_init.py", encoding="utf-8").read(), g)
exec(open("D:/3d shorts/veins/scripts/world/v3.py", encoding="utf-8").read(), g)
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = pct; r.use_motion_blur = False
r.image_settings.color_management = "FOLLOW_SCENE"
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"; r.image_settings.compression = 15
log.write(f"jobs {ja}-{jb}: {len(todo)} to do, init {time.time() - t0:.1f}s\n"); log.flush()
from bpy_extras.object_utils import world_to_camera_view
for f, K, var in todo:
    g["VARIANT"] = var
    ts = moments(f, K, var); outs = [final_path(f, var)] if K == 1 else moment_paths(f, K, var)
    sc.eevee.taa_render_samples = SPP if K == 1 else max(6, int(math.ceil(SPP / K)))
    t1 = time.time()
    for t, out in zip(ts, outs):
        if os.path.exists(out): continue
        g["state"](t)
        r.filepath = out; bpy.ops.render.render(write_still=True)
    if var == "N" and f >= 1060:        # where the hero egg sits on screen (iris centre for the loop composite)
        g["state"](float(f))
        egg = bpy.data.objects[bpy.app.driver_namespace["vw_nest"]["egg"]]
        c = sum((egg.matrix_world @ __import__("mathutils").Vector(b) for b in egg.bound_box), __import__("mathutils").Vector()) / 8
        p = world_to_camera_view(sc, bpy.data.objects["Camera"], c)
        json.dump({"x": p.x, "y": p.y}, open(os.path.join(ROOT, "var", f"N_{f:04d}.json"), "w"))
    log.write(f"{var or 'M'} {f} K{K} {time.time() - t1:.1f}s\n"); log.flush()
g["VARIANT"] = None
log.write(f"jobs {ja}-{jb} DONE\n"); log.close()
