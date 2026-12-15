# plan_full.py (bg Blender, no render): per-frame on-screen motion inside a 0.5-frame shutter -> motion-blur moments.
#   blender -b cactus.blend --python plan_full.py
# Replays the reel in order (the approved preview's semantics: from the f894 state, then 1..894), so every measure
# sees exactly the state the render will see. out: D:/3d shorts/cactus/render_full/plan.json
#   {"motion": [[f, px], ...], "jobs": [[f, K, mode], ...]}   mode: "c" centred, "fwd" [f, f+.5], "bwd" [f-.5, f]
import bpy, json, math, os, numpy as np
from bpy_extras.object_utils import world_to_camera_view
g = {"__name__": "cactus_bg"}
exec(open("D:/3d shorts/cactus/scripts/bg_init.py", encoding="utf-8").read(), g)
sc = bpy.context.scene; cam = bpy.data.objects["Camera"]
W, H = 1080, 1920
FWD = {1, 200}          # never open the shutter before these (loop start, S02 -> S03 world switch)
BWD = {894}             # loop end: shutter closes on the frame

def at(t):
    sc.frame_set(int(math.floor(t)), subframe=t - math.floor(t)); g["apply"](float(t)); bpy.context.view_layer.update()

def sample_points():
    """world points that must stay sharp: subsampled evaluated vertices of every visible mesh/text + camera grid."""
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in bpy.data.objects:
        if o.hide_render or o.type not in ("MESH", "FONT", "CURVE"): continue
        try:
            oe = o.evaluated_get(dg); me = oe.to_mesh()
        except Exception: continue
        n = len(me.vertices)
        if n:
            co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            idx = np.linspace(0, n - 1, min(n, 120)).astype(int)
            mw = np.array(oe.matrix_world)
            w = co[idx] @ mw[:3, :3].T + mw[:3, 3]
            pts.append((o.name, idx, w))
        oe.to_mesh_clear()
    return pts

def project(wpts):
    out = []
    for p in wpts:
        v = world_to_camera_view(sc, cam, __import__("mathutils").Vector(p)); out.append((v.x, v.y, v.z))
    return np.array(out)

def world_now(names_idx):
    dg = bpy.context.evaluated_depsgraph_get(); res = {}
    for name, idx in names_idx:
        o = bpy.data.objects.get(name)
        if o is None or o.hide_render: continue
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        if len(me.vertices) > idx.max():
            co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3)
            mw = np.array(oe.matrix_world); res[name] = co[idx] @ mw[:3, :3].T + mw[:3, 3]
        oe.to_mesh_clear()
    return res

def measure(f, lo, hi):
    at(lo)
    A = sample_points(); keys = [(n, i) for n, i, _ in A]
    pa = {n: project(w) for n, _, w in A}
    fd = cam.data.dof.focus_distance; M0 = cam.matrix_world.copy()
    grid = [M0 @ __import__("mathutils").Vector((u * d * .3, v * d * .55, -d)) for u in (-1, 0, 1) for v in (-1, 0, 1) for d in (fd, fd * 2.5)]
    ga = project(grid)
    at(hi)
    B = world_now(keys); gb = project(grid)
    worst = 0.
    for n, w in B.items():
        a = pa[n]; b = project(w)
        ok = (a[:, 2] > 0) & (b[:, 2] > 0) & (np.minimum(a[:, 0], b[:, 0]) > -.05) & (np.maximum(a[:, 0], b[:, 0]) < 1.05) \
             & (np.minimum(a[:, 1], b[:, 1]) > -.05) & (np.maximum(a[:, 1], b[:, 1]) < 1.05)
        if ok.sum() < 3: continue
        d = np.hypot((a[ok, 0] - b[ok, 0]) * W, (a[ok, 1] - b[ok, 1]) * H)
        worst = max(worst, float(np.percentile(d, 90)))
    d = np.hypot((ga[:, 0] - gb[:, 0]) * W, (ga[:, 1] - gb[:, 1]) * H)
    worst = max(worst, float(np.median(d)))
    return worst

at(894.)
motion, jobs = [], []
for f in range(1, 895):
    mode = "fwd" if f in FWD else ("bwd" if f in BWD else "c")
    lo, hi = (f, f + .5) if mode == "fwd" else ((f - .5, f) if mode == "bwd" else (f - .25, f + .25))
    m = measure(f, lo, hi)
    K = 1 if m < 5. else min(10, int(math.ceil(m / 9.)))
    motion.append([f, round(m, 2)]); jobs.append([f, K, mode])
    if f % 50 == 0: print("PLAN", f, round(m, 1), K, flush=True)
os.makedirs("D:/3d shorts/cactus/render_full", exist_ok=True)
json.dump({"motion": motion, "jobs": jobs}, open("D:/3d shorts/cactus/render_full/plan.json", "w"))
print("PLAN DONE", len(jobs), "frames", sum(1 for j in jobs if j[1] > 1), "blurred", sum(j[1] for j in jobs), "renders")
