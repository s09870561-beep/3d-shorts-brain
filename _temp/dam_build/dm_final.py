"""Gate 6 final render: production settings exactly as saved in dam.blend (1080x1920, 32 spp, RT 1:2, motion blur 0.5)
+ dm_perf (solid leaf shadows, as benchmarked). PNG sequence, resumable (no overwrite + placeholders). Never saves.
blender -b dam.blend --python dm_final.py -- <outdir> <start> <end> [prefix=dam_]"""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_perf as PF
a = sys.argv[sys.argv.index("--") + 1:]
outd, s, e = a[0], int(a[1]), int(a[2]); pre_ = a[3] if len(a) > 3 else "dam_"; os.makedirs(outd, exist_ok=True)
sc = bpy.context.scene; r = sc.render
PF.apply(sc)
assert (r.resolution_x, r.resolution_y, r.resolution_percentage) == (1080, 1920, 100), "production resolution changed!"
assert sc.eevee.taa_render_samples == 32 and r.use_motion_blur, "production settings changed!"
r.use_persistent_data = True; r.use_overwrite = False; r.use_placeholder = True
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
r.image_settings.compression = 15; r.image_settings.color_management = "FOLLOW_SCENE"
r.filepath = os.path.join(outd, pre_ + "####")
sc.frame_start, sc.frame_end, sc.frame_step = s, e, 1
T = {}
def pre(sc_, *_): T["t"] = time.time()
def post(sc_, *_): print(f"FINAL f{sc_.frame_current} {time.time() - T['t']:.1f} s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
bpy.ops.render.render(animation=True); print(f"CHUNK DONE {s}-{e}", flush=True)
