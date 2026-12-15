"""Find a caption height per peach-callout window that touches NO overlay stroke (stays in the 9:16 safe zone).
Writes g7c/caption_overrides.json {caption f0: {"y": px}}. Runs on the FINAL cave.blend (never saves)."""
import bpy, json
from bpy_extras.object_utils import world_to_camera_view as w2c
sc = bpy.context.scene; cam = sc.camera
caps = json.load(open(r"D:\3d shorts\_temp\g7c\captions.json"))
OV = [o for o in bpy.data.objects if o.name.startswith(("FXA_Peach", "OVL_10FT")) and o.type in ("MESH", "CURVE", "FONT")]
CANDS = [998, 1180, 1300, 830, 700, 1360, 560]                 # caption centre y (px); zone 346-1421 incl. box
def strokes(f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); segs = []
    for o in OV:
        if o.hide_render: continue
        if "alpha" in o.keys() and float(o["alpha"]) < 0.05: continue
        ev = o.evaluated_get(dg)
        if max(ev.matrix_world.to_scale()) < 1e-3: continue
        try: me = ev.to_mesh()
        except RuntimeError: continue
        mw = ev.matrix_world; P = [(lambda v: (v.x * 1080, (1 - v.y) * 1920, v.z))(w2c(sc, cam, mw @ v.co)) for v in me.vertices]
        if o.type == "FONT":
            vis = [p for p in P if p[2] > 0]
            if vis: segs.append(("box", min(p[0] for p in vis), min(p[1] for p in vis), max(p[0] for p in vis), max(p[1] for p in vis)))
        else:
            for e in me.edges:
                a, b = P[e.vertices[0]], P[e.vertices[1]]
                if a[2] > 0 and b[2] > 0: segs.append(("seg", a, b))
        ev.to_mesh_clear()
    return segs
def hits(segs, c, y):
    x0, y0, x1, y1 = c["x"] - c["w"] / 2 - 18, y - c["h"] / 2 - 14, c["x"] + c["w"] / 2 + 18, y + c["h"] / 2 + 14
    for s in segs:
        if s[0] == "box":
            if s[1] < x1 and s[3] > x0 and s[2] < y1 and s[4] > y0: return True
            continue
        a, b = s[1], s[2]
        for k in range(21):
            t = k / 20; x = a[0] + (b[0] - a[0]) * t; yy = a[1] + (b[1] - a[1]) * t
            if x0 <= x <= x1 and y0 <= yy <= y1: return True
    return False
# windows = runs of frames where any overlay is visible; captions overlapping each window move together
vis_frames = []
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f)
    if any(not o.hide_render and not ("alpha" in o.keys() and float(o["alpha"]) < 0.05) for o in OV): vis_frames.append(f)
wins = []
for f in vis_frames:
    if wins and f == wins[-1][1] + 1: wins[-1][1] = f
    else: wins.append([f, f])
over = {}
for a, b in wins:
    cs = [c for c in caps if c["f0"] <= b and c["f1"] - 1 >= a]
    if not cs: continue
    S = {f: strokes(f) for f in range(a, b + 1)}
    def bad(y): return sum(1 for c in cs for f in range(max(a, c["f0"]), min(b, c["f1"] - 1) + 1) if hits(S[f], c, y))
    scores = [(bad(y), abs(y - 998), y) for y in CANDS]; best = min(scores)
    print(f"PLC| window f{a}-{b}: captions {[c['text'] for c in cs]} | hits per y {[(y, n) for n, _, y in scores]} -> y={best[2]}")
    if best[2] != 998:
        for c in cs: over[str(c["f0"])] = {"y": best[2]}
json.dump(over, open(r"D:\3d shorts\_temp\g7c\caption_overrides.json", "w"), indent=1)
print("PLC| overrides", over)
