import bpy, math
ns = {}; exec(open(r"D:\3d shorts\bunker\scripts\b_retarget.py", encoding="utf-8").read(), ns)
M = r"D:\3d shorts\assets\bunker\mixamo"
for cn in ("DAD", "MOM", "KID"):
    arm = next(o for o in bpy.data.collections[cn].objects if o.type == "ARMATURE")
    for clip in ("react_look_behind", "climb_down", "cover_to_stand", "helping_out"):
        name = f"{cn}_{clip}"
        if bpy.data.actions.get(name): bpy.data.actions.remove(bpy.data.actions[name])
        src, sact, extra = ns["load_clip"](rf"{M}\{clip}.fbx")
        act = ns["retarget"](src, sact, arm, name, max_frames=240)
        for o in [src] + extra: bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.actions.remove(sact)
        print("RET", name, int(act.frame_range[1]))
bpy.ops.wm.save_mainfile()
# pose strips for the two unclear clips on dad
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == "MESH": o.hide_render = True
dad = next(o for o in bpy.data.collections["DAD"].objects if o.type == "ARMATURE")
for o in bpy.data.collections["DAD"].all_objects:
    if o.type == "MESH": o.hide_render = False
root = dad
while root.parent: root = root.parent
root.location = (0, 0, 0)
cam_d = bpy.data.cameras.new("pc"); cam = bpy.data.objects.new("pc", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = (4.2, -4.2, 1.3); cam.rotation_euler = (math.radians(83), 0, math.radians(45)); cam_d.lens = 35
sd = bpy.data.lights.new("ps", "SUN"); sd.energy = 4; s = bpy.data.objects.new("ps", sd); sc.collection.objects.link(s); s.rotation_euler = (0.7, 0.2, 0.5)
sc.render.engine = "BLENDER_EEVEE"; sc.render.resolution_x, sc.render.resolution_y = 360, 480; sc.render.resolution_percentage = 100
sc.eevee.taa_render_samples = 4; sc.render.image_settings.file_format = "JPEG"
for clip in ("climb_down", "helping_out"):
    a = bpy.data.actions[f"DAD_{clip}"]; dad.animation_data_create(); dad.animation_data.action = a
    try: dad.animation_data.action_slot = a.slots[0]
    except Exception: pass
    n = int(a.frame_range[1])
    for k, f in enumerate((1, n // 4, n // 2, 3 * n // 4, n)):
        sc.frame_set(f); sc.render.filepath = rf"D:\3d shorts\bunker\renders\test\pose_{clip}_{k}.jpg"
        bpy.ops.render.render(write_still=True)
print("POSES DONE")
