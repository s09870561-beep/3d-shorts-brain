import bpy
D=bpy.data; g=lambda f:(bpy.ops.wm.open_mainfile(filepath=f),{k:{x.name for x in getattr(D,k)} for k in("objects","meshes","armatures","collections","actions","materials")})[1]
a=g("D:/3d shorts/stitches/stitches_pre_v4.blend"); b=g("D:/3d shorts/stitches/stitches.blend")
for k in a: print("DIFF",k,"lost",sorted(a[k]-b[k]),"new",sorted(b[k]-a[k]))
