"""World, lights, volumes, blizzard FX and LOCKED production render settings for cave.blend."""
import bpy, math, os
from mathutils import Vector, Matrix
import cv_common as C
from cv_common import coll, NB, kelvin, new_mat, box_bm, obj_from_bm
import bmesh

HDRI = os.path.join(C.PH, "hdri", "kloofendal_overcast_puresky_2k.hdr")


def world():
    w = bpy.data.worlds.get("W_Blizzard") or bpy.data.worlds.new("W_Blizzard")
    bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    g = NB(nt)
    out = g.n("ShaderNodeOutputWorld")
    tc = g.n("ShaderNodeTexCoord")
    env = g.n("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(HDRI, check_existing=True)
    g.l(tc.outputs["Generated"], env.inputs[0])
    clamp = g.n("ShaderNodeVectorMath", operation="MINIMUM"); clamp.inputs[1].default_value = (6, 6, 6)
    g.l(env.outputs[0], clamp.inputs[0])
    tint = g.mix(1.0, clamp.outputs[0], (0.86, 0.93, 1.06), "MULTIPLY")
    light_bg = g.n("ShaderNodeBackground"); light_bg.inputs[1].default_value = 0.20; g.l(tint, light_bg.inputs[0])
    light_bg.name = "ENV_LIGHT"                                    # strength keyed: overcast 0.20 -> night 0.06
    # camera-ray storm sky gradient (cool, bright enough to pop on mobile)
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["Generated"], sep.inputs[0])
    nz = g.n("ShaderNodeTexNoise", Scale=2.5); nz.inputs["Detail"].default_value = 6; g.l(tc.outputs["Generated"], nz.inputs["Vector"])
    h = g.math("ADD", sep.outputs[2], g.math("MULTIPLY", g.math("SUBTRACT", nz.outputs[0], 0.5), 0.25))
    # Gate 4 earthy: moody overcast slate storm (#38444F) -> deep twilight/night forest (#121821..#1C2633), NIGHT_FAC keyed
    hh = g.maprange(h, -0.05, 0.75, 0, 1)
    # director pass: soft cool-neutral overcast daylight (#8594A1); NIGHT_FAC now means a LIT cool storm-dusk (S10-S12)
    day = g.ramp(hh, [(0.0, (0.30, 0.36, 0.42)), (0.35, (0.235, 0.302, 0.356)), (1.0, (0.15, 0.19, 0.24))])
    night = g.ramp(hh, [(0.0, (0.15, 0.18, 0.23)), (0.5, (0.105, 0.13, 0.17)), (1.0, (0.07, 0.085, 0.115))])
    nf = g.n("ShaderNodeValue"); nf.name = nf.label = "NIGHT_FAC"; nf.outputs[0].default_value = 0.0
    sky = g.mix(nf.outputs[0], day, night)
    cam_bg = g.n("ShaderNodeBackground"); cam_bg.inputs[1].default_value = 1.0; g.l(sky, cam_bg.inputs[0])
    lp = g.n("ShaderNodeLightPath"); mx = g.n("ShaderNodeMixShader")
    g.l(lp.outputs["Is Camera Ray"], mx.inputs[0]); g.l(light_bg.outputs[0], mx.inputs[1]); g.l(cam_bg.outputs[0], mx.inputs[2])
    g.l(mx.outputs[0], out.inputs[0])
    try: w.sun_threshold = 1000.0
    except AttributeError: pass
    return w


