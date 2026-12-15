import bpy, time
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True; T = {}
def pre(s, *a): T["t"] = time.time()
def post(s, *a): print("F2| f", s.frame_current, round(time.time() - T["t"], 1), "s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
for f, path in ((861, "D:/3d shorts/basement/previews/preflight/fix_f861_tar.png"), (1800, "D:/3d shorts/basement/previews/preflight/fix_f1800_strap.png")):
    sc.frame_set(f); r.filepath = path; bpy.ops.render.render(write_still=True)
