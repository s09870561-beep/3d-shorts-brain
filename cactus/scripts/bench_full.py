import bpy, os, sys, time
g = {"__name__": "cactus_bg"}
exec(open("D:/3d shorts/cactus/scripts/bg_init.py", encoding="utf-8").read(), g)
sc = bpy.context.scene; r = sc.render; r.resolution_percentage = 100
sc.render.use_persistent_data = True
out = "D:/3d shorts/_temp/cactus_bench/"; os.makedirs(out, exist_ok=True)
sc.frame_set(894); g["apply"](894.)
last = 1
for f, spps in ((65, (32, 64)), (250, (32, 64)), (460, (32, 64)), (720, (32, 64))):
    for x in range(last, f): sc.frame_set(x); g["apply"](float(x))
    last = f
    for s in spps:
        sc.frame_set(f); g["apply"](float(f)); sc.eevee.taa_render_samples = s
        t = time.time(); r.filepath = out + "f%04d_%d.png" % (f, s); bpy.ops.render.render(write_still=True)
        print("BENCH", f, s, round(time.time() - t, 1), "s", flush=True)
