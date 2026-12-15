"""Keep the hero inside the cabin: per-frame bake of HeroRig x/y/z so every bone (+margin) stays within
the cabin walls, floor and ceiling. Base offsets come from the existing HeroRig curves (z float, x=0, y=0.1)."""
import bpy, math
from mathutils import Vector
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene
arm = D.objects["HeroArm"]; hr = D.objects["HeroRig"]; rig = D.objects["CarRig"]
END = sc.frame_end
# cabin interior in CarRig-local space (from the side/back walls, floor and ceiling meshes)
sc.frame_set(150)
inv = rig.matrix_world.inverted()
def bb_local(name):
    o = D.objects[name]; pts = [inv @ (o.matrix_world @ Vector(v)) for v in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)])
xs = [bb_local(n) for n in ("elevator_car_wall_par_8", "elevator_car_wall_par_6")]
X0 = min(b[1].x for b in xs); X1 = max(b[0].x for b in xs)
Y1 = bb_local("elevator_car_wall_par_4")[0].y          # back wall (doors side)
Y0 = bb_local("elevator_car_wall_par_7")[1].y          # front wall (cut side)
Z0 = bb_local("elevator_car_part_7")[1].z               # floor
Z1 = bb_local("elevator_car_part_1")[0].z               # ceiling
if X0 > X1: X0, X1 = X1, X0
if Y0 > Y1: Y0, Y1 = Y1, Y0
M = 0.09
print("cabin local x", round(X0, 2), round(X1, 2), "y", round(Y0, 2), round(Y1, 2), "z", round(Z0, 2), round(Z1, 2))
fz = next(fc for fc in fcurves(hr) if fc.data_path == "location" and fc.array_index == 2)
base_z = {f: fz.evaluate(f) for f in range(1, END + 1)}
hr.animation_data_clear()
hidden = range(922, 1218)
bones = [b for b in arm.pose.bones]
nfix = 0
for f in range(1, END + 1):
    by = 0.45 if 606 <= f <= 658 else 0.1
    hr.location = (0.0, by, base_z[f])
    if f not in hidden:
        sc.frame_set(f)
        hr.location = (0.0, by, base_z[f]); bpy.context.view_layer.update()
        inv = rig.matrix_world.inverted()
        pts = []; zpts = []
        for b in bones:
            ph = inv @ (arm.matrix_world @ b.head); pt = inv @ (arm.matrix_world @ b.tail)
            pts += [ph, pt]
            if not any(k in b.name for k in ("Hand", "ForeArm")): zpts += [ph, pt]
        hd = arm.pose.bones["mixamorig:Head_0"]
        top = inv @ (arm.matrix_world @ (hd.tail + (hd.tail - hd.head).normalized() * 0.12))
        pts.append(top); zpts.append(top)
        mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
        d = Vector((0, 0, 0))
        for i, (lo, hi) in enumerate(((X0 + M, X1 - M), (Y0 + M, Y1 - M), (Z0 + 0.0, Z1 - 0.01))):
            if i == 2:                                           # ceiling has priority over the floor
                ztop = max(p.z for p in zpts)
                if ztop > hi: d[i] = hi - ztop
                elif mn[i] < lo: d[i] = lo - mn[i]
            elif mx[i] - mn[i] > hi - lo:                        # too big for the box: centre it
                d[i] = (lo + hi) / 2 - (mn[i] + mx[i]) / 2
            elif mn[i] < lo: d[i] = lo - mn[i]
            elif mx[i] > hi: d[i] = hi - mx[i]
        # feet never below the floor, head never above the ceiling (z handled above)
        if d.length > 1e-4: nfix += 1
        hr.location = Vector((0.0, by, base_z[f])) + d
    hr.keyframe_insert("location", frame=f)
set_interp(hr, 'LINEAR')
# light smoothing of the clamp corrections (3-frame average) to avoid jitter
for fc in fcurves(hr):
    if fc.array_index == 2: continue          # height stays exact (ceiling/floor contact)
    pts = fc.keyframe_points; vals = [p.co.y for p in pts]
    for i in range(1, len(pts) - 1):
        pts[i].co.y = (vals[i - 1] + vals[i] + vals[i + 1]) / 3
    fc.update()
print("clamp baked; corrected frames:", nfix)
