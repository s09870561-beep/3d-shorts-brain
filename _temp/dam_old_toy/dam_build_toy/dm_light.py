"""World (bright day sky -> legible golden-blue twilight via scene['twi']), sun rig, LOCKED render settings, compositor."""
import bpy, math, os
from mathutils import Vector
import dm_common as C
from dm_common import NB, kelvin
from dm_mats import lin_raw

DAY = dict(key=4.6, key_k=5600, key_dir=(0.32, 0.68, -0.66), fill=0.75, fill_k=9000, env=1.05, exposure=0.0)
TWI = dict(key=2.6, key_k=2700, key_dir=(-0.80, 0.42, -0.42), fill=1.9, fill_k=14000, env=1.25, exposure=0.20)


def world():
    w = bpy.data.worlds.get("W_Valley") or bpy.data.worlds.new("W_Valley")
    bpy.context.scene.world = w; w.use_nodes = True; nt = w.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    g = NB(nt)
    out = g.n("ShaderNodeOutputWorld")
    tc = g.n("ShaderNodeTexCoord")
    tw = g.n("ShaderNodeAttribute"); tw.attribute_type = "VIEW_LAYER"; tw.attribute_name = "twi"
    sep = g.n("ShaderNodeSeparateXYZ"); g.l(tc.outputs["Generated"], sep.inputs[0])
    h = g.maprange(sep.outputs[2], -0.40, 1.0, 0.0, 1.0)          # 0.286 = horizon
    day = g.ramp(h, [(0.0, lin_raw("#C4D9E6")), (0.25, lin_raw("#E2EAEA")), (0.29, lin_raw("#F1ECDD")), (0.36, lin_raw("#CFE2EC")),
                     (0.62, lin_raw("#A6CEEA")), (1.0, lin_raw("#8CBFE4"))])
    twi = g.ramp(h, [(0.0, lin_raw("#4E5B88")), (0.24, lin_raw("#C98B78")), (0.29, lin_raw("#FFC07A")), (0.36, lin_raw("#E9A27C")),
                     (0.48, lin_raw("#A58FB0")), (0.70, lin_raw("#6D82BC")), (1.0, lin_raw("#3B5996"))])
    sky = g.mix(tw.outputs["Fac"], day, twi)
    cam_bg = g.n("ShaderNodeBackground"); cam_bg.inputs[1].default_value = 1.0; g.l(sky, cam_bg.inputs[0])
    # lighting env (non-camera rays): soft uniform sky, cool at twilight
    envc = g.mix(tw.outputs["Fac"], lin_raw("#A9CDEA"), lin_raw("#6E86C8"))
    envs = g.mixf(tw.outputs["Fac"], DAY["env"], TWI["env"])
    light_bg = g.n("ShaderNodeBackground"); g.l(envc, light_bg.inputs[0]); g.l(envs, light_bg.inputs[1])
    lp = g.n("ShaderNodeLightPath"); mx = g.n("ShaderNodeMixShader")
    g.l(lp.outputs["Is Camera Ray"], mx.inputs[0]); g.l(light_bg.outputs[0], mx.inputs[1]); g.l(cam_bg.outputs[0], mx.inputs[2])
    g.l(mx.outputs[0], out.inputs[0])
    try: w.sun_threshold = 1000.0
    except AttributeError: pass
    return w


def light(name, kind, energy, temp, size=1.0, direction=(0, 0, -1), shadow=True, loc=(0, 0, 20)):
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    ld = bpy.data.lights.get(name)
    if ld: bpy.data.lights.remove(ld)
    ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = kelvin(temp)
    if kind == "SUN": ld.angle = math.radians(size)
    ld.use_shadow = shadow
    o = bpy.data.objects.new(name, ld); o.location = loc; C.coll("06_Lights").objects.link(o)
    o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector(direction).normalized().to_track_quat("-Z", "Y")
    return o


def lights():
    light("SUN_Key", "SUN", DAY["key"], DAY["key_k"], 1.6, DAY["key_dir"], True)
    light("SUN_Fill", "SUN", DAY["fill"], DAY["fill_k"], 8.0, (-0.55, -0.30, -0.78), False)


def set_time(twi):
    """0 = crisp day, 1 = golden-blue twilight. Lights interpolate; world reads scene['twi']."""
    sc = bpy.context.scene; sc["twi"] = float(twi)
    lerp = lambda a, b: a + (b - a) * twi
    k = bpy.data.objects["SUN_Key"]; f = bpy.data.objects["SUN_Fill"]
    k.data.energy = lerp(DAY["key"], TWI["key"])
    k.data.color = tuple(lerp(a, b) for a, b in zip(kelvin(DAY["key_k"]), kelvin(TWI["key_k"])))
    d = Vector(DAY["key_dir"]).normalized().lerp(Vector(TWI["key_dir"]).normalized(), twi)
    k.rotation_quaternion = d.normalized().to_track_quat("-Z", "Y")
    f.data.energy = lerp(DAY["fill"], TWI["fill"])
    f.data.color = tuple(lerp(a, b) for a, b in zip(kelvin(DAY["fill_k"]), kelvin(TWI["fill_k"])))
    sc.view_settings.exposure = lerp(DAY["exposure"], TWI["exposure"])


