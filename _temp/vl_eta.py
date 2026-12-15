import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; T = {}; out = []
def pre(s, *a): T["t"] = time.time()
def post(s, *a): dt = time.time() - T["t"]; out.append(dt); print("ETA| f", s.frame_current, round(dt, 1), flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
for f in (46, 300, 500, 700, 900, 1150, 1300, 1450, 1600, 1750, 1900, 2050):
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/eta_%04d.png" % f; bpy.ops.render.render(write_still=True)
s = out[1:]; print("ETA| mean excl first", round(sum(s) / len(s), 2), "min", round(min(s), 1), "max", round(max(s), 1))
