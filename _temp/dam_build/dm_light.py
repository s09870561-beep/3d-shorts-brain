"""World (physical Nishita sky + blue-hour twilight blend), sun key, atmospheric haze, practical lights, locked
production render settings and compositor. Day/night blend is the View-Layer attribute 'night' (scene['night'])."""
import bpy, math, os
from mathutils import Vector
import dm_common as C, dm_layout as L
from dm_mats import G, hx

SUN_DIR = Vector((-0.70, -0.54, 0.47)).normalized()          # towards the sun: front-left, ~28 deg elevation


def _sky_type(node):
    ids = [i.identifier for i in node.bl_rna.properties["sky_type"].enum_items]
    for want in ("NISHITA", "SINGLE_SCATTERING", "MULTIPLE_SCATTERING"):
        if want in ids: node.sky_type = want; return want
    return node.sky_type


def world(sun_dir=SUN_DIR):
    w = bpy.data.worlds.get("W_Alpine") or bpy.data.worlds.new("W_Alpine")
    bpy.context.scene.world = w; w.use_nodes = True
    nt = w.node_tree; nt.nodes.clear(); g = G(nt)
    out = g.n("ShaderNodeOutputWorld")
    sky = g.n("ShaderNodeTexSky"); st = _sky_type(sky)
    elev = math.asin(sun_dir.z); azi = math.atan2(sun_dir.x, sun_dir.y)
    for k, v in (("sun_disc", False), ("sun_elevation", elev), ("sun_rotation", (-azi) % (2 * math.pi)), ("altitude", 800.0),
                 ("air_density", 1.0), ("dust_density", 2.2), ("ozone_density", 1.0), ("sun_intensity", 1.0)):
        try: setattr(sky, k, v)
        except (AttributeError, TypeError): pass
    day = g.n("ShaderNodeBackground"); g.l(sky.outputs[0], day.inputs[0]); day.inputs[1].default_value = 0.30
    # blue-hour twilight: sapphire zenith, cyan-blue mid sky, warm amber horizon band on the sunset side
    tc = g.n("ShaderNodeTexCoord"); vx, vy, vz = g.sep(tc.outputs["Generated"])
    up = g.maprange(vz, -0.05, 0.75, 0.0, 1.0)
    grad = g.ramp(up, [(0.0, hx("#F2A660")), (0.06, hx("#EDB487")), (0.17, hx("#9DB0D6")), (0.42, hx("#5A82CC")), (1.0, hx("#2C4A98"))])
    side = g.maprange(g.add(g.mul(vx, -sun_dir.x), g.mul(vy, -sun_dir.y)), -1.0, 1.0, 1.0, 0.0)   # 1 = sunset side
    warm = g.mul(g.sm(side, 0.45, 1.0), g.sm(g.math("SUBTRACT", 0.25, vz), 0.0, 0.25))
    tw = g.mix(warm, grad, hx("#F2A55E"))
    nightb = g.n("ShaderNodeBackground"); g.l(tw, nightb.inputs[0]); nightb.inputs[1].default_value = 1.0
    lp = g.n("ShaderNodeLightPath")
    ms = g.n("ShaderNodeMixShader"); g.l(g.vat("night"), ms.inputs[0]); g.l(day.outputs[0], ms.inputs[1]); g.l(nightb.outputs[0], ms.inputs[2])
    g.l(ms.outputs[0], out.inputs["Surface"])
    # NOTE: EEVEE Next treats a WORLD volume as infinite -> it swallows the sky and the sun (black frame).
    # Atmospheric perspective lives in a bounded box instead (haze_box below).
    haze_box()
    try: w.sun_threshold = 1e6           # never extract a second sun from the sky; the lamp is the key
    except AttributeError: pass
    print("WORLD sky", st, f"elev {math.degrees(elev):.1f} azi {math.degrees(azi):.1f}")
    return w


