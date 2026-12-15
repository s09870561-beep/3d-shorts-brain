# bg test: namespace parity + a few 50%/16spp frames to compare with the GUI preview frames.
import bpy, os, sys, time
t0 = time.time()
g = {"__name__": "cactus_bg"}
exec(open("D:/3d shorts/cactus/scripts/bg_init.py", encoding="utf-8").read(), g)
print("INIT", round(time.time() - t0, 1), "s  mismatch:", g["BG_FN_MISMATCH"], " missing:", g["BG_FN_MISSING"])
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = 50; sc.eevee.taa_render_samples = 16
out = "D:/3d shorts/_temp/cactus_bgtest/"; os.makedirs(out, exist_ok=True)
for f in [int(x) for x in sys.argv[sys.argv.index("--") + 1:]]:
    t1 = time.time(); sc.frame_set(f); g["apply"](float(f))
    r.filepath = out + "%04d.png" % f; bpy.ops.render.render(write_still=True)
    print("FRAME", f, round(time.time() - t1, 1), "s")
