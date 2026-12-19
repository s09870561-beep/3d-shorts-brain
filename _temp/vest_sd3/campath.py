import bpy, types, json, math
m = types.ModuleType("vest"); m.__dict__["__builtins__"] = __builtins__
exec(compile(open(r"D:\3d shorts\vest\scripts\s_shots.py", encoding="utf8").read(), "s_shots", "exec"), m.__dict__)
out = []
f = 1.0
while f <= 1066.0001:
    try:
        c, nm = m.camera_at(f)
    except Exception as e:
        m.go(f); c, nm = m.camera_at(f)
    q = c.q; d = q @ m.V(0, 0, -1); u = q @ m.V(0, 1, 0)
    out.append(dict(f=f, loc=list(c.loc), d=list(d), u=list(u), lens=c.lens, fd=float(c.fd or 0), nm=nm))
    f += .25
json.dump(out, open(r"D:\3d shorts\_temp\vest_sd3\campath.json", "w"))
print("CAMPATH OK", len(out))
