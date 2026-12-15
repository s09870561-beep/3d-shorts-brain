import bpy, sys
for p in sys.argv[sys.argv.index("--")+1:]:
    with bpy.data.libraries.load(p) as (src, _):
        print(p.split("\\")[-1].split("/")[-1], "| objs:", ", ".join(src.objects[:40]), "| colls:", ", ".join(src.collections[:20]))
