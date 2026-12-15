import bpy, os
D = r"D:\3d shorts\assets\bunker\mixamo"
for f in ("react_look_behind.fbx", "climb_down.fbx", "cover_to_stand.fbx", "helping_out.fbx"):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    bpy.ops.import_scene.fbx(filepath=os.path.join(D, f))
    arm = next(o for o in bpy.data.objects if o.type == "ARMATURE"); act = arm.animation_data.action
    f0, f1 = [int(x) for x in act.frame_range]
    hips = next(b for b in arm.pose.bones if b.name.lower().endswith("hips"))
    head = next(b for b in arm.pose.bones if b.name.lower().endswith("head"))
    sc = bpy.context.scene; rows = []
    for fr in (f0, (f0 + f1) // 2, f1):
        sc.frame_set(fr); p = arm.matrix_world @ hips.head; h = arm.matrix_world @ head.head
        rows.append((fr, tuple(round(x, 2) for x in p), round(h.z, 2)))
    print(f"CLIP {f:24s} frames {f1 - f0}: hips/head-z start-mid-end {rows}")
