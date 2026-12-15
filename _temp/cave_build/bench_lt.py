import bpy, time
sc = bpy.context.scene; r = sc.render; ee = sc.eevee
r.filepath = "D:/3d shorts/_temp/bench/lt_####"; r.use_overwrite = True
print("LT base light_threshold", ee.light_threshold, flush=True)
LAB = {1830: "warm", 1831: "base 0.01", 1832: "light_threshold 0.03", 1833: "light_threshold 0.03", 1834: "light_threshold 0.05"}
def fc(s, *a):
    f = s.frame_current
    ee.light_threshold = 0.05 if f >= 1834 else (0.03 if f >= 1832 else 0.01)
_t = {}
def pre(s, *a): _t[s.frame_current] = time.time()
def post(s, *a): print(f"LT f{s.frame_current} {LAB.get(s.frame_current, ''):24s} {time.time() - _t[s.frame_current]:6.2f}s", flush=True)
bpy.app.handlers.frame_change_pre.append(fc); bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_write.append(post)
