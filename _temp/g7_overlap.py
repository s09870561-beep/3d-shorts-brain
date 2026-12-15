import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
caps = json.load(open(r"D:\3d shorts\_temp\g7\captions.json"))
objs = [o for o in bpy.data.objects if o.name.startswith(("OUT_", "STAT_40TONS"))]
hits = []; seen = {}
for c in caps:
    x0, x1 = (540 - c["w"] / 2 - 12) / 1080, (540 + c["w"] / 2 + 12) / 1080; y0, y1 = (1037 - 52) / 1920, (1037 + 52) / 1920
    for f in range(c["f0"], c["f1"]):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            ev = o.evaluated_get(dg)
            if o.hide_render or max(ev.matrix_world.to_scale()) < 1e-3: continue
            pts = [w2c(sc, cam, ev.matrix_world @ Vector(b)) for b in ev.bound_box]
            if all(p.z <= 0 for p in pts): continue
            X0, X1 = min(p.x for p in pts), max(p.x for p in pts); Y0, Y1 = 1 - max(p.y for p in pts), 1 - min(p.y for p in pts)
            if X1 < 0 or X0 > 1 or Y1 < 0 or Y0 > 1: continue
            seen.setdefault(o.name, [f, f]); seen[o.name][1] = f
            if X0 < x1 and X1 > x0 and Y0 < y1 and Y1 > y0: hits.append((f, c["text"], o.name, round(Y0, 3), round(Y1, 3)))
print("OV| visible ranges:", {k: tuple(v) for k, v in seen.items()})
print("OV| overlaps:", len(hits), hits[:12])
