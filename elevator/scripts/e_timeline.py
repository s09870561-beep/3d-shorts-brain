"""Master timeline: physics clock -> car + counterweight z (baked per frame), hero NLA + float offsets, shot table.
Writes elevator/vo/fall_clock.json (frame -> tau, z, mph) for the HUD overlays."""
import bpy, math, json
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data; sc = bpy.context.scene
END = sc.frame_end
T_IMPACT = 2.47
Z0 = CAR_START_FLOOR * FLOOR_H          # 30
Z_HIT = -0.33
K = (Z0 - Z_HIT) / T_IMPACT ** 2         # ~g/2

# shot table (start frames); end = next start - 1
SHOTS = [("S1", 1), ("S2a", 100), ("S2b", 132), ("S3", 175), ("S4", 293), ("S5", 417), ("S6", 506),
         ("S7a", 571), ("S7b", 606), ("S8", 659), ("S9", 801), ("S10a", 922), ("S10b", 1029), ("S11", 1120), ("S12", 1218)]
def shot_at(f):
    cur = SHOTS[0][0]
    for n, s in SHOTS:
        if f >= s: cur = n
    return cur

# physics clock keys (frame, tau) - piecewise linear between keys, per segment
TAU = [(1, 1.95), (99, 2.12),                 # cold open: flash-forward near the end of the fall
       (100, 0.0), (C("snapped"), 0.0),         # hanging until the snap
       (292, 1.35),                            # S3 fall to ~floor 7
       (293, 1.35), (416, 1.40),               # S4 near-freeze
       (417, 1.40), (505, 1.75),               # S5 slow-mo
       (506, 1.75), (570, 2.15),               # S6
       (571, 2.15), (C("over"), T_IMPACT),     # S7a: impact on "over"
       ]
def tau_at(f):
    if f > C("over") and f < 659: return T_IMPACT
    for (fa, ta), (fb, tb) in zip(TAU, TAU[1:]):
        if fa <= f <= fb and fb > fa:
            u = (f - fa) / (fb - fa)
            return ta + (tb - ta) * u
    return None

def car_z(f):
    s = shot_at(f)
    t = tau_at(f)
    if t is not None and f <= C("over"):
        return Z0 - K * t * t
    if C("over") < f < 659:                    # crashed: crunch & settle on buffers
        k = f - C("over")
        return Z_HIT - 0.12 * math.exp(-k / 3) * math.cos(k * 0.9)
    if s == "S8":                              # demonstration: hanging mid-shaft, slow drift
        return 13.6 - 0.006 * (f - 659)
    if s == "S9":                              # falling, governor trips on "brakes", wedges stop it
        fb = C("brakes"); fs = fb + 16
        z0, v0 = 24.0, 0.11                    # m per frame (stylised)
        if f <= fb: return z0 - v0 * (f - 801)
        zb = z0 - v0 * (fb - 801)
        if f <= fs:
            u = (f - fb) / (fs - fb); return zb - v0 * (fs - fb) * (u - 0.5 * u * u)
        return zb - v0 * (fs - fb) * 0.5
    if s == "S10a":                            # 1945 exterior: car not seen
        return 33.0
    if s == "S10b":                            # 1945: operator rides down at normal speed, cables snap
        if f < C("snap"): return 33.0 - 0.045 * (f - 1029)
        z1 = 33.0 - 0.045 * (C("snap") - 1029); k = f - C("snap")
        return max(Z_HIT, z1 - 0.5 * 0.02 * k * k)
    if s == "S11":
        return Z_HIT
    if s == "S12":                             # back to the modern fall (matches the cold open)
        return Z0 - K * (1.80 + 0.15 * (f - 1218) / (END - 1218)) ** 2
    return Z0

rig = D.objects["CarRig"]; cw = D.objects["Counterweight"]
rig.animation_data_clear(); cw.animation_data_clear()
clock = {}
CW_TOP = Z0 + 2.0
for f in range(1, END + 1):
    z = car_z(f)
    rig.location.z = z; rig.keyframe_insert("location", index=2, frame=f)
    # counterweight moves opposite while ropes are intact; after the snap it stays/drops slowly
    roped = shot_at(f) in ("S1", "S2a", "S9", "S12", "S8") or (shot_at(f) == "S2b" and f < C("snapped"))
    czf = (CW_TOP - (z - Z_HIT) * 0.97) if roped else max(0.2, (CW_TOP - (Z0 - Z_HIT) * 0.97) + 0.0)
    cw.location.z = max(PIT_Z + 0.75, min(MR0_SAFE := 36.5, (Z0 - z) + 1.5)) if roped else 1.5
    cw.keyframe_insert("location", index=2, frame=f)
    t = tau_at(f)
    if t is not None and shot_at(f) not in ("S1",):
        clock[f] = {"tau": round(t, 4), "remain": round(max(0.0, T_IMPACT - t), 3), "mph": round(9.81 * t * 2.23694, 1), "z": round(z, 3)}
set_interp(rig, 'LINEAR'); set_interp(cw, 'LINEAR')
json.dump({"shots": SHOTS, "clock": clock}, open(r"D:\3d shorts\elevator\vo\fall_clock.json", "w"), indent=0)

