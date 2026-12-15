import bpy, time
sc = bpy.context.scene; r = sc.render; e = sc.eevee; r.use_overwrite = True
def run(tag, f):
    sc.frame_set(f); r.filepath = "D:/3d shorts/_temp/bench/prof3_%s.png" % tag; t = time.time(); bpy.ops.render.render(write_still=True)
    print("PF3|", tag, round(time.time() - t, 1), flush=True)
T = [o for o in bpy.data.objects if o.name.startswith("Tree_Yard")]
run("warm", 1024); run("f1024_base", 1024)
for o in T: o.hide_render = True
run("f1024_notrees", 1024)
for o in T: o.hide_render = False
run("f2150_base", 2150)
for o in T: o.visible_shadow = False
run("f2150_tree_noshadow", 2150)
for o in T: o.visible_shadow = True
e.light_threshold = 0.03; run("f2150_lt03", 2150)
e.light_threshold = 0.05; run("f2150_lt05", 2150)
