# blender -b sniper_v2.blend --python v2_render.py -- <pct> <spp> <outdir> <frames: 1-30,55,987-1023:4>
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; pct, spp, out = int(a[0]), int(a[1]), a[2]; sc = bpy.context.scene; r = sc.render; os.makedirs(out, exist_ok=True); F = []
for p in a[3].split(","):
    p, _, st = p.partition(":"); q = p.split("-"); F += list(range(int(q[0]), int(q[-1]) + 1, int(st or 1)))
r.resolution_percentage = pct; r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"; r.use_persistent_data = True; ng = sc.compositing_node_group.nodes; ng["SHIMRES"].inputs[1].default_value = pct / 100; ng["SHIMERODE"].inputs["Size"].default_value = -max(3, round(12 * pct / 100)); t00 = time.time()
for f in F:
    p = os.path.join(out, f"f_{f:04d}.png")
    if os.path.exists(p) and os.path.getsize(p) > 20000: continue
    fast = 26 <= f <= 35; fast = fast or any(a <= f <= b for a, b in ((130, 174), (190, 206), (894, 904), (912, 922), (939, 949))); snap = any(a <= f <= b for a, b in ((1080, 1083), (1029, 1056), (1109, 1117), (175, 178), (187, 189), (207, 245), (326, 368), (452, 500), (526, 612), (635, 662), (868, 872), (893, 906), (911, 924), (938, 951), (1156, 1185)))       # real sub-frame accumulation where the picture moves furthest
    sc.eevee.motion_blur_steps = 12 if fast else (8 if snap else 1); sc.eevee.taa_render_samples = max(spp, 24) if (fast or snap) else spp
    sc.frame_set(f); r.filepath = p; t = time.time(); bpy.ops.render.render(write_still=True); print("FRAME", f, round(time.time() - t, 1), flush=True)
print("DONE", len(F), round(time.time() - t00), "s", flush=True)