# ---------------------------------------------------------------- hero NLA
arm = D.objects["HeroArm"]; hr = D.objects["HeroRig"]
arm.animation_data_create(); arm.animation_data.action = None
for tr in list(arm.animation_data.nla_tracks): arm.animation_data.nla_tracks.remove(tr)
tracks = [arm.animation_data.nla_tracks.new() for _ in range(2)]
for i, t in enumerate(tracks): t.name = f"hero_{i}"
_k = [0]
def strip(clip, f0, f1, src0=None, src1=None, speed=1.0, blend=5):
    act = D.actions["HERO_" + clip]
    a0, a1 = act.frame_range
    s0 = a0 if src0 is None else src0; s1 = a1 if src1 is None else src1
    tr = tracks[_k[0] % 2]; _k[0] += 1
    st = tr.strips.new(f"{clip}_{f0}", int(f0), act)
    st.action_frame_start = s0; st.action_frame_end = s1
    seg = (s1 - s0) / speed
    st.repeat = max(1.0, (f1 - f0) / seg) if seg > 0 else 1.0
    st.scale = 1.0 / speed
    st.frame_end = f1
    st.blend_in = blend if f0 > 1 else 0; st.blend_out = 0
    st.extrapolation = 'HOLD' if f0 <= 1 else 'NOTHING'   # never let an upper-track clip linger over the next one
    try: st.action_slot = act.slots[0]
    except Exception: pass
    return st
# S1 cold open: jump (slowed) -> float up -> head hit at the BONK
strip("jump", 1, 40, 5, 26, speed=0.55)          # starts mid-crouch (jump src frame 5) = where S12 ends
strip("floating", 40, 80, 1, 40, speed=1.0)
strip("headhit", 80, 100, 1, 22, speed=1.0, blend=3)
# S2 terrified (hanging, then snap)
strip("idle", 100, 175, 1, 299)
# S3 falling, arms flailing
strip("falling", 175, 293, 1, 22, speed=0.8)
# S4 floating -> shrug on "Congrats"
strip("floating", 293, C("congrats") - 14)
strip("shrug", C("congrats") - 14, C("congrats") + 50, 1, 61, speed=1.0)
strip("floating", C("congrats") + 50, 417, 20, 109)
# S5 floating, then crouch + push-off ("Jump a split second early")
strip("floating", 417, C("split") - 10, 1, 109)
strip("jump", C("split") - 10, 506, 1, 26, speed=0.45)
# S6 drifting up, head hit at "ceiling"
strip("floating", 506, C("ceiling") - 6, 30, 109, speed=0.7)
strip("headhit", C("ceiling") - 6, 571, 1, 40, speed=0.9, blend=3)
# S7 (closed cabin, before impact) terrified
strip("falling", 571, 659, 1, 22, speed=0.55)
# S8 lying flat
strip("headhit", 659, 801, 38, 42, speed=4.0 / 142)   # flat on his back (Laying Idle is a reclined sit)
# S9 relieved breathing idle
strip("idle", 801, 922, 1, 299)
# S10/S11 hero not in shot (hidden below)
strip("idle", 922, 1218, 1, 299)
# S12 crouch, ready to jump on "don't"
strip("idle", 1218, C("dont") - 2, 1, 299)
strip("jump", C("dont") - 2, END + 1, 1, 5, speed=4.0 / (END + 3 - C("dont")), blend=4)   # knee bend on "don't jump" -> flows into frame 1

# float offset of the hero inside the cabin (zero-g drift), local z of HeroRig
hr.animation_data_clear()
def hz(f, z): hr.location.z = z; hr.keyframe_insert("location", index=2, frame=f)
BASE = 0.08
for f, z in [(1, BASE), (20, BASE + 0.05), (60, BASE + 0.45), (C("bonk"), BASE + 0.66), (100, BASE),
             (175, BASE), (200, BASE + 0.12), (292, BASE + 0.18), (293, BASE + 0.22), (416, BASE + 0.30),
             (417, BASE + 0.30), (C("split"), BASE + 0.25), (505, BASE + 0.42),
             (506, 0.08), (520, 0.2), (535, 0.42), (548, 0.74), (C("ceiling"), 1.30), (560, 1.33), (566, 1.25), (570, 1.15),
             (571, BASE), (659, BASE), (801, BASE), (1218, BASE), (END, BASE)]:
    hz(f, z)
set_interp(hr, 'BEZIER')
# hide hero in the 1945 section
for p in ("hide_render", "hide_viewport"):
    for f, v in ((921, False), (922, True), (1217, True), (1218, False)):
        for o in [arm] + [c for c in arm.children]:
            setattr(o, p, v); o.keyframe_insert(p, frame=f)
for o in [arm] + list(arm.children):
    set_interp(o, 'CONSTANT', path="hide_render"); set_interp(o, 'CONSTANT', path="hide_viewport")
print("timeline baked; impact frame", C("over"), "car z at impact", round(car_z(C("over")), 2))
