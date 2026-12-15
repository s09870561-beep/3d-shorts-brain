import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; T = {}
def pre(s, *a): T["t"] = time.time()
def post(s, *a): print("FIN| f", s.frame_current, round(time.time() - T["t"], 1), "s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
for f, n in ((45, "final_f45"), (2150, "final_f2150")):
    sc.frame_set(f); r.filepath = "D:/3d shorts/basement/previews/leap/" + n + ".png"; bpy.ops.render.render(write_still=True)
r.use_overwrite = False; print("FIN| overwrite restored in memory only; file unchanged")
