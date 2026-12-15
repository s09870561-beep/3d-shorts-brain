import os
exec(open("D:/3d shorts/stitches/scripts/common_s.py").read()); __name__ = "lib"; exec(open(WS + "rig_s.py").read()); exec(open(WS + "wound.py").read()); exec(open(WS + "look_v4.py").read())
setup_scene(); look_v4(); print(still(os.environ["OUT"], int(os.environ.get("PCT", "50")), int(os.environ.get("SPP", "24"))), "s")
if os.environ.get("SAVE"): D.orphans_purge(do_recursive=True); bpy.ops.wm.save_mainfile()
