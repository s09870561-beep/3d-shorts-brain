exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, math, random
from mathutils import Vector
random.seed(57)
sc = bpy.context.scene
O = bpy.data.objects
CAMC = coll("CameraRig")
for n in ("CamRig", "CamTarget"):
    if n in O:
        bpy.data.objects.remove(O[n], do_unlink=True)
rig = bpy.data.objects.new("CamRig", None); CAMC.objects.link(rig)
tgt = bpy.data.objects.new("CamTarget", None); CAMC.objects.link(tgt); tgt.empty_display_size = 0.5
cam = O["Cam"]; cam.animation_data_clear(); cam.data.animation_data_clear()
for c in list(cam.users_collection):
    c.objects.unlink(cam)
CAMC.objects.link(cam)
cam.parent = rig; cam.location = (0, 0, 0); cam.rotation_euler = (0, 0, 0)
cam.constraints.clear()
tr = rig.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
cd = cam.data; cd.sensor_fit = 'AUTO'; cd.clip_end = 400
cd.dof.use_dof = True; cd.dof.focus_object = tgt
sc.camera = cam

# (time, rig, target, lens, roll, fstop)
SH = [
    (0.00,            (45.4, -7.5, 8.9),  (47.8, 9, 8.2),   34, -3, 2.0),   # family window close
    (CUE["y1964"]+1.2,(46.6, -5.0, 8.6),  (47.8, 9, 8.1),   34, -2, 2.0),
    (CUE["wall"]-0.45,(42.0, -9.0, 8.5),  (40.0, 9, 6.5),   30, 0, 2.8),    # start pulling away
    (CUE["wall"]+0.15,(1.6, -9.0, 2.2),   (-2.7, 14.0, 2.6),18, 4, 4.0),    # WALL SLAMS - low, down its length
    (CUE["west"]-0.1, (0.8, -11.0, 2.8),  (-3.5, 14.0, 2.4),18, 0, 4.0),
    (CUE["west"]+0.6, (-24.0, -25.0, 6.0),(-30.0, 6.0, 2.5),24, -2, 4.0),   # whip West
    (CUE["breakin"]-0.1,(-31.0,-21.0, 3.5),(-32.5, 4.0, 1.8),26, 0, 3.2),   # bakery facade
    (CUE["breakin"]+1.8,(-32.0,-18.0, 0.5),(-32.0, 4.0, -1.2),26, 0, 3.2),  # sink: facade + basement
    (CUE["straight"]+0.2,(-30.6,-12.5,-1.4),(-30.6, 1.0, -4.0),30, 1, 2.4), # descend with the shaft
    (CUE["sand"]-0.2, (-29.2, -11.0, -3.6),(-29.4, 1.0, -5.5),30, 0, 2.4),
    (CUE["caves"]+0.4,(-29.0, -10.0, -4.4),(-29.0, 1.0, -5.7),30, -2, 2.4), # cave-in
    (CUE["boards"]-0.4,(-30.4,-8.0, -4.8), (-30.7, 1.0, -5.8),32, 0, 2.0),  # boards pop in
    (CUE["deeper"]+0.1,(-30.2,-9.0, -6.6), (-30.6, 1.0, -7.8),30, 1, 2.2),  # dive
    (CUE["nine"]+0.5, (-27.0, -17.0, -5.0),(-28.6, 1.0, -5.2),22, 0, 4.0),  # 9 m reveal
    (CUE["guards"]-0.3,(-12.0,-36.0, -1.5),(-12.0, 1.0, -3.0),18, 0, 5.6),  # guards above / tunnel below
    (CUE["guards"]+1.1,(-13.0,-34.0, -2.5),(-13.0, 1.0, -4.0),18, 0, 5.6),
    (CUE["crawl"]-0.15,(-28.2, -4.6, -9.0), (-27.6, 1.0, -9.15),28, -1, 1.6),# crawl - tight & dark
    (CUE["dark"]+0.2, (-27.6, -4.0, -9.05),(-27.0, 1.0, -9.2), 30, 1, 1.6),
    (CUE["bucket"]+0.2,(-28.8,-6.2, -8.9), (-29.2, 1.0, -9.25),28, 0, 1.8), # bucket dragged back
    (CUE["months"]-0.2,(-27.0,-13.0,-6.5), (-25.5, 1.0, -8.6), 22, 0, 4.0), # time-lapse begins
    (CUE["death"]-0.3,(4.0, -14.0, -3.0),  (5.5, 1.0, -4.5),   20, 2, 5.6), # under the death strip
    (CUE["boots"]+0.2,(16.0, -14.0, -2.2), (17.0, 1.0, -3.5),  20, -2, 5.6),# guards' boots overhead
    (CUE["east"]-0.6, (33.0, -13.0, -5.0), (35.5, 1.0, -6.0),  22, 0, 4.0),
    (CUE["east"]+0.4, (34.2, -12.0, -0.6), (36.2, 1.0, 0.2),   24, -1, 3.2),# breakthrough
    (CUE["outhouse1"]+0.3,(35.0,-9.5, 1.4),(36.2, 2.0, 1.1),   30, 0, 2.4), # outhouse reveal
    (CUE["night"]+0.1,(33.5, -18.0, 4.5),  (36.0, 2.0, 4.0),   26, 0, 4.0), # 3 OCTOBER 1964
    (CUE["step"]-0.1, (34.4, -11.0, 1.8),  (35.8, 2.0, 1.1),   30, 0, 2.4), # people step in
    (CUE["climb"]+0.2,(36.0, -9.5, -4.2),  (36.2, 1.0, -6.5),  28, 1, 2.4), # dive down the shaft
    (CUE["freedom"]-0.2,(-6.0,-10.5,-8.0), (-8.0, 1.0, -9.2),  22, -3, 2.8),# RACE WEST with the crawlers
    (CUE["f57"]-0.1,  (-27.0,-15.0,-4.0),  (-30.0, 1.0, -3.0), 24, 0, 4.0),
    (CUE["f57"]+0.6,  (-31.0,-24.0, 1.5),  (-31.0, 1.0, 1.8),  26, 0, 5.6), # 57
    (CUE["second"]-0.2,(-30.0,-24.0,2.0),  (-31.0, 1.0, 2.0),  26, 0, 5.6),
    (CUE["second"]+0.35,(29.0,-24.0, 5.0), (34.0, 2.0, 2.0),   24, -5, 4.0),# whip East: ALARM
    (CUE["too"]-0.05, (30.5, -21.0, 4.5),  (34.5, 2.0, 1.8),   24, 4, 4.0),
    (CUE["thats"]-0.2,(31.0, -20.0, 4.2),  (34.5, 2.0, 1.8),   24, 0, 4.0), # silence - hold
    (CUE["tunnel"]+0.2,(-46.0,-22.0, 1.0), (4.0, 4.0, -2.5),   22, 0, 8.0), # 3/4: tunnel recedes diagonally
    (53.8,            (-52.0, -28.0, 4.5), (4.0, 4.0, -1.5),   22, 0, 8.0),
]
for t_, r, g, lens, roll, fs in SH:
    f = F(t_)
    key(rig, "location", f, Vector(r)); key(tgt, "location", f, Vector(g))
    key(cd, "lens", f, lens); key(cam, "rotation_euler", f, math.radians(roll), index=2)
    key(cd.dof, "aperture_fstop", f, fs)
for idb in (rig, tgt, cd, cam):
    for fc in fcurves(idb):
        for k in fc.keyframe_points:
            k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

# impact shakes (local camera offset, decaying)
def shake(t_, amp=0.25, frames=14):
    f0 = F(t_)
    cam.location = (0, 0, 0); cam.keyframe_insert("location", frame=f0 - 1)
    for i in range(1, frames + 1):
        a = amp * (1 - i / frames) ** 2
        cam.location = (random.uniform(-a, a), random.uniform(-a, a), 0); cam.keyframe_insert("location", frame=f0 + i)
    cam.location = (0, 0, 0); cam.keyframe_insert("location", frame=f0 + frames + 1)
for t_, a in ((CUE["wall"] - 0.15, 0.35), (CUE["caves"], 0.12), (CUE["east"], 0.15), (CUE["f57"], 0.25),
              (CUE["second"], 0.2), (CUE["tunnel"], 0.45)):
    shake(t_, a)
sc.render.use_motion_blur = True
try:
    sc.render.motion_blur_shutter = 0.45
except Exception:
    pass
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
print("camera ok", len(SH), "shots")
