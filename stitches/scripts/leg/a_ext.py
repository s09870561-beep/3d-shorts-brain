# Exterior shots, v2 timing (816 frames): S01-S04 (1-246), S09 end, the scurvy beat and S10 (673-816). State is a pure function of the frame number.
exec(open("D:/3d shorts/stitches/scripts/leg/a_base.py").read()); setup_scene(); w = load_w(); calf_prep(w)
HB = [None] + [V(x) for x in sc["HB"]]; OR_L = V(sc["OR_LOCAL"]); PINCH = V(sc["PINCH2"])
hpose(); WC = V(to_world(w, (0, 0, 0))); _i = (shin_rest().inverted() @ w.m).to_3x3(); Wu, Wv, Wn = (_i @ V(x) for x in ((1, 0, 0), (0, 1, 0), (0, 0, 1))); OC = foot_mat() @ OR_L; print("WC", WC, "Wu", Wu, "Wv", Wv, "Wn", Wn, "OC", OC)
def es(f, a, b): return ss(f, a, b)
def eo(f, a, b): t = min(1, max(0, (f - a) / (b - a))); return 1 - (1 - t) ** 3
def ei(f, a, b): t = min(1, max(0, (f - a) / (b - a))); return t ** 2.2
def snap(f, a, n=3., os=.12):
    """hit: 0 -> 1 in n frames with a decaying overshoot"""
    if f < a: return 0.
    t = (f - a + 1) / n; return min(1., t) if t <= 1 else 1 + os * exp(-(f - a - n + 1) / 4.) * cos((f - a - n + 1) / 2.2)
def pulse(f, a, up=2., dn=6.): return 0. if f < a - up else (es(f, a - up, a) if f <= a else exp(-(f - a) / dn))
def loopn(f, k, p=0.): return sin(2 * pi * k * (f - 1) / 815. + p)
# ---- leg motion: knee (+ = heel back), foot (+ = toe up), muscle
def rip_clock(f):
    """frame that the tear is shown at: forward 58-100, then the rewind runs it back in nine frames"""
    return f if f <= 100 else 100 - (100 - 57) * es(f, 100, 109)
def leg_state(f):
    k = .45 * loopn(f, 9) + .25 * loopn(f, 17, 1.); t = .7 * loopn(f, 13, .5) + .35 * loopn(f, 23, 2.); fl = .12 + .06 * loopn(f, 11)
    if 40 <= f <= 112:
        g = rip_clock(f); t += -7 * es(g, 46, 57) + (9 + 3 * exp(-(g - 61) / 5.) * cos((g - 61) / 2.) if g >= 61 else 16 * es(g, 57, 61) * 1.) * (1 if g >= 57 else 0); k += 3 * es(g, 46, 57) - 7 * es(g, 57, 61); fl += .45 * es(g, 44, 57) + .5 * snap(g, 61) + .25 * (pulse(g, 68) + pulse(g, 80) + pulse(g, 85)); q = 1 - es(f, 104, 112); t *= q if f > 104 else 1; k *= q if f > 104 else 1; fl = fl * q if f > 104 else fl
    if 112 <= f <= 155: k += 8 * es(f, 113, 120) - 15 * es(f, 120, 124) + 7 * es(f, 125, 133) + 5 * es(f, 133, 137) - 5 * es(f, 137, 147); t += -8 * es(f, 113, 120) + 16 * es(f, 120, 124) - 8 * es(f, 125, 133) - 6 * es(f, 133, 137) + 6 * es(f, 137, 148); fl += .6 * pulse(f, 123, 4, 5) + .4 * pulse(f, 135, 2, 5)
    for a, s_ in ((213, 1.), (218, .7), (226, 1.), (230, .7), (235, 1.5)): t += 3.2 * s_ * pulse(f, a + 1, 1.5, 3.2) if f < 260 else 0; fl += .25 * s_ * pulse(f, a + 1, 1.5, 4) if f < 260 else 0
    if 640 < f < 786: g = f; e = es(f, 688, 696); t += -5 * e + 12 * snap(f, 697, 3) * (1 - .6 * es(f, 712, 750)) - 2.5 * pulse(f, 731, 5, 9); k += 2 * e - 5 * snap(f, 697, 3); fl += .4 * e + .6 * snap(f, 697) + .3 * pulse(f, 704)
    if f >= 786: q = es(f, 788, 794); d = es(f, 793, 797) - es(f, 797, 810) * 1.; k += 5 * d; t += -7 * d; 
    return k, t, max(0., fl)
