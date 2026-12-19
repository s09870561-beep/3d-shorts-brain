import bpy, os
exec(compile(open(r"D:\3d shorts\lucas\scripts\s_load.py", encoding="utf8").read(), "s_load", "exec"))
sh = bpy.app.driver_namespace["sh"]; lc = bpy.app.driver_namespace["lc"]
tr = bpy.data.objects["TRUMAN_ROOT"]; rig = lc.rig_of(tr)
print("RIG", rig.name, "parent", rig.parent.name if rig.parent else None, "root loc", tuple(tr.location), "rig mw", tuple(rig.matrix_world.translation), "rig scale", tuple(rig.matrix_world.to_scale()))
sh.go(960)
throat, face, mp = sh.ceremony(960)
print("FACE", face, "THEAD", sh.twp("Head", 8), "REL", lc._rel.get("TRUMAN_ROOT"))
