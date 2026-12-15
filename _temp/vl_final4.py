import bpy, time, os
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
OUT = "D:/3d shorts/basement/previews/leap/"; os.makedirs(OUT, exist_ok=True)
T = {}
def pre(s, *a): T["t"] = time.time()
def post(s, *a): print("LEAP| f", s.frame_current, round(time.time() - T["t"], 1), "s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
t0 = time.time()
for f, n in ((45, "leap_f45_hook"), (171, "leap_f171_mud"), (1024, "leap_f1024_sump"), (2150, "leap_f2150_payoff")):
    sc.frame_set(f); r.filepath = OUT + n + ".png"; bpy.ops.render.render(write_still=True)
print("LEAP| total in-process", round(time.time() - t0, 1), "spp", sc.eevee.taa_render_samples, "vsamp", sc.eevee.volumetric_samples, "mb", r.use_motion_blur, r.resolution_x, r.resolution_y, r.resolution_percentage, flush=True)
