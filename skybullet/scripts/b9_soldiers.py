# 1919 Miami: two men SITTING under the armour plate (the payoff line). Nathan and Manuel (Renderpeople rigs) re-posed by
# aiming limb segments in world directions; ammo boxes as seats. sit(...) is called by s_shots in the Miami shots;
# stand_back(...) gives them their actions back for the city/rooftop shots.
import bpy, math, mathutils, bmesh
from mathutils import Vector as V, Quaternion as Q, Matrix
D = bpy.data
MO = V((0.0, 20000.0, -18.55)); DECK = MO.z + 3.03
SEATS = {   # rig, root, bone prefix, seat centre (deck coords), heading deg (world), variant
    "A": ("MANUEL_RIG", "MANUEL_ROOT", "rp_manuel_animated_001_dancing_", (.62, .55), 215, "gun"),
    "B": ("NATHAN_RIG", "NATHAN_ROOT", "rp_nathan_animated_003_walking_", (-.55, -.75), 290, "watch"),
}
ACT = {"MANUEL_RIG": "A_MANUEL_DANCE", "NATHAN_RIG": "A_NATHAN_WALK"}

def boxes():
    m = D.materials.get("M_MI_Pile")
    for k, (_, _, _, (x, y), hd, _) in SEATS.items():
        n = "MI_ammo_" + k
        if n in D.objects: continue
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); me = D.meshes.new(n); bm.to_mesh(me); bm.free()
        o = D.objects.new(n, me); D.collections["02_Sets"].objects.link(o); o.location = MO + V((x, y, 3.03 + .21)); o.scale = (.42, .32, .42)
        o.rotation_euler = (0, 0, math.radians(hd)); me.materials.append(m)
        b = o.modifiers.new("bevel", "BEVEL"); b.width = .01; b.segments = 2
boxes()

def _aim(rig, pb, end_name, d):
    bpy.context.view_layer.update()
    end = rig.pose.bones[end_name].head
    v = (end - pb.head).normalized(); dl = (rig.matrix_world.inverted().to_3x3() @ V(d)).normalized()
    M = pb.matrix.copy(); loc, rot, sca = M.decompose(); q = v.rotation_difference(dl)
    R = (q @ rot).to_matrix().to_4x4(); R.translation = loc; pb.matrix = R @ Matrix.Diagonal(sca.to_4d())
    bpy.context.view_layer.update()

def sit(key):
    rn, root, P, (x, y), hd, var = SEATS[key]
    rig = D.objects[rn]; ro = D.objects[root]
    if rig.animation_data: rig.animation_data.action = None
    for pb in rig.pose.bones: pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0); pb.scale = (1, 1, 1)
    h = math.radians(hd); fwd = V((math.cos(h), math.sin(h), 0)); up = V((0, 0, 1)); rt = fwd.cross(up)
    ro.rotation_mode = "QUATERNION"; ro.rotation_quaternion = Q((0, 0, 1), h + math.pi / 2) @ Q((1, 0, 0), math.radians(-90))
    ro.location = MO + V((x, y, 3.03)) - fwd * .05 + V((0, 0, -.42))           # hips drop onto the box (seat top 0.42 m)
    b = lambda n: rig.pose.bones[P + n]
    A = lambda n, e, d: _aim(rig, b(n), P + e, d)
    A("spine_01_03", "spine_02_04", up + fwd * .10); A("spine_02_04", "spine_03_05", up + fwd * .12); A("spine_03_05", "neck_06", up + fwd * .05)
    for s, sg in (("l", -1), ("r", 1)):
        A("upperleg_%s_%s" % (s, "074" if s == "l" else "081"), "lowerleg_%s_%s" % (s, "075" if s == "l" else "082"), fwd * .97 + rt * (.16 * sg) - up * .08)
        A("lowerleg_%s_%s" % (s, "075" if s == "l" else "082"), "foot_%s_%s" % (s, "076" if s == "l" else "083"), -up + fwd * .12)
        A("foot_%s_%s" % (s, "076" if s == "l" else "083"), "ball_%s_%s" % (s, "077" if s == "l" else "084"), fwd - up * .45)
    if var == "gun":        # leaning in, both hands up on the gun's spade grips beside him
        A("upperarm_l_024", "lowerarm_l_025", -up * .55 + fwd * .7 - rt * .15); A("lowerarm_l_025", "hand_l_026", fwd * .8 + up * .45 + rt * .2)
        A("upperarm_r_049", "lowerarm_r_050", -up * .55 + fwd * .7 + rt * .15); A("lowerarm_r_050", "hand_r_051", fwd * .8 + up * .45 - rt * .2)
    else:                   # forearms on the knees, one hand holding a stopwatch
        A("upperarm_l_024", "lowerarm_l_025", -up * .8 + fwd * .45 - rt * .12); A("lowerarm_l_025", "hand_l_026", fwd * .95 - up * .15 + rt * .25)
        A("upperarm_r_049", "lowerarm_r_050", -up * .8 + fwd * .45 + rt * .12); A("lowerarm_r_050", "hand_r_051", fwd * .7 + up * .55 - rt * .2)
    A("neck_06", "head_07", up + fwd * .12)

def stand_back(rn):
    rig = D.objects[rn]
    if rig.animation_data and rig.animation_data.action is None: rig.animation_data.action = D.actions[ACT[rn]]
