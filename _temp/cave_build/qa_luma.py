"""Director QA gate 1: exterior sandstone cliff luma per beat (never saves). Renders each audit frame (540x960, 8 spp),
ray-casts a pixel mask of EXTERIOR cliff rock (rock not inside the room/mouth; sky, trees, interior excluded) and
reports the mean display luma (0-255) of exactly those pixels.  blender -b cave.blend --python qa_luma.py -- f1 f2 ..."""
import bpy, sys, os, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_set as S

frames = [int(x) for x in sys.argv[sys.argv.index("--") + 1:]]
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = 50; sc.eevee.taa_render_samples = 8; r.use_overwrite = True
r.image_settings.color_management = "FOLLOW_SCENE"
OUTD = r"D:/3d shorts/_temp/qa"; os.makedirs(OUTD, exist_ok=True)
W, H, STEP = 540, 960, 8
res = []
for f in frames:
    sc.frame_set(f); out = f"{OUTD}/luma_{f:04d}.png"; r.filepath = out
    bpy.ops.render.render(write_still=True)
    img = bpy.data.images.load(out, check_existing=False); px = img.pixels[:]
    cam = sc.camera; dg = bpy.context.evaluated_depsgraph_get()
    tr, br, bl, tl = [Vector(v) for v in cam.data.view_frame(scene=sc)]
    M = cam.matrix_world; R3 = M.to_3x3(); o = M.translation
    vals = []
    for yy in range(STEP // 2, H, STEP):
        for xx in range(STEP // 2, W, STEP):
            u, v = xx / W, yy / H
            loc_ = tl + (tr - tl) * u + (bl - tl) * v
            d = (R3 @ loc_).normalized()
            ok, hit, nrm, idx, ob, mtx = sc.ray_cast(dg, o, d)
            if not ok or ob is None or not ob.name.startswith("BAKE_Rock_"): continue
            if S.chamber_r(hit) < 1.16 or S.mouth_r(hit) < 1.12: continue          # interior / mouth: not "exterior cliff"
            i = ((H - 1 - yy) * W + xx) * 4                                         # Blender pixels: bottom-up rows
            vals.append(255 * (0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2]))
    m = sum(vals) / max(1, len(vals)); res.append((f, m, len(vals)))
    print(f"QA_LUMA f{f}: exterior cliff mean luma {m:.1f}/255 over {len(vals)} mask samples -> {'PASS' if m >= 62 else 'FAIL'}", flush=True)
    bpy.data.images.remove(img)
print("QA_LUMA ALL", "PASS" if all(m >= 62 for f, m, n in res) else "FAIL", [(f, round(m, 1)) for f, m, n in res])
