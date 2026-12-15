# Frames 200-894: dispatcher for the late shots (S03 now; S04-S08 added by their own files).
LATE = []          # (first_frame, last_frame, fn) registered by later shot files

def late_common(f):
    """Hide the S01/S02 graphics; full barbs, no glow; reset clip props."""
    for n in ("POP_HALF_LB", "POP_HALF_LB_OUT", "ARROW_PULL", "FISH_HOOK", "SPARKLE_0", "SPARKLE_1", "SPARKLE_2"):
        o = D.objects.get(n)
        if o: o.hide_render = True; o.hide_viewport = True
    sc["barb_glow"] = 0.; sc["barb_sweep"] = 0.
    D.objects["TWEEZERS"].hide_render = False; D.objects["TWEEZERS"].hide_viewport = False   # anim_h hides them per frame when needed
    global SPINE_BEND
    SPINE_BEND = .0012; spine_bend_update(SPINE_BEND); pose_barbs(1., 1.)
    for n in ("RIM_MACRO", "KEY_MACRO"):
        o = D.objects.get(n)
        if o: o.hide_render = True

def apply_s03(f):
    k_lights_on(True)
    rew = k_state(f)
    sp = D.objects["SPINE_HERO"]
    tweezers_pose(sp)
    if f <= 205:                                                         # end of the whip from the pork macro
        cs = match_pose(f)
    elif f < 300:
        cs = k_cam_witness(f)
    else:
        cs = k_cam_push(f)
    P = V(cs["P"]) + shake(f, 239, .0016) + shake(f, 298, .0020)
    if rew > 0:                                                          # rewind scrub: lateral warble
        P = P + V((.0012 * rew * math.sin(f * 2.1), 0, .0005 * rew * math.sin(f * 3.3)))
        cs["roll"] = cs.get("roll", 0.) + 1.2 * rew * math.sin(f * 1.7)
    cam_apply(P, cs["T"], cs["eq"], (V(cs["F"]) - P).length, cs["fst"], cs.get("roll", 0.))

def apply_late(f):
    late_common(f)
    for a, b, fn in LATE:
        if a <= f <= b:
            return fn(f)
    if f <= 330 or not LATE:
        return apply_s03(min(f, 330.))

print("anim_late loaded")
