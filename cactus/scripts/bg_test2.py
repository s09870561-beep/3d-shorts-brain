import bpy, os, sys, time
g = {"__name__": "cactus_bg"}
exec(open("D:/3d shorts/cactus/scripts/bg_init.py", encoding="utf-8").read(), g)
sc = bpy.context.scene; r = sc.render
def warm(upto):
    t0 = time.time(); sc.frame_set(894); g["apply"](894.)
    for f in range(1, upto): sc.frame_set(f); g["apply"](float(f))
    return time.time() - t0
r.resolution_percentage = 50; sc.eevee.taa_render_samples = 16
out = "D:/3d shorts/_temp/cactus_bgtest/"
for f in (720, 866, 338, 65):
    print("WARM", f, round(warm(f), 1), "s")
    sc.frame_set(f); g["apply"](float(f)); r.filepath = out + "w%04d.png" % f; bpy.ops.render.render(write_still=True)
