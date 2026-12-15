"""Gate-4 render overrides IN MEMORY ONLY (dam.blend is never saved; it keeps production 1080x1920/32spp/RT 1:2/MB).
blender -b dam.blend --python dm_animatic.py -- <mode anim|still> <outdir> <frames: a-b | f1,f2,..> [name1,name2,..]
anim : 360x640, 4 spp, ray tracing OFF, motion blur OFF   (animatic)
still: 540x960, 16 spp, ray tracing ON (RT 1:2), production motion blur"""
import bpy, sys, os, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_perf as PF
a = sys.argv[sys.argv.index("--") + 1:]
mode, outd, spec = a[0], a[1], a[2]
names = a[3].split(",") if len(a) > 3 else None
frames = list(range(int(spec.split("-")[0]), int(spec.split("-")[1]) + 1)) if "-" in spec else [int(f) for f in spec.split(",")]
os.makedirs(outd, exist_ok=True)
sc = bpy.context.scene; r = sc.render; ee = sc.eevee
PF.apply(sc)
r.resolution_percentage = 100
if mode == "fast":                                  # option C (director 2026-12-03): + shadows off, distant forest hidden
    r.resolution_x, r.resolution_y = 360, 640; ee.taa_render_samples = 4
    ee.use_raytracing = False; r.use_motion_blur = False
    try: ee.use_shadows = False
    except AttributeError: pass
    for L_ in bpy.data.lights: L_.use_shadow = False
    for o in sc.objects:
        if o.name.startswith("FOL_") and o.name.endswith("L2"): o.hide_render = True
elif mode == "anim":
    r.resolution_x, r.resolution_y = 360, 640; ee.taa_render_samples = 4
    ee.use_raytracing = False; r.use_motion_blur = False
else:
    r.resolution_x, r.resolution_y = 540, 960; ee.taa_render_samples = 16
    ee.use_raytracing = True
r.use_persistent_data = True; r.use_overwrite = True
r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
t0 = time.time()
for i, f in enumerate(frames):
    sc.frame_set(f)
    r.filepath = os.path.join(outd, names[i] if names else f"f{f:04d}.png")
    t = time.time(); bpy.ops.render.render(write_still=True)
    print(f"RENDER {mode} f{f} {time.time() - t:.1f} s", flush=True)
print(f"DONE {len(frames)} frames {time.time() - t0:.0f} s", flush=True)