def set_engine(scene):
    for e in ("BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"):
        try:
            scene.render.engine = e; return e
        except TypeError:
            continue


def render_settings(scene, N, raytrace=False):
    r = scene.render; ee = scene.eevee
    eng = set_engine(scene)
    r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
    r.fps, r.fps_base = 30, 1.0
    scene.frame_start, scene.frame_end = 1, N
    ee.taa_render_samples = 24; ee.taa_samples = 8
    ee.use_raytracing = raytrace
    try:
        ee.ray_tracing_options.resolution_scale = "2"
        ee.ray_tracing_options.use_denoise = True
        ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    except (AttributeError, TypeError): pass
    try: ee.shadow_pool_size = "512"
    except (AttributeError, TypeError): pass
    try: ee.use_shadows = True; ee.shadow_ray_count = 1; ee.shadow_step_count = 6
    except (AttributeError, TypeError): pass
    try: ee.use_volumetric_shadows = False
    except AttributeError: pass
    r.use_motion_blur = True; r.motion_blur_shutter = 0.5
    r.use_persistent_data = True
    ee.light_threshold = 0.05
    r.use_overwrite = False; r.use_placeholder = False
    r.filepath = os.path.join(C.DAM, "frames", "frame_####")
    ims = r.image_settings
    try: ims.media_type = "IMAGE"
    except (AttributeError, TypeError): pass
    ims.file_format = "PNG"; ims.color_mode = "RGB"; ims.color_depth = "8"; ims.compression = 15
    try: ims.color_management = "FOLLOW_SCENE"
    except (AttributeError, TypeError): pass
    vs = scene.view_settings; scene.display_settings.display_device = "sRGB"
    vs.view_transform = "AgX"; vs.look = "AgX - Medium High Contrast"; vs.exposure = 0.0; vs.gamma = 1.0
    return eng


def compositor(scene):
    ng = bpy.data.node_groups.get("DAM_Comp") or bpy.data.node_groups.new("DAM_Comp", "CompositorNodeTree")
    for n in list(ng.nodes): ng.nodes.remove(n)
    if not any(i.in_out == "OUTPUT" for i in ng.interface.items_tree):
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    N = ng.nodes; L = ng.links
    def set_menu(sock, opts):
        for o in opts:
            try: sock.default_value = o; return o
            except Exception: pass
    rl = N.new("CompositorNodeRLayers")
    gl = N.new("CompositorNodeGlare")
    set_menu(gl.inputs["Type"], ["Fog Glow", "FOG_GLOW", "Bloom"]); set_menu(gl.inputs["Quality"], ["Medium", "MEDIUM"])
    gl.inputs["Threshold"].default_value = 1.6; gl.inputs["Strength"].default_value = 0.18
    try: gl.inputs["Size"].default_value = 0.5
    except Exception: pass
    ld_ = N.new("CompositorNodeLensdist"); ld_.inputs["Distortion"].default_value = 0.0; ld_.inputs["Dispersion"].default_value = 0.004
    el = N.new("CompositorNodeEllipseMask"); el.inputs["Value"].default_value = 1.0
    try: el.inputs["Size"].default_value = (0.95, 0.97)
    except Exception: pass
    bl = N.new("CompositorNodeBlur")
    try: bl.inputs["Size"].default_value = (220, 220)
    except Exception: pass
    inv = N.new("ShaderNodeMix"); inv.data_type = "RGBA"; inv.blend_type = "MIX"; inv.inputs[0].default_value = 0.11
    inv.inputs[6].default_value = (1, 1, 1, 1)
    vg = N.new("ShaderNodeMix"); vg.data_type = "RGBA"; vg.blend_type = "MULTIPLY"; vg.inputs[0].default_value = 1.0
    cb = N.new("CompositorNodeColorBalance"); set_menu(cb.inputs["Type"], ["Lift/Gamma/Gain", "LIFT_GAMMA_GAIN"])
    for s in cb.inputs:
        if s.type != "RGBA": continue
        if s.name == "Lift": s.default_value = (0.99, 0.995, 1.015, 1)
        if s.name == "Gamma": s.default_value = (1.015, 1.0, 0.985, 1)
    go = N.new("NodeGroupOutput")
    L.new(rl.outputs["Image"], gl.inputs["Image"]); L.new(gl.outputs["Image"], ld_.inputs["Image"])
    L.new(el.outputs["Mask"], bl.inputs["Image"])
    # vignette factor = mix(1, blurred_mask, 0.11): 11 % darkening at the corners only
    L.new(bl.outputs["Image"], inv.inputs[7])
    L.new(ld_.outputs["Image"], vg.inputs[6]); L.new(inv.outputs[2], vg.inputs[7])
    L.new(vg.outputs[2], cb.inputs["Image"]); L.new(cb.outputs["Image"], go.inputs[0])
    scene.compositing_node_group = ng
    try: scene.render.use_compositing = True
    except Exception: pass
    return ng
