# final render: blender -b sniper_v2_FINAL_LOCK.blend --python v2_final.py -- <outdir> <frames> [max frames this process]
# same as v2_render.py at 100 % / 48 samples, plus: crosshair is solid so heat haze skips it; 32 blur steps where rings sweep past the lens
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; F = []; cap = int(a[2]) if len(a) > 2 else 10 ** 6; sc = bpy.context.scene; r = sc.render; os.makedirs(out, exist_ok=True)
for p in a[1].split(","):
    p, _, st = p.partition(":"); q = p.split("-"); F += list(range(int(q[0]), int(q[-1]) + 1, int(st or 1)))
assert (r.resolution_x, r.resolution_y) == (1080, 1920)
r.resolution_percentage = 100; r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"; r.use_persistent_data = True
cg = sc.compositing_node_group; ng = cg.nodes; ng["SHIMRES"].inputs[1].default_value = 1.0; er = ng["SHIMERODE"]; er.inputs["Size"].default_value = -12
m = bpy.data.materials.new("G2_BlackSolid"); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); e = nt.nodes.new("ShaderNodeEmission"); e.inputs[0].default_value = (.004, .004, .005, 1); o = nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(e.outputs[0], o.inputs[0]); m.surface_render_method = "DITHERED"; bpy.data.objects["SCOPE_ret"].data.materials[0] = m
bl = ng.new("CompositorNodeBlur"); cg.links.new(er.outputs[0], bl.inputs["Image"]); am = ng["SHIMAMT"]
R = lambda f, rs: any(x <= f <= y for x, y in rs); n = 0
for f in F:
    p = os.path.join(out, f"f_{f:04d}.png")
    if os.path.exists(p) and os.path.getsize(p) > 20000: continue
    if n >= cap: break
    scope = 266 <= f <= 345; cg.links.new((bl if scope else er).outputs[0], am.inputs[0]); er.inputs["Size"].default_value = -26 if scope else -12; bl.inputs["Size"].default_value = (16, 16)
    ring = R(f, ((895, 900), (913, 918), (939, 944))); fast = R(f, ((26, 35), (130, 174), (190, 206), (894, 904), (912, 922), (939, 949)))
    snap = R(f, ((1080, 1083), (1029, 1056), (1109, 1117), (175, 178), (187, 189), (207, 245), (326, 368), (452, 500), (526, 612), (635, 662), (868, 872), (893, 906), (911, 924), (938, 951), (1156, 1185)))
    sc.eevee.motion_blur_steps = 32 if ring else 12 if fast else 8 if snap else 1; sc.eevee.taa_render_samples = 64 if ring else 48
    sc.frame_set(f); tmp = p[:-4] + "_part.png"; r.filepath = tmp; t = time.time(); bpy.ops.render.render(write_still=True); os.replace(tmp, p); n += 1; print("FRAME", f, round(time.time() - t, 1), flush=True)
print("DONE", n, flush=True)
