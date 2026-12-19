"""Load s_shots as module 'snow' into bpy.app.driver_namespace and drive it from frame_change_pre.
Run in the GUI (via MCP) or at the start of a background render script.
"""
import bpy, sys, importlib, types
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')

src = open(r'D:/3d shorts/snowsniper/scripts/s_shots.py', encoding='utf-8').read()
mod = types.ModuleType('snow')
mod.__file__ = r'D:/3d shorts/snowsniper/scripts/s_shots.py'
exec(compile(src, mod.__file__, 'exec'), mod.__dict__)
sys.modules['snow'] = mod
bpy.app.driver_namespace['snow'] = mod

for h in list(bpy.app.handlers.frame_change_pre):
    if getattr(h, '__name__', '') == 'snow_handler':
        bpy.app.handlers.frame_change_pre.remove(h)


def snow_handler(scene, depsgraph=None):
    m = bpy.app.driver_namespace.get('snow')
    if m:
        m.go(scene.frame_current + scene.frame_subframe)


bpy.app.handlers.frame_change_pre.append(snow_handler)
print('snow loaded', len(mod.SHOTS), 'shots')
