# Load char_lib (+ s_shots when present) as modules into bpy.app.driver_namespace (each MCP call has its own namespace).
import bpy, types, os
H = r"D:\3d shorts\lucas\scripts"
def load(name, file):
    m = types.ModuleType(name); m.__file__ = os.path.join(H, file)
    exec(compile(open(m.__file__, encoding="utf8").read(), m.__file__, "exec"), m.__dict__)
    bpy.app.driver_namespace[name] = m; return m
lc = load("lc", "char_lib.py")
if os.path.exists(os.path.join(H, "s_shots.py")):
    import sys; sys.modules["lc"] = lc
    load("sh", "s_shots.py")
print("loaded")
