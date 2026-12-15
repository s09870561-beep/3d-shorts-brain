import bpy
from mathutils import Vector
sc = bpy.context.scene; sc.frame_set(2150)
skip = ("Grass_Clump","Stone_InFace","Pebble_","Root_Overhang","Shingle_","FX_Mud_Clod","PROP_JamFill","Rebar","grass_medium")
rows = {}
for o in bpy.data.objects:
    if o.name.startswith(skip): continue
    c = o.users_collection[0].name if o.users_collection else "-"
    if o.type in ("MESH","CURVE","FONT") :
        bb=[o.matrix_world @ Vector(x) for x in o.bound_box]; mn=[min(p[i] for p in bb) for i in range(3)]; mx=[max(p[i] for p in bb) for i in range(3)]
        rows.setdefault(c,[]).append(f"{o.name}[{o.type[0]}] {[round(v,2) for v in mn]}..{[round(v,2) for v in mx]} m={o.active_material.name if o.active_material else None} hr={o.hide_render}")
    else:
        rows.setdefault(c,[]).append(f"{o.name}[{o.type}] at {[round(v,2) for v in o.matrix_world.translation]}")
for c, rs in rows.items():
    print("VL| ==", c, len(rs))
    for r in rs[:40]: print("VL|   ", r)
n = sum(1 for o in bpy.data.objects if o.name.startswith("Shingle_")); print("VL| shingles", n, [o.name for o in bpy.data.objects if o.name.startswith("Shingle_")][:5])
