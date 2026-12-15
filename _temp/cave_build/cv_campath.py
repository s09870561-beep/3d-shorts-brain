"""Shared S01-S12 camera path + hero definitions (single source for cv_anim, cam_fit and cv_check).
Pose = (rig target xyz, yaw deg, pitch deg, distance m, lens mm). cam_fit.py refines selected keys so their hero
payoffs sit inside the 9:16 safe zone and writes cam_overrides.json, which cv_anim applies on top of P."""
from mathutils import Vector
import cv_cam as CM, cv_set as S

P = {
    "hook": CM.POSES["hook"],
    "s01": ((0.20, 0.95, 1.95), 10, 7, 12.4, 33.5),
    "s02a": ((0.00, 1.10, 2.35), 6, -6, 9.8, 34.0),      # look UP into the cracking ceiling
    "s02b": ((-0.20, 1.20, 1.85), 4, -1, 10.0, 34.0),    # slabs falling
    "s02c": ((-0.25, 1.20, 1.25), 1, 9, 10.6, 34.0),     # rubble on the floor
    "s03": ((0.00, 1.50, 1.40), -6, 5, 11.0, 34.6),      # low enough that the crowns clear the opening edge
    "s03b": ((-0.06, 1.50, 1.40), -7, 5, 10.8, 34.6),
    "s04a": ((-0.90, 2.30, 1.00), -8, 18, 9.8, 34.0),    # seeping walls + pooling floor
    "s04b": ((-1.80, 2.60, 0.00), 0, 18, 4.8, 26.0),      # low + close, looking straight DOWN the chiselled channel
    "s04b2": ((-1.85, 2.55, 0.00), 2, 17, 4.6, 26.0),
    "s04c": ((-2.60, 1.80, 0.00), 10, 16, 4.6, 26.0),     # follow the water out of the mouth
    "s04d": ((-2.40, 1.70, 0.60), 22, 14, 7.2, 32.0),
    "s05a": ((-2.35, 1.30, 1.20), 12, 8, 10.0, 33.5),
    "s05b": ((-2.30, 1.30, 1.15), -15, 10, 9.4, 34.0),
    "s05b2": ((-2.32, 1.28, 1.12), -15, 10, 9.2, 34.0),
    "s05c": ((-2.45, 1.10, 1.00), -15, 9, 8.1, 34.0),
    "s05d": ((-2.35, 1.55, 1.20), -14, 8, 8.0, 34.0),
    "s05e": ((-2.30, 1.55, 1.20), -13, 8, 8.3, 34.0),
    "s05f": ((0.35, 1.40, 0.95), -10, 9, 9.2, 34.5),     # hearth being laid
    "s06a": ((0.70, 1.40, 0.85), -8, 8, 7.6, 36.0),
    "s06a2": ((0.70, 1.40, 0.88), -8, 8, 7.4, 36.0),
    "s06b": ((0.25, 1.50, 1.85), -6, 3, 9.0, 36.0),
    "s06c": ((0.12, 1.50, 1.60), -5, 5, 10.2, 36.0),
    "s07a": ((0.11, 1.50, 1.58), -5, 5, 10.3, 36.0),
    "s07b": ((0.55, 1.00, 3.00), -7, 4, 11.8, 36.0),
    "s07c": ((0.50, 1.00, 4.30), -8, 5, 13.2, 36.0),
    "s07c2": ((0.50, 1.00, 4.20), -8, 5, 13.0, 36.0),
    "s07d": ((0.75, 1.20, 0.55), -8, 12, 7.2, 36.0),
    "s07d2": ((0.75, 1.20, 0.60), -8, 12, 7.5, 36.0),
    "s07e": ((0.45, 1.00, 3.90), -8, 5, 14.2, 36.4),
    "s08": CM.POSES["thermal_10ft"],
    "s08b": ((0.20, 1.00, 3.10), -10, 5, 13.6, 36.44),
    "s09a": ((0.00, 1.70, 0.45), -6, 18, 9.4, 34.0),
    "s09a2": ((0.05, 1.70, 0.48), -6, 17, 9.2, 34.0),
    "s09b": ((-0.20, 1.90, 1.35), -6, 7, 9.6, 34.0),
    "s09b2": ((-0.10, 1.90, 1.30), -6, 8, 9.2, 34.0),
    "s09c": ((0.70, 0.90, 0.45), -5, 15, 7.2, 34.0),
    "s09c2": ((0.70, 0.90, 0.50), -5, 14, 7.5, 34.0),
    "s10": ((0.40, 2.50, 6.10), 6, 12, 14.5, 33.0),
    "s10b": ((0.30, 2.50, 6.15), 7, 12, 14.8, 33.0),
    "s11": CM.POSES["cozy_payoff"],
    "s11b": ((0.771, 1.034, 0.76), -6, 8, 7.75, 34.02),
    "s11c": ((0.74, 1.034, 0.80), -5, 8, 7.95, 34.02),
}

