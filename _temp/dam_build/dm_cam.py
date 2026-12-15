"""CAM_RIG_MASTER (empty) + CAM_Main child. Gate-2 still poses: rig at camera position aimed at a target."""
import bpy, math
from mathutils import Vector
import dm_common as C

POSES = {   # name: (location, target, lens_mm, fstop, focus_target)   -- Gate 2 fix pass 2026-12-03
    "river_valley":     ((-3.0, -5.5, 7.0), (4.0, 5.5, -0.2), 22.0, 11.0, (1.5, 2.5, -0.1)),     # open valley + sky, river off the cut
    "pressure_cutaway": ((-0.6, -6.2, 2.3), (-0.6, 0.0, 0.9), 40.0, 11.0, (-0.6, -0.05, 1.0)),   # frontal: arrows + thin wall
    "gravity_turbine":  ((6.05, -2.55, 1.80), (3.55, 1.05, 0.72), 32.0, 5.6, (3.95, 0.95, 0.95)),# hero (unchanged)
    "village_payoff":   ((0.6, -2.6, 3.3), (9.6, 8.5, 0.85), 25.0, 11.0, (9.0, 7.6, 0.9)),      # dam -> dynamo -> lines -> village
}


def rig():
    r = bpy.data.objects.get("CAM_RIG_MASTER")
    if r is None:
        r = bpy.data.objects.new("CAM_RIG_MASTER", None); r.empty_display_type = "ARROWS"; C.coll("07_Cameras").objects.link(r)
    cd = bpy.data.cameras.get("CAM_Main") or bpy.data.cameras.new("CAM_Main")
    cd.sensor_fit = "AUTO"; cd.sensor_width = 36.0; cd.clip_start = 0.03; cd.clip_end = 400.0
    cam = bpy.data.objects.get("CAM_Main")
    if cam is None:
        cam = bpy.data.objects.new("CAM_Main", cd); C.coll("07_Cameras").objects.link(cam)
    cam.parent = r; cam.location = (0, 0, 0); cam.rotation_euler = (0, 0, 0)
    bpy.context.scene.camera = cam
    return r, cam


def set_pose(name):
    r, cam = rig()
    loc, tgt, lens, fstop, focus = POSES[name]
    r.location = loc
    r.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    cd = cam.data; cd.lens = lens
    cd.dof.use_dof = True; cd.dof.aperture_fstop = fstop; cd.dof.focus_distance = (Vector(focus) - Vector(loc)).length
    return cam
