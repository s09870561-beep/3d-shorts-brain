import bpy, time, os
sc = bpy.context.scene
sc.render.resolution_percentage = 50; sc.eevee.taa_render_samples = 8
sc.render.image_settings.file_format = "JPEG"
sc.frame_set(104)
def timed(tag):
    sc.render.filepath = rf"D:\3d shorts\bunker\renders\test\speed_{tag}_"
    t = time.time(); bpy.ops.render.render(write_still=True); print("SPEED", tag, round(time.time() - t, 1), "s", flush=True)
timed("base")
for n in ("GrassNear", "GrassFar", "GrassSlice"):
    o = bpy.data.objects.get(n)
    if o: o.hide_render = True
timed("nograss")
try:
    sc.eevee.use_raytracing = False
except Exception: pass
timed("nograss_noRT")