# ---- DIRECTOR pass: start from the approved fitted framings, then the new 3D orbital choreography
import json as _json, os as _os
_base = _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "cam_base_director.json")
if _os.path.exists(_base):
    for _k, _v in _json.load(open(_base)).items(): P[_k] = (tuple(_v[0]), _v[1], _v[2], _v[3], _v[4])
_W = S.wall_matrix()[0]; _N = -(_W.to_3x3() @ Vector((1, 0, 0))).normalized()
_DOOR = _W @ Vector((0.0, (S.DOOR_S[0] + S.DOOR_S[1]) / 2, 1.0)); _WIN = _W @ Vector((0.0, (S.WIN_S[0] + S.WIN_S[1]) / 2, 1.3))
P.update({
    # S01 hook: OUTSIDE, bold ~40 deg 3/4 across mossy ground + pines to the cliff corner, cut-away cave on the right
    # FINAL hook: dramatic 29.5 mm 3/4 storm corner -> 2.3 s push + orbital swoop "ducking" into the cutaway
    "hook": ((-1.6, 1.0, 1.9), 44, 8, 10.4, 29.5),
    "h24": ((-1.3, 1.05, 1.75), 30, 7, 9.4, 29.8),
    "h48": ((-0.7, 1.1, 1.6), 15, 5, 8.6, 30.0),
    "h70": ((-0.3, 1.2, 1.55), 5, 4, 7.9, 30.5),                       # cave fills ~85 % of the width
    "s02a": ((-0.25, 1.0, 2.35), 3, -9, 5.6, 30.0),                     # tight push UP into the cracking roof
    "s02t": ((-0.28, 1.0, 2.42), 2, -10, 5.3, 30.0),                    # tension: hero slab overhead
    "s02w1": ((-0.30, 1.0, 1.85), 2, 3, 5.4, 30.0),                     # whip-tilt down after the falling hero slab
    "s02w2": ((-0.30, 1.0, 1.05), 2, 10, 5.6, 30.0),                    # touchdown (impact jolt rides on top)
    "s02w3": ((-0.20, 1.0, 1.05), 1, 9, 6.6, 30.5),                    # settle on the rubble + dust burst
    "s02c": ((0.083, 0.956, -0.251), 1, 9, 10.177, 34.0),               # = approved fitted pose (locked S03 entry)
    # S03 silky 3/4 arc
    "s03": (P["s03"][0], 6, P["s03"][2], P["s03"][3], P["s03"][4]),
    "s03b": (P["s03b"][0], -10, P["s03b"][2], P["s03b"][3], P["s03b"][4]),
    # S04 signature: drop low INTO the cave and glide along the drain channel toward the open mouth
    "s04g0": ((-1.6, 2.8, 0.00), -8, 16, 6.5, 28.0),
    "s04g0b": ((-1.65, 2.75, 0.00), -11, 15, 6.3, 28.0),
    "s04w1": ((-2.4, 2.0, 0.10), -31.6, 15.5, 3.17, 26.0),             # low, just in front of the opening
    "s04w2": ((-2.8, 1.6, 0.00), -90, 22, 2.38, 25.0),                  # just inside, past the front arch (through its opening)
    "s04g1": ((-3.3, 1.5, -0.10), -115, 18, 2.7, 24.0),            # clear of the rear arch pier
    "s04g2": ((-4.3, 1.35, -0.20), -112, 22, 2.9, 24.0),           # clear of the left wall
    # S05 exterior 3/4 wall orbit (camera on the forest side of the mouth wall, ~35 deg off its normal)
    # S05 orbit clamp: camera always well in FRONT of the Y=0 cut plane, section read at an open 3/4 angle (no razor edge)
    "s05x": ((-2.7, 1.3, 1.1), 60, 9, 9.8, 30.0),
    "s05x2": ((-2.37, 0.89, 1.1), 56, 9, 10.6, 30.0),                 # wall courses centred inside the safe zone
    "s05x3": ((_DOOR.x, _DOOR.y, 1.0), 62, 6, 4.8, 30.0),
    "s05x4": ((_WIN.x, _WIN.y, 1.3), 60, 6, 5.0, 30.0),
    # S10: gentler pitch, framing the storm-swept ridge AND the glowing cave
    "s10": ((0.94, 2.24, 3.40), 6, 9, 12.8, 33.0),
    "s10b": ((0.97, 2.21, 3.45), 7, 9, 12.6, 33.0),
    # S09 low tactile floor glide
    "s09a": (P["s09a"][0], P["s09a"][1], 11, P["s09a"][3], P["s09a"][4]),
    "s09a2": (P["s09a2"][0], P["s09a2"][1] + 4, 10, P["s09a2"][3], P["s09a2"][4]),
})
for _k, _d, _y in (("s11b", 0.975, -3.0), ("s11c", 0.95, 0.0)):          # monotonic dolly + yaw: no clamped dead stop
    if _k in P: P[_k] = (P[_k][0], _y, P[_k][2], P["s11"][3] * _d, P[_k][4])
