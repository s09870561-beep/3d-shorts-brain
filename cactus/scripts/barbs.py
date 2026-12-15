# Cactus: backward micro-barbs on the hero spine (+ peach inverted-hull outline), fixed topology, posed per frame.
# exec(open(r"D:/3d shorts/cactus/scripts/barbs.py").read())   (after look_c.py, spine.py)
# Barbs point toward the spine BASE (+Z local): they fold flat going in, and snag coming out.
# Licence: real barbs are ~50 um; drawn at hero scale (~0.5 mm on the 4x spine) so they read.

BARB_SP = .00062          # spacing between barbs along the shaft and around it (m)
BARB_LEN = .00115         # barb length at full size
BARB_W = .00040           # barb base width
BARB_COVER = .82          # fraction of the shaft (from the tip) that carries barbs
OUTLINE_W = .00009        # peach hull thickness
SPINE_BEND = .0012        # shaft bow (anim.py flexes it; barbs follow)

def _spine_r(t, r0=None):
    r0 = r0 or SPINE_R
    return r0 * (max(t, 1e-6) ** .62) * (1. + .10 * max(0., t - .9) / .1)

def barb_layout(L=None, r0=None, seed=7):
    """Staggered shingle rows: (t, angle, jitter) per barb."""
    L = L or SPINE_L; r0 = r0 or SPINE_R
    rng = np.random.default_rng(seed); rows = []
    z = .0012
    k = 0
    while z < L * BARB_COVER:
        t = z / L; r = _spine_r(t, r0); n = max(6, int(2 * math.pi * r / BARB_SP))
        off = (k % 2) * .5
        for j in range(n):
            a = 2 * math.pi * (j + off + rng.uniform(-.18, .18)) / n
            rows.append((t, a, rng.uniform(.8, 1.15), rng.uniform(-.06, .06), rng.uniform(-1., 1.)))
        z += BARB_SP * .78 * (.6 + .4 * min(1., t / .25)); k += 1      # tighter near the tip
    return np.array(rows)

# one barb = a flattened thorn: 6 base points (ellipse in the tangent plane) + 1 apex
_NB = 6

def _barb_geo(lay, grow, flare, L, r0, w_out=0.):
    """Vertex array (N*7, 3) for the barb layout. grow/flare are per-barb arrays (0..1+)."""
    t, a, s, jz = lay[:, 0], lay[:, 1], lay[:, 2], lay[:, 3]
    r = np.array([_spine_r(x, r0) for x in t])
    z = t * L
    bend = SPINE_BEND * np.sin(np.pi * t)                              # same bow as the shaft
    nx, ny = np.cos(a), np.sin(a)
    base = np.stack([bend + r * nx, r * ny, z], 1)
    nrm = np.stack([nx, ny, np.zeros_like(nx)], 1)
    ax = np.array([0., 0., 1.])
    tan = np.stack([-ny, nx, np.zeros_like(nx)], 1)
    ang = np.radians(5. + (31. + 7. * lay[:, 4]) * flare)             # angle out from the surface (flat when folded, 29-43 deg flared)
    d = nrm * np.sin(ang)[:, None] + ax * np.cos(ang)[:, None] + tan * (.12 * lay[:, 4])[:, None]   # toward the base, lifted off the skin, slight twist
    ln = BARB_LEN * s * grow * np.clip(r / (r0 * .45), .25, 1.)       # smaller where the shaft is thin
    w = BARB_W * s * np.clip(grow * 1.6, 0, 1) * np.clip(r / (r0 * .45), .3, 1.)
    V_ = np.zeros((len(lay), _NB + 1, 3))
    for i in range(_NB):
        th = 2 * math.pi * i / _NB
        e = tan * (np.cos(th) * w * .5)[:, None] + ax * (np.sin(th) * w * .9)[:, None] - ax * (w * .35)[:, None]
        V_[:, i] = base + e - nrm * (w * .15)[:, None]
    apex = base + d * ln[:, None]
    apex[:, 2] += jz * ln
    V_[:, _NB] = apex
    if w_out > 0:                                                      # inverted hull: grow each barb about its own centre
        c = V_.mean(1, keepdims=True)
        V_ = c + (V_ - c) * np.minimum(1.6, 1. + w_out / np.maximum(w, 1e-7) * .9)[:, None, None] + nrm[:, None, :] * w_out * .3 * np.clip(grow, 0, 1)[:, None, None]
    return V_.reshape(-1, 3)

def _barb_faces(n):
    F = []
    for b in range(n):
        o = b * (_NB + 1)
        for i in range(_NB):
            F.append((o + i, o + (i + 1) % _NB, o + _NB))
        F.append(tuple(o + i for i in range(_NB - 1, -1, -1)))
    return F

