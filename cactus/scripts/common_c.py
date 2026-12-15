# Cactus reel: shared helpers (adapted from veins/scripts/world/common_w.py). Units: metres.
# exec(open(r"D:/3d shorts/cactus/scripts/common_c.py").read())
exec(open("D:/3d shorts/dragon/scripts/lib.py").read())   # NT, coll, link, mesh, empty, append, ss, aim
ROOT = "D:/3d shorts/"; VD = ROOT + "cactus/"; WS = VD + "scripts/"
sc = bpy.context.scene; r = sc.render
EXPO = -1.0   # scene exposure; the sky strength is compensated (2**-EXPO) so it stays on Zack's cyan
COLLS = ("01_Hand", "02_Slice", "03_Spines", "04_Pork", "05_Props", "06_Lights", "07_Camera", "08_Asset_Anchors")

def lin(hexs):
    """#RRGGBB -> linear RGB tuple"""
    h = hexs.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

def setup_scene():
    try: r.engine = "BLENDER_EEVEE_NEXT"
    except TypeError: r.engine = "BLENDER_EEVEE"
    r.resolution_x = 1080; r.resolution_y = 1920; r.fps = 30; sc.frame_start = 1; sc.frame_end = 894
    r.use_persistent_data = True
    # Khronos PBR Neutral, not AgX: measured 2026-12-09, AgX cannot render Zack's cyan sky
    # (R stays >= 102 even at R=0 input); Khronos hits it within 5/255 and keeps highlight roll-off.
    vs_ = sc.view_settings; sc.display_settings.display_device = "sRGB"
    try: vs_.view_transform = "Khronos PBR Neutral"; vs_.look = "None"
    except TypeError:
        vs_.view_transform = "AgX"; vs_.look = "AgX - Punchy"
    vs_.exposure = EXPO; vs_.gamma = 1.0
    im = r.image_settings
    try: im.media_type = "IMAGE"
    except Exception: pass
    im.file_format = "PNG"; im.color_mode = "RGB"; im.color_management = "FOLLOW_SCENE"; im.compression = 15
    e_ = sc.eevee
    for k, v in dict(use_raytracing=True, ray_tracing_method="SCREEN", use_fast_gi=True, fast_gi_method="GLOBAL_ILLUMINATION",
                     fast_gi_distance=0.3, use_shadows=True, shadow_ray_count=2, shadow_step_count=6, shadow_resolution_scale=1.,
                     light_threshold=.03, taa_render_samples=32, use_volumetric_shadows=False,
                     use_bokeh_jittered=True, bokeh_overblur=5.).items():   # jittered DOF: the fast filter stair-stepped soft edges (arrow test 2026-12-10)
        try: setattr(e_, k, v)
        except Exception as x: print("eevee", k, x)
    rt = e_.ray_tracing_options
    for k, v in dict(resolution_scale="2", screen_trace_quality=.5, screen_trace_thickness=.02, trace_max_roughness=.5, use_denoise=True).items():
        try: setattr(rt, k, v)
        except Exception as x: print("rt", k, x)
    for c in COLLS: coll(c)

def rig_cam():
    RIG = D.objects.get("CAM_RIG_MASTER") or empty("CAM_RIG_MASTER", "07_Camera", s=.05)
    RIG.rotation_mode = "QUATERNION"
    CAM = D.objects.get("Camera")
    if CAM is None or CAM.type != "CAMERA":
        cd = D.cameras.new("Camera"); CAM = D.objects.new("Camera", cd); link(CAM, "07_Camera")
    for c in list(CAM.users_collection):
        if c.name != "07_Camera": c.objects.unlink(CAM)
    if "07_Camera" not in [c.name for c in CAM.users_collection]: link(CAM, "07_Camera")
    CAM.parent = RIG; CAM.location = (0, 0, 0); CAM.rotation_euler = (0, 0, 0); sc.camera = CAM; cd = CAM.data
    cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36; cd.sensor_width = 20.25; cd.clip_start = .002; cd.clip_end = 50
    return RIG, CAM, cd

def cam(p, t, lens, foc=0., fst=2.8, roll=0.):
    RIG, CAM, cd = rig_cam(); RIG.location = V(p); RIG.rotation_quaternion = aim(p, t, roll); cd.lens = lens
    cd.dof.use_dof = foc > 0; cd.dof.focus_distance = foc or 1; cd.dof.aperture_fstop = fst

def light(nm, kind, loc, e, col_, rad=.2, aim_at=None, shadow=True, spot=None):
    o = D.objects.get(nm)
    if not o:
        l = D.lights.new(nm, kind); o = D.objects.new(nm, l); link(o, "06_Lights")
    o.location = loc; o.data.energy = e; o.data.color = col_; o.data.use_shadow = shadow
    if kind in ("POINT", "SPOT"): o.data.shadow_soft_size = rad
    if kind == "AREA": o.data.size = rad
    if kind == "SUN": o.data.angle = R(rad)
    if spot and kind == "SPOT": o.data.spot_size = R(spot); o.data.spot_blend = 1.
    if aim_at is not None: o.rotation_mode = "QUATERNION"; o.rotation_quaternion = aim(loc, aim_at)
    o.hide_render = e <= 0; return o

def kelvin(k):
    t = k / 100.
    r_ = 1. if t <= 66 else min(1, 1.293 * ((t - 60) ** -.1332))
    g_ = min(1, .39 * math.log(t) - .6318) if t <= 66 else min(1, 1.1299 * ((t - 60) ** -.0755))
    b_ = 1. if t >= 66 else (0. if t <= 19 else min(1, .5432 * math.log(t - 10) - 1.1962))
    m = max(r_, g_, b_); return (r_ / m * .95, g_ / m * .95, b_ / m * .95)

def attrf(me, name, arr, typ="FLOAT", dom="POINT"):
    a = me.attributes.get(name) or me.attributes.new(name, typ, dom)
    a.data.foreach_set("value" if typ in ("FLOAT", "INT") else "vector",
                       np.asarray(arr, dtype=np.float32 if typ != "INT" else np.int32).ravel()); return a

def lerp(a, b, t): return a + (b - a) * t

def keyv(f, *k):
    """piecewise smoothstep keys: (frame, value)..."""
    if f <= k[0][0]: return V(k[0][1]) if isinstance(k[0][1], (tuple, list)) else k[0][1]
    for (a, x), (b, y) in zip(k, k[1:]):
        if f <= b:
            t = ss(f, a, b); return V(x).lerp(V(y), t) if isinstance(x, (tuple, list)) else lerp(x, y, t)
    return V(k[-1][1]) if isinstance(k[-1][1], (tuple, list)) else k[-1][1]

def mat_replace(name):
    m = D.materials.get(name)
    if m: m.name = name + "_old"
    return name

SHOTS = [("S01", 1), ("S02", 99), ("S03", 200), ("S04", 331), ("S05", 431), ("S06", 515), ("S07", 700), ("S08", 834)]
VO = VD + "cactus_vo_LOCKED.wav"

def audio_sync():
    """Locked VO at frame 1 as AUDIO_SYNC, shot markers S01-S08 (SHOT_TABLE_v1)."""
    se = sc.sequence_editor or sc.sequence_editor_create()
    strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips):
        if s_.name == "AUDIO_SYNC": strips.remove(s_)
    snd = strips.new_sound("AUDIO_SYNC", VO, 1, 1)
    sc.sync_mode = "AUDIO_SYNC"
    for m in list(sc.timeline_markers):
        if m.name.startswith("S0"): sc.timeline_markers.remove(m)
    for n, f in SHOTS: sc.timeline_markers.new(n, frame=f)
    return snd
