# render_full.py (bg Blender): renders plan jobs [ja, jb) at full resolution.
#   blender -b leg_anim_v2.blend --python render_full.py -- <outroot> <spp> <ja> <jb>
# apply(f) is pure, so nothing is replayed. K>1 -> K moments spread over the 0.5-frame shutter,
# each at max(8, spp/K) samples, written to tmp/ and merged in linear light by run_full.py.
import bpy, sys, os, time, json, math
argv = sys.argv[sys.argv.index("--") + 1:]
ROOT, SPP, ja, jb = argv[0], int(argv[1]), int(argv[2]), int(argv[3])
P = json.load(open(os.path.join(ROOT, "plan.json")))["jobs"]
for d in ("frames", "tmp"): os.makedirs(os.path.join(ROOT, d), exist_ok=True)
log = open(os.path.join(ROOT, "render.log"), "a")

def final_path(f): return os.path.join(ROOT, "frames", f"f_{f:04d}.png")
def moment_paths(f, K): return [os.path.join(ROOT, "tmp", f"M_{f:04d}_{i:02d}of{K:02d}.png") for i in range(K)]
def moments(f, K, mode):
    if K == 1: return [float(f)]
    lo = {"fwd": f, "bwd": f - .5}.get(mode, f - .25)
    return [lo + (i + .5) / K * .5 for i in range(K)]
def done(f, K): return os.path.exists(final_path(f)) or (K > 1 and all(os.path.exists(p) for p in moment_paths(f, K)))

jobs = P[ja:jb]
todo = [j for j in jobs if not done(j[0], j[1])]
if not todo:
    log.write(f"jobs {ja}-{jb}: nothing to do\n"); log.close(); sys.exit(0)

t0 = time.time()
g = {"__name__": "cactus_bg"}
exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read(), g); exec(open("D:/3d shorts/stitches/scripts/leg/a_sec2.py").read(), g)
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = 100; r.use_motion_blur = False; r.use_persistent_data = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
r.image_settings.compression = 60

def at(t):
    sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t)); g["apply"](float(t))

log.write(f"jobs {ja}-{jb}: {len(todo)} to do, init+replay {time.time() - t0:.1f}s\n"); log.flush()
for f, K, mode in jobs:
    if done(f, K):
        continue
    ts = moments(f, K, mode); outs = [final_path(f)] if K == 1 else moment_paths(f, K)
    sc.eevee.taa_render_samples = SPP if K == 1 else max(8, int(math.ceil(SPP / K)))
    t1 = time.time()
    for t, out in zip(ts, outs):
        at(t)
        if os.path.exists(out): continue
        r.filepath = out + ".part.png"; bpy.ops.render.render(write_still=True)
        os.replace(out + ".part.png", out)
    log.write(f"{f} K{K} {mode} {time.time() - t1:.1f}s\n"); log.flush()
log.write(f"jobs {ja}-{jb} DONE {time.time() - t0:.0f}s\n"); log.close()
