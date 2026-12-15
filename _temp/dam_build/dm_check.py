"""Gate-3 automated camera audit on the baked timeline (read-only, never saves):
blender -b dam.blend --python dm_check.py -- <report.json> [step=1]
 - near-clip / inside-geometry: camera distance to terrain, cut block and visible hero meshes (>= 0.15 m), camera not under ground
 - 9:16 safe zone: per-beat hero points inside x 15-85 %, y 25-85 % from the bottom (top 15 % / bottom 25 % clear)
 - occlusion: terrain between the camera and a hero point
 - loop lock (frame 1 == frame N rig matrix + lens) and motion stats (moving %, longest hold)"""
import bpy, sys, os, json, math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene; N = sc.frame_end
cam = bpy.data.objects["CAM_Main"]; rig = bpy.data.objects["CAM_RIG_MASTER"]
SX, SY = (0.15, 0.85), (0.25, 0.85)

# per-beat hero points (world); the subject that must sit in the safe zone
HERO = [
    (1, 1, "village", [(9.4, 8.3, 0.9)]),
    (2, 13, "boulder #1 plunge", "HERO_Boulder_5"),
    (12, 90, "boulder line", [(0.25, 0.28, 0.45), (0.25, 2.58, 0.45), (0.25, 1.4, -0.1)]),
    (91, 214, "line + red jets", [(0.25, 0.28, 0.45), (0.25, 2.58, 0.45), (0.9, 1.2, 0.0)]),
    (232, 344, "clay wall + lake", [(0.25, 0.28, 0.45), (0.25, 2.58, 0.45), (-0.9, 1.5, 0.25)]),
    (360, 470, "rim + overtop", [(0.25, 0.4, 0.4), (0.25, 2.5, 0.4), (0.9, 1.5, -0.1)]),
    (478, 513, "washout debris", [(0.25, 0.28, 0.45), (0.25, 2.58, 0.45), (0.25, 1.4, 0.0)]),
    (520, 545, "wall rises + spillway", [(0.0, 0.6, 2.3), (0.0, 5.6, 2.3), (0.4, 6.8, 2.2)]),
    (560, 721, "spillway + floodwater", [(0.4, 6.8, 2.2), (2.4, 6.86, 1.3), (4.5, 4.9, -0.1)]),
    (745, 805, "wall + lake rise", [(-1.6, 0.0, 1.8), (0.6, 0.0, 3.1), (-1.6, 0.0, 2.9)]),
    (842, 930, "pressure cutaway", [(-1.5, 0.0, -0.45), (0.6, 0.0, 3.05), (0.6, 0.0, -1.1)]),
    (945, 1003, "bottom arrows pulse", [(-1.5, 0.0, -0.45), (0.0, 0.0, -1.1), (0.0, 0.0, 1.0)]),
    (1004, 1042, "cracks + jets", [(-1.45, 0.0, -0.45), (1.5, -0.1, -0.75), (0.26, 0.0, -0.5)]),
    (1070, 1219, "gravity dam", [(0.0, 0.2, 3.15), (2.9, 0.0, -1.2), (0.0, 5.0, 3.15)]),
    (1250, 1300, "penstock + gate", [(2.97, 0.95, 1.3), (3.95, 0.95, 0.98)]),
    (1301, 1411, "gate + wheel + jet", [(2.97, 0.95, 1.4), (3.95, 0.95, 0.98), (3.4, 0.95, 0.5)]),
    (1420, 1480, "wheel + generator", [(3.95, 0.95, 0.98), (3.95, 2.12, 0.98)]),
    (1490, 1530, "lines -> village", [(9.4, 8.3, 0.9)]),
    (1531, 1560, "finale: wheel + dynamo + village", [(3.95, 0.95, 0.98), (3.95, 2.12, 1.1), (9.4, 8.3, 0.9)]),
]


def bvh_of(objs, dg):
    V, F = [], []
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world; b = len(V)
        V += [mw @ v.co for v in me.vertices]; F += [[b + i for i in p.vertices] for p in me.polygons]
        e.to_mesh_clear()
    return BVHTree.FromPolygons(V, F, all_triangles=False) if F else None


