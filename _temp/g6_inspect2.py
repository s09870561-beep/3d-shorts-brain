import bpy
from mathutils import Vector
sc=bpy.context.scene; sc.frame_set(1850); dg=bpy.context.evaluated_depsgraph_get()
def bb(o):
    oe=o.evaluated_get(dg); ps=[oe.matrix_world @ Vector(c) for c in oe.bound_box]
    return tuple(round(min(p[i] for p in ps),3) for i in range(3)), tuple(round(max(p[i] for p in ps),3) for i in range(3))
sh=list(bpy.data.collections["P_House_Shingles_Detach"].objects)
for o in sh[:3]: print("I|",o.name,o.type,o.parent and o.parent.name,tuple(round(v,3) for v in o.location),tuple(round(v,3) for v in o.rotation_euler),tuple(round(v,3) for v in o.dimensions),bb(o),o.data.name,len(o.data.vertices),[m.name for m in o.data.materials])
print("I| shingle mesh users", sh[0].data.users, "n", len(sh))
print("I| roof sides", sorted(set(round(o.location.y,1) for o in sh)))
for n in ("Radon_Pipe_Exterior","Radon_Vent_Cap","FX_Radon_Puff","FX_Radon_Haze","Water_Groundwater","HOUSE_DROP"):
    o=bpy.data.objects.get(n); print("I|",n, o and (o.type, bb(o), o.parent and o.parent.name))
print("I| P_Radon", [o.name for o in bpy.data.collections["P_Radon"].objects])
e=sc.eevee
for a in ("volumetric_tile_size","volumetric_samples","volumetric_start","volumetric_end","volumetric_light_clamp","use_volumetric_shadows","volumetric_shadow_samples","volumetric_ray_depth"):
    print("I| eevee",a,getattr(e,a,None))
for o in bpy.data.objects:
    if "water" in o.name.lower() or "strata" in o.name.lower(): print("I| obj",o.name,bb(o))
m=bpy.data.materials["Mat_Soil_Strata"]
print("I| strata nodes",[ (n.type,n.name) for n in m.node_tree.nodes if n.type in ("VALTORGB","MAP_RANGE","TEX_COORD","SEPXYZ","SEPARATE_XYZ")])
gm=bpy.data.materials["Mat_Lawn_PH"]; print("I| lawn", [(n.type, n.name) for n in gm.node_tree.nodes])
