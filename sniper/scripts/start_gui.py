import bpy
def go():
    try:
        r=bpy.ops.blendermcp.start_server(); print("MCP",r,flush=True)
    except Exception as e: print("MCP fail",e,flush=True)
    return None
bpy.app.timers.register(go,first_interval=3)
