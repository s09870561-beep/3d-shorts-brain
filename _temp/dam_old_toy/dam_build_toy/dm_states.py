"""Story-state visibility sets for Gate-2 stills (Gate 4 will key these instead)."""
import bpy
import dm_light as LT

GROUPS = {
    "terrain_nat": ["TERRAIN_Natural"], "terrain_spill": ["TERRAIN_Spill"],
    "river": ["WATER_River", "FOAM_B"], "pond": ["WATER_Pond"], "res_thin": ["WATER_Res_Thin"],
    "res_grav": ["WATER_Res_Grav"], "down": ["WATER_Down"],
    "spill": ["SPILLWAY_", "WATER_Spill", "BRIDGE_"],
    "boulders": ["BOULDER_"], "clay": ["CLAY_"],
    "thin": ["WALL_Thin"], "crack": ["CRACK_", "LEAK_"],
    "arrows_thin": ["OVL_Pressure_Thin"], "arrows_grav": ["OVL_Pressure_Grav"],
    "dam": ["DAM_"], "pipe": ["PIPE_", "GATE_"], "jet": ["FX_Jet", "FX_Spray", "FX_Tailwater"],
    "turbine": ["TURBINE_", "GEN_"], "grid": ["POLE_", "WIRE_"],
}
FULL = ["terrain_spill", "res_grav", "down", "spill", "dam", "pipe", "jet", "turbine", "grid"]
STATES = {
    "river": dict(on=["terrain_nat", "river", "boulders"], twi=0.0, wins=0),
    "clay": dict(on=["terrain_nat", "pond", "down", "boulders", "clay"], twi=0.0, wins=0),
    "pressure": dict(on=["terrain_spill", "res_thin", "down", "spill", "thin", "crack", "arrows_thin"], twi=0.0, wins=0),
    "gravity": dict(on=FULL, twi=0.0, wins=0),
    "payoff": dict(on=FULL, twi=1.0, wins=7),
}


def members(group):
    pre = GROUPS[group]
    return [o for o in bpy.data.objects if any(o.name.startswith(p) for p in pre)]


def apply(state):
    st = STATES[state]; on = set(st["on"])
    for g in GROUPS:
        for o in members(g):
            vis = g in on
            o.hide_render = not vis; o.hide_viewport = not vis
    LT.set_time(st["twi"])
    for o in bpy.data.objects:
        if o.name.startswith("WIN_"):
            k = int(o.name.split("_")[1]); o["on"] = 1.0 if k < st["wins"] else 0.0
    bpy.context.view_layer.update()
