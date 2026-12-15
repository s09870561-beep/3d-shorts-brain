"""Beat states (what exists / is lit at each story beat). Used for Gate-2 audit stills now and as the
build-on reference for animation later. Pure visibility / modifier / light / value switches."""
import bpy

ORDER = ["hook", "arch_drain", "wall_hearth", "thermal_10ft", "cozy_payoff"]


def _vis(name_prefixes, on):
    for o in bpy.data.objects:
        if any(o.name.startswith(p) for p in name_prefixes):
            o.hide_render = not on; o.hide_viewport = not on


def _mod(obj_names, mod_prefix, on):
    for n in obj_names:
        o = bpy.data.objects.get(n)
        if not o: continue
        for m in o.modifiers:
            if m.name.startswith(mod_prefix): m.show_render = on; m.show_viewport = on


def _energy(name, fac):
    o = bpy.data.objects.get(name)
    if o: o.data.energy = o.get("base_energy", o.data.energy) * fac if fac <= 1.5 else fac


def _setE(name, e):
    o = bpy.data.objects.get(name)
    if o: o.data.energy = e


def _plaster(v):
    m = bpy.data.materials.get("M_Limestone")
    n = m and m.node_tree.nodes.get("PLASTER_FAC")
    if n: n.outputs[0].default_value = v


def _baked(state, flue):
    """Render-time geometry = pre-applied per-beat meshes (no live booleans evaluated while rendering)."""
    if not bpy.context.scene.get("baked"): return
    for n in ("Earth_Cutaway_Block", "SOIL_Plateau", "SNOW_Plateau"):
        o = bpy.data.objects.get(n)
        if o: o.hide_render = True; o.hide_viewport = True
    for o in bpy.data.objects:
        if o.name.startswith("BAKE_Rock_"): on = o.name == "BAKE_Rock_" + state
        elif o.name.startswith(("BAKE_SOIL_Plateau_", "BAKE_SNOW_Plateau_")): on = o.name.endswith("_flue" if flue else "_base")
        else: continue
        o.hide_render = not on; o.hide_viewport = not on


def apply(state):
    i = ORDER.index(state)
    arch, wall, fire, flue, cozy = i >= 1, i >= 2, i >= 2, i >= 3, i >= 4
    rock = ["Earth_Cutaway_Block"]; top = ["SOIL_Plateau", "SNOW_Plateau"]
    _vis(["SLAB_"], i == 0)
    _mod(rock, "LIVE_CUT_Crack", i == 0)                 # fissures resolved once the arch locks in
    _vis(["ARCH_Rib"], arch)
    _mod(rock, "LIVE_CUT_Trench", arch)
    _vis(["WALL_", "DOOR_", "WINDOW_"], wall)
    _mod(rock, "LIVE_CUT_HearthRecess", fire)
    _vis(["HEARTH_", "FX_Flames", "FX_Embers", "FX_CharLogs"], fire)
    _vis(["VOL_CarbonMonoxide"], state == "wall_hearth")
    _mod(rock + top, "LIVE_CUT_Flue", flue)
    _mod(rock, "LIVE_CUT_Intake", flue)
    _vis(["CHIMNEY_Cap"], flue)
    _vis(["OVL_10FT"], state == "thermal_10ft")
    _mod(rock, "LIVE_CUT_Niche", cozy)
    _vis(["FLOOR_", "RUG_", "SHELF_", "PROP_Kettle", "FIREWOOD_", "FX_Steam"], cozy)
    _plaster(1.0 if cozy else 0.0)
    _setE("AREA_Mouth_Cool", 0.0 if wall else 55.0)
    _setE("AREA_Window", 10.0 if wall else 0.0)
    _setE("AREA_Interior_Cool", 85.0 if not fire else 6.0)
    boost = 1.6 if cozy else 1.0                         # plaster visibly doubles the room's glow
    _setE("POINT_Fire_A", 130.0 * boost if fire else 0.0)
    _setE("POINT_Fire_B", 110.0 * boost if fire else 0.0)
    _setE("POINT_Fire_Spill", 70.0 * boost if fire else 0.0)
    _setE("AREA_Plaster_Bounce", 70.0 if cozy else 0.0)
    _setE("SPOT_Flue_Rim", 220.0 if flue else 0.0)
    _setE("SPOT_Flue_Warm", 160.0 if flue else 0.0)            # warm hearth uplight climbing the bore
    _setE("POINT_Flue_Glow", 18.0 if flue else 0.0)
    for k in range(1, 4): _setE(f"POINT_Candle_{k}", 35.0 if cozy else 0.0)
    _baked(state, flue)
    for o in bpy.data.objects:                           # zero-energy lights leave the render entirely (Gate-6 budget)
        if o.type == "LIGHT": o.hide_render = o.data.energy <= 0.0
