import bpy, numpy as np, time
sc = bpy.context.scene; e = sc.eevee; r = sc.render; r.use_overwrite = True
lights = [o for o in bpy.data.objects if o.type == "LIGHT" and o.data.type != "SUN"]
print("CD|", [(o.name, o.data.type, o.data.use_custom_distance) for o in lights])
ok = []
for o in lights:
    L = o.data
    if L.use_custom_distance: continue          # room/accent lamps already custom
    for f, v in ((1, False), (1531, False), (1532, True), (1839, True), (1840, False)):
        L.use_custom_distance = v; ok.append(L.keyframe_insert("use_custom_distance", frame=f))
    L.cutoff_distance = 40.0
print("CD| keyable", all(ok), len(ok))
def rend(f, tag):
    sc.frame_set(f); r.filepath = f"D:/3d shorts/_temp/bench/cd_{tag}.png"; t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    im = bpy.data.images.load(r.filepath, check_existing=False); a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)[::-1, :, :3] * 255; bpy.data.images.remove(im); return a, dt
rend(1640, "warm")
a, t1 = rend(1640, "custom40")
ref = bpy.data.images.load("D:/3d shorts/_temp/bench/pc_lt01.png"); b = np.array(ref.pixels[:], dtype=np.float32).reshape(ref.size[1], ref.size[0], 4)[::-1, :, :3] * 255
c, t3 = rend(1500, "f1500_check")
ref3 = bpy.data.images.load("D:/3d shorts/_temp/bench/pc_lt03.png")
print("CD| f1640 custom40@thr0.03 vs thr0.01: mean abs diff %.3f/255 p99 %.1f | time %.1f s" % (np.abs(a - b).mean(), np.percentile(np.abs(a - b), 99), t1))
for f in (1500, 1531, 1532, 1700, 1839, 1840): sc.frame_set(f); print("CD| f", f, "ShopLamp custom", bpy.data.objects["LGT_ShopLamp"].data.use_custom_distance)
