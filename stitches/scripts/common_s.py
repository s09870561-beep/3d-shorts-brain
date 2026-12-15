# Stitches reel: shared helpers. Units: metres. World -Z = gravity = frame-down.
# exec(open(r"D:/3d shorts/stitches/scripts/common_s.py").read())
_t = open("D:/3d shorts/cactus/scripts/common_c.py", encoding="utf-8").read().split("SHOTS = [")[0]
exec(_t)
VD = ROOT + "stitches/"; WS = VD + "scripts/"; N_END = 780
COLLS = ("01_Arm", "02_Wound", "03_Section", "04_Rope", "05_Props", "06_Lights", "07_Camera", "08_Asset_Anchors")
SHOTS = [("S01", 1), ("S02", 61), ("S03", 110), ("S04", 155), ("S05", 256), ("S06", 380), ("S07", 480), ("S08", 535), ("S09", 624), ("S10", 728)]
VO = VD + "stitches_vo_LOCKED.wav"
_setup0 = setup_scene
def setup_scene():
    _setup0(); sc.frame_end = N_END; c_ = rig_cam()[2]; c_.shift_x = c_.shift_y = 0.
def audio_sync():
    se = sc.sequence_editor or sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips): strips.remove(s_)
    strips.new_sound("AUDIO_SYNC", VO, 1, 1); sc.sync_mode = "AUDIO_SYNC"
    for m in list(sc.timeline_markers): sc.timeline_markers.remove(m)
    for n, f in SHOTS: sc.timeline_markers.new(n, frame=f)
def co_of(me):
    c = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", c); return c.reshape(-1, 3)
def still(path, pct=100, spp=64, f=None):
    p0, s0 = r.resolution_percentage, sc.eevee.taa_render_samples
    r.resolution_percentage = pct; sc.eevee.taa_render_samples = spp; r.filepath = path; t = time.time()
    bpy.ops.render.render(write_still=True); r.resolution_percentage = p0; sc.eevee.taa_render_samples = s0
    return round(time.time() - t, 1)
