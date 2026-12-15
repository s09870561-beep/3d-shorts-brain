"""Option C animatic (director 2026-12-03), IN-MEMORY overrides only (dam.blend never saved):
360x640, 4 spp, RT off, MB off, shadows off, distant forest (FOL_*L2) hidden, every 2nd frame, ONE animation job
(persistent data reused across frames). Resumable: existing PNGs are skipped (no overwrite + placeholders).
blender -b dam.blend --python dm_animatic_fast.py -- <outdir> <start> <end> [step=2]"""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_perf as PF
a = sys.argv[sys.argv.index("--") + 1:]
outd, s, e = a[0], int(a[1]), int(a[2]); step = int(a[3]) if len(a) > 3 else 2
os.makedirs(outd, exist_ok=True)
sc = bpy.context.scene; r = sc.render; ee = sc.eevee
PF.apply(sc)
r.resolution_x, r.resolution_y, r.resolution_percentage = 360, 640, 100
ee.taa_render_samples = 4; ee.use_raytracing = False; r.use_motion_blur = False
try: ee.use_shadows = False
except AttributeError: pass
for L_ in bpy.data.lights: L_.use_shadow = False
for o in sc.objects:
    if o.name.startswith("FOL_") and o.name.endswith("L2"): o.hide_render = True
r.use_persistent_data = True; r.use_overwrite = False; r.use_placeholder = True
r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
r.filepath = os.path.join(outd, "f####")
sc.frame_start, sc.frame_end, sc.frame_step = s, e, step
T = {}
def pre(sc_, *_): T["t"] = time.time()
def post(sc_, *_): print(f"RENDER f{sc_.frame_current} {time.time() - T['t']:.1f} s", flush=True)
bpy.app.handlers.render_pre.append(pre); bpy.app.handlers.render_post.append(post)
t0 = time.time(); bpy.ops.render.render(animation=True); print(f"DONE {s}-{e} {time.time() - t0:.0f} s", flush=True)
