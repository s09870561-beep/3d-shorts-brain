import bpy, ctypes, ctypes.wintypes as W
class PMC(ctypes.Structure):
    _fields_=[("cb",W.DWORD),("a",W.DWORD),("b",ctypes.c_size_t),("c",ctypes.c_size_t),("d",ctypes.c_size_t),("e",ctypes.c_size_t),("f",ctypes.c_size_t),("g",ctypes.c_size_t),("PagefileUsage",ctypes.c_size_t),("h",ctypes.c_size_t)]
ctypes.windll.kernel32.GetCurrentProcess.restype = W.HANDLE
ctypes.windll.psapi.GetProcessMemoryInfo.argtypes = [W.HANDLE, ctypes.c_void_p, W.DWORD]
def mem():
    p=PMC(); p.cb=ctypes.sizeof(p); ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.windll.kernel32.GetCurrentProcess(), ctypes.byref(p), p.cb); return p.PagefileUsage/2**20
m0=mem(); n=0
for im in bpy.data.images:
    if im.source=='FILE' and im.users:
        _=im.pixels[0]; n+=1
print(f"IMGMEM {n} images decoded: +{mem()-m0:.0f} MiB")