def light(name, kind, loc, energy, temp, size=0.1, rot=None, direction=None, spot=None, shadow=True):
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    ld = bpy.data.lights.get(name)
    if ld: bpy.data.lights.remove(ld)
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = kelvin(temp)
    if kind == "SUN": ld.angle = math.radians(size)
    elif kind == "AREA": ld.shape = "RECTANGLE"; ld.size, ld.size_y = (size if isinstance(size, tuple) else (size, size))
    else: ld.shadow_soft_size = size
    if kind == "SPOT" and spot: ld.spot_size = math.radians(spot[0]); ld.spot_blend = spot[1]
    ld.use_shadow = shadow
    try: ld.shadow_resolution_limit = 0.02 if kind != "SUN" else 0.0
    except AttributeError: pass
    o = bpy.data.objects.new(name, ld); o.location = loc; coll("06_Lights").objects.link(o)
    if direction is not None:
        o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(direction).normalized().to_track_quat("-Z", "Y")
    elif rot is not None:
        o.rotation_euler = [math.radians(a) for a in rot]
    o["base_energy"] = energy
    return o


def lights(fx, flue_xy, niches, window_center, window_normal):
    L = {}
    L["sun"] = light("SUN_Key", "SUN", (6, -6, 14), 3.6, 7200, size=2.0, direction=(-0.50, 0.45, -0.74))
    L["rim"] = light("SUN_Rim_Cool", "SUN", (-6, 20, 14), 1.1, 9000, size=4.0, direction=(0.30, -0.80, -0.50))
    L["int_cool"] = light("AREA_Interior_Cool", "AREA", (-0.2, 0.6, 2.7), 60.0, 8500, size=(3.6, 2.6), direction=(0.05, 0.35, -1))
    L["mouth"] = light("AREA_Mouth_Cool", "AREA", (-2.95, 1.3, 1.3), 90.0, 9000, size=(2.4, 2.0), direction=(1, -0.15, -0.15))
    L["window"] = light("AREA_Window", "AREA", tuple(window_center), 0.0, 9000, size=(0.55, 0.6), direction=tuple(window_normal))
    hx, hy = flue_xy                                 # hearth centre x, firebox centre y
    L["fire_a"] = light("POINT_Fire_A", "POINT", (hx, hy + 0.15, 0.45), 0.0, 2100, size=0.14)
    L["fire_b"] = light("POINT_Fire_B", "POINT", (hx + 0.06, hy + 0.05, 0.85), 0.0, 2400, size=0.22)
    L["fire_front"] = light("POINT_Fire_Spill", "POINT", (hx, hy - 0.55, 0.6), 0.0, 2200, size=0.3, shadow=False)
    L["bounce"] = light("AREA_Plaster_Bounce", "AREA", (-0.4, 2.2, 2.55), 0.0, 2700, size=(3.6, 3.4), direction=(0, 0, -1))
    L["flue_rim"] = light("SPOT_Flue_Rim", "SPOT", (hx - 0.35, -1.2, 6.9), 0.0, 8500, size=0.15, direction=(0.12, 0.55, -1.0), spot=(30, 0.9))
    for k, (x, y, z) in enumerate(niches):
        L[f"candle{k}"] = light(f"POINT_Candle_{k+1}", "POINT", (x, y, z), 0.0, 2300, size=0.05)
    # Gate-6 budget: shadows only where they read or where a light could leak through rock (both suns: the rim sun
    # comes from BEHIND and lit every floor through the rock when unshadowed); candles/fire fills/bounce/window are
    # interior-only and unshadowed -> ~-40 s/frame
    for k, l_ in L.items():
        l_.data.use_shadow = l_.name in ("SUN_Key", "SUN_Rim_Cool", "POINT_Fire_A", "SPOT_Flue_Rim", "AREA_Interior_Cool", "AREA_Mouth_Cool")
    for k in ("int_cool", "mouth", "window", "fire_a", "fire_b", "fire_front", "bounce"):
        try: L[k].data.use_soft_falloff = True
        except AttributeError: pass
    return L


