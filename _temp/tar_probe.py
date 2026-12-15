import bpy
for n in ("Tar_Coat_L", "Tar_Coat_R", "Tar_Coat_Back"):
    o = bpy.data.objects[n]; print("TP|", n, tuple(round(v, 3) for v in o.scale), tuple(round(v, 2) for v in o.dimensions))
