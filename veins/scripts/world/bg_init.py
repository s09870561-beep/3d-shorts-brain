# Veins v2: rebuild the animation namespace inside a fresh Blender (GUI or background) from the saved veins_world.blend.
# g = {"__name__": "vload"}; exec(open(r"D:\3d shorts\veins\scripts\world\bg_init.py").read(), g); g["state"](f)
import bpy, json, io, contextlib
WSD = "D:/3d shorts/veins/scripts/world/"
_ns = bpy.app.driver_namespace
_sc = bpy.context.scene
_rig = bpy.data.objects["ARM_RIG"]; import math as _m
_rig.pose.bones["fore1"].rotation_euler = (0, _m.radians(-30), 0)
bpy.context.view_layer.update()
exec(open(WSD + "nsload.py", encoding="utf-8").read())
_ns.pop("vw_skin_bvh", None)
build_corr()
_ns["vw_cells"] = cells_state()
_ns["vw_corridor"] = None
tq_build()
_ns["vw_hand"] = {k: tuple(v) for k, v in json.loads(_sc["vw_hand_json"]).items()}
_ns["vw_nest"] = {k: (tuple(v) if isinstance(v, list) else v) for k, v in json.loads(_sc["vw_nest_json"]).items()}
for _m_ in ("anim_world", "clot", "outside", "final"):
    exec(open(WSD + _m_ + ".py", encoding="utf-8").read())
clot_setup(); mac_build()
for _o in ("FX_CARD",):
    if not D.objects.get(_o): card_setup()