def light_blocker():
    """Camera-invisible shadow caster exactly filling the cutaway opening (intersection of the chamber/mouth
    cutters with a thin slab just in front of Y=0), so the sun stays out of the interior without shadowing the cut face."""
    out = bmesh.new(); tmp = bpy.data.meshes.new("_tmp_blk")
    # chamber lobes: a THICK plug (y -0.05..+0.22) whose outline is the lobe section at y=+0.30 (lobes widen inward,
    # so it overlaps the opening rim and the first 22 cm of wall). A thin plate at y=-0.04 was ~6 mm smaller than the
    # opening and leaked a pale sun sliver across the floor. Shadow-linked: ONLY the suns see it (interior lights don't).
    for cname, plug in (("CUT_Chamber_A", True), ("CUT_Chamber_B", True), ("CUT_Mouth", False)):
        bm = bmesh.new(); box_bm(bm, -8, 6, *((0.29, 0.31) if plug else (-0.05, -0.03)), -0.02, 4.5)
        o = obj_from_bm("_blk_" + cname, bm, "06_Lights", None)
        C.apply_boolean(o, [bpy.data.objects[cname]], "INTERSECT")
        if plug:
            for v in o.data.vertices: v.co.y = -0.05 if v.co.y < 0.30 else 0.22
        out.from_mesh(o.data); bpy.data.objects.remove(o, do_unlink=True)
    o = obj_from_bm("FX_SunBlocker", out, "06_Lights", None); bpy.data.meshes.remove(tmp)
    o.visible_camera = False; o.visible_diffuse = False; o.visible_glossy = False
    o.visible_transmission = False; o.visible_volume_scatter = False; o.visible_shadow = True
    ex = bpy.data.collections.get("LINK_NoSunBlocker") or bpy.data.collections.new("LINK_NoSunBlocker")
    if o.name not in ex.objects: ex.objects.link(o)
    for co in ex.collection_objects: co.light_linking.link_state = "EXCLUDE"
    for L in bpy.data.objects:
        if L.type == "LIGHT" and L.data.type != "SUN":
            L.light_linking.blocker_collection = ex
    return o


def vol_mat(name, col, dens, aniso, noise_scale=0.0, ramps=(), emit=None):
    m = bpy.data.materials.get(name)
    if m: bpy.data.materials.remove(m)
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != "OUTPUT_MATERIAL": nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    g = NB(nt); pv = g.n("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*col, 1); pv.inputs["Anisotropy"].default_value = aniso
    if name == "M_Vol_CO":
        pv.inputs["Absorption Color"].default_value = (0.45, 0.30, 0.28, 1)
        pv.inputs["Emission Color"].default_value = (0.55, 0.42, 0.40, 1); pv.inputs["Emission Strength"].default_value = 0.06
    d = dens
    tc = g.n("ShaderNodeTexCoord")
    if noise_scale:
        nz = g.n("ShaderNodeTexNoise", noise_dimensions="4D", Scale=noise_scale); nz.name = "VOL_NOISE"; nz.inputs["Detail"].default_value = 2
        g.l(tc.outputs["Object"], nz.inputs["Vector"])
        d = g.math("MULTIPLY", g.maprange(nz.outputs[0], 0.3, 0.75, 0.25, 1.6), dens)
    if ramps:
        sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["Object"], sep.inputs[0])
        for ax, a0, a1 in ramps:
            rz = g.maprange(sep.outputs[ax], a0, a1, 0.0, 1.0); rz.node.name = f"RAMP_{ax}"
            d = g.math("MULTIPLY", rz, d if not isinstance(d, float) else dens)
    dv = g.n("ShaderNodeValue"); dv.name = dv.label = "DENSITY_SCALE"; dv.outputs[0].default_value = 1.0
    dd = g.math("MULTIPLY", dv.outputs[0], d if not isinstance(d, float) else dens)
    g.l(dd, pv.inputs["Density"])
    g.l(pv.outputs[0], out.inputs["Volume"])
    return m


