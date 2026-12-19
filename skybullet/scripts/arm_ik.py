# Analytic two-bone arm solve for the Renderpeople Eric rig, on top of pose_lib.aim().
# reach(side, wrist_world, pole_world): aims upperarm and lowerarm so the wrist (hand head) lands on wrist_world.
import bpy, math
from mathutils import Vector as V
exec(compile(open(r"D:\3d shorts\skybullet\scripts\pose_lib.py", encoding="utf8").read(), "pose_lib", "exec"), globals())

ARM = {"r": ("upperarm_r_049", "lowerarm_r_050", "hand_r_051"), "l": ("upperarm_l_024", "lowerarm_l_025", "hand_l_026")}

def reach(side, wrist, pole, iters=4):
    ua, la, ha = ARM[side]; wrist = V(wrist); pole = V(pole)
    for _ in range(iters):                       # repeat: twist bones and odd axes make one pass slightly off
        bpy.context.view_layer.update()
        S = head_w(ua); E0 = head_w(la); W0 = head_w(ha)
        a = (E0 - S).length; b = (W0 - E0).length
        d = wrist - S; L = min(d.length, (a + b) * .999); dn = d.normalized()
        x = (a * a - b * b + L * L) / (2 * L); h = math.sqrt(max(a * a - x * x, 0))
        pv = (pole - S); pv = (pv - dn * pv.dot(dn)).normalized()
        E = S + dn * x + pv * h
        aim(ua, E - S); aim(la, (S + dn * L) - E)
    bpy.context.view_layer.update()
    return (head_w(ha) - wrist).length

def hand_dir(side, d, twist_deg=0):
    hb = ARM[side][2]; aim(hb, d)
    if twist_deg: twist(hb, twist_deg)
