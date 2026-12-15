import bpy, time, gpu, shutil
sc = bpy.context.scene; r = sc.render; T = {}
def pre(scene, *a): T["t"] = time.perf_counter()
def post(scene, *a): T.setdefault("times", []).append((scene.frame_current, time.perf_counter() - T["t"]))
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
sc.frame_start, sc.frame_end = 1635, 1644
r.filepath = "D:/3d shorts/_temp/bench/b_"; r.use_overwrite = True
t0 = time.perf_counter(); bpy.ops.render.render(animation=True); tot = time.perf_counter() - t0
try: print("BN| GPU vendor:", gpu.platform.vendor_get(), "| renderer:", gpu.platform.renderer_get(), "| backend:", gpu.platform.backend_type_get(), "| device:", gpu.platform.device_type_get())
except Exception as ex: print("BN| gpu query failed", ex)
for f, t in T["times"]: print(f"BN| f{f} {t:.1f}s")
ts = [t for _, t in T["times"]]
print(f"BN| total {tot:.1f}s first {ts[0]:.1f}s steady-mean {sum(ts[1:])/len(ts[1:]):.1f}s")
shutil.copy("D:/3d shorts/_temp/bench/b_1640.png", "D:/3d shorts/basement/previews/spot/spot_f1640_fast.png")
