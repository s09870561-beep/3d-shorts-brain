import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; frames = [int(x) for x in a[0].split(",")]; out = os.path.abspath(a[1]); pct = int(a[2]) if len(a) > 2 else 25
spp = int(a[3]) if len(a) > 3 else 4
sc = bpy.context.scene; r = sc.render; e = sc.eevee
r.resolution_percentage = pct; e.taa_render_samples = spp; e.use_raytracing = False; r.use_motion_blur = False; e.volumetric_samples = 16
r.use_overwrite = True; os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, f"p_{f:04d}.png"); bpy.ops.render.render(write_still=True)
print("PREV done", len(frames))
