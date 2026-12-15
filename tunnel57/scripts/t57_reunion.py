"""Reunion payoff: family escapes first, digger waits in the bakery basement, hug on '57 of them'.
Window is empty from the escape night on (used by the loop ending)."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_mocap_drive.py").read().split("def climb")[0])
import bpy, math
O = bpy.data.objects
STAND, PRONE, FLOOR_T, BASE = 0.98, 0.22, -9.68, -3.38

def set_path(root, pts, scale=1.0):
    root.animation_data_clear()
    for f, loc, rot in pts:
        root.location = loc; root.keyframe_insert("location", frame=f)
        root.rotation_euler = [math.radians(a) for a in rot]; root.keyframe_insert("rotation_euler", frame=f)
    for fc in fcurves(root):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'

HUG = C("f57", -0.25)          # hug starts just before "57"
END = F(53.8) + 2
# ---------------- digger: after the outhouse he waits in the West basement
dg = O["Digger"]
for fc in fcurves(dg):
    kp = fc.keyframe_points
    for i in reversed(range(len(kp))):
        if kp[i].co[0] >= C("outhouse1", 0.4) - 0.5: kp.remove(kp[i])
    fc.update()
DPOS = (-33.2, 1.0, BASE + STAND)
for f, loc, rot in ((C("outhouse1", 0.4), (DPOS[0], DPOS[1], -40), (0, 0, 0)), (C("outhouse1", 0.45), DPOS, (0, 0, 0)), (END, DPOS, (0, 0, 0))):
    dg.location = loc; dg.keyframe_insert("location", frame=f); dg.rotation_euler = [math.radians(a) for a in rot]; dg.keyframe_insert("rotation_euler", frame=f)
for fc in fcurves(dg):
    for k in fc.keyframe_points:
        if k.co[0] >= C("outhouse1", 0.4) - 1: k.interpolation = 'CONSTANT' if k.co[0] < C("outhouse1", 0.45) else 'LINEAR'

# ---------------- family: window -> (inside) -> yard door -> outhouse -> shaft -> crawl west -> up -> into the basement
WIN = [(47.2, 8.86), (47.95, 8.86), (48.7, 8.86)]
GOAL = [(-32.86, 1.0, 180), (-32.3, 2.0, 210), (-32.75, 0.25, 150)]     # father in front of digger, mother & child beside
leave = C("step", -1.6)
for i in range(3):
    root = O[f"Family{i}"]; s = root.scale[0]; hz = 7.05 + 0.98 * s
    g = GOAL[i]; d = i * 5
    sp, fs, fd, fc_, fe = leave + 6 + d, C("step", -0.5) + d, C("step", 0.2) + d, C("step", 0.9) + d, HUG - 42 + d // 2
    set_path(root, [
        (1, (WIN[i][0], WIN[i][1], hz), (0, 0, -90)),
        (leave, (WIN[i][0], WIN[i][1], hz), (0, 0, -90)),
        (leave + 1, (31.0, 16.0, -40), (0, 0, 0)),                      # inside the house (hidden)
        (sp - 1, (31.0, 16.0, -40), (0, 0, 0)),
        (sp, (31.0, 13.6, STAND * s), (0, 0, -60)),                     # out of the back door
        (fs, (35.4, 2.2, STAND * s), (0, 0, -60)),
        (fd, (36.25, 0.6, STAND * s), (0, 0, 0)),
        (fc_, (36.25, 0.6, FLOOR_T + STAND * s), (0, 0, 0)),            # down the shaft
        (fc_ + 3, (35.6, 0.55, FLOOR_T + PRONE * s), (0, 90, 180)),
        (fe, (-29.6, 0.55, FLOOR_T + PRONE * s), (0, 90, 180)),         # crawl to the West
        (fe + 5, (-30.7, 0.55, FLOOR_T + STAND * s), (0, 0, 180)),
        (fe + 28, (-30.7, 0.55, BASE + STAND * s), (0, 0, 180)),        # up the ladder
        (HUG - 2, (g[0], g[1], BASE + STAND * s), (0, 0, g[2])),         # run to him
        (END, (g[0], g[1], BASE + STAND * s), (0, 0, g[2])),
    ])
    for fcv in fcurves(root):
        for k in fcv.keyframe_points:
            if leave <= k.co[0] < sp: k.interpolation = 'CONSTANT'
    climb_r = [(fd, fc_ + 2), (fe + 4, fe + 28)]
    r = place(f"Family{i}", climb_r)
    segs = [("Waving", 1, F(2.4), False)] if i == 0 else []
    segs += [("Running", sp, fd, False), ("Climbing Ladder", fd, fc_ + 3, True), ("Crawling", fc_ + 3, fe + 4, False),
             ("Climbing Ladder", fe + 4, fe + 28, False), ("Running", fe + 28, HUG - 2, False)]
    segs += [("HugLow", HUG, C("second", 0.2), False)] if i == 0 else [("Waving", HUG, C("second", 0.2), False)]
    schedule(r, segs)

# ---------------- digger schedule incl. waiting + hug
fA, fB, fC = C("west"), C("breakin", -0.3), C("straight", -0.15)
r = place("Digger", [(C("deeper", -0.2), C("nine", 0.45)), (C("until", 0.1), C("east", 0.05))])
schedule(r, [("Running", fA, fB, False), ("Walking", fB, fB + 9, False), ("Digging", fC, C("caves", -0.3), False),
             ("Terrified", C("caves", -0.25), C("caves", 0.5), False), ("Pick Up Item", C("caves", 0.5), C("deeper", -0.3), False),
             ("Climbing Ladder", C("deeper", -0.2), C("nine", 0.45), True), ("Digging", C("nine", 0.45), C("crawl", -0.5), False),
             ("Crawling", C("crawl", -0.4), C("until", 0.1), False), ("Climbing Ladder", C("until", 0.1), C("east", 0.1), False),
             ("Terrified", C("east", 0.1), C("outhouse1", 0.4), False), ("HugHigh", HUG, C("second", 0.2), False)])
# spade + lantern out of his hands once he is waiting
sp_ = O["rusted_spade_01"]
for p in ("hide_render", "hide_viewport"):
    setattr(sp_, p, True); sp_.keyframe_insert(p, frame=C("outhouse1", 0.4))
set_interp(sp_, 'CONSTANT', path="hide_render"); set_interp(sp_, 'CONSTANT', path="hide_viewport")
bpy.ops.wm.save_mainfile()
print("reunion ok, hug at", HUG)
