"""CAM_RIG_MASTER + CAM_Main, still poses (orbit spec), screen projection + 9:16 safe-zone check."""
import bpy, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import dm_common as C

HERE = os.path.dirname(os.path.abspath(__file__))
# pose = target xyz, yaw (deg, 0 = looking +Y from the front), pitch (deg down), distance, lens mm
POSES = {
    "river":    dict(t=(3.6, 4.0, 0.0), yaw=-62, pitch=31, dist=22.0, lens=32),
    "clay":     dict(t=(0.4, 1.8, -0.4), yaw=40, pitch=36, dist=11.0, lens=32),
    "pressure": dict(t=(-1.7, 1.4, 1.5), yaw=-13, pitch=10, dist=17.5, lens=40),
    "gravity":  dict(t=(5.9, 2.2, 0.30), yaw=-46, pitch=18, dist=9.4, lens=30),
    "payoff":   dict(t=(6.2, 4.4, 0.2), yaw=-64, pitch=30, dist=25.0, lens=32),
}
OVR = os.path.join(HERE, "pose_overrides.json")


def rig():
    r = bpy.data.objects.get("CAM_RIG_MASTER")
    if r is None:
        r = bpy.data.objects.new("CAM_RIG_MASTER", None); r.empty_display_type = "ARROWS"
        C.coll("08_Asset_Anchors").objects.link(r)
    cd = bpy.data.cameras.get("CAM_Main") or bpy.data.cameras.new("CAM_Main")
    cd.sensor_fit = "AUTO"; cd.sensor_width = 36.0; cd.clip_start = 0.1; cd.clip_end = 400
    c = bpy.data.objects.get("CAM_Main")
    if c is None:
        c = bpy.data.objects.new("CAM_Main", cd); C.coll("08_Asset_Anchors").objects.link(c)
    c.parent = r; c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0)
    bpy.context.scene.camera = c
    return r, c


def pose_spec(name):
    p = dict(POSES[name])
    if os.path.exists(OVR):
        p.update(json.load(open(OVR)).get(name, {}))
    return p


def set_pose(name):
    p = pose_spec(name); r, c = rig()
    t = Vector(p["t"]); yaw, pitch = math.radians(p["yaw"]), math.radians(p["pitch"])
    d = Vector((math.sin(yaw) * math.cos(pitch), math.cos(yaw) * math.cos(pitch), -math.sin(pitch)))   # view dir
    r.location = t - d * p["dist"]
    r.rotation_mode = "XYZ"; r.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    c.data.lens = p["lens"]
    bpy.context.view_layer.update()
    return p


def project(points):
    sc = bpy.context.scene; cam = sc.camera
    out = []
    for p in points:
        v = world_to_camera_view(sc, cam, Vector(p)); out.append((v.x, 1 - v.y))      # y from top
    return out


def obj_screen_box(obs):
    pts = []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in obs:
        pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    s = project(pts)
    return (min(p[0] for p in s), max(p[0] for p in s), min(p[1] for p in s), max(p[1] for p in s))


def in_zone(box):
    return box[2] >= 0.15 - 1e-3 and box[3] <= 0.75 + 1e-3 and box[0] >= 0.0 and box[1] <= 1.0
