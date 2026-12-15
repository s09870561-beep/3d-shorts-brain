# Visual Leap master: run on a FRESH copy of _temp/basement_pre_visual_leap.blend.  args: -- part1,part2,...  (cam,world,props,cozy,speed)
import bpy, sys, os
D = r"D:\3d shorts\_temp"
parts = sys.argv[sys.argv.index("--") + 1].split(",") if "--" in sys.argv else ["cam", "world", "props", "cozy", "speed"]
g = {"__name__": "vl"}
exec(open(os.path.join(D, "vl_common.py"), encoding="utf-8").read(), g)
for p in parts:
    g["log"]("=== part", p)
    exec(open(os.path.join(D, f"vl_{p}.py"), encoding="utf-8").read(), g)
g["apply_interp"]()
bpy.ops.wm.save_mainfile(); g["log"]("SAVED", bpy.data.filepath, "parts", parts)
