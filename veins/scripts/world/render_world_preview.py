# background preview render (resumable): blender -b veins_world.blend --python render_world_preview.py -- <pct> <spp> <a> <b>
import bpy, sys, os, time
argv = sys.argv[sys.argv.index("--") + 1:]
pct, spp, a, b = int(argv[0]), int(argv[1]), int(argv[2]), int(argv[3])
OUT = os.environ.get("VOUT", "D:/3d shorts/veins/preview/world_frames/"); os.makedirs(OUT, exist_ok=True)
log = open("D:/3d shorts/veins/preview/render_world.log", "a")
todo = [f for f in range(a, b + 1) if not os.path.exists(OUT + f"f_{f:04d}.png")]
if not todo:
    log.write(f"chunk {a}-{b} already done\n"); log.close(); sys.exit(0)
t0 = time.time()
g = {"__name__": "vbg"}
exec(open("D:/3d shorts/veins/scripts/world/bg_init.py", encoding="utf-8").read(), g)
log.write(f"chunk {a}-{b}: init {time.time() - t0:.1f}s\n"); log.flush()
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = pct; sc.eevee.taa_render_samples = spp; r.use_motion_blur = False
for f in todo:
    t = time.time(); g["state"](f); t1 = time.time()
    r.filepath = OUT + f"f_{f:04d}.png"; bpy.ops.render.render(write_still=True)
    log.write(f"{f} state {t1 - t:.2f} render {time.time() - t1:.2f}\n"); log.flush()
log.write(f"chunk {a}-{b} DONE\n"); log.close()
