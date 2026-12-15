"""Stroke-level caption vs 3D-overlay overlap check on the FINAL cave.blend (never saves)."""
import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera
caps = json.load(open(r"D:\3d shorts\_temp\g7c\captions.json"))
groups = {"overlay": ("FXA_Peach", "OVL_10FT"), "arrow": ("FXA_Arrow_",)}
objs = {g: [o for o in bpy.data.objects if o.name.startswith(p) and o.type in ("MESH", "CURVE", "FONT")] for g, p in groups.items()}
def seg_hits_rect(a, b, r):
    x0, y0, x1, y1 = r
    for k in range(21):
        t = k / 20; x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        if x0 <= x <= x1 and y0 <= y <= y1: return True
    return False
hits = {}
for c in caps:
    r = ((c["x"] - c["w"] / 2 - 14) / 1080, (c["y"] - c["h"] / 2 - 10) / 1920, (c["x"] + c["w"] / 2 + 14) / 1080, (c["y"] + c["h"] / 2 + 10) / 1920)
    for f in range(c["f0"], c["f1"]):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        for g, lst in objs.items():
            for o in lst:
                if o.hide_render: continue
                ev = o.evaluated_get(dg)
                if max(ev.matrix_world.to_scale()) < 1e-3: continue
                if "alpha" in o.keys() and float(o["alpha"]) < 0.05: continue
                try: me = ev.to_mesh()
                except RuntimeError: continue
                mw = ev.matrix_world
                P = [(lambda v: (v.x, 1 - v.y, v.z))(w2c(sc, cam, mw @ v.co)) for v in me.vertices]
                if o.type == "FONT" or g == "arrow":
                    vis = [p for p in P if p[2] > 0]
                    hit = bool(vis) and min(p[0] for p in vis) < r[2] and max(p[0] for p in vis) > r[0] and min(p[1] for p in vis) < r[3] and max(p[1] for p in vis) > r[1]
                else:
                    hit = any(seg_hits_rect(P[e.vertices[0]], P[e.vertices[1]], r) for e in me.edges if P[e.vertices[0]][2] > 0)
                ev.to_mesh_clear()
                if hit: hits.setdefault((g, o.name, c["text"], c["f0"]), []).append(f)
ov = {k: v for k, v in hits.items() if k[0] == "overlay"}; ar = {k: v for k, v in hits.items() if k[0] == "arrow"}
print("OVC| overlay-vs-caption overlaps:", len(ov))
for k, v in sorted(ov.items(), key=lambda kv: kv[1][0]): print("OVC|   ", k[1], "x", repr(k[2]), "(caption f%d)" % k[3], "frames", v[0], "-", v[-1], "n", len(v))
from collections import defaultdict
agg = defaultdict(list)
for k, v in ar.items(): agg[(k[2], k[3])] += v
print("OVC| arrow-vs-caption (captions crossed by flow arrows):", len(agg))
for k, v in sorted(agg.items(), key=lambda kv: kv[0][1]): print("OVC|    arrows x", repr(k[0]), "(caption f%d)" % k[1], "frames", min(v), "-", max(v), "n", len(set(v)))
