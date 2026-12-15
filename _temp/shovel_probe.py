import bpy
sc = bpy.context.scene
S = bpy.data.objects["SHOVEL_rig"]
arm = next(o for o in bpy.data.objects if o.type == "ARMATURE" and o.data.bones.get("rp_manuel_animated_001_dancing_hand_r"))
for f in (1, 9, 40):
    sc.frame_set(f)
    hr = arm.matrix_world @ arm.pose.bones["rp_manuel_animated_001_dancing_hand_r"].head
    hl = arm.matrix_world @ arm.pose.bones["rp_manuel_animated_001_dancing_hand_l"].head
    kids = [c for c in S.children_recursive if c.type == "MESH"]
    print("SHV", f, "rig", tuple(round(x, 2) for x in S.matrix_world.translation), "handR", tuple(round(x, 2) for x in hr), "handL", tuple(round(x, 2) for x in hl),
          "mesh", [(k.name[:20], k.hide_render, tuple(round(x, 2) for x in k.matrix_world.translation), tuple(round(x, 2) for x in k.dimensions)) for k in kids][:2])