MANUAL = {"hook", "h24", "h48", "h70", "s02a", "s02t", "s02w1", "s02w2", "s02w3", "s02c",
          "s04w1", "s04w2", "s04g1", "s04g2", "s05x", "s05x2", "s05x3", "s05x4", "s10", "s10b"}
CAMKEYS = [(1, "hook"), (24, "h24"), (48, "h48"), (70, "h70"), (100, "s02a"), (121, "s02t"), (137, "s02w1"), (147, "s02w2"),
           (163, "s02w3"), (178, "s02c"), (260, "s03"), (300, "s03b"),
           (425, "s04a"), (468, "s04g0"), (506, "s04g0b"), (524, "s04w1"), (538, "s04w2"), (556, "s04g1"), (588, "s04g2"), (632, "s04d"),
           (674, "s05x"), (741, "s05x2"), (791, "s05x3"), (812, "s05x4"), (860, "s05f"),
           (889, "s06a"), (931, "s06a2"), (962, "s06b"), (1089, "s06c"), (1101, "s07a"),
           (1140, "s07b"), (1176, "s07c"), (1203, "s07c2"), (1248, "s07d"), (1262, "s07d2"), (1302, "s07e"),
           (1331, "s08"), (1480, "s08b"), (1530, "s09a"), (1572, "s09a2"), (1609, "s09b"), (1650, "s09b2"),
           (1688, "s09c"), (1702, "s09c2"), (1745, "s10"), (1789, "s10b"), (1830, "s11"), (1880, "s11b"), (1939, "s11c"), (1999, "hook")]

COLD_X = (-1.2, 0.3, 1.6)
HEAT = (((-2.65, 1.35), (-1.90, 1.35)), ((-1.1, 3.75), (-1.0, 2.85)), ((0.9, 3.75), (0.85, 2.85)), ((2.35, 1.35), (1.65, 1.35)))
def cold_path(hx):
    zs = S.ztop(0.0, hx) + 0.15                    # mossy forest floor (no snow blanket)
    return [(hx - 0.9, -0.35, zs + 0.8), (hx, -0.35, zs), (hx + 0.9, -0.35, zs + 0.75)]


