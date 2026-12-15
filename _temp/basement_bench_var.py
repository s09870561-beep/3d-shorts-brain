import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]; tile, vs, vend, tag = a[0], int(a[1]), float(a[2]), a[3]
sc = bpy.context.scene; e = sc.eevee; r = sc.render
e.volumetric_tile_size = tile; e.volumetric_samples = vs; e.volumetric_end = vend
T = {}
def pre(s, *x): T["t"] = time.perf_counter()
def post(s, *x): T.setdefault("ts", []).append(time.perf_counter() - T["t"])
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
sc.frame_start, sc.frame_end = 1639, 1640; r.use_overwrite = True; r.filepath = f"D:/3d shorts/_temp/bench/v_{tag}_"
bpy.ops.render.render(animation=True)
print(f"BV| {tag} tile{tile} vsamp{vs} vend{vend}: first {T['ts'][0]:.1f}s steady {T['ts'][1]:.1f}s")
