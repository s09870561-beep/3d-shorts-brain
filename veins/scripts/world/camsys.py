# Veins v2 animation: camera poses in window space (WIN_FRAME) or nest space (NEST_FRAME).
# pose = dict(t=(x,y,z), az, el, dist, roll, lens, shy, fst, sp)  -> camera at t + dist*(cos el cos az, cos el sin az, sin el)
# Interpolation: target linear, az/el/roll/lens linear, dist in log space -> eased arcs, no straight-line cuts.
def pose(t, az, el, dist, roll, lens, shy=0.0, fst=8.0, sp="W", fp=None):
    """fp = focus point (same space); default = target"""
    return dict(t=tuple(t), az=az, el=el, dist=dist, roll=roll, lens=lens, shy=shy, fst=fst, sp=sp, fp=tuple(fp) if fp is not None else tuple(t))

def space_mat(sp):
    return D.objects["WIN_FRAME" if sp == "W" else "NEST_FRAME"].matrix_world

def pmod(p, **kw):
    q = dict(p); q.update(kw)
    if "t" in kw and "fp" not in kw: q["fp"] = tuple(kw["t"])
    return q

def pose_lerp(a, b, t):
    o = {}
    for k in ("az", "el", "roll", "lens", "shy", "fst"): o[k] = a[k] + (b[k] - a[k]) * t
    o["dist"] = math.exp(math.log(a["dist"]) + (math.log(b["dist"]) - math.log(a["dist"])) * t)
    o["t"] = tuple(x + (y - x) * t for x, y in zip(a["t"], b["t"]))
    o["sp"] = a["sp"] if t < 0.5 else b["sp"]
    o["fp"] = tuple(x + (y - x) * t for x, y in zip(a["fp"], b["fp"]))
    return o

def pose_world(p):
    Mx = space_mat(p["sp"])
    e, a = R(p["el"]), R(p["az"])
    t = V(p["t"])
    loc = t + V((math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e))) * p["dist"]
    return Mx @ loc, Mx @ t

def apply_pose(p, shake=(0, 0, 0)):
    RIG, CAM, cd = rig_cam()
    pw, tw = pose_world(p)
    RIG.location = pw
    q = aim(pw, tw, p["roll"])
    if any(shake):
        q = q @ Q((1, 0, 0), shake[0]) @ Q((0, 1, 0), shake[1]) @ Q((0, 0, 1), shake[2])
    RIG.rotation_quaternion = q
    cd.lens = p["lens"]; cd.shift_y = p["shy"]; cd.shift_x = 0.0
    cd.dof.use_dof = True; cd.dof.aperture_fstop = p["fst"]
    fpw = space_mat(p["sp"]) @ V(p["fp"])
    fwd = (tw - pw).normalized()
    cd.dof.focus_distance = max(0.003, (fpw - pw).dot(fwd))
    return pw, tw

def ease(kind, x):
    x = min(1., max(0., x))
    if kind == "io": return x * x * (3 - 2 * x)
    if kind == "io5": return x * x * x * (x * (6 * x - 15) + 10)
    if kind == "out": return 1 - (1 - x) ** 3
    if kind == "out2": return 1 - (1 - x) ** 2
    if kind == "in": return x ** 3
    if kind == "in2": return x * x
    return x

def cam_track(f, keys):
    """keys: [(frame, pose, ease_into_this_key), ...] sorted; holds outside."""
    if f <= keys[0][0]: return dict(keys[0][1])
    for (fa, pa, _), (fb, pb, eb) in zip(keys, keys[1:]):
        if f <= fb:
            if fb == fa: return dict(pb)
            return pose_lerp(pa, pb, ease(eb, (f - fa) / (fb - fa)))
    return dict(keys[-1][1])
