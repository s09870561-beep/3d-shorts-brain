import bpy, os
for s in ("s_load.py",):
    exec(compile(open(os.path.join(r"D:\3d shorts\lucas\scripts", s), encoding="utf8").read(), s, "exec"))
sh = bpy.app.driver_namespace["sh"]
for f in (900, 930, 960, 1000, 1045):
    sh.go(f)
    r = bpy.data.objects["CAM_RIG_MASTER"]; from mathutils import Vector as V
    d = r.rotation_quaternion @ V((0, 0, -1))
    print("F", f, [round(v, 2) for v in r.location], "dir", [round(v, 2) for v in d], "lens", round(bpy.data.objects["CAM"].data.lens, 1),
          "jack", [round(v, 2) for v in bpy.data.objects["JACK_ROOT"].location], "tru", [round(v, 2) for v in bpy.data.objects["TRUMAN_ROOT"].location])