def haze_box(x=(-62.0, 62.0), y=(-16.0, 88.0), z=(-6.0, 34.0)):
    """Finite aerial-perspective volume enclosing camera + valley (low density, slightly blue, forward scattering)."""
    import bmesh
    m, nt, _b = C.new_mat("MAT_AtmosHaze"); nt.nodes.clear(); g = G(nt)
    out = g.n("ShaderNodeOutputMaterial")
    pv = g.n("ShaderNodeVolumePrincipled")
    pv.inputs["Color"].default_value = (*hx("#C9D6E6"), 1); pv.inputs["Anisotropy"].default_value = 0.45
    # thicker near the valley floor, thinning with height (valley inversion haze)
    gz = g.sep(g.n("ShaderNodeNewGeometry").outputs["Position"])[2]
    hfall = g.maprange(gz, -2.0, 30.0, 1.25, 0.35)
    g.l(g.mul(g.add(g.mul(g.vat("night"), 0.0012), 0.0022), hfall), pv.inputs["Density"])
    g.l(pv.outputs[0], out.inputs["Volume"])
    me = bpy.data.meshes.get("ATM_Haze") or bpy.data.meshes.new("ATM_Haze")
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bm.to_mesh(me); bm.free()
    me.materials.clear(); me.materials.append(m)
    ob = bpy.data.objects.get("ATM_Haze") or bpy.data.objects.new("ATM_Haze", me)
    if ob.name not in C.coll("06_Lights").objects: C.coll("06_Lights").objects.link(ob)
    ob.location = ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, (z[0] + z[1]) / 2)
    ob.scale = (x[1] - x[0], y[1] - y[0], z[1] - z[0])
    ob.visible_shadow = True
    return ob


def light(name, kind, loc, energy, color, size=0.1, direction=None, spot=None, shadow=True, cname="06_Lights"):
    ld = bpy.data.lights.get(name)
    if ld is None or ld.type != kind:
        if ld: bpy.data.lights.remove(ld)
        ld = bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.color = color
    try: ld.use_shadow = shadow
    except AttributeError: pass
    if kind == "SUN": ld.angle = size
    elif kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    elif kind == "AREA": ld.size = size
    if spot is not None: ld.spot_size, ld.spot_blend = spot
    ob = bpy.data.objects.get(name) or bpy.data.objects.new(name, ld)
    ob.data = ld
    if ob.name not in C.coll(cname).objects: C.coll(cname).objects.link(ob)
    ob.location = loc
    if direction is not None:
        ob.rotation_euler = Vector(direction).normalized().to_track_quat("-Z", "Y").to_euler()
    return ob


