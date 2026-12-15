import bpy, time, sys
argv = sys.argv[sys.argv.index("--") + 1:]; frames = [int(x) for x in argv[0].split(",")]; nograss_from = int(argv[1])
sc = bpy.context.scene; r = sc.render; r.use_overwrite = True
T = {}
def pre(s, *a): T["t"] = time.time()
def post(s, *a): print("TM| f", s.frame_current, "grass", not bpy.data.objects["Grass_Lip_Strip"].hide_render, round(time.time() - T["t"], 1), flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
for i, f in enumerate(frames):
    if i >= nograss_from: bpy.data.objects["Grass_Lip_Strip"].hide_render = True
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/t_%04d_%d.png" % (f, i)
    bpy.ops.render.render(write_still=True)
