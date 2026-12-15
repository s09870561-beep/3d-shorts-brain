"""Camera v3: reframed shots (action in middle third), readable crawl/race, flying time-lapse,
reunion two-shot, finale rush + loop ending on the empty barred window, punch-in zooms."""
exec(open(r"D:\3d shorts\tunnel57\scripts\t57_common.py").read())
import bpy, json
from mathutils import Vector
sc = bpy.context.scene
O = bpy.data.objects
rig, tgt, cam = O["CamRig"], O["CamTarget"], O["Cam"]; cd = cam.data
W = json.load(open(r"D:\3d shorts\audio\vo_words.json", encoding="utf-8"))
def wt(word, after=0.0):
    k = word.lower()
    return next(x["s"] for x in W if x["s"] >= after - 1e-6 and x["w"].lower().strip(".,!?'") == k)
END = F(52.4)                       # trimmed: ends on the loop shot
sc.frame_end = END

def clear_from(idb, path, f0):
    for fc in fcurves(idb):
        if fc.data_path != path: continue
        kp = fc.keyframe_points
        for i in reversed(range(len(kp))):
            if kp[i].co[0] >= f0: kp.remove(kp[i])
        fc.update()
F0 = 98
for idb, p in ((rig, "location"), (tgt, "location"), (cd, "lens"), (cam, "rotation_euler")):
    clear_from(idb, p, F0)
clear_from(cd, "dof.aperture_fstop", F0)

CUTS = set()
def K(f, r, g, lens, fs=4.0, roll=0.0, cut=False):
    f = int(f)
    if cut:      # hold previous value on f-1, jump on f
        for idb, path in ((rig, "location"), (tgt, "location"), (cd, "lens")):
            for fc in fcurves(idb):
                if fc.data_path == path:
                    v = fc.evaluate(f - 1); fc.keyframe_points.insert(f - 1, v).interpolation = 'CONSTANT'
        CUTS.add(f - 1)
    rig.location = r; rig.keyframe_insert("location", frame=f)
    tgt.location = g; tgt.keyframe_insert("location", frame=f)
    cd.lens = lens; cd.keyframe_insert("lens", frame=f)
    cd.dof.aperture_fstop = fs; cd.dof.keyframe_insert("aperture_fstop", frame=f)
    cam.rotation_euler[2] = math.radians(roll); cam.keyframe_insert("rotation_euler", index=2, frame=f)