# ---- orange
def orange_rest(f): k, t, _ = leg_state(f); hpose(k, t); return foot_mat() @ OR_L
TOSS = (123, 134); CATCH = 794
def orange_state(f, cam_at):
    """world position and spin; None when there is no orange"""
    if f < TOSS[0] or TOSS[1] <= f < 256: return orange_rest(f), 0.
    if f < TOSS[1]:
        a, b = orange_rest(TOSS[0]), orange_rest(TOSS[1]); n = (f - TOSS[0]) / (TOSS[1] - TOSS[0]); T_ = (TOSS[1] - TOSS[0]) / 30.; return a.lerp(b, n) + V((0, 0, .5 * 9.81 * T_ * T_ * n * (1 - n))), n
    if f < 780: return None, 0.
    if f >= CATCH: return orange_rest(f), 1.
    p, q = cam_at(786); fw = q @ V((0, 0, -1)); up = q @ V((0, 1, 0)); o0 = p + fw * .072
    if f <= 786: return o0 + up * (.014 * (786 - f) + .0022 * (786 - f) ** 2), (f - 794) / 12.
    b = orange_rest(CATCH); n = (f - 786) / (CATCH - 786); return o0.lerp(b, n) + V((0, 0, .07 * 4 * n * (1 - n))), (f - 794) / 12.
# ---- cameras: target, direction, distance, roll; blended in log distance so pushes feel even
HOMEC = (V((.14, -.118, .292)), V((1., .13, .10)), 1.16, 0.); MEDC = (WC + V((0, .012, -.018)), V((1., .10, .06)), .60, 0.); RIPC = (WC + V((0, .004, -.004)), V((1., .06, .07)), .355, 1.5)
def off(c, dt=(0, 0, 0), k=1., roll=None, d=None): return (c[0] + V(dt), V(d) if d else c[1], c[2] * k, c[3] if roll is None else roll)
def cdir(u, v, n): return Wu * u + Wv * v + Wn * n
THR0 = (WC + Wu * -.012 + Wn * .003, cdir(.80, .30, .62), .20, -2.); THR1 = (WC + Wu * .006 + Wn * .002, cdir(.62, .12, .78), .215, 1.); DIVE = (WC + Wn * -.002, cdir(.10, .02, 1.), .030, 0.)
EMERGE = (WC + V((0, .004, -.004)), V((1., .06, .07)), .030, 0.)
CK = [(1, HOMEC, "io"), (28, MEDC, "io"), (52, off(MEDC, k=.94), "lin"), (56, off(MEDC, k=.985), "io"), (63, off(RIPC, k=.97), "in"), (67, RIPC, "out"), (100, off(RIPC, k=.93), "lin"), (111, off(HOMEC, k=.93), "io"), (154, off(HOMEC, (0, .01, .01), .87), "lin"), (174, THR0, "io"), (212, THR1, "io"), (246, off(THR1, k=.97), "lin"), (260, off(THR1, k=.965), "lin"),
      (672, off(RIPC, k=1.04), "out"), (714, RIPC, "lin"), (724, off(RIPC, k=.97), "lin"), (752, off(RIPC, (0, .004, -.016), 1.42), "io"), (766, off(RIPC, (0, .004, -.016), 1.36), "lin"), (779, off(RIPC, (0, 0, .016), 1.16), "io"), (786, off(RIPC, (0, 0, .020), 1.16), "lin"), (797, off(HOMEC, (0, 0, -.006), .985), "out"), (816, HOMEC, "io")]
