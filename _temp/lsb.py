import bpy,sys
with bpy.data.libraries.load(sys.argv[-1]) as (a,b): print('OBJ',a.objects[:80]); print('COL',a.collections)
