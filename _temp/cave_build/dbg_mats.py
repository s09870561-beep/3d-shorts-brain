import bpy
for o in bpy.data.objects:
    if o.name.startswith(("fir_sapling", "stone_01", "dead_tree")) and o.type == "MESH":
        print("M", o.name, [m.name for m in o.data.materials if m])