def cam_state(f):
    for (a, A, _), (b, B, e) in zip(CK, CK[1:]):
        if f <= b or b == 816:
            t = min(1, max(0, (f - a) / (b - a))); t = dict(io=t * t * (3 - 2 * t), lin=t, **{"in": t ** 2.2, "out": 1 - (1 - t) ** 2.6})[e]; d = A[1].normalized().slerp(B[1].normalized(), t); D_ = exp(lerp(math.log(A[2]), math.log(B[2]), t)); return A[0].lerp(B[0], t), d, D_, lerp(A[3], B[3], t)
def shake(f):
    s = V((0, 0)); 
    for a, k in ((61, 1.), (68, .5), (80, .6), (85, 1.1), (134, .5), (213, .35), (226, .35), (235, .7), (697, 1.), (704, 1.1), (731, .45), (794, .9)):
        if f >= a and f < a + 7: s += V((cos((f - a) * 2.4 + a), sin((f - a) * 2.9 + a))) * k * exp(-(f - a) / 1.7)
    return s * .0045
def cam_at(f): T, d, dist, ro = cam_state(f); p = T + d * dist; return p, aim(p, T, ro)
def cam_set(f):
    T, d, dist, ro = cam_state(f); s = shake(f); p = T + d * dist; cam(p, T, 60, dist if not 779 < f < 787 else 0, 2.2 if dist > .9 else 4.5 if dist > .45 else 9., ro); rig = D.objects["CAM_RIG_MASTER"]; q = rig.rotation_quaternion.copy(); rig.location += (q @ V((s.x, s.y, 0))) * dist; sc.camera.data.clip_start = .003
# ---- wound, thread, hand
def tear(g, T=(61, 68, 80, 85)):
    """front and gape for the four hits"""
    a, b, c, d = T; F = -HL + 2 * HL * (.36 * snap(g, a) + .20 * snap(g, b) + .20 * snap(g, c, 2.5) + .24 * snap(g, d, 2.5)); A = .34 * snap(g, a) + .16 * snap(g, b) + .18 * snap(g, c, 2.5) + .32 * snap(g, d, 2.5, .2); return dict(front=min(HL, F), amp=max(0., A), rag=1., ridge=.4 * (1 - min(1, A * 4)))