def lights(dam_lamps, street, house_centers):
    out = {}
    out["sun"] = light("LT_Sun", "SUN", (0, 0, 20), 4.6, C.kelvin(4300), size=math.radians(0.7), direction=-SUN_DIR)
    # cool rim from behind-right (sky bounce off the far mountains) so dark silhouettes separate
    out["rim"] = light("LT_SkyRim", "SUN", (0, 0, 20), 0.55, C.kelvin(8500), size=math.radians(6.0),
                       direction=-Vector((0.55, 0.75, 0.35)), shadow=True)
    # blue-hour moon/sky key (only lit at night; energy keyed by states)
    out["moon"] = light("LT_TwilightKey", "SUN", (0, 0, 20), 0.0, C.kelvin(9000), size=math.radians(4.0),
                        direction=-Vector((0.62, 0.35, 0.70)), shadow=True)
    # warm low dusk key for the blue-hour finale (golden rim on the far slopes; energy keyed by states)
    out["dusk"] = light("LT_DuskKey", "SUN", (0, 0, 20), 0.0, C.kelvin(3000), size=math.radians(2.0),
                        direction=-Vector((-0.78, 0.52, 0.34)), shadow=True)   # ~20 deg: a 7.6 deg grazing sun faulted the GPU (VSM)
    # practicals: SHADOW-OFF (perf: each shadowed point light re-renders every fir into a cube map).
    # Village glow = emissive windows + glare + two broad warm shadowless bounce areas.
    for k, p in enumerate(dam_lamps):
        out[f"crest{k}"] = light(f"LT_Crest_{k}", "POINT", Vector(p) + Vector((0.0, 0, -0.04)), 0.0, C.kelvin(2400), size=0.08, shadow=False)
    for k, (e, p) in enumerate(street):
        out[f"street{k}"] = light(f"LT_Street_{k}", "POINT", p, 0.0, C.kelvin(2200), size=0.08, shadow=False)
    for k, c in enumerate(house_centers):
        out[f"house{k}"] = light(f"LT_House_{k}", "POINT", c, 0.0, C.kelvin(2500), size=0.12, shadow=False)
    gx, gy, gz = L.GEN_C
    out["work"] = light("LT_Powerhouse", "SPOT", (gx + 0.9, -0.9, 2.1), 0.0, C.kelvin(2700), size=0.15, shadow=False,
                        direction=Vector(L.WHEEL_C) - Vector((gx + 0.9, -0.9, 2.1)), spot=(math.radians(55), 0.6))
    out["gen"] = light("LT_GenGlow", "POINT", (gx, gy - 0.1, gz), 0.0, C.kelvin(2300), size=0.2, shadow=False)
    vx0, vx1, vy0, vy1 = L.VILLAGE
    for k, (bx, by, sz) in enumerate((((vx0 + vx1) / 2 - 1.4, (vy0 + vy1) / 2 - 0.8, 4.0), ((vx0 + vx1) / 2 + 1.6, (vy0 + vy1) / 2 + 1.2, 3.6))):
        bz = float(L.h_at(bx, by)) + 2.6
        o = light(f"LT_VillageBounce_{k}", "AREA", (bx, by, bz), 0.0, C.kelvin(2500), size=sz, shadow=False,
                  direction=Vector((0, 0, -1)))
        o.data.shape = "DISK"
    return out


def set_engine(scene):
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try: scene.render.engine = e; return e
        except TypeError: continue


def _try(obj, k, v):
    try: setattr(obj, k, v); return True
    except (AttributeError, TypeError, ValueError): return False


def render_settings(scene, N):
    r = scene.render; ee = scene.eevee
    eng = set_engine(scene)
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.fps, r.fps_base = 30, 1.0
    scene.frame_start, scene.frame_end = 1, N
    ee.taa_render_samples = 32; ee.taa_samples = 16      # director lock 2026-12-03: 32 spp
    _try(ee, "use_raytracing", True); _try(ee, "ray_tracing_method", "SCREEN")
    ro = getattr(ee, "ray_tracing_options", None)
    if ro is not None:
        _try(ro, "resolution_scale", "2"); _try(ro, "use_denoise", True); _try(ro, "denoise_spatial", True)   # RT 1:2 = director lock
        _try(ro, "denoise_temporal", True); _try(ro, "denoise_bilateral", True); _try(ro, "trace_max_roughness", 0.6)
        _try(ro, "screen_trace_quality", 0.5); _try(ro, "screen_trace_thickness", 0.25)
    _try(ee, "fast_gi_method", "GLOBAL_ILLUMINATION"); _try(ee, "fast_gi_resolution", "2"); _try(ee, "fast_gi_step_count", 8)
    _try(ee, "fast_gi_distance", 2.0); _try(ee, "horizon_quality", 0.5)
    _try(ee, "use_shadows", True); _try(ee, "shadow_pool_size", "256"); _try(ee, "shadow_ray_count", 2)
    _try(ee, "shadow_step_count", 6); _try(ee, "shadow_resolution_scale", 1.0)
    _try(ee, "volumetric_tile_size", "16"); _try(ee, "volumetric_samples", 64); _try(ee, "volumetric_end", 160.0)
    _try(ee, "volumetric_start", 0.1); _try(ee, "use_volumetric_shadows", True); _try(ee, "volumetric_shadow_samples", 16)
    _try(ee, "volumetric_ray_depth", 16)
    _try(ee, "light_threshold", 0.01); _try(ee, "clamp_surface_indirect", 10.0)
    r.use_motion_blur = True; r.motion_blur_shutter = 0.5
    _try(ee, "motion_blur_steps", 1)
    r.use_persistent_data = True
    r.use_overwrite = False; r.use_placeholder = False
    os.makedirs(os.path.join(C.DAM, "frames"), exist_ok=True)
    r.filepath = os.path.join(C.DAM, "frames", "frame_####")
    ims = r.image_settings
    _try(ims, "media_type", "IMAGE")
    ims.file_format = "PNG"; ims.color_mode = "RGB"; ims.color_depth = "8"; ims.compression = 15
    _try(ims, "color_management", "FOLLOW_SCENE")
    vs = scene.view_settings; scene.display_settings.display_device = "sRGB"
    vs.view_transform = "AgX"; vs.look = "AgX - Medium High Contrast"; vs.exposure = 0.0; vs.gamma = 1.0
    try: bpy.context.preferences.system.gl_texture_limit = "CLAMP_OFF"
    except Exception: pass
    return eng


