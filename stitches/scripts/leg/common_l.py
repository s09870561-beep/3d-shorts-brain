# Leg build for the stitches reel: shared setup. Body faces -Y, +X = its left leg (the near leg). Camera sits at +X, so the man walks to screen-left.
exec(open("D:/3d shorts/stitches/scripts/common_s.py").read())
LEG_BLEND = VD + "leg.blend"; TMP = ROOT + "_temp/leg/"; COLLS = ("01_Leg", "02_Wound", "03_Cloth", "05_Props", "06_Lights", "07_Camera", "08_Asset_Anchors")
HIP = {1: V((.095, -.005, .875)), -1: V((-.095, -.005, .875))}; KNEE = {s: V((.138 * s, .024, .455)) for s in (1, -1)}; ANK = {s: V((.176 * s, .058, .088)) for s in (1, -1)}; BALL = {s: V((.205 * s, -.070, .022)) for s in (1, -1)}; TOE = {s: V((.222 * s, -.135, .018)) for s in (1, -1)}
E_, W_ = KNEE[1], ANK[1]       # the names wound.py expects: top and bottom of the limb
SD = {1: "L", -1: "R"}
# walking pose, degrees. +thigh = knee forward, +knee = heel back, +foot = toe up. add = legs brought in under the hips
POSE = dict(L=dict(thigh=29., knee=24., foot=-15., add=4.5, up=0.), R=dict(thigh=14., knee=29.5, foot=8., add=3., up=.028))
ROOT_OFF = V((0, .0831, -.0287))     # keeps the near knee where the cameras were solved
def pose(p=None, k=1.):
    D.objects['LEG_RIG'].location = ROOT_OFF
    rg = D.objects["LEG_RIG"]
    for s in (1, -1):
        q = (p or POSE)[SD[s]]; n = SD[s]
        # bones are built with local X = world +X, so rotation X < 0 swings the leg forward (-Y)
        a = rg.pose.bones; X = V((1, 0, 0)); Y = V((0, 1, 0))
        def setr(b, ax, ang): m = b.bone.matrix_local.to_3x3(); return Q(m.inverted() @ ax, R(ang))
        b = a["thigh." + n]; b.rotation_quaternion = setr(b, X, -q["thigh"] * k) @ setr(b, Y, q["add"] * s * k)
        b.location = b.bone.matrix_local.to_3x3().inverted() @ V((0, 0, q["up"] * k))
        b = a["shin." + n]; b.rotation_quaternion = setr(b, X, q["knee"] * k)
        b = a["foot." + n]; b.rotation_quaternion = setr(b, X, -q["foot"] * k)
# solved against the leg silhouette in Zack's frames 21 / 131 / 901 (5-8 px rms on an 800 px wide frame): position, target, lens, roll, f-stop
CAMS = {"med": ((.8094, -.0048, .4168), (.14, -.0696, .3541), 60, -.907, 5.6), "close": ((.4773, .0284, .3728), (.14, -.0767, .3518), 60, 2.445, 16.), "wide": ((1.2955, .2384, .4947), (.14, -.0987, .3779), 60, -2.463, 9.)}
FOC = V((.195, -.02, .33))     # skin around the cut
def setcam(n, dof=True):
    p, t, l, ro, fs = CAMS[n]; f = (V(t) - V(p)).normalized(); cam(p, t, l, (FOC - V(p)).dot(f) if dof else 0, fs, ro)
