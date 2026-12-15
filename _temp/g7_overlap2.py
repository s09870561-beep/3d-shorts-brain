import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
caps = json.load(open(r"D:\3d shorts\_temp\g7\captions.json"))
objs = [o for o in bpy.data.objects if o.name.startswith(("OUT_", "STAT_40TONS"))]
def seg_hits_rect(a, b, r):
    x0, y0, x1, y1 = r
    for k in range(21):
        t = k / 20; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        if x0 <= x <= x1 and y0 <= y <= y1: return True
    return False
hits = {}
for c in caps:
    cx = c.get("x", 540); hh = 52 if c.get("lines", 1) == 1 else 104
    r = ((cx - c["w"] / 2 - 12) / 1080, (1037 - hh) / 1920, (cx + c["w"] / 2 + 12) / 1080, (1037 + hh) / 1920)
    for f in range(c["f0"], c["f1"]):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for o in objs:
            ev = o.evaluated_get(dg)
            if o.hide_render or max(ev.matrix_world.to_scale()) < 1e-3: continue
            me = ev.to_mesh(); mw = ev.matrix_world
            P = [(lambda v: (v.x, 1 - v.y))(w2c(sc, cam, mw @ v.co)) for v in me.vertices]
            hit = any(seg_hits_rect(P[e.vertices[0]], P[e.vertices[1]], r) for e in me.edges) or (not me.edges and any(r[0] <= p[0] <= r[2] and r[1] <= p[1] <= r[3] for p in P))
            if o.type == "FONT":
                xs = [p[0] for p in P]; ys = [p[1] for p in P]; hit = min(xs) < r[2] and max(xs) > r[0] and min(ys) < r[3] and max(ys) > r[1]
            ev.to_mesh_clear()
            if hit: hits.setdefault((o.name, c["text"]), []).append(f)
print("OV2| stroke-level overlaps:", {f"{k[0]} x '{k[1]}'": (v[0], v[-1], len(v)) for k, v in hits.items()} or "NONE")
