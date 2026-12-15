import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; T = {}
def pre(s, *a): T["t"] = time.time()
def post(s, *a): print("SR| f", s.frame_current, round(time.time() - T["t"], 1), "s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
P = "D:/3d shorts/basement/previews/preflight/"; B = "D:/3d shorts/_temp/bench/"
for f, path in ((885, P + "patch_f885_backfill.png"), (1865, P + "patch_f1865_tornado.png"), (911, B + "seam_0911.png"), (1847, B + "seam_1847.png"), (879, B + "seam_0879.png"), (1882, B + "seam_1882.png")):
    sc.frame_set(f); r.filepath = path; bpy.ops.render.render(write_still=True)
