import bpy, os, sys, json
D = r"D:\3d shorts\assets\bunker\mixamo\raw"
out = {}
for f in sorted(os.listdir(D)):
    if not f.lower().endswith(".fbx"): continue
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for a in list(bpy.data.actions): bpy.data.actions.remove(a)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, f))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    act = arm.animation_data.action
    f0, f1 = [int(x) for x in act.frame_range]
    hips = next(b for b in arm.pose.bones if b.name.lower().endswith("hips"))
    sc = bpy.context.scene; zs = []; xs = []
    for fr in range(f0, f1 + 1, 2):
        sc.frame_set(fr); p = arm.matrix_world @ hips.head; zs.append(p.z); xs.append((p.x, p.y))
    travel = ((xs[-1][0] - xs[0][0]) ** 2 + (xs[-1][1] - xs[0][1]) ** 2) ** 0.5
    out[f] = dict(frames=f1 - f0, hips_start=round(zs[0], 2), hips_min=round(min(zs), 2), hips_max=round(max(zs), 2), hips_end=round(zs[-1], 2), travel=round(travel, 2))
for k, v in out.items(): print(f"{k:34s} {v}")