NOSCALE = {"s04b", "s04b2", "s04c", "s04d"}        # hand-built close poses: not part of the 0.8x push-in
PUSH = 0.80                                          # Gate 4 intimacy pass: ~20 % closer everywhere else


def hero_points(name, cap_top):
    H = S.HX; Z0 = S.ZTOP0
    D = {
        "@core": [(-1.4, 0, 0.2), (1.3, 0, 0.2), (-1.4, 0, 2.7), (1.3, 0, 2.7)],
        "@vspan": [(-0.5, 0, -0.25), (0.5, 0, -0.25), (-0.5, 0, Z0 + 0.35), (0.5, 0, Z0 + 0.35)],      # height-driven
        "@trench_end": [(-2.1, 1.95, -0.1), (-3.3, 1.55, -0.2)],
        "@mouth": [(-3.3, 0.2, 0.2), (-2.0, 2.4, 0.2), (-3.0, 0.8, 2.2), (-2.2, 2.2, 2.2)],
        "@ceiling_core": [(-1.2, 1.0, 2.9), (1.2, 1.0, 2.9), (-1.2, 1.0, 2.3), (1.2, 1.0, 2.3)],
        "@co_core": [(-1.5, 0.5, 1.4), (1.5, 0.5, 1.4), (-1.5, 0.5, 2.9), (1.5, 0.5, 2.9)],
        "@thermal_core": [(-1.5, 0, 2.8), (1.3, 0, 2.8), (-1.5, 0, 5.2), (1.3, 0, 5.2)],
        "@floor_core": [(-1.5, 0.4, 0), (1.3, 0.4, 0), (-1.2, 3.2, 0), (1.0, 3.2, 0)],
        "@cliff_core": [(-1.5, 0, Z0), (2.0, 0, Z0), (-1.5, 0, Z0 - 1.0), (2.0, 0, Z0 - 1.0)],
        "@chamber": [(-2.25, 0, 0), (1.95, 0, 0), (-2.25, 0, 2.95), (1.95, 0, 2.95)],
        "@ceiling": [(-2.0, 1.0, 2.95), (1.8, 1.0, 2.95), (-2.0, 2.6, 2.95), (1.8, 2.6, 2.95), (-2.0, 1.0, 2.1), (1.8, 1.0, 2.1)],
        "@floor": [(-2.2, 0.3, 0), (1.9, 0.3, 0), (-1.8, 3.5, 0), (1.2, 3.5, 0)],
        "@puddle": [(-1.7, 2.75, 0), (0.2, 2.75, 0), (-0.75, 2.05, 0), (-0.75, 3.45, 0)],
        "@trench": [tuple(p) for p in S.TRENCH_PATH[:-1]] + [(-3.25, 1.53, -0.25)],
        "@outlet": [(-4.3, 1.2, -0.3), (-3.3, 1.55, 0.35)],
        "@flue": [(H - 0.3, 0, 1.55), (H + 0.3, 0, 1.55), (H - 0.3, 0, cap_top), (H + 0.3, 0, cap_top)],
        "@flue_low": [(H - 0.3, 0, 1.40), (H + 0.3, 0, 1.40), (H - 0.3, 0, 3.9), (H + 0.3, 0, 3.9)],
        "@flue_top": [(H - 0.7, 1.2, Z0 + 1.9), (H + 0.7, 1.2, Z0 + 1.9)],
        "@draft_top": [(H + 0.5, 1.6, cap_top + 0.95), (H - 0.15, 1.3, cap_top + 0.3)],
        "@cold": [p for hx in COLD_X for p in (cold_path(hx)[0], cold_path(hx)[2])],
        "@heat": [(a[0], -0.25, a[1]) for a, b in HEAT],
        "@cliff": [(-3.0, 0, Z0 + 0.35), (2.0, 0, Z0 + 0.35), (-3.0, 0, Z0 - 1.0), (2.0, 0, Z0 - 1.0)],
    }
    return D[name]