def volumes():
    V = {}
    def vbox(name, b, mat):
        bm = bmesh.new(); box_bm(bm, *b)
        o = obj_from_bm(name, bm, "07_FX_Overlays", mat)   # NOT 'BOUNDS': EEVEE skips Bounds/Wire objects in renders
        o.visible_shadow = False
        return o
    ext = vol_mat("M_Vol_Blizzard", (0.80, 0.86, 0.96), 0.011, 0.25, noise_scale=0.18)
    V["ext_left"] = vbox("VOL_Blizzard_Left", (-26, -3.6, -2.0, 45.0, -4.0, 22.0), ext)
    V["ext_top"] = vbox("VOL_Blizzard_Top", (-3.6, 20.0, 0.25, 45.0, 6.6, 22.0), ext)
    V["int"] = vbox("VOL_Interior_Haze", (-2.6, 2.1, 0.06, 4.95, 0.0, 3.05), vol_mat("M_Vol_Interior", (0.92, 0.9, 0.86), 0.012, 0.6, ramps=((1, 0.7, 1.6),)))
    co = vol_mat("M_Vol_CO", (0.22, 0.17, 0.16), 7.0, 0.1, noise_scale=0.9, ramps=((2, 1.45, 1.85), (1, 0.25, 0.6)))
    V["co"] = vbox("VOL_CarbonMonoxide", (-2.3, 1.95, 0.12, 4.7, 0.10, 3.0), co)
    return V


def _sock(socks, name, typ):
    return next(x for x in socks if x.name == name and x.type == typ)


def sleet_mat():
    """Storm streaks: translucent blue-grey sleet f1-1700, white squall snow once scene['squall'] rises (S10)."""
    m = bpy.data.materials.get("M_SnowFlake")
    if m: bpy.data.materials.remove(m)
    m, nt, b = new_mat("M_SnowFlake"); g = NB(nt); out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
    sq = g.n("ShaderNodeAttribute", attribute_type="VIEW_LAYER", attribute_name="squall")
    col = g.mix(sq.outputs["Fac"], (0.30, 0.36, 0.42), (0.80, 0.83, 0.87))
    em = g.n("ShaderNodeEmission"); g.l(col, em.inputs["Color"]); g.l(g.maprange(sq.outputs["Fac"], 0, 1, 0.35, 0.7), em.inputs["Strength"])
    tr = g.n("ShaderNodeBsdfTransparent"); mx = g.n("ShaderNodeMixShader")
    g.l(g.maprange(sq.outputs["Fac"], 0, 1, 0.45, 0.9), mx.inputs[0]); g.l(tr.outputs[0], mx.inputs[1]); g.l(em.outputs[0], mx.inputs[2])
    nt.nodes.remove(b); g.l(mx.outputs[0], out.inputs[0])
    try: m.surface_render_method = "BLENDED"
    except (AttributeError, TypeError): pass
    return m


