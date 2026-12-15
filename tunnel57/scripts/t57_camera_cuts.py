"""Camera pass: hard cuts on sound hits instead of smeared fly-throughs, continuous-velocity drifts elsewhere."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy
O = bpy.data.objects
rig, tgt, cam = O["CamRig"], O["CamTarget"], O["Cam"]
cd = cam.data

def channels():
    out = []
    for idb in (rig, tgt, cd):
        for fc in fcurves(idb):
            out.append(fc)
    for fc in fcurves(cam):
        if fc.data_path == "rotation_euler":   # roll only (location = shakes, untouched)
            out.append(fc)
    return out

def nearest_key(fc, f, before=True):
    ks = sorted(k.co[0] for k in fc.keyframe_points)
    c = [k for k in ks if (k <= f if before else k >= f)]
    return (c[-1] if before else c[0]) if c else None

CUTS = [  # (cut frame, last key of outgoing shot, first key of incoming shot)
    (C("wall", -0.05), 98, 116),
    (F(CUE["crawl"] - 0.40), 628, 651),
    (F(CUE["f57"] - 0.10), 1298, 1299),
    (C("second", -0.05), 1346, 1363),
    (C("tunnel", -0.05), 1435, 1478),
]
for fc in channels():
    for fcut, a, b in CUTS:
        va, vb = fc.evaluate(a), fc.evaluate(b)
        for k in list(fc.keyframe_points):
            if a < k.co[0] <= b:
                fc.keyframe_points.remove(k)
        k1 = fc.keyframe_points.insert(fcut - 1, va); k2 = fc.keyframe_points.insert(fcut, vb)
        if b - fcut > 2:      # keep the incoming shot's own drift: re-add its first key a bit later
            fc.keyframe_points.insert(b, vb)
    # interpolation: continuous velocity in drifts, constant across cuts
    cut_frames = {c[0] - 1 for c in CUTS}
    for k in fc.keyframe_points:
        k.interpolation = 'BEZIER'
        k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        if int(round(k.co[0])) in cut_frames:
            k.interpolation = 'CONSTANT'
    fc.update()

# report speeds (ignoring the cut frames themselves)
from mathutils import Vector
fx = [next(fc for fc in fcurves(rig) if fc.data_path == "location" and fc.array_index == i) for i in range(3)]
pos = lambda f: Vector([c.evaluate(f) for c in fx])
cutset = {c[0] for c in CUTS}
peaks = []
for f in range(1, F(53.8)):
    if f + 1 in cutset:
        continue
    v = (pos(f + 1) - pos(f)).length * 30
    if v > 30:
        peaks.append((f, round(v, 1)))
print("cuts at", sorted(cutset))
print("frames still faster than 30 m/s:", peaks[:40])
bpy.ops.wm.save_mainfile()
