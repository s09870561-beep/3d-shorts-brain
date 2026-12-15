# plan_v3.py (bg Blender, no render): per-frame screen motion of the camera -> motion-blur moments + whoosh cue curve
# out: D:/3d shorts/veins/render_v3/plan.json  {"cam": [[f, px_disp, ang_speed_deg, dolly_speed_rel], ...], "jobs": [[f, K, variant], ...]}
import bpy, json, math, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
g = {"__name__": "vbg"}
exec(open("D:/3d shorts/veins/scripts/world/bg_init.py", encoding="utf-8").read(), g)
exec(open("D:/3d shorts/veins/scripts/world/v3.py", encoding="utf-8").read(), g)
sc = bpy.context.scene; cam = bpy.data.objects["Camera"]
W, H = 1080, 1920

def cam_at(f, variant=None):
    g["VARIANT"] = variant
    p = g["variant_pose"](f) or g["cam_pose"](f)
    s = g["shake"](f); d = g["drift"](f)
    g["apply_pose"](p, [s[i] + d[i] for i in range(3)])
    bpy.context.view_layer.update()
    return cam.matrix_world.copy(), cam.data.dof.focus_distance

def disp(f, variant=None):
    M0, fd = cam_at(f, variant)
    pts = []
    for u in (-.4, 0, .4):
        for v in (-.4, 0, .4):
            for dd in (fd, fd * 2.5):
                pts.append(M0 @ Vector((u * dd * .6, v * dd, -dd)))
    def proj(ff):
        cam_at(ff, variant)
        return [world_to_camera_view(sc, cam, p) for p in pts]
    a, b = proj(f - .25), proj(f + .25)
    m = max(math.hypot((x.x - y.x) * W, (x.y - y.y) * H) for x, y in zip(a, b))
    Ma, _ = cam_at(f - .5, variant); Mb, _ = cam_at(f + .5, variant)
    ang = math.degrees(Ma.to_quaternion().rotation_difference(Mb.to_quaternion()).angle)
    dl = (Ma.translation - Mb.translation).length / max(fd, 1e-4)
    return m, ang, dl

# object motion the camera measure cannot see (frame ranges -> minimum moments)
OBJ = [((49, 51), 4), ((110, 118), 4), ((152, 160), 5), ((268, 279), 5), ((524, 545), 3), ((549, 566), 3), ((574, 598), 4),
       ((633, 655), 3), ((681, 686), 4), ((740, 758), 3), ((773, 790), 3), ((788, 812), 3), ((879, 891), 3)]
cams, jobs = [], []
for f in range(1, 1077):
    m, ang, dl = disp(f)
    cams.append([f, round(m, 2), round(ang, 4), round(dl, 5)])
    K = 1 if m < 6 else min(8, int(math.ceil(m / 12.)))
    if f in (1013, 1014, 1059, 1060): K = 3                    # camera-space switch: measure is meaningless here
    for (a, b), k in OBJ:
        if a <= f <= b: K = max(K, k)
    jobs.append([f, max(1, K), None])
for f in range(1007, 1014): jobs.append([f, max(1, min(8, int(math.ceil(disp(f, "N")[0] / 12.)))), "N"])
for f in range(1014, 1018): jobs.append([f, max(1, min(8, int(math.ceil(disp(f, "S")[0] / 12.)))), "S"])
for f in range(1060, 1076): jobs.append([f, max(1, min(8, int(math.ceil(disp(f, "N")[0] / 12.)))), "N"])
g["VARIANT"] = None
os.makedirs("D:/3d shorts/veins/render_v3", exist_ok=True)
json.dump({"cam": cams, "jobs": jobs}, open("D:/3d shorts/veins/render_v3/plan.json", "w"))
nK = sum(j[1] for j in jobs); nb = sum(1 for j in jobs if j[1] > 1)
print("PLAN", len(jobs), "jobs", nb, "blurred", nK, "moments")