dg = bpy.context.evaluated_depsgraph_get()
T_static = bvh_of([bpy.data.objects[n] for n in ("Terrain_Valley", "Earth_Cutaway_Block")], dg)
HP = ("HERO_", "WATER_Sec", "VIL_H", "PROP_PowerPoles", "OVL_")
res = {"frames": {}, "safe_fail": {}, "occluded": {}, "clip": [], "underground": []}
poses = {}
hero_bvh = None
for f in range(1, N + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    if hero_bvh is None or f % 10 == 1:                    # hero geometry moves slowly: refresh every 10 frames
        hero_bvh = bvh_of([o for o in sc.objects if o.type == "MESH" and o.name.startswith(HP) and not o.hide_render], dg)
    cp = cam.matrix_world.translation.copy(); poses[f] = (rig.matrix_world.copy(), cam.data.lens, cp)
    dmin = 99.0
    for B in (T_static, hero_bvh):
        if B is None: continue
        hit = B.find_nearest(cp)
        if hit[0] is not None: dmin = min(dmin, hit[3])
    if dmin < 0.15: res["clip"].append((f, round(dmin, 3)))
    up = T_static.ray_cast(cp, Vector((0, 0, 1)))
    if up[0] is not None and up[1].z > 0.2: res["underground"].append(f)
    for (f0, f1, label, pts) in HERO:
        if not (f0 <= f <= f1): continue
        if isinstance(pts, str): pts = [tuple(bpy.data.objects[pts].matrix_world.translation)]
        for p in pts:
            P = Vector(p); v = world_to_camera_view(sc, cam, P)
            ok = v.z > 0 and SX[0] <= v.x <= SX[1] and SY[0] <= v.y <= SY[1]
            if not ok: res["safe_fail"].setdefault(label, []).append((f, p, round(v.x, 2), round(v.y, 2)))
            d = (P - cp); L_ = d.length
            hit = T_static.ray_cast(cp, d.normalized(), L_ - 0.2)
            if hit[0] is not None: res["occluded"].setdefault(label, []).append((f, p, round(hit[3], 2)))
    res["frames"][f] = round(dmin, 3)

# loop lock
m1, l1, _ = poses[1]; mN, lN, _ = poses[max(poses)]
dpos = (m1.translation - mN.translation).length
drot = max(abs(a_ - b_) for r1, rN in zip(m1, mN) for a_, b_ in zip(r1, rN))
# motion stats (camera translation + aim change per frame)
fr = sorted(poses); mov = []
for f_a, f_b in zip(fr, fr[1:]):
    (ma, la, pa), (mb, lb, pb) = poses[f_a], poses[f_b]
    da = (ma.to_3x3() @ Vector((0, 0, -1))).angle(mb.to_3x3() @ Vector((0, 0, -1)), 0.0)
    mov.append((pb - pa).length > 0.002 or da > math.radians(0.08) or abs(lb - la) > 0.02)
hold, best, cur = 0, (0, 0), 0
for i, m in enumerate(mov):
    cur = 0 if m else cur + 1
    if cur > best[0]: best = (cur, fr[i + 1] - cur + 1)
total = sum(len(v) for v in res["safe_fail"].values())
nchk = sum(len(p) * max(0, (min(f1, N) - f0) // step + 1) for f0, f1, _, p in HERO)
summary = {
    "frames_checked": len(poses), "loop_lock_pos_m": round(dpos, 6), "loop_lock_rot": round(drot, 6), "loop_lock_lens": [l1, lN],
    "near_clip_frames(<0.15m)": len(res["clip"]), "min_geometry_distance_m": round(min(res["frames"].values()), 3),
    "underground_frames": len(res["underground"]),
    "safe_zone_point_checks": nchk, "safe_zone_failures": total,
    "safe_fail_by_beat": {k: [len(v), v[0][0], v[-1][0]] for k, v in res["safe_fail"].items()},
    "occluded_by_beat": {k: [len(v), v[0][0], v[-1][0]] for k, v in res["occluded"].items()},
    "camera_moving_pct": round(100.0 * sum(mov) / max(1, len(mov)), 1), "longest_hold_frames": best,
}
res["summary"] = summary
json.dump(res, open(out, "w"), indent=1, default=str)
print("CHECK", json.dumps(summary, default=str))
