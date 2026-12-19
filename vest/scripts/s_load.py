# (Re)load s_shots.py as module "vest" in bpy.app.driver_namespace and register its frame handler.
import bpy, types
m = types.ModuleType("vest"); m.__dict__["__builtins__"] = __builtins__
exec(compile(open(r"D:\\3d shorts\\vest\\scripts\\s_shots.py", encoding="utf8").read(), "s_shots", "exec"), m.__dict__)
bpy.app.driver_namespace["vest"] = m; m.register()
vest = m
