import bpy, math
sc = bpy.context.scene; cam = sc.camera
prev = None; moving = 0; spans = []; still_run = 0; longest_still = (0, 0)
data = []
for f in range(1, 2201):
    sc.frame_set(f)
    m = cam.matrix_world.copy(); lens = cam.data.lens
    if prev:
        dp = (m.translation - prev[0].translation).length
        q = m.to_quaternion().rotation_difference(prev[0].to_quaternion()).angle
        dl = abs(lens - prev[1])
        mv = dp > 0.0015 or math.degrees(q) > 0.02 or dl > 0.01
        data.append((f, dp, math.degrees(q), dl, mv))
        if mv: moving += 1; still_run = 0
        else:
            still_run += 1
            if still_run > longest_still[1] - longest_still[0]: longest_still = (f - still_run + 1, f)
    prev = (m, lens)
sc.frame_set(1); m1 = cam.matrix_world.copy(); l1 = cam.data.lens
sc.frame_set(2200); m2 = cam.matrix_world.copy(); l2 = cam.data.lens
print("MOT| moving frames", moving, "/", 2199, f"{100*moving/2199:.1f}%")
print("MOT| longest still run", longest_still)
print("MOT| f1 vs f2200 pos diff", (m1.translation - m2.translation).length, "lens", l1, l2)
print("MOT| frame1 moving:", data[0][4], "dp", round(data[0][1], 4))
runs = []; s = None
for f, dp, q, dl, mv in data:
    if not mv and s is None: s = f
    if mv and s is not None:
        if f - s >= 10: runs.append((s, f - 1))
        s = None
if s is not None: runs.append((s, 2200))
print("MOT| still runs >=10f:", runs)
