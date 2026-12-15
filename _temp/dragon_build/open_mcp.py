import bpy
def _go():
    try:
        srv = getattr(bpy.types, "blendermcp_server", None)
        if not (srv and getattr(srv, "running", False)):
            print("MCP start:", bpy.ops.blendermcp.start_server())
    except Exception as e:
        print("MCP start failed:", e)
    return None
bpy.app.timers.register(_go, first_interval=3.0)
