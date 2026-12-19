"""DNA v3 hook (2026-12-19): the thread was hidden until f11, so frames 1-10 were a man standing still (motion 3 vs 20+ later).
Now a glowing stub is already at the fingertip on frame 1 and the whip starts on f2 (with the sound v2 frame-1 hit);
Eric's anticipation/twist moves from f9/f11 to f1/f3. Only frames 1-38 change. Saves dna.blend.
blender -b dna.blend -P scripts/o1_hookv3.py"""
import bpy
def fcs(idb):
    a = idb.animation_data.action if idb.animation_data else None
    if not a: return []
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

# thread Trim End: (frame, value, interpolation, easing)
ob = bpy.data.objects["THREAD_S01"]
fc = next(f for f in fcs(ob) if f.data_path.endswith("Socket_5.value"))
for k in [k for k in fc.keyframe_points if k.co.x <= 20][::-1]: fc.keyframe_points.remove(k)
for f, v, ip, ea in [(1, 0.012, "LINEAR", "AUTO"), (2, 0.04, "EXPO", "EASE_OUT"), (10, 0.16, "LINEAR", "AUTO")]:
    k = fc.keyframe_points.insert(f, v); k.interpolation = ip; k.easing = ea
fc.update()
print("thread", [(round(k.co.x), round(k.co.y, 3), k.interpolation) for k in fc.keyframe_points][:8])

# Eric: drop the f9 hold, move the f11 twist to f3
arm = bpy.data.objects["ERIC_RIG"]; n9 = n11 = 0
for f in fcs(arm):
    for k in [k for k in f.keyframe_points if round(k.co.x) == 9][::-1]: f.keyframe_points.remove(k); n9 += 1
    for k in f.keyframe_points:
        if round(k.co.x) == 11:
            for p in (k.co, k.handle_left, k.handle_right): p.x -= 8
            n11 += 1
    f.update()
print("eric removed f9", n9, "moved f11->f3", n11)
bpy.ops.wm.save_mainfile()
print("saved")
