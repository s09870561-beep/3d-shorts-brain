import bpy
from mathutils import Vector
def top(o):
    while o.parent: o = o.parent
    return o
for cn in ("DAD", "MOM", "KID", "NEIGHBOUR"):
    arm = next(o for o in bpy.data.collections[cn].objects if o.type == 'ARMATURE')
    r = top(arm)
    print(f"{cn}: arm={arm.name} top={r.name}({r.type}) top_scale={tuple(round(s,3) for s in r.scale)} rot={tuple(round(x,2) for x in r.rotation_euler)}")
    hips = next(b for b in arm.pose.bones if b.name.lower().endswith(("hip", "_hip", "cc_base_hip")) or b.name.lower().endswith("hip"))
    head = next(b for b in arm.pose.bones if b.name.lower().endswith("head"))
    sc = bpy.context.scene
    for an in [a.name for a in bpy.data.actions if a.name.startswith(cn + "_") and any(k in a.name for k in ("walk", "run_", "jumpdown", "digging"))]:
        a = bpy.data.actions[an]; arm.animation_data_create(); arm.animation_data.action = a
        try: arm.animation_data.action_slot = a.slots[0]
        except Exception: pass
        f0, f1 = int(a.frame_range[0]), int(a.frame_range[1])
        sc.frame_set(f0); p0 = arm.matrix_world @ hips.head; h0 = arm.matrix_world @ head.head
        sc.frame_set(f1); p1 = arm.matrix_world @ hips.head
        # facing: nose direction ~ (head - hips) horizontal won't work; use chest forward = local -Y of hips bone in world
        sc.frame_set(f0); fwd = (arm.matrix_world.to_3x3() @ hips.matrix.to_3x3() @ Vector((0, 0, 1)))
        extra = ""
        if "digging" in an:
            hand = next(b for b in arm.pose.bones if b.name.lower().endswith(("hand_r", "r_hand", "righthand")))
            zs = []
            for f in range(f0, f1 + 1):
                sc.frame_set(f); zs.append(((arm.matrix_world @ hand.head).z, f))
            lows = [f for (z, f) in zs if z == min(zz for zz, ff in zs if abs(ff - f) <= 12)]
            extra = f" hand-low frames {lows[:8]}"
        print(f"   {an:28s} f{f0}-{f1} hips {tuple(round(x,2) for x in p0)} -> {tuple(round(x,2) for x in p1)} fwd~{tuple(round(x,2) for x in fwd)}{extra}")