def blizzard():
    """GN snow streaks: wrapped wind-advected points outside the rock + in front of the exterior."""
    name = "GN_Blizzard"
    ng = bpy.data.node_groups.get(name)
    if ng: bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    dsock = ng.interface.new_socket("Density", in_out="INPUT", socket_type="NodeSocketFloat"); dsock.default_value = 0.75
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes; Lk = ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    lo, hi = Vector((-14.0, -2.5, -2.5)), Vector((10.0, 24.0, 15.0))
    pts = N.new("GeometryNodePoints"); pts.inputs["Count"].default_value = 40000      # Density 0.75 = the approved 30k flakes
    rv = N.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"
    _sock(rv.inputs, "Min", "VECTOR").default_value = lo; _sock(rv.inputs, "Max", "VECTOR").default_value = hi
    st = N.new("GeometryNodeInputSceneTime")
    wind = Vector((3.6, 0.9, -1.7))
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = wind
    Lk(st.outputs["Seconds"], sc.inputs["Scale"])
    # per-point speed variation
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; _sock(rs.inputs, "Min", "VALUE").default_value = 0.7; _sock(rs.inputs, "Max", "VALUE").default_value = 1.4
    rs.inputs["Seed"].default_value = 3
    sc2 = N.new("ShaderNodeVectorMath"); sc2.operation = "SCALE"; Lk(sc.outputs[0], sc2.inputs[0]); Lk(_sock(rs.outputs, "Value", "VALUE"), sc2.inputs["Scale"])
    add = N.new("ShaderNodeVectorMath"); add.operation = "ADD"; Lk(rv.outputs[0], add.inputs[0]); Lk(sc2.outputs[0], add.inputs[1])
    wrap = N.new("ShaderNodeVectorMath"); wrap.operation = "WRAP"; Lk(add.outputs[0], wrap.inputs[0])
    wrap.inputs[1].default_value = hi; wrap.inputs[2].default_value = lo
    Lk(wrap.outputs[0], pts.inputs["Position"])
    # NO deletion (keeps instance indices stable for motion blur): fade scale to 0 inside the keep-out zone
    # (in front of / inside the rock) and within 1 m of every wrap boundary, so wraps never streak.
    pos = N.new("GeometryNodeInputPosition"); sp = N.new("ShaderNodeSeparateXYZ"); Lk(pos.outputs[0], sp.inputs[0])
    def mr(sock, a0, a1):
        m = N.new("ShaderNodeMapRange"); m.clamp = True; Lk(sock, m.inputs[0])
        m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = a0, a1, 0.0, 1.0
        return m.outputs[0]
    def mul(a, b):
        m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; Lk(a, m.inputs[0]); Lk(b, m.inputs[1]); return m.outputs[0]
    def mx(a, b):
        m = N.new("ShaderNodeMath"); m.operation = "MAXIMUM"; Lk(a, m.inputs[0]); Lk(b, m.inputs[1]); return m.outputs[0]
    keep = mx(mr(sp.outputs[0], -3.4, -4.0), mr(sp.outputs[2], 6.4, 7.0))       # outside the rock/chamber block
    edge = mul(mul(mr(sp.outputs[0], lo.x, lo.x + 1.0), mr(sp.outputs[0], hi.x, hi.x - 1.0)),
               mul(mul(mr(sp.outputs[2], lo.z, lo.z + 1.0), mr(sp.outputs[2], hi.z, hi.z - 1.0)),
                   mul(mr(sp.outputs[1], lo.y, lo.y + 1.0), mr(sp.outputs[1], hi.y, hi.y - 1.0))))
    rd = N.new("FunctionNodeRandomValue"); rd.data_type = "FLOAT"; rd.inputs["Seed"].default_value = 17
    dens = N.new("FunctionNodeCompare"); dens.data_type = "FLOAT"; dens.operation = "LESS_THAN"
    Lk(_sock(rd.outputs, "Value", "VALUE"), dens.inputs[0]); Lk(gi.outputs[1], dens.inputs[1])
    fade = mul(mul(keep, edge), dens.outputs[0])        # Density (keyed, S10 'buries the cliff') thins/thickens the snow
    dl = pts
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.0075; ico.inputs["Subdivisions"].default_value = 1
    al = N.new("FunctionNodeAlignRotationToVector"); al.axis = "Z"; al.inputs["Vector"].default_value = wind
    ip = N.new("GeometryNodeInstanceOnPoints"); Lk(pts.outputs[0], ip.inputs["Points"]); Lk(ico.outputs[0], ip.inputs["Instance"])
    Lk(al.outputs[0], ip.inputs["Rotation"])
    rsz = N.new("FunctionNodeRandomValue"); rsz.data_type = "FLOAT"; _sock(rsz.inputs, "Min", "VALUE").default_value = 0.6; _sock(rsz.inputs, "Max", "VALUE").default_value = 1.5
    rsz.inputs["Seed"].default_value = 9
    rszo = _sock(rsz.outputs, "Value", "VALUE"); cs = N.new("ShaderNodeCombineXYZ"); Lk(rszo, cs.inputs[0]); Lk(rszo, cs.inputs[1])
    mz = N.new("ShaderNodeMath"); mz.operation = "MULTIPLY"; Lk(rszo, mz.inputs[0]); mz.inputs[1].default_value = 6.0   # long fine sleet streaks
    Lk(mz.outputs[0], cs.inputs[2])
    fs = N.new("ShaderNodeVectorMath"); fs.operation = "SCALE"; Lk(cs.outputs[0], fs.inputs[0]); Lk(fade, fs.inputs["Scale"])
    Lk(fs.outputs[0], ip.inputs["Scale"])
    sm = N.new("GeometryNodeSetMaterial")
    mat = sleet_mat()
    sm.inputs["Material"].default_value = mat
    Lk(ip.outputs[0], sm.inputs[0]); Lk(sm.outputs[0], go.inputs[0])
    me = bpy.data.meshes.get("FX_Blizzard") or bpy.data.meshes.new("FX_Blizzard")
    old = bpy.data.objects.get("FX_Blizzard")
    if old: bpy.data.objects.remove(old, do_unlink=True)
    o = bpy.data.objects.new("FX_Blizzard", me); coll("07_FX_Overlays").objects.link(o)
    md = o.modifiers.new("blizzard", "NODES"); md.node_group = ng
    o.visible_shadow = False
    o["density_socket"] = dsock.identifier
    return o