def barb_materials():
    if not D.materials.get("Barb"):
        s = NT("Barb")
        P = s.tc("Object"); t = s.f("DIVIDE", s.sep(P)[2], SPINE_L)
        c = s.ramp(t, [(0., (*lin("#4E2A12"), 1)), (.25, (*lin("#8A561C"), 1)), (1., (*lin("#9C6624"), 1))])
        tw = s.attr("tipw")                                            # 0 at the barb root, 1 at its point
        c = s.mix(s.mr(tw, .35, 1., 0, 1, True), c, lin("#E3B66A"))   # amber root -> golden glassy point
        sh = s.bsdf(col=c, rough=.28, sss=.25, sssr=.0006, spec=.65, coat=.35, coatr=.15)
        sh.node.inputs["Transmission Weight"].default_value = .0
        s.put(sh.node.inputs["Transmission Weight"], s.f("MULTIPLY", tw, .35))
        # peach "these are the barbs" highlight: a glow band sweeps up the shaft (keys: barb_sweep in m along the spine, barb_glow 0..1)
        z = s.sep(P)[2]
        band = s.mr(s.f("ABSOLUTE", s.f("SUBTRACT", z, s.prop("barb_sweep"))), 0., .0024, 1., 0., True)
        trail = s.mr(s.f("SUBTRACT", s.prop("barb_sweep"), z), 0., .012, .15, 0., True)          # faint afterglow below the band
        gl = s.f("MULTIPLY", s.f("MAXIMUM", band, s.f("MULTIPLY", trail, s.f("GREATER_THAN", s.prop("barb_sweep"), z))), s.f("ADD", .35, s.f("MULTIPLY", tw, .65)))
        s.put(sh.node.inputs["Emission Color"], lin("#FFA060"))
        s.put(sh.node.inputs["Emission Strength"], s.f("MULTIPLY", s.f("MULTIPLY", gl, s.prop("barb_glow")), 5.))
        sh.node.inputs["Subsurface Radius"].default_value = (1., .7, .35)
        s.fin(sh)
    if not D.materials.get("BarbOutline"):
        s = NT("BarbOutline")
        a = s.prop("barb_outline")                                     # 0..1 keyable pop
        em = s.emis(lin("#F5B88A"), 2.0)
        sh = s.mixs(a, s.transp(), em)
        m = s.fin(sh); m.surface_render_method = "DITHERED"; m.use_backface_culling = True   # BLENDED writes no depth -> DOF smeared it into a glowing column
        try: m.use_backface_culling_shadow = True
        except Exception: pass
    return D.materials["Barb"], D.materials["BarbOutline"]

def build_barbs(sp_name="SPINE_HERO"):
    sp = D.objects[sp_name]
    lay = barb_layout()
    mb, mo = barb_materials()
    for nm in ("BARBS_HERO", "BARBS_HULL"):
        o = D.objects.get(nm)
        if o: D.objects.remove(o, do_unlink=True)
    one = np.ones(len(lay))
    vb = _barb_geo(lay, one, one, SPINE_L, SPINE_R)
    F = _barb_faces(len(lay))
    ob = mesh("BARBS_HERO", vb, F, mb, "03_Spines", smooth=False)
    F2 = [tuple(reversed(f)) for f in F]                                # flipped: inverted hull
    oh = mesh("BARBS_HULL", _barb_geo(lay, one, one, SPINE_L, SPINE_R, OUTLINE_W), F2, mo, "03_Spines", smooth=False)
    tipw = np.tile(np.r_[np.zeros(_NB), 1.], len(lay))
    for o in (ob, oh):
        attrf(o.data, "tipw", tipw, "FLOAT")
        o.parent = sp; o.matrix_parent_inverse = M.Identity(4); o.location = (0, 0, 0)
    oh.visible_shadow = False
    oh.hide_render = True; oh.hide_viewport = True                     # hull kept for reference; the rim-emission outline reads better
    bpy.app.driver_namespace["cactus_barbs"] = dict(lay=lay)
    print("barbs", len(lay), "verts", len(vb))
    return ob, oh

def pose_barbs(grow, flare):
    """grow, flare: arrays per barb or scalars."""
    lay = bpy.app.driver_namespace["cactus_barbs"]["lay"]; n = len(lay)
    g = np.broadcast_to(np.asarray(grow, float), (n,)); fl = np.broadcast_to(np.asarray(flare, float), (n,))
    for nm, w in (("BARBS_HERO", 0.), ("BARBS_HULL", OUTLINE_W)):
        o = D.objects[nm]; v = _barb_geo(lay, g, fl, SPINE_L, SPINE_R, w)
        o.data.vertices.foreach_set("co", v.ravel()); o.data.update()

def barb_t():
    return bpy.app.driver_namespace["cactus_barbs"]["lay"][:, 0]

print("barbs loaded")