def compositor(scene):
    ng = bpy.data.node_groups.get("CMP_Dam") or bpy.data.node_groups.new("CMP_Dam", "CompositorNodeTree")
    ng.nodes.clear()
    if not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree):
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N, Lk = ng.nodes, ng.links.new
    def menu(sock, opts):
        for o in opts:
            try: sock.default_value = o; return o
            except Exception: pass
    rl = N.new("CompositorNodeRLayers")
    gl = N.new("CompositorNodeGlare"); menu(gl.inputs["Type"], ["Fog Glow", "FOG_GLOW", "Bloom"]); menu(gl.inputs["Quality"], ["High", "HIGH", "Medium"])
    gl.inputs["Threshold"].default_value = 1.6; gl.inputs["Strength"].default_value = 0.18
    try: gl.inputs["Size"].default_value = 0.55
    except Exception: pass
    ld = N.new("CompositorNodeLensdist"); ld.inputs["Distortion"].default_value = 0.0; ld.inputs["Dispersion"].default_value = 0.004
    el = N.new("CompositorNodeEllipseMask"); el.inputs["Value"].default_value = 1.0
    try: el.inputs["Size"].default_value = (0.95, 0.97)
    except Exception: pass
    bl = N.new("CompositorNodeBlur")
    try: bl.inputs["Size"].default_value = (300, 300)
    except Exception: pass
    vg = N.new("ShaderNodeMix"); vg.data_type = "RGBA"; vg.blend_type = "MULTIPLY"; vg.inputs[0].default_value = 0.12
    cb = N.new("CompositorNodeColorBalance"); menu(cb.inputs["Type"], ["Lift/Gamma/Gain", "LIFT_GAMMA_GAIN"])
    for s in cb.inputs:
        if s.type == "RGBA" and s.name == "Lift": s.default_value = (0.985, 0.995, 1.03, 1)
        if s.type == "RGBA" and s.name == "Gamma": s.default_value = (1.03, 1.0, 0.97, 1)
    go = N.new("NodeGroupOutput")
    Lk(rl.outputs["Image"], gl.inputs["Image"]); Lk(gl.outputs["Image"], ld.inputs["Image"])
    Lk(ld.outputs["Image"], vg.inputs[6]); Lk(el.outputs["Mask"], bl.inputs["Image"]); Lk(bl.outputs["Image"], vg.inputs[7])
    Lk(vg.outputs[2], cb.inputs["Image"]); Lk(cb.outputs["Image"], go.inputs[0])
    scene.compositing_node_group = ng
    _try(scene.render, "use_compositing", True)
    return ng
