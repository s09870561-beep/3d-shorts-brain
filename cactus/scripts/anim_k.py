# S03 (200-330): two bad endings on one locked Witness framing. exec after set_skin.py and anim.py.
# Attempt 1 (200-262): yank, skin tents, the barbs rip a plug of flesh out. Rewind (263-280). Attempt 2 (281-299): yank, snap at the skin line.

def k_axis():
    t = R(K_TILT); return V((-math.sin(t), 0., math.cos(t)))          # up the shaft

def k_spine_matrix(L, extra=None):
    """Spine with its tip K_EMB below the surface, pulled L metres up its axis."""
    u = k_axis(); tip = KO + V((0., K_AXY, 0.)) - u * (K_EMB - L)
    m = M.Translation(tip) @ M.Rotation(-R(K_TILT), 4, "Y")
    return (extra @ m) if extra is not None else m

def jig(x, seed):
    return math.sin(x * 12.9898 + seed * 78.233) * 43758.5453 % 1. - .5

def attempt1(a):
    """a = frames since 200. Returns pull L, tent T, crater C, ripped flag."""
    if a < 3: return -.0009 * math.sin(math.pi * a / 6.), 0., 0., False
    if a < 39:
        k = seg(a, 3, 38)
        L = .0018 * eout(seg(a, 3, 6)) + .0060 * ein(k) ** .8
        L += .00025 * math.sin(a * 2.6) * k                            # barbs snag and slip
        return L, .9 * L, 0., False
    k = a - 39.
    L = .0078 + .021 * eout(k / 7.) + .0012 * math.sin(k / 5.) * min(1., k / 8.)
    wob = .0078 * .9 * math.exp(-k / 3.2) * math.cos(k * 1.05)         # released tissue rebounds and wobbles
    C = .0032 * eout(k / 4.)
    return L, wob, C, True

def attempt2(b):
    """b = frames since 281."""
    if b < 8: return 0., 0., False, 0.
    if b < 11: return -.0008 * math.sin(math.pi * (b - 8) / 3.), 0., False, 0.
    if b < 17:                                                         # yank on "tip" (292): grips, tents
        L = .0034 * ein(seg(b, 11, 17)) ** .7; return L, .9 * L, False, 0.
    k = b - 17.                                                        # snap (298)
    wob = .0034 * .9 * math.exp(-k / 3.) * math.cos(k * 1.1)
    return 0., wob, True, k

def deform_skin(T, C, L=0.):
    o = D.objects["SKIN_SLICE"]; kd = bpy.app.driver_namespace["cactus_k"]
    co = kd["rest"]; dep = kd["dep"]
    t = math.tan(R(K_TILT)); xa = -t * co[:, 2]
    r = np.hypot(co[:, 0] - xa, co[:, 1] - K_AXY)
    u = np.array(k_axis())
    up = T * np.exp(-(r / .0078) ** 2) * np.exp(-dep / .012)
    grip = (.12 * T) * np.exp(-(r / .0026) ** 2) * (co[:, 2] > -(K_EMB + .002))
    down = -C * np.exp(-(r / .0043) ** 2) * np.exp(-dep / .0065)
    new = co + (up + grip)[:, None] * u + down[:, None] * np.array((0., 0., 1.))
    o.data.vertices.foreach_set("co", new.ravel()); o.data.update()

def k_cam_witness(f):
    T = KO + V((0., 0., .009)); P = T + V((.004, -.118, .030))           # looks down ~14 deg: the palm skin recedes behind the slice
    return dict(P=P, T=T, eq=54., F=KO + V((0., -.001, 0.)), fst=9., roll=0.)

def k_cam_push(f):
    A = k_cam_witness(f)
    stub = KO - k_axis() * .006
    k = eout(seg(f, 300, 338))
    T = V(A["T"]).lerp(stub + V((0, 0, .003)), k); P = T + (V(A["P"]) - V(A["T"])) * (1. - .30 * k)
    return dict(P=P, T=T, eq=54. + 30. * k, F=stub, fst=9. + 5 * k, roll=0.)

def shake(f, f0, amp=.0012, n=3):
    if f0 <= f < f0 + n:
        k = (f - f0); a = amp * (1. - k / n)
        return V((jig(f, 1) * a, 0., jig(f, 2) * a))
    return V((0, 0, 0))

