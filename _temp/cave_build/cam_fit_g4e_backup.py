"""Refine camera keys so each key's hero payoff sits inside the 9:16 safe zone (pan + dolly, yaw/pitch/lens kept).
Hero geometry is taken from the animated scene at the spec's hero frame. Writes cam_overrides.json. Never saves.
blender -b cave.blend --python cam_fit.py"""
import bpy, sys, os, json, math
from mathutils import Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_cam as CM, cv_campath as CP

sc = bpy.context.scene; Z = CM.ZONE; M = 0.018
cap = bpy.data.objects["CHIMNEY_Cap"]
CAPTOP = max((cap.matrix_world @ Vector(c)).z for c in cap.bound_box)
rig, cam = CM.rig()
for idb in (rig, cam, cam.data):          # the keyed camera would snap back on every depsgraph update (fit in memory only)
    idb.animation_data_clear()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cam_overrides.json")
_old = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cam_overrides_g4.json")
OLD = json.load(open(_old)) if os.path.exists(_old) else {}
OLD.setdefault("hook", [list(CM.POSES["hook"][0]), *CM.POSES["hook"][1:]]); OLD.setdefault("s11", [list(CM.POSES["cozy_payoff"][0]), *CM.POSES["cozy_payoff"][1:]])


def hero_boxes(heroes):
    pts_boxes = []
    for h in heroes:
        if h.startswith("@"):
            pr = [p for p in CM.project(CP.hero_points(h, CAPTOP)) if p[2] > 0]
            if pr: pts_boxes.append((min(p[0] for p in pr), max(p[0] for p in pr), min(p[1] for p in pr), max(p[1] for p in pr)))
            continue
        for o in bpy.data.objects:
            if o.name.startswith(h) and not o.hide_render:
                if o.type == "EMPTY" and o.instance_collection: b = CM.obj_screen_box([o])
                else:
                    pr = [p for p in CM.project([o.matrix_world @ Vector(c) for c in o.bound_box]) if p[2] > 0]
                    b = (min(p[0] for p in pr), max(p[0] for p in pr), min(p[1] for p in pr), max(p[1] for p in pr)) if pr else None
                if b: pts_boxes.append(b)
                if os.environ.get("FIT_DEBUG") and b: print("   DBG", o.name, [round(v, 3) for v in b], [round(v, 3) for v in cam.matrix_world.translation])
    if not pts_boxes: return None
    return (min(b[0] for b in pts_boxes), max(b[1] for b in pts_boxes), min(b[2] for b in pts_boxes), max(b[3] for b in pts_boxes))


res = {}
for key, hf, heroes, fill in CP.FITS:
    if os.environ.get("FIT_DEBUG") and key != os.environ["FIT_DEBUG"]: continue
    sc.frame_set(hf)
    # intimacy pass: start from the approved Gate-4 framing (cam_overrides_g4.json) pushed PUSH x closer
    base = OLD.get(key)
    t, yaw, pitch, dist, lens = (tuple(base[0]), base[1], base[2], base[3], base[4]) if (base and key not in CP.NOSCALE) else CP.P[key]
    T = Vector(t); D = dist * (CP.PUSH if key not in CP.NOSCALE else 1.0)
    zw, zh = (Z[1] - Z[0]) - 2 * M, (Z[3] - Z[2]) - 2 * M
    cx, cy = (Z[0] + Z[1]) / 2, (Z[2] + Z[3]) / 2
    b = None
    for it in range(30):
        CM.set_pose((tuple(T), yaw, pitch, D, lens)); cam.rotation_euler = (math.radians(90), 0, 0); bpy.context.view_layer.update()
        b = hero_boxes(heroes)
        if b is None: break
        s = max((b[1] - b[0]) / zw, (b[3] - b[2]) / zh)
        target = fill if fill else min(max(s, 0.0), 0.98)
        if s > 0.98 or (fill and abs(s - fill) > 0.02):
            D *= (s / target) ** 0.9
        ex, ey = (b[0] + b[1]) / 2 - cx, (b[2] + b[3]) / 2 - cy
        mw = cam.matrix_world; right = (mw.to_3x3() @ Vector((1, 0, 0))).normalized(); up = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
        hh = D * 18.0 / lens; hw = hh * 1080 / 1920
        T += right * (ex * 2 * hw * 0.9) - up * (ey * 2 * hh * 0.9)
        if abs(ex) < 0.004 and abs(ey) < 0.004 and (s <= 0.99 and (not fill or abs(s - fill) <= 0.02)): break
    CM.set_pose((tuple(T), yaw, pitch, D, lens)); bpy.context.view_layer.update(); b = hero_boxes(heroes)
    ok = b is not None and b[0] >= Z[0] and b[1] <= Z[1] and b[2] >= Z[2] and b[3] <= Z[3]
    res[key] = [[round(v, 3) for v in T], yaw, pitch, round(D, 3), lens]
    print("FIT", key, res[key], "box", [round(v, 3) for v in b] if b else None, "OK" if ok else "OUTSIDE", flush=True)
if not os.environ.get("FIT_DEBUG"): json.dump(res, open(OUT, "w"), indent=1)
print("WROTE", OUT)
