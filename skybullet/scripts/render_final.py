"""Final full-quality render: 1080x1920 PNG, EEVEE, RT resolution_scale 2, motion blur shutter 0.5 at START
(set swaps at shot cuts never smear; go() takes the fractional frame of every blur step). Resumable.
blender -b skybullet.blend -P scripts/render_final.py -- START END [SAMPLES]"""
import bpy, os, sys, time
argv = sys.argv[sys.argv.index("--") + 1:]
f0, f1 = int(argv[0]), int(argv[1]); spp = int(argv[2]) if len(argv) > 2 else 48
OUT = os.environ.get("SKY_OUT", r"D:\3d shorts\skybullet\render_full")
os.makedirs(OUT, exist_ok=True)
exec(compile(open(r"D:\3d shorts\skybullet\scripts\s_load.py", encoding="utf8").read(), "s_load", "exec"))
sc = bpy.context.scene; r = sc.render; ee = sc.eevee
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
try: r.image_settings.media_type = "IMAGE"
except Exception: pass
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"; r.image_settings.compression = 40
try: r.image_settings.color_management = "FOLLOW_SCENE"
except Exception: pass
r.use_motion_blur = os.environ.get("SKY_NOMB") != "1"; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.use_persistent_data = True
ee.taa_render_samples = spp
try: ee.ray_tracing_options.resolution_scale = "2" if isinstance(ee.ray_tracing_options.resolution_scale, str) else 2
except Exception: pass
try: ee.shadow_pool_size = "1024"          # S08b street fly-in overflowed the default pool (3744 / 2048 pages)
except Exception as e: print("shadow pool", e)
try: ee.use_bokeh_jittered = True; ee.bokeh_overblur = 3.0   # true-sample DoF: no pale halos round blurred balloons
except Exception as e: print("jitter", e)
sc.camera = bpy.data.objects["CAM"]
# blur steps: fast camera / bullet moments get true sub-frame samples, the rest a light blur
FAST = [(1, 8), (20, 67), (105, 125), (151, 165), (340, 352), (527, 560), (562, 600), (650, 700), (975, 1000), (1160, 1200)]
# the balloon chase (20-67): EEVEE's blur turns the defocused balloons whipping past into hard-edged pale shells,
# and sub-frame averaging leaves visible copies (tested 2026-12-17), so those frames render without motion blur
NOMB = [(20, 67)]
def steps(f): return 8 if any(a <= f <= b for a, b in FAST) else 3
MB = os.environ.get("SKY_NOMB") != "1"
import json   # v2 2026-12-18: SKY_ONLY = json list of frames to render (partial re-render into SKY_OUT)
ONLY = set(json.load(open(os.environ["SKY_ONLY"]))) if os.environ.get("SKY_ONLY") else None
for f in range(f0, f1 + 1):
    path = os.path.join(OUT, f"f{f:04d}.png")
    if os.path.exists(path) or (ONLY is not None and f not in ONLY): continue
    t = time.time(); r.use_motion_blur = MB and not any(a <= f <= b for a, b in NOMB)
    ee.motion_blur_steps = steps(f)
    sc.frame_set(f)
    r.filepath = os.path.join(OUT, f"tmp_{f0}.png")
    bpy.ops.render.render(write_still=True)
    os.replace(r.filepath, path)
    with open(os.path.join(OUT, "log.txt"), "a") as lg: lg.write(f"{f} steps={steps(f)} {time.time() - t:.1f}s {time.strftime('%H:%M:%S')}\n")
    print("DONE", f, flush=True)
