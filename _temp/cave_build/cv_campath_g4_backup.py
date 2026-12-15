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
    "s04b": ((-1.45, 2.80, 0.00), -12, 30, 8.6, 34.0),    # trench seen THROUGH the front arch from the right
    "s04b2": ((-1.50, 2.70, 0.00), -13, 29, 8.4, 34.0),
    "s04c": ((-2.80, 1.50, 0.00), 6, 22, 9.0, 34.0),     # water pours out of the mouth onto the slope
    "s04d": ((-2.40, 1.80, 0.40), 10, 22, 9.6, 34.0),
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

CAMKEYS = [(1, "hook"), (70, "s01"), (100, "s02a"), (132, "s02b"), (178, "s02c"), (260, "s03"), (300, "s03b"),
           (425, "s04a"), (456, "s04b"), (498, "s04b2"), (562, "s04c"), (620, "s04d"),
           (680, "s05a"), (741, "s05b"), (768, "s05b2"), (791, "s05c"), (812, "s05d"), (835, "s05e"), (858, "s05f"),
           (889, "s06a"), (931, "s06a2"), (945, "s06b"), (1089, "s06c"), (1101, "s07a"),
           (1140, "s07b"), (1176, "s07c"), (1212, "s07c2"), (1241, "s07d"), (1255, "s07d2"), (1292, "s07e"),
           (1331, "s08"), (1480, "s08b"), (1530, "s09a"), (1572, "s09a2"), (1609, "s09b"), (1650, "s09b2"),
           (1688, "s09c"), (1702, "s09c2"), (1745, "s10"), (1789, "s10b"), (1830, "s11"), (1880, "s11b"), (1939, "s11c"), (1999, "hook")]

COLD_X = (-1.2, 0.3, 1.6)
HEAT = (((-3.05, 1.35), (-2.05, 1.35)), ((-1.1, 3.75), (-1.0, 2.85)), ((0.9, 3.75), (0.85, 2.85)), ((2.75, 1.35), (1.85, 1.35)))
def cold_path(hx):
    zs = S.ztop(0.0) + S.snow_t(hx, 0.0) + 0.12
    return [(hx - 0.9, -0.35, zs + 0.8), (hx, -0.35, zs), (hx + 0.9, -0.35, zs + 0.75)]


def hero_points(name, cap_top):
    H = S.HX; Z0 = S.ZTOP0
    D = {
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
FITS = [("s01", 70, ["@chamber"], 0.95), ("s02a", 100, ["SLAB_", "@ceiling"], None), ("s02b", 140, ["SLAB_"], None),
        ("s02c", 178, ["SLAB_", "@floor"], None), ("s03", 270, ["ARCH_"], 0.9), ("s03b", 300, ["ARCH_"], 0.87),
        ("s04a", 420, ["@puddle", "@ceiling"], None), ("s04b", 490, ["@trench", "FXA_Peach_DrainTrench"], 0.9),
        ("s04b2", 498, ["@trench", "FXA_Peach_DrainTrench"], 0.88), ("s04c", 562, ["@trench", "@outlet"], None),
        ("s05b", 835, ["WALL_C"], 0.92), ("s05b2", 835, ["WALL_C"], 0.9), ("s05c", 800, ["DOOR_Oak", "DOOR_Frame", "WALL_Lintel_Door"], 0.78),
        ("s05d", 820, ["WINDOW_Frame", "DOOR_Frame"], 0.8), ("s05e", 835, ["WALL_C", "WINDOW_Frame"], 0.93),
        ("s05f", 900, ["HEARTH_Stone", "HEARTH_Mantel", "FIREWOOD_Alcove"], 0.9),
        ("s06a", 900, ["HEARTH_Stone", "HEARTH_Mantel", "FX_Flames", "FIREWOOD_Alcove"], 0.95),
        ("s06a2", 931, ["HEARTH_Stone", "HEARTH_Mantel", "FX_Flames", "FIREWOOD_Alcove"], 0.92),
        ("s06b", 945, ["HEARTH_Mantel", "@ceiling"], None), ("s06c", 1089, ["@chamber"], 0.97), ("s07a", 1101, ["@chamber"], 0.96),
        ("s07b", 1140, ["@flue_low", "HEARTH_Mantel"], None), ("s07c", 1190, ["@flue", "@flue_top", "HEARTH_Mantel"], None),
        ("s07c2", 1205, ["@flue", "@flue_top", "HEARTH_Mantel"], None),
        ("s07d", 1245, ["HEARTH_Grate", "HEARTH_Hatch", "HEARTH_Stone_00", "HEARTH_Mantel"], 0.9),
        ("s07d2", 1255, ["HEARTH_Grate", "HEARTH_Hatch", "HEARTH_Stone_00", "HEARTH_Mantel"], 0.85),
        ("s07e", 1300, ["@flue", "@draft_top", "HEARTH_Stone_00"], None),
        ("s08", 1345, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap", "@chamber"], None),
        ("s08b", 1480, ["CHIMNEY_Cap", "@chamber"], None),
        ("s09a", 1572, ["FLOOR_P"], 0.97), ("s09a2", 1572, ["FLOOR_P"], 0.95),
        ("s09b", 1615, ["FXA_Peach_LimePlaster", "HEARTH_Mantel"], 0.95), ("s09b2", 1615, ["FXA_Peach_LimePlaster", "HEARTH_Mantel"], 0.92),
        ("s09c", 1695, ["RUG_Wool", "HEARTH_Stone_00", "HEARTH_Mantel"], 0.92), ("s09c2", 1702, ["RUG_Wool", "HEARTH_Stone_00", "HEARTH_Mantel"], 0.88),
        ("s10", 1745, ["CHIMNEY_Cap", "@cliff"], None), ("s10b", 1789, ["CHIMNEY_Cap", "@cliff"], None),
        ("s11b", 1880, PAYOFF_SET, None), ("s11c", 1939, PAYOFF_SET, None)]

PAYOFF = [(70, 79, ["@chamber"]), (100, 120, ["SLAB_"]), (128, 165, ["SLAB_"]), (258, 290, ["ARCH_"]), (400, 440, ["@puddle"]),
          (452, 508, ["@trench"]), (741, 760, ["WALL_C"]), (784, 800, ["DOOR_Oak", "DOOR_Frame"]), (806, 835, ["WINDOW_Frame", "DOOR_Frame"]),
          (872, 930, ["HEARTH_Stone", "FX_Flames"]), (1090, 1101, ["@chamber"]), (1161, 1190, ["@flue"]),
          (1238, 1250, ["HEARTH_Grate", "HEARTH_Hatch"]), (1331, 1390, ["OVL_10FT_TextOutline", "OVL_10FT_ArrowOutline", "CHIMNEY_Cap"]),
          (1537, 1562, ["FLOOR_P"]), (1609, 1638, ["FXA_Peach_LimePlaster"]), (1688, 1700, ["RUG_Wool"]),
          (1830, 1939, PAYOFF_SET), (1990, 1999, ["@chamber"])]
