import bpy, numpy as np, time, math
sc = bpy.context.scene; e = sc.eevee; r = sc.render; r.use_overwrite = True
lights = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type != "SUN" and not o.data.use_custom_distance]
for o in lights:
    L = o.data; emax = 0.0
    for f in range(1532, 1840, 2): sc.frame_set(f); emax = max(emax, L.energy)
    L.cutoff_distance = max(0.5, math.sqrt(max(L.color) * emax * max(L.diffuse_factor, L.specular_factor, L.volume_factor) / 100.0 / 0.01)) * (1.3 if L.type == "AREA" else 1.0)
    for f, v in ((1, False), (1531, False), (1532, True), (1839, True), (1840, False)):
        L.use_custom_distance = v; L.keyframe_insert("use_custom_distance", frame=f)
    print("CD2|", o.name, "Emax", round(emax, 1), "cutoff", round(L.cutoff_distance, 2))
def rend(f, tag):
    sc.frame_set(f); r.filepath = f"D:/3d shorts/_temp/bench/cd2_{tag}.png"; t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    im = bpy.data.images.load(r.filepath, check_existing=False); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[::-1, :, :3] * 255; bpy.data.images.remove(im); return a, dt
rend(1640, "warm"); a, t1 = rend(1640, "eq01")
ref = bpy.data.images.load("D:/3d shorts/_temp/bench/pc_lt01.png"); b = np.array(ref.pixels[:], dtype=np.float32).reshape(ref.size[1], ref.size[0], 4)[::-1, :, :3] * 255
Lm = lambda x: (x @ np.array([0.2126, 0.7152, 0.0722])).mean()
print("CD2| f1640 equiv-0.01 custom vs true thr0.01: mean abs diff %.3f/255 p99 %.1f | luma %.2f vs %.2f | time %.1f s" % (np.abs(a - b).mean(), np.percentile(np.abs(a - b), 99), Lm(a), Lm(b), t1))
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc.frame_set(1640); cam = sc.camera
pts = [Vector((x, y, z)) for x in (-3, 3) for y in (0, 5) for z in (-2.5, 0.3)]; v = [w2c(sc, cam, p) for p in pts]
xs = slice(max(0, int(min(p.x for p in v) * 1080)), min(1080, int(max(p.x for p in v) * 1080))); ys = slice(max(0, int((1 - max(p.y for p in v)) * 1920)), min(1920, int((1 - min(p.y for p in v)) * 1920)))
c03 = bpy.data.images.load("D:/3d shorts/_temp/bench/pc_lt03.png"); c = np.array(c03.pixels[:], dtype=np.float32).reshape(c03.size[1], c03.size[0], 4)[::-1, :, :3] * 255
LL = lambda x: (x @ np.array([0.2126, 0.7152, 0.0722])).mean()
print("CD2| radon region luma: thr0.03 %.2f | fix %.2f | true0.01 %.2f -> fix recovers %.0f%% of the dimming" % (LL(c[ys, xs]), LL(a[ys, xs]), LL(b[ys, xs]), 100 * (LL(a[ys, xs]) - LL(c[ys, xs])) / max(1e-6, LL(b[ys, xs]) - LL(c[ys, xs]))))
