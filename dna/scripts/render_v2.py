"""v2 (2026-12-18: face fill + Milky Way backdrop): re-renders only the lawn + space frames in render_v2_frames.json into render_v2.
Final full-quality render: 1080x1920 PNG, EEVEE (RT resolution_scale 2), motion blur shutter 0.5 at START
(set swaps never smear), steps per frame from render_full/blur_plan.json. Resumable (skips written frames).
blender -b dna.blend -P scripts/render_final.py -- START END [SAMPLES]"""
import bpy, os, sys, json, time

argv = sys.argv[sys.argv.index("--") + 1:]
f0, f1 = int(argv[0]), int(argv[1]); spp = int(argv[2]) if len(argv) > 2 else 64
OUT = os.environ.get("DNA_OUT", r"D:\3d shorts\dna\render_v2"); PLAN = r"D:\3d shorts\dna\render_full\blur_plan.json"
ONLY = set(json.load(open(os.environ.get("DNA_ONLY", r"D:\3d shorts\dna\render_v2_frames.json"))))   # v3: DNA_OUT/DNA_ONLY override
os.makedirs(OUT, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.image_settings.media_type = "IMAGE"
r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGB"; r.image_settings.color_depth = "8"
r.image_settings.compression = 40; r.image_settings.color_management = "FOLLOW_SCENE"
r.use_motion_blur = os.environ.get("DNA_NOMB") != "1"; r.motion_blur_shutter = 0.5; r.motion_blur_position = "START"
r.use_persistent_data = True
sc.eevee.taa_render_samples = spp
sc.eevee.ray_tracing_options.resolution_scale = "2" if isinstance(sc.eevee.ray_tracing_options.resolution_scale, str) else 2
sc.camera = bpy.data.objects["CAM_MAIN"]
steps = {int(k): v for k, v in json.load(open(PLAN))["steps"].items()}
for f in range(f0, f1 + 1):
    path = os.path.join(OUT, f"f{f:04d}.png")
    if f not in ONLY or os.path.exists(path):
        continue
    t = time.time()
    sc.eevee.motion_blur_steps = steps.get(f, 2)
    sc.frame_set(f)
    r.filepath = os.path.join(OUT, f"tmp_{f0}.png")
    bpy.ops.render.render(write_still=True)
    os.replace(r.filepath, path)
    with open(os.path.join(OUT, "log.txt"), "a") as lg:
        lg.write(f"{f} steps={steps.get(f, 2)} {time.time() - t:.1f}s {time.strftime('%H:%M:%S')}\n")
    print("DONE", f, flush=True)
