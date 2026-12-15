"""Several low-cost diagnostic stills in ONE Blender process (never saves). -- <outdir> <pct> <spp> f1 f2 ..."""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
od, pct, spp = a[0], int(a[1]), int(a[2])
sc = bpy.context.scene; sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = spp
sc.render.use_overwrite = True; sc.render.image_settings.color_management = "FOLLOW_SCENE"
for f in a[3:]:
    sc.frame_set(int(f)); sc.render.filepath = f"{od}/d_{int(f):04d}.png"
    bpy.ops.render.render(write_still=True); print("WROTE", f)
