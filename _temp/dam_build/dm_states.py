"""Set states for the Gate-2 stills (and later the Gate-4 beat states). Visibility by object-name prefix groups,
water levels, day / blue-hour, light energies."""
import bpy, math
from mathutils import Vector
import dm_layout as L

G = {
    "boulders": ["HERO_Boulder_"],
    "clay": ["HERO_ClayFill"],                         # HERO_ClayFill_0..5 (one plug per gap)
    "river_free": ["WATER_RiverFree", "WATER_SecRiverFree", "FOAM_Ring"],
    "res_zone_veg": ["FOL_GrassResZone"],
    "thin": ["HERO_ThinWall"],
    "dam": ["HERO_GravityDam", "HERO_DamCrest", "HERO_DamLamps"],
    "spill": ["HERO_Spillway", "WATER_Chute", "FOAM_Chute"],
    "pitlid": ["HERO_PitLid", "FOL_GrassPH"],
    "chutelid": ["HERO_ChuteLid"],                    # B1-B3 hillside before the spillway is built
    "reservoir": ["WATER_Reservoir", "WATER_Tailwater", "WATER_SecTailwater"],
    "res_sec_dam": ["WATER_SecReservoirDam"],      # section meets the gravity dam face (x=0)
    "res_sec_thin": ["WATER_SecReservoirThin"],    # section stops at the thin wall face (x=-0.092)
    "machinery": ["HERO_Penstock", "HERO_PeltonWheel", "HERO_ShaftBearings", "HERO_Generator", "HERO_GenCoils", "HERO_Powerhouse",
                  "WATER_Pit", "WATER_SecPit", "FOAM_Pit"],
    "jet": ["FX_"],
    "grid": ["PROP_PowerPoles", "CABLE_", "HERO_Footbridge"],
    "overlay": ["OVL_"],
}
STATES = {
    #                     groups on                                                           lvl_res  night
    "river_valley":     (["boulders", "river_free", "res_zone_veg", "pitlid", "chutelid"], -10.0, 0.0),
    "clay_lake":        (["boulders", "clay", "river_free", "res_zone_veg", "pitlid", "chutelid"], -10.0, 0.0),
    "pressure_cutaway": (["thin", "spill", "reservoir", "res_sec_thin", "overlay", "pitlid"], L.RES_LVL, 0.0),
    "gravity_dam":      (["dam", "spill", "reservoir", "res_sec_dam", "pitlid"], L.RES_LVL, 0.0),
    "gravity_turbine":  (["dam", "spill", "reservoir", "res_sec_dam", "machinery", "jet", "grid"], L.RES_LVL, 0.0),
    "village_payoff":   (["dam", "spill", "reservoir", "res_sec_dam", "machinery", "jet", "grid"], L.RES_LVL, 1.0),
}
DAY = {"LT_Sun": 4.6, "LT_SkyRim": 0.55, "LT_TwilightKey": 0.0, "LT_DuskKey": 0.0}
NIGHT = {"LT_Sun": 0.0, "LT_SkyRim": 0.6, "LT_TwilightKey": 2.2, "LT_DuskKey": 1.6}
PRACT = {"LT_Crest_": 1.2, "LT_Street_": 1.6, "LT_House_": 1.4, "LT_Powerhouse": 18.0, "LT_GenGlow": 1.5, "LT_VillageBounce_": 45.0}


def _match(name, prefixes): return any(name.startswith(p) for p in prefixes)


def apply(state, flow=None):
    sc = bpy.context.scene
    on, lvl, night = STATES[state]
    on_pref = [p for g in on for p in G[g]]
    all_pref = [p for g in G.values() for p in g]
    for o in bpy.data.objects:
        if o.name.endswith("_src"):                     # instancing templates (droplet icosphere at origin) never render
            o.hide_render = True; continue
        if _match(o.name, all_pref):
            vis = _match(o.name, on_pref)
            o.hide_render = not vis; o.hide_viewport = not vis
    sc["lvl_res"] = float(lvl); sc["riv_off"] = 0.50 if "river_free" in on else 0.45
    sc["night"] = float(night); sc["flow"] = float(flow if flow is not None else sc.frame_current / 30.0)
    for n, e in (NIGHT if night > 0.5 else DAY).items():
        o = bpy.data.objects.get(n)
        if o: o.data.energy = e; o.hide_render = e <= 0.0          # zero-energy lights cost shadow passes: hide
    for o in bpy.data.objects:
        if o.type == "LIGHT":
            for p, e in PRACT.items():
                if o.name.startswith(p): o.data.energy = e * night; o.hide_render = night < 0.5
    sc.view_settings.exposure = 0.55 if night > 0.5 else 0.0
    sc["vlit"] = 1.5 * night; sc["dyn"] = night; sc["crack"] = 0.0; sc["pglow"] = 0.0      # Gate-4 shader controls (stills)
    # thin wall: base cells bow a few mm downstream as it fails (pressure still shows the first fissures)
    return on
