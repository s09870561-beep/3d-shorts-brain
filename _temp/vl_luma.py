import bpy, sys, os
a = sys.argv[sys.argv.index("--") + 1:]; frames = [int(x) for x in a[0].split(",")]; out = os.path.abspath(a[1]); pct = int(a[2])
sc = bpy.context.scene; r = sc.render; r.resolution_percentage = pct; r.use_overwrite = True; sc.eevee.taa_render_samples = 12
os.makedirs(out, exist_ok=True)
for f in frames:
    sc.frame_set(f); r.filepath = os.path.join(out, f"l_{f:04d}.png"); bpy.ops.render.render(write_still=True)
