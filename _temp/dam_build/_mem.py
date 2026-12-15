import bpy, sys, os, ctypes, ctypes.wintypes as W
sys.path.insert(0, "D:/3d shorts/_temp/dam_build")
class PMC(ctypes.Structure):
    _fields_=[("cb",W.DWORD),("PageFaultCount",W.DWORD),("PeakWorkingSetSize",ctypes.c_size_t),("WorkingSetSize",ctypes.c_size_t),("QuotaPeakPagedPoolUsage",ctypes.c_size_t),("QuotaPagedPoolUsage",ctypes.c_size_t),("QuotaPeakNonPagedPoolUsage",ctypes.c_size_t),("QuotaNonPagedPoolUsage",ctypes.c_size_t),("PagefileUsage",ctypes.c_size_t),("PeakPagefileUsage",ctypes.c_size_t)]
ctypes.windll.kernel32.GetCurrentProcess.restype = W.HANDLE
ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [W.HANDLE, ctypes.c_void_p, W.DWORD]
def mem(tag):
    p=PMC(); p.cb=ctypes.sizeof(p); ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(p), p.cb)
    print(f"MEM {tag:12s} commit {p.PagefileUsage/2**20:7.0f} MiB peak {p.PeakPagefileUsage/2**20:7.0f}", flush=True)
mem("loaded")
import dm_states as ST, dm_cam as CM
sc=bpy.context.scene; ST.apply("river_valley", flow=1.3); CM.set_pose("river_valley")
dg=bpy.context.evaluated_depsgraph_get(); dg.update(); mem("depsgraph")
for im in bpy.data.images:
    if im.users: im.pixels[0] if False else im.size[0]
sc.render.resolution_percentage=25; sc.eevee.taa_render_samples=1
sc.render.filepath="D:/3d shorts/_temp/dam_build/prev/probe/mem.png"
bpy.ops.render.render(write_still=True); mem("rendered")
