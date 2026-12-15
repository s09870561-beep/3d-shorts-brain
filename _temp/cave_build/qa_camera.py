"""Director QA gate 2: camera smoothness + clipping + loop lock over ALL frames of the animated cave.blend (never saves).
blender -b cave.blend --python qa_camera.py"""
import bpy, sys, os, math, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_set as S

sc = bpy.context.scene; N = sc.frame_end
rig = bpy.data.objects["CAM_RIG_MASTER"]; cam = bpy.data.objects["CAM_Main"]
_bvh = {}
def bvh(o):
    if o.name not in _bvh:
        mw = o.matrix_world; me = o.data
        _bvh[o.name] = BVHTree.FromPolygons([mw @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    return _bvh[o.name]
SOLIDS = lambda: [o for o in bpy.data.objects if not o.hide_render and o.type == "MESH" and
                  (o.name.startswith(("BAKE_Rock_", "BAKE_SOIL_")) or o.name == "SOIL_Terrain")]
BOX_PREFIX = ("ARCH_", "WALL_C", "WALL_Seal", "WALL_Lintel", "HEARTH_", "DOOR_", "WINDOW_", "CHIMNEY_Cap", "FIREWOOD_", "NICHE_Plug")
pines = []
for o in bpy.data.objects:
    if o.name.startswith("PINE_") and o.instance_collection:
        h = max((so.dimensions.z for so in o.instance_collection.all_objects if so.type == "MESH"), default=6.0) * o.scale.z
        pines.append((o.location.copy(), h))
DIRS = (Vector((0, 0, 1)), Vector((0.577, 0.577, 0.577)), Vector((-0.6, 0.0, 0.8)))
def parity(tree, p, d):
    n, o = 0, p.copy()
    for _ in range(64):
        loc, nrm, idx, dist = tree.ray_cast(o, d)
        if loc is None: break
        n += 1; o = loc + d * 1e-4
    return n % 2 == 1
SHAKE_WIN = [(1, 78), (93, 104), (139, 170), (263, 273), (789, 798), (1134, 1172), (1173, 1186), (1940, 1999)]   # impacts + storm buffet
SILENCE = (1090, 1101)
pos, fwd, hits, clear_min = [], [], [], 9.0
for f in range(1, N + 1):
    sc.frame_set(f)
    p = cam.matrix_world.translation.copy(); d = (cam.matrix_world.to_3x3() @ Vector((0, 0, -1))).normalized()
    pos.append(p); fwd.append(d)
    for o in SOLIDS():
        tree = bvh(o); loc, nrm, idx, dist = tree.find_nearest(p)
        if loc is None: continue
        inside = sum(parity(tree, p, dv) for dv in DIRS) >= 2           # ray-parity, majority of 3 directions
        clear_min = min(clear_min, dist if not inside else -dist)
        if inside or dist < 0.18: hits.append((f, o.name, round(dist, 3), "INSIDE" if inside else "near"))
    for o in bpy.data.objects:
        if o.hide_render or o.type != "MESH" or not o.name.startswith(BOX_PREFIX): continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = Vector([min(v[i] for v in bb) - 0.12 for i in range(3)]); hi = Vector([max(v[i] for v in bb) + 0.12 for i in range(3)])
        if all(lo[i] <= p[i] <= hi[i] for i in range(3)): hits.append((f, o.name, 0.0, "in-bbox"))
    for loc, h in pines:
        if loc.z - 0.5 <= p.z <= loc.z + h:
            r = 0.26 * h * (1 - (p.z - loc.z) / h) + 0.35
            if (Vector((p.x, p.y)) - Vector((loc.x, loc.y))).length < r: hits.append((f, "pine", round(r, 2), "canopy"))
def in_win(f, wins): return any(a <= f <= b for a, b in wins)
acc, ang = [], []
for i in range(1, N - 1):
    a = (pos[i + 1] - 2 * pos[i] + pos[i - 1]).length
    w1 = math.degrees(fwd[i - 1].angle(fwd[i])); w2 = math.degrees(fwd[i].angle(fwd[i + 1]))
    acc.append((a, i + 1)); ang.append((abs(w2 - w1), i + 1))
acc_n = sorted([a for a, f in acc if not in_win(f, SHAKE_WIN)]); ang_n = sorted([a for a, f in ang if not in_win(f, SHAKE_WIN)])
med = acc_n[len(acc_n) // 2]
static = [i + 1 for i in range(N - 1) if (pos[i + 1] - pos[i]).length < 1e-4 and math.degrees(fwd[i].angle(fwd[i + 1])) < 1e-3
          and not in_win(i + 1, [SILENCE])]
sc.frame_set(1); s1 = (tuple(round(v, 6) for v in rig.location), tuple(round(v, 6) for v in rig.rotation_euler), round(cam.data.lens, 6),
                        tuple(round(v, 6) for v in cam.location), tuple(round(v, 6) for v in cam.rotation_euler))
sc.frame_set(N); sN = (tuple(round(v, 6) for v in rig.location), tuple(round(v, 6) for v in rig.rotation_euler), round(cam.data.lens, 6),
                        tuple(round(v, 6) for v in cam.location), tuple(round(v, 6) for v in cam.rotation_euler))
sc.frame_set(N - 1); moving = (cam.matrix_world.translation - pos[N - 1]).length > 1e-5
worst = sorted(acc, reverse=True)[:5]
print(f"QA_CAM frames {N} | clipping hits {len(hits)} | min clearance {clear_min:.3f} m")
print(f"QA_CAM smooth (outside impact-shake windows): max pos accel {acc_n[-1]*1000:.2f} mm/f^2 (median {med*1000:.3f}, p99 {acc_n[int(len(acc_n)*0.99)]*1000:.2f}) | "
      f"max view-direction accel {ang_n[-1]:.3f} deg/f^2 | worst frames {[(f, round(a*1000, 2)) for a, f in worst]}")
print(f"QA_CAM static frames outside silence beat: {len(static)} {static[:10]}")
print(f"QA_CAM loop lock f1 == f{N}: {s1 == sN} | camera still moving into f{N}: {moving}")
s05 = [(f, pos[f - 1].y) for f in range(645, 831)]
print(f"QA_CAM S05 f645-830 camera always in front of Y=0: {all(y < 0 for f, y in s05)} | max camera y {max(y for f, y in s05):.2f} m")
for h in hits[:25]: print("QA_CAM HIT", h)
json.dump({"hits": hits[:500], "loop": s1 == sN}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "g2logs", "qa_camera.json"), "w"))