import math
# --- hook whip (lands as a motion-blurred pan, not on a blank wall)
K(98, (45.0, -6.0, 8.4), (40.0, 9.0, 4.0), 34)
K(105, (42.0, -8.0, 6.0), (25.0, 9.0, 1.0), 24)
K(109, (42.0, -8.0, 6.0), (25.0, 9.0, 1.0), 24)
# --- WALL SLAM: low, close, towering
K(110, (-0.6, -4.8, 1.0), (-2.75, 9.0, 3.4), 16, 5.6, 3, cut=True)
K(C("west", -0.1), (-0.2, -5.8, 1.4), (-3.0, 9.0, 3.0), 17, 5.6, 0)
# --- whip west to the bakery
K(C("west", 0.6), (-24.0, -14.0, 3.5), (-31.0, 3.0, 1.5), 22, 5.6, -2)
K(C("breakin", -0.1), (-31.5, -9.0, 2.2), (-32.0, 3.0, 0.4), 26, 5.6, 0)
K(C("breakin", 1.8), (-32.0, -8.0, -0.6), (-32.0, 3.0, -1.6), 26, 4.0, 0)
# --- dig straight down
K(C("straight", 0.2), (-30.4, -5.6, -3.6), (-30.4, 1.0, -4.5), 30, 4.0, 1)
K(C("sand", -0.2), (-29.2, -6.4, -4.4), (-28.8, 1.0, -5.0), 28, 4.0, 0)
K(C("caves", 0.4), (-28.9, -6.2, -4.9), (-29.0, 1.0, -5.6), 28, 4.0, -2)
K(C("boards", -0.4), (-30.5, -5.2, -4.9), (-30.7, 1.0, -5.8), 30, 4.0, 0)
K(C("deeper", 0.1), (-30.4, -5.6, -6.8), (-30.6, 1.0, -7.9), 28, 4.0, 1)
# --- 9 m column reveal
K(C("nine", 0.5), (-29.2, -7.8, -4.6), (-29.6, 1.0, -4.8), 22, 5.6, 0)
K(C("guards", -0.5), (-29.0, -8.2, -4.4), (-29.5, 1.0, -4.6), 22, 5.6, 0)
# --- guards above: on the guard, then tilt straight down 9 m
K(C("guards", -0.3), (5.2, -7.0, 1.0), (6.0, 1.0, 1.0), 26, 4.0, 0, cut=True)
K(C("crawl", -0.75), (5.8, -8.6, -1.0), (6.3, 1.0, -2.8), 24, 5.6, 0)
# --- crawl (sharp, readable)
K(643, (-28.0, -6.6, -8.7), (-27.6, 1.0, -9.2), 30, 4.0, 0, cut=True)
K(C("dark", 0.2), (-27.4, -6.2, -8.8), (-27.0, 1.0, -9.2), 31, 4.0, 1)
K(C("bucket", 0.2), (-28.8, -6.6, -8.7), (-29.1, 1.0, -9.2), 28, 4.0, 0)
# --- time-lapse: fly along the growing tunnel face
tun = O["Cut_Tunnel"]
fcL = next(fc for fc in fcurves(tun) if fc.data_path == "scale" and fc.array_index == 0)
fa, fb = C("months", -0.2), C("east", -0.7)
DG = O["Digger"]; G1 = O["Guard1"]
cA0, cA1 = F(wt("under", 29) - 0.05), F(wt("under", 29) + 0.75)      # death strip cut-in
cB0, cB1 = F(wt("under", 30.5) - 0.05), F(wt("boots") + 0.35)         # boots cut-in
def tun_key(f, cut=False):
    sc.frame_set(f); x = DG.matrix_world.translation.x
    K(f, (x - 1.0, -7.6, -8.0), (x + 0.8, 1.0, -9.0), 26, 5.6, 0, cut=cut)
for f in range(fa, fb + 1, 6):
    if cA0 - 3 <= f <= cA1 + 3 or cB0 - 3 <= f <= cB1 + 3: continue
    tun_key(f)