def k_state(f):
    """Everything for frames 200-330 except the camera."""
    sc["k_crater"] = 0.; sc["k_channel"] = 0.; sc["stub_glow"] = 0.; sc["clip_lo"] = -1.; sc["clip_hi"] = -1.
    coat = D.objects["TISSUE_COAT"]; coat.hide_render = True; coat.hide_viewport = True
    st = D.objects["STUB_SPINE"]; st.hide_render = True; st.hide_viewport = True
    D.objects["STUB_BARBS"].hide_render = True; D.objects["BREAK_TOP"].hide_render = True; D.objects["BREAK_STUB"].hide_render = True
    sp = D.objects["SPINE_HERO"]
    rew = 0.
    if f < 263:
        L, T, C, ripped = attempt1(f - 200.)
    elif f < 281:                                                        # rewind: attempt 1 played backwards, fast
        k = ease5(seg(f, 263, 280)); a = 62. * (1. - k); rew = math.sin(math.pi * seg(f, 263, 280))
        L, T, C, ripped = attempt1(a)
    else:
        L, T, snapped, k = attempt2(f - 281.)
        C = 0.; ripped = False
    if f < 281:
        sp.matrix_world = k_spine_matrix(L)
        deform_skin(T, C)
        if ripped:
            coat.hide_render = False; coat.hide_viewport = False
            sc["k_crater"] = min(1., C / .0025); sc["k_channel"] = min(1., C / .0018)
    else:
        if not snapped:
            sp.matrix_world = k_spine_matrix(L); deform_skin(T, 0.)
        else:
            zb = K_EMB
            sc["clip_lo"] = zb; sc["clip_hi"] = zb
            fly = eout(k / 8.)
            up = V((0., 0., 1.)) * (.11 * fly) + V((-.03 * fly, 0., 0.))
            spin = M.Translation(KO + V((0, 0, .02))) @ M.Rotation(R(-70.) * fly, 4, "Y") @ M.Translation(-(KO + V((0, 0, .02))))
            sp.matrix_world = M.Translation(up) @ spin @ k_spine_matrix(.0034)
            u = k_axis(); stub_m = k_spine_matrix(0.) ; stub_m = M.Translation(u * (T * .5)) @ stub_m
            st.matrix_world = stub_m; st.hide_render = False; st.hide_viewport = False
            D.objects["STUB_BARBS"].hide_render = False; D.objects["BREAK_TOP"].hide_render = fly > .9; D.objects["BREAK_STUB"].hide_render = False
            deform_skin(T, 0.)
            sc["stub_glow"] = eback(seg(f, 313, 319), 1.6) * (.85 + .15 * math.sin((f - 313) / 3.))
    return rew

def k_lights_on(on):
    for n in ("KEY_K", "FILL_K", "RIM_K"):
        o = D.objects.get(n)
        if o: o.hide_render = not on
    for n in ("KEY", "FILL", "RIM"):
        o = D.objects.get(n)
        if o: o.hide_render = on

print("anim_k loaded")

# ---------------------------------------------------------------- S02 -> S03 match transition (spine-centred)
def sp_pork_matrix(f):
    hook = V((H.x, H.y, hook_height(f)))
    return M.Translation(hook - V((0, 0, spine_embed(f)))) @ M.Rotation(R(2.5), 4, "X")

def xform_pose(cs, X):
    out = dict(cs)
    for k_ in ("P", "T", "F", "S"):
        if k_ in cs: out[k_] = X @ V(cs[k_])
    return out

def match_pose(f):
    """191-205: macro (pork) -> Witness (slice), blended in spine-local space; the world swaps at 200 behind a centred shaft."""
    Mp = sp_pork_matrix(min(f, 199.)); Mk = k_spine_matrix(0.)
    hook = V((H.x, H.y, hook_height(min(f, 199.))))
    sp = D.objects["SPINE_HERO"]; keep = sp.matrix_world.copy(); sp.matrix_world = Mp      # the macro pose is defined on the pork spine
    A = pose_macro_shaft(.0183, hook, 1.); sp.matrix_world = keep
    B = k_cam_witness(206)
    w = ease5(seg(f, 191, 205))
    if f < 200: X, A_, B_ = Mp, A, xform_pose(B, Mp @ Mk.inverted())
    else:       X, A_, B_ = Mk, xform_pose(A, Mk @ Mp.inverted()), B
    out = pose_blend(A_, B_, w); out["roll"] += 10. * math.sin(math.pi * w)
    return out
