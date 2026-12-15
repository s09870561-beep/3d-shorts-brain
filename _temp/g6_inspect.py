import bpy
from mathutils import Vector
def bb(o):
    ps=[o.matrix_world @ Vector(c) for c in o.bound_box]
    return tuple(round(min(p[i] for p in ps),2) for i in range(3)), tuple(round(max(p[i] for p in ps),2) for i in range(3))
sc=bpy.context.scene; sc.frame_set(1300)
for n in ("Earth_Cutaway_Block",):
    o=bpy.data.objects[n]; print("I|",n,bb(o),[m.type+":"+m.name for m in o.modifiers], o.data.materials[:] and o.data.materials[0].name)
for o in bpy.data.objects:
    if o.type=="LIGHT": print("I| LIGHT",o.name,o.data.type,tuple(round(v,2) for v in o.matrix_world.translation),round(o.data.energy,2),tuple(round(c,2) for c in o.data.color), o.data.use_temperature and o.data.temperature, o.users_collection[0].name, bool(o.data.animation_data and o.data.animation_data.action))
for o in bpy.data.objects:
    nl=o.name.lower()
    if any(k in nl for k in ("root","tree","hill","lawn","ground","yard","horizon","backdrop","mountain","grass_plane","tar_","backfill","shingle","roof","earth","soil","topsoil","sky")) and not o.name.startswith("Grass_Clump"):
        print("I|",o.name,o.type,o.users_collection[0].name,bb(o), [s.material.name for s in o.material_slots if s.material][:3], "hide_r",o.hide_render)
