import bpy, addon_utils

addon_utils.enable("blender_mcp", default_set=True, persistent=True)
bpy.ops.wm.save_userpref()

def _go():
    sc = bpy.context.scene
    for p in ("blendermcp_use_polyhaven", "blendermcp_use_polypizza", "blendermcp_use_sketchfab"):
        if hasattr(sc, p):
            setattr(sc, p, True)
    if hasattr(sc, "blendermcp_auto_start_server"):
        sc.blendermcp_auto_start_server = True
    try:
        bpy.ops.blendermcp.start_server()
    except Exception as e:
        print("start_server:", e)
    return None

bpy.app.timers.register(_go, first_interval=2.0)
