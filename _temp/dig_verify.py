import bpy, time, os
sc = bpy.context.scene; r = sc.render; e = sc.eevee; r.use_overwrite = True
dig = [o for o in bpy.data.objects if o.name.startswith("DIG_")]
def rend(f, path):
    sc.frame_set(f); r.filepath = path; t = time.time(); bpy.ops.render.render(write_still=True); return time.time() - t
rend(18, "D:/3d shorts/_temp/bench/dig_warm.png")
res = {}
for f in (18, 30):
    a = rend(f, "D:/3d shorts/basement/previews/leap/dig_f18.png" if f == 18 else "D:/3d shorts/_temp/bench/dig_on_30.png")
    hr = {o.name: o.hide_render for o in dig}
    for o in dig:
        o.animation_data.action_slot  # keep
    mute = []
    for o in dig:
        for fc in [fc for fc in (o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves) if fc.data_path == "hide_render"]: fc.mute = True; mute.append(fc)
        o.hide_render = True
    b = rend(f, "D:/3d shorts/_temp/bench/dig_off_%d.png" % f)
    for fc in mute: fc.mute = False
    print("DV| f%d full-res: dig ON %.1f s | dig OFF %.1f s | delta %+.2f s" % (f, a, b, a - b), flush=True)
r.resolution_percentage = 50; e.taa_render_samples = 8
out = "D:/3d shorts/_temp/dig_prev"; os.makedirs(out, exist_ok=True)
t = time.time()
for f in range(1, 61):
    sc.frame_set(f); r.filepath = f"{out}/{f:04d}.png"; bpy.ops.render.render(write_still=True)
print("DV| preview 60 frames at 540x960/8spp in %.0f s (file NOT saved; production settings untouched on disk)" % (time.time() - t), flush=True)
