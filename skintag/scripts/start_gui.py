"""Opens with the Blender window: makes sure the MCP add-on is on and its server runs. usage: blender [file] --python start_gui.py"""
import bpy, addon_utils
if not addon_utils.check("blender_mcp")[1]: addon_utils.enable("blender_mcp")
def go():
    try: bpy.ops.blendermcp.start_server(); print("MCP server start requested")
    except Exception as e: print("MCP start failed:", e)
bpy.app.timers.register(go, first_interval=3.0)