# (key, hero frame, heroes, fill)  fill=None: only shrink/centre if outside; fill=f: hero box fills f of the zone
PAYOFF_SET = ["HEARTH_Stone", "PROP_Kettle", "FIREWOOD_Alcove", "RUG_Wool", "SHELF_"]
FITS = [("s04g0", 490, ["FXA_Peach_DrainTrench"], None), ("s04g0b", 500, ["FXA_Peach_DrainTrench"], None), 
        ("s03", 270, ["ARCH_"], None), ("s03b", 300, ["ARCH_"], None),
        ("s04a", 420, ["@puddle"], None), 
        
        ("s04d", 620, ["@outlet"], None), 
        
        
        ("s05f", 900, ["HEARTH_Stone", "FIREWOOD_Alcove"], None),
        ("s06a", 900, ["HEARTH_Stone", "FX_Flames", "FIREWOOD_Alcove"], None),
        ("s06a2", 931, ["HEARTH_Stone", "FX_Flames", "FIREWOOD_Alcove"], None),
        ("s06b", 945, ["HEARTH_Mantel", "@ceiling_core"], None), ("s06c", 1089, ["HEARTH_Mantel", "@co_core"], None),
        ("s07a", 1101, ["HEARTH_Mantel", "@co_core"], None),
        ("s07b", 1140, ["@flue_low", "@flue"], None), ("s07c", 1190, ["@flue", "@flue_top"], None), ("s07c2", 1205, ["@flue", "@flue_top"], None),
        ("s07d", 1245, ["HEARTH_Grate", "HEARTH_Hatch"], None), ("s07d2", 1255, ["HEARTH_Grate", "HEARTH_Hatch"], None),
        ("s07e", 1300, ["@flue", "@draft_top"], None),
        ("s08", 1345, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap", "@vspan"], 0.97),
        ("s08b", 1480, ["CHIMNEY_Cap", "@thermal_core", "@vspan"], 0.96),
        ("s09a", 1572, ["@floor_core"], None), ("s09a2", 1572, ["@floor_core"], None),
        ("s09b", 1615, ["FXA_Peach_LimePlaster"], None), ("s09b2", 1615, ["FXA_Peach_LimePlaster"], None),
        ("s09c", 1695, ["RUG_Wool"], None), ("s09c2", 1702, ["RUG_Wool"], None),
        ("s10", 1745, ["CHIMNEY_Cap", "@cliff_core"], None), ("s10b", 1789, ["CHIMNEY_Cap", "@cliff_core"], None),
        ("s11", 1830, PAYOFF_SET, None), ("s11b", 1880, PAYOFF_SET, None), ("s11c", 1939, PAYOFF_SET, None)]

PAYOFF = [(1, 30, ["@mouth"]), (100, 120, ["SLAB_0"]), (128, 165, ["SLAB_0"]), (258, 290, ["ARCH_"]), (400, 440, ["@puddle"]),
          (481, 508, ["FXA_Peach_DrainTrench"]), (741, 760, ["WALL_C"]), (784, 800, ["DOOR_Oak"]), (806, 824, ["WINDOW_Frame"]),
          (872, 930, ["HEARTH_Stone", "FX_Flames"]), (1090, 1101, ["HEARTH_Mantel"]), (1161, 1190, ["@flue"]),
          (1238, 1250, ["HEARTH_Grate", "HEARTH_Hatch"]), (1331, 1390, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap"]),
          (1537, 1562, ["@floor_core"]), (1609, 1638, ["FXA_Peach_LimePlaster"]), (1688, 1700, ["RUG_Wool"]),
          (1830, 1939, PAYOFF_SET), (1990, 1999, ["@mouth"])]
