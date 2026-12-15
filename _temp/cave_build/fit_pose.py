"""Tighten a pose (distance x scale, same lens/yaw/pitch) and re-centre its hero box in the 9:16 safe zone by
sliding the rig target along camera right/up. Prints the new POSES tuple + final hero box. Never saves.
blender -b cave.blend --python fit_pose.py -- <state> <dist_scale> [cx=0.43] [cy=0.46]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cv_states as ST, cv_cam as CM
from mathutils import Vector

a = sys.argv[sys.argv.index("--") + 1:]
state, ds = a[0], float(a[1])
cx = float(a[2]) if len(a) > 2 else (CM.ZONE[0] + CM.ZONE[1]) / 2
cy = float(a[3]) if len(a) > 3 else (CM.ZONE[2] + CM.ZONE[3]) / 2
HERO = {
    "hook": ["SLAB_0", "SLAB_1", "SLAB_2", "SLAB_3"],
    "cozy_payoff": ["HEARTH_Mantel", "HEARTH_Stone", "PROP_Kettle", "FIREWOOD_Stack", "FIREWOOD_Alcove", "FX_Flames", "RUG_Wool"]
                   + [f"SHELF_{k}" for k in range(6)],
}
ST.apply(state)
t, yaw, pitch, dist, lens = CM.POSES[state]
dist *= ds
T = Vector(t)


def box():
    CM.set_pose((tuple(T), yaw, pitch, dist, lens))
    pts = []
    if state == "hook":
        pr = CM.project([(-2.25, 0, 0), (1.95, 0, 0), (-2.25, 0, 2.95), (1.95, 0, 2.95)])
        pts.append((min(p[0] for p in pr), max(p[0] for p in pr), min(p[1] for p in pr), max(p[1] for p in pr)))
    for n in HERO.get(state, []):
        o = bpy.data.objects.get(n) or next((x for x in bpy.data.objects if x.name.startswith(n + "_")), None)
        if o is None or o.hide_render: continue
        b = CM.obj_screen_box([o])
        if b: pts.append(b)
    return (min(p[0] for p in pts), max(p[1] for p in pts), min(p[2] for p in pts), max(p[3] for p in pts))


r, cam = CM.set_pose((tuple(T), yaw, pitch, dist, lens))
for it in range(12):
    b = box()
    ex, ey = (b[0] + b[1]) / 2 - cx, (b[2] + b[3]) / 2 - cy
    mw = cam.matrix_world; right = (mw.to_3x3() @ Vector((1, 0, 0))).normalized(); up = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    hh = dist * 18.0 / lens                      # half frame height in metres at the target (36 mm on the long side)
    hw = hh * 1080 / 1920
    T += right * (ex * 2 * hw) - up * (ey * 2 * hh)
    if abs(ex) < 0.002 and abs(ey) < 0.002: break
b = box()
print("FIT", state, f'({tuple(round(v, 3) for v in T)}, {yaw}, {pitch}, {round(dist, 3)}, {lens})',
      "box", [round(v, 3) for v in b], "OK" if CM.in_zone(b) else "OUTSIDE", "w", round(b[1] - b[0], 3), "h", round(b[3] - b[2], 3))
