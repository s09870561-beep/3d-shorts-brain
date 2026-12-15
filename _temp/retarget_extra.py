import bpy
ns = {}; exec(open(r"D:\3d shorts\bunker\scripts\b_retarget.py", encoding="utf-8").read(), ns)
M = r"D:\3d shorts\assets\bunker\mixamo"
for cn, clip in (("KID", "sit_chair"),):
    arm = next(o for o in bpy.data.collections[cn].objects if o.type == "ARMATURE")
    name = f"{cn}_{clip}"
    if bpy.data.actions.get(name): bpy.data.actions.remove(bpy.data.actions[name])
    src, sact, extra = ns["load_clip"](rf"{M}\{clip}.fbx")
    act = ns["retarget"](src, sact, arm, name, max_frames=200)
    for o in [src] + extra: bpy.data.objects.remove(o, do_unlink=True)
    bpy.data.actions.remove(sact)
    print("RET", name, act.frame_range[:])
bpy.ops.wm.save_mainfile()
