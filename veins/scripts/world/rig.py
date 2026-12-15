# Veins v2: armature for ARM with analytic smooth weights (upper, 3 forearm twist bones, hand).
# exec(open(r"D:\3d shorts\veins\scripts\world\rig.py").read())
import bpy, numpy as np
from mathutils import Vector

S = Vector((0.247, 0.005, 1.185))   # top of the cut upper arm
E = Vector((0.296, -0.006, 1.085))  # elbow joint centre
W = Vector((0.374, -0.062, 0.885))  # wrist centre
K = Vector((0.405, -0.112, 0.795))  # knuckles
T = Vector((0.428, -0.105, 0.712))  # finger tips

def smooth(x):
    x = np.clip(x, 0.0, 1.0); return x * x * (3 - 2 * x)

def build_rig():
    arm = bpy.data.objects["ARM"]
    old = bpy.data.objects.get("ARM_RIG")
    if old:
        bpy.data.objects.remove(old, do_unlink=True)
    ad = bpy.data.armatures.new("ARM_RIG")
    rig = bpy.data.objects.new("ARM_RIG", ad)
    bpy.data.collections["01_Arm"].objects.link(rig)
    rig.matrix_world = arm.matrix_world.copy()
    vl = bpy.context.view_layer
    for o in vl.objects: o.select_set(False)
    vl.objects.active = rig; rig.select_set(True)
    if True:
        bpy.ops.object.mode_set(mode='EDIT')
        eb = ad.edit_bones
        def bone(name, h, t, parent=None):
            b = eb.new(name); b.head = h; b.tail = t
            if parent: b.parent = eb[parent]; b.use_connect = (parent and (eb[parent].tail - h).length < 1e-6)
            return b
        bone("upper", S, E)
        f = [E.lerp(W, i / 3) for i in range(4)]
        bone("fore1", f[0], f[1], "upper"); bone("fore2", f[1], f[2], "fore1"); bone("fore3", f[2], f[3], "fore2")
        bone("hand", W, K, "fore3"); bone("fingers", K, T, "hand")
        # align bone rolls so local Z points to the arm's front (-Y world)
        for b in eb:
            b.align_roll(Vector((0, -1, 0)))
        bpy.ops.object.mode_set(mode='OBJECT')

    # ---- analytic weights ----
    me = arm.data
    co = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    def along(a, b):
        a = np.array(a); d = np.array(b) - a; L = np.linalg.norm(d)
        return ((co - a) @ (d / L)) / L
    tU = along(S, E)            # 0 at cut, 1 at elbow
    tF = along(E, W)            # 0 at elbow, 1 at wrist
    tH = along(W, K)            # 0 at wrist, 1 at knuckles
    tG = along(K, T)
    lenF = (W - E).length
    bw = 0.035 / lenF           # elbow blend half-width (3.5 cm)
    w_fore = smooth((tF + bw) / (2 * bw))          # 0 above elbow, 1 below
    w_upper = 1 - w_fore
    w_hand = smooth((tH + 0.12) / 0.30)            # wrist blend
    w_fing = smooth((tG + 0.10) / 0.25)
    w_hand = w_hand * (1 - w_fing)
    w_forearm = w_fore * (1 - smooth((tH + 0.12) / 0.30))
    # split forearm across 3 twist bones (linear interpolation between bone centres)
    c = np.array([1 / 6, 3 / 6, 5 / 6])
    x = np.clip(tF, c[0], c[2])
    f1 = np.clip(1 - np.abs(x - c[0]) * 3, 0, 1); f2 = np.clip(1 - np.abs(x - c[1]) * 3, 0, 1); f3 = np.clip(1 - np.abs(x - c[2]) * 3, 0, 1)
    s = f1 + f2 + f3; f1, f2, f3 = f1 / s, f2 / s, f3 / s
    groups = {"upper": w_upper, "fore1": w_forearm * f1, "fore2": w_forearm * f2, "fore3": w_forearm * f3,
              "hand": w_hand, "fingers": w_fing}
    arm.vertex_groups.clear()
    for n, w in groups.items():
        vg = arm.vertex_groups.new(name=n)
        for val in np.unique(np.round(w, 3)):
            if val <= 0.001: continue
            idx = np.where(np.round(w, 3) == val)[0].tolist()
            vg.add(idx, float(val), 'REPLACE')
    for m in list(arm.modifiers):
        if m.type == 'ARMATURE': arm.modifiers.remove(m)
    md = arm.modifiers.new("Armature", 'ARMATURE'); md.object = rig; md.use_deform_preserve_volume = True
    arm.parent = rig; arm.matrix_parent_inverse = rig.matrix_world.inverted()
    return rig

rig = build_rig()
print("rig bones", [b.name for b in rig.data.bones])
