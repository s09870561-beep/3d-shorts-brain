"""Final full-quality render: 1080x1920 PNG, EEVEE, RT resolution_scale 2, motion blur shutter 0.5 at START
(set swaps at shot cuts never smear; go() takes the fractional frame of every blur step). Resumable.
blender -b lucas.blend -P scripts/render_final.py -- START END [SAMPLES]"""
import bpy, os, sys, time
argv = sys.argv[sys.argv.index("--") + 1:]
f0, f1 = int(argv[0]), int(argv[1]); spp = int(argv[2]) if len(argv) > 2 else 48
OUT = os.environ.get("LUCAS_OUT", r"D:\3d shorts\lucas\render_full")
os.makedirs(OUT, exist_ok=True)
for s_ in ("s_load.py", "h_handler.py"):
    exec(compile(open(os.path.join(r"D:\3d shorts\lucas\scripts", s_), encoding="utf8").read(), s_, "exec"))
sc = bpy.context.scene; r = sc.render; ee = sc.eevee
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
try: r.image_settings.media_type = "IMAGE"
except Exception: pass
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"; r.image_settings.compression = 40
try: r.image_settings.color_management = "FOLLOW_SCENE"
except Exception: pass
r.use_motion_blur = os.environ.get("LUCAS_NOMB") != "1"; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.use_persistent_data = True
ee.taa_render_samples = spp
try: ee.ray_tracing_options.resolution_scale = "2" if isinstance(ee.ray_tracing_options.resolution_scale, str) else 2
except Exception: pass
try: ee.shadow_pool_size = "1024"          # S08b street fly-in overflowed the default pool (3744 / 2048 pages)
except Exception as e: print("shadow pool", e)
try: ee.use_bokeh_jittered = True; ee.bokeh_overblur = 3.0   # true-sample DoF: no pale halos round blurred balloons
except Exception as e: print("jitter", e)
sc.camera = bpy.data.objects["CAM"]
# blur steps: whips and fast camera moves get true sub-frame samples, the rest a light blur (the handler runs go(frame + subframe))
FAST = [(48, 58), (109, 120), (284, 293), (360, 376), (566, 592), (638, 680), (700, 712), (811, 836), (884, 895), (1027, 1035), (1048, 1062)]
NOMB = [tuple(int(v) for v in x.split("-")) for x in os.environ.get("LUCAS_NOMB_RANGES", "").split(",") if x]
def steps(f): return 8 if any(a <= f <= b for a, b in FAST) else 3
MB = os.environ.get("LUCAS_NOMB") != "1"
for f in range(f0, f1 + 1):
    path = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(path): continue
    t = time.time(); r.use_motion_blur = MB and not any(a <= f <= b for a, b in NOMB)
    ee.motion_blur_steps = steps(f)
    sc.frame_set(f)
    r.filepath = os.path.join(OUT, f"tmp_{f0}.png")
    bpy.ops.render.render(write_still=True)
    os.replace(r.filepath, path)
    with open(os.path.join(OUT, "log.txt"), "a") as lg: lg.write(f"{f} steps={steps(f)} {time.time() - t:.1f}s {time.strftime('%H:%M:%S')}\n")
    print("DONE", f, flush=True)
