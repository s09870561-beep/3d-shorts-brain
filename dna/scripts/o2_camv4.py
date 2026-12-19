"""DNA v4 camera energy (2026-12-19, user: "first 18 s ... camera moment that hook the viewers").
Measured motion dead spots (v4 edit): 0-1 s push 3.3, S03 'taller than you' 1.1, S04 cell glide 2.7.
- S01 f1-37: faster push on the fingertip (0.30 -> 0.45 m, still linear); the loop-end creep (f1105 key) gets the
  new per-frame velocity so f1129 -> f1 stays seamless.
- S03 f64-103: big low arc (0.85 m, expo-out) instead of a 0.3 m creep; lands at f91 on the old f103 framing
  (f92-101 are trimmed in edit_v4), so the hand-off to S04 at f104 is unchanged.
- S04 f140-210: a real push into the nucleus instead of the slow side glide.
Re-render: 1-37, 64-103, 122-210, 1078-1129 (render_v4_frames.json). Saves dna.blend.
blender -b dna.blend -P scripts/o2_camv4.py [-- dry]"""
import bpy, sys, json
from mathutils import Vector as V, Matrix
DRY = "dry" in sys.argv
def fcs(idb):
    a = idb.animation_data.action if idb.animation_data else None
    if not a: return []
    try: return list(a.fcurves)
    except Exception: pass
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out
rg = bpy.data.objects["CAM_RIG_MASTER"]; cd = bpy.data.objects["CAM_MAIN"].data
F = {(fc.data_path, fc.array_index): fc for fc in fcs(rg) + fcs(cd)}
def kval(path, n, f): return next(k.co.y for k in F[(path, n)].keyframe_points if round(k.co.x) == f)
def loc(f): return V([kval("location", i, f) for i in range(3)])
def quat(f): return [kval("rotation_quaternion", i, f) for i in range(4)]
def look_q(pos, tgt): return (V(tgt) - V(pos)).to_track_quat("-Z", "Y")              # a1_opening.look
def basis_q(pos, tgt, up=(0, 0, 1)):                                                  # anim.cam_key/basis
    f = (V(tgt) - V(pos)).normalized(); r = f.cross(V(up)).normalized(); u = r.cross(f)
    return Matrix((r, u, -f)).transposed().to_quaternion()
def setkey(f, pos, q, lens=None, interp=None, easing=None):
    prev = None
    for path, vals in (("location", list(pos)), ("rotation_quaternion", list(q))):
        for i, v in enumerate(vals):
            fc = F[(path, i)]
            k = next((k for k in fc.keyframe_points if round(k.co.x) == f), None)
            if k is None: k = fc.keyframe_points.insert(f, v)
            else: k.co.y = v
            if interp: k.interpolation = interp
            if easing: k.easing = easing
    if lens is not None:
        fc = F[("lens", 0)]; k = next((k for k in fc.keyframe_points if round(k.co.x) == f), None) or fc.keyframe_points.insert(f, lens)
        k.co.y = lens
        if interp: k.interpolation = interp
def sign_fix(q, ref):
    return q if sum(a * b for a, b in zip(q, ref)) >= 0 else -q

tip = V(bpy.context.scene["fingertip"])
P = loc(140) - V((-3.8, -10.5, 8.2))
# self-check: our aim math reproduces the stored keys
q140 = basis_q(loc(140), P + V((-2.0, -2.2, 2.2))); print("check S04 basis", [round(x, 3) for x in q140], "stored", [round(x, 3) for x in quat(140)])
q103 = look_q(loc(103), V((-0.10, 0, 1.60))); print("check S03 look ", [round(x, 3) for x in q103], "stored", [round(x, 3) for x in quat(103)])

# S01: faster push (keep f1, move f37)
p1 = loc(1); p37 = tip + V((0.11, -0.70, 0.015)); q37 = sign_fix(look_q(p37, tip + V((0.08, 0.10, 0.06))), quat(1))
vel_old = (loc(37) - p1) / 36; vel = (p37 - p1) / 36
print("S01 push", round((loc(37) - p1).length, 3), "->", round((p37 - p1).length, 3))
# S03: big low arc, lands on the f103 framing at f91
p64 = V((1.45, -2.55, 0.22)); q64 = sign_fix(look_q(p64, V((-0.10, 0, 1.55))), quat(103))
p91 = V((0.83, -1.88, 0.415)); q91 = sign_fix(look_q(p91, V((-0.10, 0, 1.60))), quat(103))
# S04: push into the nucleus
S4 = [(162, P + V((-1.9, -8.8, 6.7)), P + V((-0.9, -1.2, 1.2)), 35),
      (186, P + V((-0.6, -5.4, 4.3)), P + V((-0.15, -0.3, 0.5)), 40),
      (210, P + V((-0.3, -3.1, 2.4)), P + V((-0.05, -0.1, 0.25)), 40)]
# loop end: creep into f1 at the new S01 velocity
q1 = quat(1); p1105 = p1 - vel * 24
print("loop creep per frame", round(vel_old.length, 4), "->", round(vel.length, 4))
if DRY: sys.exit()
setkey(37, p37, q37, 50)
setkey(64, p64, q64, 24, "EXPO", "EASE_OUT")
setkey(91, p91, q91, 24, "BEZIER")
ref = quat(140)
for f, pos, tgt, lens in S4:
    q = sign_fix(basis_q(pos, tgt), ref); ref = q
    setkey(f, pos, q, lens)
setkey(1105, p1105, q1, 50)
for fc in F.values(): fc.update()
json.dump(list(range(1, 38)) + list(range(64, 104)) + list(range(122, 211)) + list(range(1078, 1130)),
          open(r"D:\3d shorts\dna\render_v4_frames.json", "w"))
bpy.ops.wm.save_mainfile(); print("saved")
