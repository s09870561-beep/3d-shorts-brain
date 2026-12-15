"""Gate-4 beat still from the ANIMATED cave.blend (no state switching; never saves).
blender -b cave.blend --python cv_still4.py -- <frame> <out.png> [pct=50] [samples=8]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:]
f, out = int(a[0]), a[1]
pct = int(a[2]) if len(a) > 2 else 50; spp = int(a[3]) if len(a) > 3 else 8
sc = bpy.context.scene; sc.frame_set(f)
sc.render.resolution_percentage = pct; sc.eevee.taa_render_samples = spp
sc.render.use_overwrite = True; sc.render.filepath = out
sc.render.image_settings.color_management = "FOLLOW_SCENE"
bpy.ops.render.render(write_still=True)
print("WROTE", out)
