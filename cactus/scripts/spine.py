# Cactus: procedural jumping-cholla spine (tip at the object origin, shaft along local +Z).
# Licence: drawn slightly bigger than life (real ~1 mm x 25 mm) so it reads at reel scale.
# exec(open(r"D:/3d shorts/cactus/scripts/spine.py").read())   (after look_c.py)

def spine_material():
    m = D.materials.get("Spine")
    if m: m.name = "Spine_old"
    s = NT("Spine")
    P = s.tc("Object"); z = s.sep(P)[2]
    t = s.f("DIVIDE", z, SPINE_L)                                        # 0 at the tip, 1 at the base
    base = lin("#A8783A"); mid = lin("#8C5A24"); tip = lin("#4E2A12")   # straw -> gold -> dark tip
    c = s.ramp(t, [(0., (*tip, 1)), (.16, (*mid, 1)), (.55, (*base, 1)), (1., (*lin("#BE9A64"), 1))])
    stri = s.noise(s.mp(P, sc=(5200., 5200., 60.)), 1., 3, .55)          # fine lengthwise striations
    c = s.mix(s.f("MULTIPLY", s.mr(stri, .35, .7, 0, 1, True), .35), c, lin("#A97E45"))
    nrm = s.bump(stri, .35, .00012)
    rough = s.mr(stri, .3, .7, .22, .38)
    sh = s.bsdf(col=c, rough=rough, nrm=nrm, sss=.35, sssr=.0015, spec=.6, sheen=.15, coat=.35, coatr=.18)
    sh.node.inputs["Subsurface Radius"].default_value = (1., .7, .35)
    return s.fin(sh)

SPINE_L = .044; SPINE_R = .0021

def build_spine(name="SPINE_HERO", L=SPINE_L, r0=SPINE_R, nseg=96, nrad=20, bend=.0012):
    """Tapered shaft: sharp tip at z=0, slight natural bow, a soft break-cup at the base."""
    old = D.objects.get(name)
    if old: D.objects.remove(old, do_unlink=True)
    verts = [(0., 0., 0.)]; faces = []
    for i in range(1, nseg + 1):
        t = i / nseg
        r = r0 * (t ** .62) * (1. + .10 * max(0., t - .9) / .1)
        bx = bend * math.sin(math.pi * t)
        for j in range(nrad):
            a = 2 * math.pi * j / nrad
            verts.append((bx + r * math.cos(a), r * math.sin(a), L * t))
    for j in range(nrad):                                               # tip fan
        faces.append((0, 1 + j, 1 + (j + 1) % nrad))
    for i in range(nseg - 1):
        a0 = 1 + i * nrad; a1 = a0 + nrad
        for j in range(nrad):
            faces.append((a0 + j, a0 + (j + 1) % nrad, a1 + (j + 1) % nrad, a1 + j))
    cap = len(verts); verts.append((bend * 0, 0., L * .985))           # shallow base cup
    last = 1 + (nseg - 1) * nrad
    for j in range(nrad): faces.append((last + (j + 1) % nrad, last + j, cap))
    mat = D.materials.get("Spine") or spine_material()
    o = mesh(name, verts, faces, mat, "03_Spines")
    return o

print("spine loaded")
