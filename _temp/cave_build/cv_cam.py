"""CAM_RIG_MASTER: empty at the look-at target; rotation = (-pitch, 0, -yaw); child CAM_Main sits at local (0,-dist,0).
Yaw < 0 puts the camera right of the target looking slightly left (opens the mouth wall's inner face).
POSES are the Gate-2 audit framings. Keyframes are only written by bake_blockout() after the shot table is Approved."""
import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
import cv_common as C

# name: (target xyz, yaw deg, pitch deg, distance m, lens mm)
POSES = {   # solved by pose_solver.py against the 9:16 UI safe zone
    "hook": ((0.371, 0.848, 2.515), 12, 11, 14.106, 33.12),          # v3: 12 % closer
    "arch_drain": ((0.26, 1.5, 0.927), -13, 16, 13.046, 34.63),
    "wall_hearth": ((-0.208, 1.2, 0.97), -15, 10, 14.717, 34.01),
    "thermal_10ft": ((0.241, 1.0, 3.13), -9, 5, 13.225, 36.44),     # v3: cap clears the top 18 %
    "cozy_payoff": ((0.771, 1.034, 0.74), -6, 8, 8.124, 34.02),     # v3: 25 % tighter
}
ZONE = (0.12, 0.74, 0.18, 0.74)      # x0, x1, y0(from top), y1


def rig():
    r = bpy.data.objects.get("CAM_RIG_MASTER")
    if r is None:
        r = bpy.data.objects.new("CAM_RIG_MASTER", None); r.empty_display_type = "ARROWS"; r.empty_display_size = 0.4
        bpy.context.scene.collection.objects.link(r)
    cam = bpy.data.objects.get("CAM_Main")
    if cam is None:
        cd = bpy.data.cameras.new("CAM_Main"); cam = bpy.data.objects.new("CAM_Main", cd)
        bpy.context.scene.collection.objects.link(cam)
    cam.parent = r; cam.matrix_parent_inverse.identity()
    cam.rotation_euler = (math.radians(90), 0, 0)
    cd = cam.data; cd.sensor_fit = "AUTO"; cd.sensor_width = 36.0; cd.clip_start = 0.1; cd.clip_end = 400.0
    cd.dof.use_dof = False; cd.dof.aperture_fstop = 5.6
    bpy.context.scene.camera = cam
    return r, cam


def set_pose(name_or_tuple):
    r, cam = rig()
    t, yaw, pitch, dist, lens = POSES[name_or_tuple] if isinstance(name_or_tuple, str) else name_or_tuple
    r.location = t; r.rotation_euler = (math.radians(-pitch), 0.0, math.radians(-yaw))
    cam.location = (0.0, -dist, 0.0); cam.data.lens = lens
    bpy.context.view_layer.update()
    return r, cam


def project(points, scene=None, cam=None):
    scene = scene or bpy.context.scene; cam = cam or scene.camera
    out = []
    for p in points:
        v = world_to_camera_view(scene, cam, Vector(p))
        out.append((v.x, 1.0 - v.y, v.z))      # x from left, y from TOP
    return out


def obj_screen_box(objs, scene=None):
    dg = bpy.context.evaluated_depsgraph_get(); pts = []
    for o in objs:
        if o is None: continue
        if o.type == "EMPTY" and o.instance_collection:
            off = Vector(o.instance_collection.instance_offset)
            for so in o.instance_collection.all_objects:
                pts += [o.matrix_world @ (so.matrix_world @ Vector(c) - off) for c in so.bound_box]
        else:
            pts += [o.matrix_world @ Vector(c) for c in o.bound_box]
    pr = project(pts, scene)
    xs = [p[0] for p in pr if p[2] > 0]; ys = [p[1] for p in pr if p[2] > 0]
    return (min(xs), max(xs), min(ys), max(ys)) if xs else None


def in_zone(box):
    return box is not None and box[0] >= ZONE[0] and box[1] <= ZONE[1] and box[2] >= ZONE[2] and box[3] <= ZONE[3]
