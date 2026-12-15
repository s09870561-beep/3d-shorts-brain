"""re-bake ONLY the Gate-3 camera on dam.blend and save (camera keys are fully replaced -> idempotent)."""
import bpy, sys, os, importlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import dm_camrig as CR
CR.build()
bpy.ops.wm.save_mainfile(filepath=bpy.data.filepath); print("CAM SAVED")