H0 = WC + V((.060, .062, -.058)); HD = V((.30, .93, .12)).normalized(); LOOPS = None
def ext_state(f):
    P = dict(w_scv=0., s_k=1., s_clip=1e6, age=0., w_scar=0., w_open=0., w_red=.55, w_white=0., w_holes=1., w_line=1.); st = dict(front=HL, amp=0., rag=0., ridge=.4); th = None; hand = None
    if f <= 60:
        pull = .40 * (es(f, 6, 19) * .42 + es(f, 18, 38) * .58); th = dict(h=[.0013] * NL, s=pull, hand=H0 + HD * pull); hand = th["hand"]; hand = hand if f < 40 else None; th["sag"] = .010 * (1 - es(f, 1, 7)) if False else 0.; th = th if f < 39 else None; P["w_white"] = es(f, 46, 60); P["w_line"] = 1 - .3 * es(f, 50, 60)
    elif f <= 109: g = rip_clock(f); st = tear(g); P.update(w_open=min(1., st["amp"] * 5), w_white=1 - .75 * es(g, 61, 72), w_line=max(0., .7 - st["amp"] * 4))
    elif f <= 154: q = es(f, 110, 118); P.update(w_red=.55 - .2 * q, w_line=.7 - .25 * q, w_holes=1 - .6 * q); st["ridge"] = .35
    elif f <= 256:
        b = es(f, 155, 171); op = .40 * es(f, 157, 168) + .20 * snap(f, 179, 5, .1) - .10 * es(f, 190, 208); c = [snap(f, a, 3, .15) for a in (213, 218, 226, 230, 235)]; pr = sum(c) / 5; fr = HL - 2 * HL * .86 * (c[0] * .22 + c[1] * .24 + c[2] * .26 + c[3] * .28); st = dict(front=fr, amp=max(0., op * (1 - .25 * min(1, pr * 1.2)) * (1 - min(1., max(0., c[4])))), rag=.5, ridge=.5 * max(0, c[4]))
        hg = []
        for i in range(NL): u = LU[i]; ti = min(1., max(0., (u - fr) / .012 + .15)) if f < 235 else 1.; ti = max(ti, min(1., c[4])); sl = .0030 + .0042 * es(f, 170, 180) * (.75 + .25 * sin(i * 1.9 + f * .12)); hg.append(lerp(sl, .0007, ti))
        pull = .40 * (1 - b); tug = .012 * sum(c) / 1.; th = dict(h=hg, s=pull, hand=H0 + HD * (pull + .16 * (1 - es(f, 196, 210)) * b + tug), sag=.006 * (1 - es(f, 205, 212))); hand = None
        P.update(w_open=min(1., st["amp"] * 6), w_red=.35 + .3 * b, w_line=.45 * (1 - b) + 1. * min(1., max(0, c[4])), w_holes=.4 + .6 * b, w_white=.5 * max(0., c[4]) * (1 - es(f, 240, 256)))
        if f < 157: th = None
    elif f < 786: st = dict(tear(f, (697, 699, 701, 704)), rag=1.7) if f >= 697 else dict(front=HL, amp=0., rag=0., ridge=.55); st["old"] = 1.; st["br"] = .97 - .62 * snap(f, 704, 2.5) - .25 * snap(f, 731, 3); P.update(w_scv=es(f, 716, 752), age=1., w_scar=1., w_holes=0., w_red=.0 + .35 * min(1, st["amp"] * 3), w_line=0., w_open=min(1., st["amp"] * 5), w_white=.6 * es(f, 686, 696) * (1 - es(f, 698, 712)))
    else: hand = H0; th = dict(h=[.0013] * NL, s=0., hand=H0)
    return P, st, th, hand
_last = [None]
def apply_ext(f):
    global OLDK; OLDK = 1. if 600 < f < 786 else 0.
    k, t, fl = leg_state(f); P, st, th, hand = ext_state(f); o_, spin = orange_state(f, cam_at); hpose(k, t)
    for q, v in P.items(): sc[q] = float(v)
    for n in ("LEG", "LEG_FAR", "ARM_HAIR_S"): D.objects[n].update_tag()
    D.objects["LEG"].data.materials[0] = D.materials["SkinB_leg"]
    wound_set(w, st, fl)
    if th:
        hp = from_world(w, th["hand"]); p = thread_path(w, st, th["h"], hp, th.get("sag", 0.)); thread_set(w, p, th["s"])
    else: thread_set(w, None, 0., True)
    for n in ("GHAND", "SLEEVE"): D.objects[n].hide_render = hand is None
    if hand is not None: hand_set(w, hand, (-.5, -.8, .3), 330.)
    ob = D.objects["ORANGE"]; ob.hide_render = D.objects["ORANGE_STEM"].hide_render = o_ is None
    if o_ is not None: ob.rotation_mode = "QUATERNION"; ob.location = o_; ob.rotation_quaternion = Q((1, 0, 0), -2 * pi * spin) @ Q((.3, .5, .8), .9)
    cam_set(f)
for l_ in D.lights:     # 1 mm shadow texels lose the thread's shadow at life size
    if l_.name.startswith(("SUN", "RIM")): l_.use_shadow = True; l_.shadow_maximum_resolution = .0001