def wind_streaks():
    """C3: whipping snow streaks blasting in through the open mouth (GN, wrapped, faded at box ends)."""
    name = "GN_WindStreaks"
    ng = bpy.data.node_groups.get(name)
    if ng: bpy.data.node_groups.remove(ng)
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes; Lk = ng.links.new
    gi = N.new("NodeGroupInput"); go = N.new("NodeGroupOutput")
    lo, hi = Vector((-5.2, 0.15, 0.12)), Vector((1.6, 2.6, 2.55))
    wind = Vector((7.5, 0.35, -0.25))
    pts = N.new("GeometryNodePoints"); pts.inputs["Count"].default_value = 700
    rv = N.new("FunctionNodeRandomValue"); rv.data_type = "FLOAT_VECTOR"; rv.inputs["Seed"].default_value = 5
    _sock(rv.inputs, "Min", "VECTOR").default_value = lo; _sock(rv.inputs, "Max", "VECTOR").default_value = hi
    st = N.new("GeometryNodeInputSceneTime")
    sc = N.new("ShaderNodeVectorMath"); sc.operation = "SCALE"; sc.inputs[0].default_value = wind; Lk(st.outputs["Seconds"], sc.inputs["Scale"])
    rs = N.new("FunctionNodeRandomValue"); rs.data_type = "FLOAT"; _sock(rs.inputs, "Min", "VALUE").default_value = 0.7; _sock(rs.inputs, "Max", "VALUE").default_value = 1.3
    sc2 = N.new("ShaderNodeVectorMath"); sc2.operation = "SCALE"; Lk(sc.outputs[0], sc2.inputs[0]); Lk(_sock(rs.outputs, "Value", "VALUE"), sc2.inputs["Scale"])
    add = N.new("ShaderNodeVectorMath"); add.operation = "ADD"; Lk(rv.outputs[0], add.inputs[0]); Lk(sc2.outputs[0], add.inputs[1])
    wrap = N.new("ShaderNodeVectorMath"); wrap.operation = "WRAP"; Lk(add.outputs[0], wrap.inputs[0])
    wrap.inputs[1].default_value = hi; wrap.inputs[2].default_value = lo
    Lk(wrap.outputs[0], pts.inputs["Position"])
    pos = N.new("GeometryNodeInputPosition"); sp = N.new("ShaderNodeSeparateXYZ"); Lk(pos.outputs[0], sp.inputs[0])
    def mr(sock, a0, a1):
        m = N.new("ShaderNodeMapRange"); m.clamp = True; Lk(sock, m.inputs[0])
        m.inputs[1].default_value, m.inputs[2].default_value, m.inputs[3].default_value, m.inputs[4].default_value = a0, a1, 0.0, 1.0
        return m.outputs[0]
    m1 = N.new("ShaderNodeMath"); m1.operation = "MULTIPLY"; Lk(mr(sp.outputs[0], lo.x, lo.x + 0.8), m1.inputs[0]); Lk(mr(sp.outputs[0], hi.x, hi.x - 1.2), m1.inputs[1])
    ico = N.new("GeometryNodeMeshIcoSphere"); ico.inputs["Radius"].default_value = 0.008; ico.inputs["Subdivisions"].default_value = 1
    al = N.new("FunctionNodeAlignRotationToVector"); al.axis = "Z"; al.inputs["Vector"].default_value = wind
    ip = N.new("GeometryNodeInstanceOnPoints"); Lk(pts.outputs[0], ip.inputs["Points"]); Lk(ico.outputs[0], ip.inputs["Instance"])
    Lk(al.outputs[0], ip.inputs["Rotation"])
    cs = N.new("ShaderNodeCombineXYZ"); cs.inputs[0].default_value = 1.0; cs.inputs[1].default_value = 1.0; cs.inputs[2].default_value = 16.0
    fs = N.new("ShaderNodeVectorMath"); fs.operation = "SCALE"; Lk(cs.outputs[0], fs.inputs[0]); Lk(m1.outputs[0], fs.inputs["Scale"])
    Lk(fs.outputs[0], ip.inputs["Scale"])
    sm = N.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = bpy.data.materials.get("M_SnowFlake") or C.flat_mat("M_SnowFlake", (0.80, 0.82, 0.86), rough=0.6, emit=(0.85, 0.9, 1.0), estr=0.6)
    Lk(ip.outputs[0], sm.inputs[0]); Lk(sm.outputs[0], go.inputs[0])
    me = bpy.data.meshes.get("FX_WindStreaks") or bpy.data.meshes.new("FX_WindStreaks")
    old = bpy.data.objects.get("FX_WindStreaks")
    if old: bpy.data.objects.remove(old, do_unlink=True)
    o = bpy.data.objects.new("FX_WindStreaks", me); coll("07_FX_Overlays").objects.link(o)
    md = o.modifiers.new("wind", "NODES"); md.node_group = ng
    o.visible_shadow = False
    return o