K(cA0, (9.0, -10.0, 1.4), (10.5, 8.0, 3.0), 20, 5.6, -3, cut=True)
K(cA1 - 1, (9.6, -8.5, 1.2), (10.5, 8.0, 3.2), 22, 5.6, 2)
tun_key(cA1, cut=True)
for f in (cB0, (cB0 + cB1) // 2, cB1 - 1):
    sc.frame_set(f); gx = G1.matrix_world.translation.x
    K(f, (gx + 0.6, -2.6, 0.35), (gx + 0.9, 1.6, 0.45), 24, 4.0, 0, cut=(f == cB0))
tun_key(cB1, cut=True)
# --- breakthrough + outhouse
K(C("east", 0.4), (35.2, -9.0, 0.4), (36.2, 1.5, 0.0), 26, 4.0, -1)
K(C("outhouse1", 0.3), (35.0, -7.6, 1.4), (36.2, 2.0, 1.1), 30, 4.0, 0)
# --- night establishing (date shown as overlay)
K(C("night", 0.1), (34.0, -15.0, 3.6), (36.0, 2.0, 3.0), 26, 5.6, 0)
K(C("step", -0.1), (34.4, -10.5, 1.8), (35.8, 2.0, 1.1), 30, 4.0, 0)
K(C("climb", 0.2), (36.0, -9.0, -4.2), (36.2, 1.0, -6.5), 28, 4.0, 1)
# --- race west: wider + calmer tracking on Escapee4
E4 = O["Escapee4"]; f0r, f1r = C("climb", 0.75), C("f57", -0.15)
for f in range(f0r, f1r + 1, 4):
    sc.frame_set(f); x = E4.matrix_world.translation.x
    K(f, (x + 3.0, -8.6, -8.2), (x - 1.0, 1.0, -9.2), 26, 4.0, -2)
# --- REUNION two-shot in the bakery basement
K(C("f57", -0.1), (-32.2, -4.4, -2.45), (-33.0, 1.0, -2.55), 38, 2.8, 0, cut=True)
K(C("second", -0.15), (-32.6, -3.7, -2.45), (-33.0, 1.0, -2.5), 44, 2.4, 0)
# --- alarm (searchlight beam removed)
K(C("second", 0.0), (31.0, -16.0, 3.2), (34.0, 2.0, 1.6), 26, 5.6, -4, cut=True)
K(C("too", -0.05), (31.8, -14.0, 2.8), (34.4, 2.0, 1.4), 27, 5.6, 3)
K(C("thats", -0.2), (32.0, -13.6, 2.7), (34.4, 2.0, 1.4), 27, 5.6, 0)
# --- FINALE: rush along the glowing tunnel East -> West to the family
K(1471, (34.5, -10.0, -7.8), (33.5, 1.0, -8.8), 24, 5.6, 0, cut=True)
K(F(50.55), (-30.0, -10.0, -5.6), (-31.0, 1.0, -5.4), 24, 5.6, 0)
K(F(51.1), (-31.2, -7.6, -3.4), (-32.6, 1.0, -3.0), 28, 4.0, 0)
# --- LOOP: hard cut to the opening composition, window now empty behind the bars
K(F(51.15), (46.6, -5.2, 8.7), (47.8, 9.0, 8.3), 40, 2.0, -3, cut=True)
K(END, (46.75, -4.8, 8.68), (47.8, 9.0, 8.3), 41, 2.0, -3)

for idb in (rig, tgt, cd, cam):
    for fc in fcurves(idb):
        if fc.data_path not in ("location", "lens", "rotation_euler", "dof.aperture_fstop"): continue
        if idb is cam and fc.data_path == "location": continue
        for k in fc.keyframe_points:
            if k.co[0] < F0: continue
            k.interpolation = 'CONSTANT' if int(round(k.co[0])) in CUTS else 'BEZIER'
            k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
        fc.update()

# --- punch-in zooms on key words (sensor step = 1.15x zoom, released at the next shot key)
cd.animation_data  # ensure
clear_from(cd, "sensor_width", 0)
cd.sensor_width = 36.0; cd.keyframe_insert("sensor_width", frame=1)
PUNCH = [wt("bernauer"), wt("straight"), wt("but", 11), wt("brace"), wt("wooden"), wt("deep", 18.5), wt("in", 23),
         wt("every", 24), wt("for", 26.5), wt("under", 29), wt("under", 30.5), wt("inside", 33.9), wt("october"),
         wt("people", 38), wt("climb"), wt("but", 46.3)]
shot_keys = sorted({int(round(k.co[0])) for fc in fcurves(rig) if fc.data_path == "location" for k in fc.keyframe_points})
for t_ in PUNCH:
    f = F(t_)
    nxt = next((s for s in shot_keys if s > f + 18), f + 40)
    rel = min(nxt, f + 45)
    for ff, v in ((f - 1, 36.0), (f, 31.3), (rel - 1, 31.3), (rel, 36.0)):
        cd.sensor_width = v; cd.keyframe_insert("sensor_width", frame=ff)
for fc in fcurves(cd):
    if fc.data_path == "sensor_width":
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
sc.render.motion_blur_shutter = 0.25           # less smear on fast tracking
sc.frame_set(1)
bpy.ops.wm.save_mainfile()
print("camera v3 ok; end frame", END, "cuts", sorted(CUTS))
