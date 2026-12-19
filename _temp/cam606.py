import bpy, math, os
for s_ in ("s_load.py", "h_handler.py"):
    exec(compile(open(os.path.join(r"D:\3d shorts\lucas\scripts", s_), encoding="utf8").read(), s_, "exec"))
sc = bpy.context.scene; c = bpy.data.objects["CAM"]; sc.camera = c
for f in range(598, 634):
    for sub in (0.0, .25, .5):
        sc.frame_set(f, subframe=sub)
        m = c.matrix_world
        bad = any(math.isnan(v) or math.isinf(v) for row in m for v in row)
        d = -m.col[2].xyz; u = m.col[1].xyz
        print("CAM", f, sub, "NAN" if bad else "", tuple(round(v, 3) for v in d), tuple(round(v, 2) for v in u), round(m.to_3x3().determinant(), 3), round(c.data.lens, 1))