def set_engine(scene):
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = e; return e
        except TypeError:
            continue


def render_settings(scene, N):
    r = scene.render; ee = scene.eevee
    eng = set_engine(scene)
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.fps, r.fps_base = 30, 1.0
    scene.frame_start, scene.frame_end = 1, N
    ee.taa_render_samples = 24; ee.taa_samples = 16
    ee.volumetric_samples = 64; ee.volumetric_tile_size = "8"; ee.volumetric_end = 90.0
    try: ee.volumetric_shadow_samples = 16
    except AttributeError: pass
    ee.use_raytracing = True
    try: ee.ray_tracing_options.resolution_scale = "2"
    except (AttributeError, TypeError): pass
    try: ee.shadow_pool_size = "512"
    except (AttributeError, TypeError): pass
    try: ee.use_shadows = True
    except AttributeError: pass
    r.use_motion_blur = True; r.motion_blur_shutter = 0.5
    r.use_persistent_data = True                       # keep the render depsgraph + GPU batches between frames
    ee.light_threshold = 0.05                          # Gate-4 budget: -1.1 s/frame, image diff below frame-to-frame motion
    r.use_overwrite = False; r.use_placeholder = False
    r.filepath = os.path.join(C.CAVE, "frames", "frame_####")
    ims = r.image_settings
    try: ims.media_type = "IMAGE"
    except (AttributeError, TypeError): pass
    ims.file_format = "PNG"; ims.color_mode = "RGB"; ims.color_depth = "8"; ims.compression = 15
    try: ims.color_management = "FOLLOW_SCENE"
    except (AttributeError, TypeError): pass
    vs = scene.view_settings; scene.display_settings.display_device = "sRGB"
    vs.view_transform = "AgX"; vs.look = "AgX - Medium High Contrast"; vs.exposure = 0.0; vs.gamma = 1.0
    try: bpy.context.preferences.addons["cycles"]  # noqa (EEVEE is GPU-only; nothing to set)
    except KeyError: pass
    return eng
