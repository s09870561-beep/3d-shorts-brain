"""Measured camera path for the whoosh placement: go(f) every 1/4 frame, read CAM_RIG_MASTER + lens + focus.
blender -b lucas.blend -P scripts/campath.py"""
import bpy, json, os
for s in ("s_load.py",):
    exec(compile(open(os.path.join(r"D:\3d shorts\lucas\scripts", s), encoding="utf8").read(), s, "exec"))
sh = bpy.app.driver_namespace["sh"]
from mathutils import Vector as V
rig = bpy.data.objects["CAM_RIG_MASTER"]; cam = bpy.data.objects["CAM"]
out = []; f = 1.0
while f <= 1062.0001:
    sh.go(f)
    q = rig.rotation_quaternion.copy(); d = q @ V((0, 0, -1)); u = q @ V((0, 1, 0))
    nm = next((fn.__name__ for a, b, fn, st in sh.SHOTS if a <= f < b + 1), "?")
    out.append(dict(f=f, loc=list(rig.location), d=list(d), u=list(u), lens=cam.data.lens,
                    fd=float(cam.data.dof.focus_distance if cam.data.dof.use_dof else 0), nm=nm))
    f += .25
json.dump(out, open(r"D:\3d shorts\lucas\audio\cam_path.json", "w"))
print("CAMPATH OK", len(out))
