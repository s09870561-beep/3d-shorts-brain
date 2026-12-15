# Cactus graphic FX: pale-blue 3D flow arrows (procedural), shared by S02 / S06.
# exec(open(r"D:/3d shorts/cactus/scripts/fx.py").read())

def arrow_material():
    m = D.materials.get("FlowArrow")
    if m: return m
    s = NT("FlowArrow")
    P = s.tc("Generated"); y = s.sep(P)[1]
    c = s.ramp(y, [(0., (*lin("#9FD3FF"), 1)), (1., (*lin("#F2FAFF"), 1))])
    sh = s.bsdf(col=c, rough=.25, ec=c, es=.5, coat=.6, coatr=.1)
    m = s.fin(sh)                                           # opaque: animate by scale (dithered alpha stippled under DOF)
    return m

def build_arrow(name, length=.006, width=.0011, head=.0026, headw=.0028, depth=.0007):
    """Flat extruded arrow along local +Y (tail at 0), rounded by a bevel modifier."""
    old = D.objects.get(name)
    if old: D.objects.remove(old, do_unlink=True)
    sl = length - head
    pts = [(-width / 2, 0), (width / 2, 0), (width / 2, sl), (headw / 2, sl), (0, length), (-headw / 2, sl), (-width / 2, sl)]
    n = len(pts); vs = [(x, y, -depth / 2) for x, y in pts] + [(x, y, depth / 2) for x, y in pts]
    F = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = mesh(name, vs, F, arrow_material(), "05_Props", smooth=False)
    bv = o.modifiers.new("Bevel", "BEVEL"); bv.width = depth * .45; bv.segments = 4; bv.limit_method = "ANGLE"
    o.modifiers.new("Smooth", "WEIGHTED_NORMAL")
    return o

print("fx loaded")
