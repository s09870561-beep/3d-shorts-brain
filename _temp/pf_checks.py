import bpy, numpy as np
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc = bpy.context.scene; r = sc.render; e = sc.eevee; r.use_overwrite = True; cam = sc.camera
def rend(f, tag):
    sc.frame_set(f); r.filepath = f"D:/3d shorts/_temp/bench/pc_{tag}.png"; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(r.filepath, check_existing=False); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[::-1, :, :3]
    bpy.data.images.remove(im); return a * 255.0
def region(f, lo, hi):
    sc.frame_set(f); pts = [Vector((x, y, z)) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    v = [w2c(sc, cam, p) for p in pts]; W, H = 1080, 1920
    x0, x1 = max(0, int(min(p.x for p in v) * W)), min(W, int(max(p.x for p in v) * W)); y0, y1 = max(0, int((1 - max(p.y for p in v)) * H)), min(H, int((1 - min(p.y for p in v)) * H))
    return slice(y0, y1), slice(x0, x1)
L = lambda a: a @ np.array([0.2126, 0.7152, 0.0722])
# (a) radon mist vs light threshold at f1640
rs = region(1640, (-3.0, 0.0, -2.5), (3.0, 5.0, 0.3))
a03 = rend(1640, "lt03"); e.light_threshold = 0.01; a01 = rend(1640, "lt01"); e.light_threshold = 0.03
la, lb = L(a03[rs]), L(a01[rs])
print("CHK| f1640 radon/basement region luma: thr0.03 %.2f vs thr0.01 %.2f (%.2f%%) | mean abs diff %.2f/255 | p99 %.1f | full-frame %.2f vs %.2f" % (la.mean(), lb.mean(), 100 * (la.mean() / lb.mean() - 1), np.abs(a03[rs] - a01[rs]).mean(), np.percentile(np.abs(a03[rs] - a01[rs]), 99), L(a03).mean(), L(a01).mean()))
# (b) upstairs room lights / lamp shades vs B16 pitch-black basement at f1360
bs = region(1360, (-3.0, 0.0, -2.5), (3.0, 5.0, 0.3))
on = rend(1360, "rooms_on")
hid = [o for o in bpy.data.objects if o.name.startswith(("LGT_Room_", "ROOM_"))]
for o in hid: o.hide_render = True
off = rend(1360, "rooms_off")
for o in hid: o.hide_render = False
d = np.abs(on[bs] - off[bs])
print("CHK| f1360 basement region luma rooms ON %.2f vs OFF %.2f | mean abs diff %.3f/255 | max %.1f | pixels >2/255: %.4f%% | full-frame luma %.2f" % (L(on[bs]).mean(), L(off[bs]).mean(), d.mean(), d.max(), 100 * (d.max(2) > 2).mean(), L(on).mean()))
sc.frame_set(1360); print("CHK| room light linking:", [(o.name, o.light_linking.receiver_collection.name if o.light_linking.receiver_collection else None, o.data.use_shadow) for o in bpy.data.objects if o.name.startswith("LGT_Room_")])
