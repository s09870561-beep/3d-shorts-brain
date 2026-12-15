import bpy, numpy as np
for n in ("Tree_Yard_01","Tree_Yard_02","Bush_01"):
    o=bpy.data.objects[n]; print("PW|", n, tuple(round(v,2) for v in o.location), tuple(round(v,2) for v in o.scale), len(o.data.vertices), o.data.users)
im = bpy.data.images.get("leafy_grass_Diffuse") or next(i for i in bpy.data.images if "leafy_grass" in i.name and "iff" in i.name)
a = np.empty(im.size[0]*im.size[1]*4, np.float32); im.pixels.foreach_get(a); a=a.reshape(-1,4)[:,:3]
print("PW| lawn tex mean (stored)", a.mean(0), im.colorspace_settings.name)
m = bpy.data.materials["Mat_Lawn_PH"]; lt = m.node_tree.nodes["LawnTint"]; print("PW| lawntint", lt.blend_type, lt.inputs[0].default_value, tuple(lt.inputs[7].default_value), [ (i.name) for i in m.node_tree.nodes["Map Range"].inputs][:3], m.node_tree.nodes["Mapping"].inputs["Scale"].default_value[:])
mf = bpy.data.materials["Mat_Lawn_Far"]; print("PW| far mapping", mf.node_tree.nodes["Mapping"].inputs["Scale"].default_value[:], tuple(mf.node_tree.nodes["LawnTint"].inputs[7].default_value))
for n in ("Mat_BG_Hills_Far","Mat_BG_Treeline_Near"):
    p = next(x for x in bpy.data.materials[n].node_tree.nodes if x.type=="BSDF_PRINCIPLED"); print("PW|", n, tuple(round(v,3) for v in p.inputs["Base Color"].default_value), p.inputs["Emission Strength"].default_value, tuple(p.inputs["Emission Color"].default_value))
for n in ("Mat_FX_Mist_Card_Near","Mat_FX_Mist_Card_Far"):
    nt = bpy.data.materials[n].node_tree; p = next(x for x in nt.nodes if x.type=="BSDF_PRINCIPLED")
    print("PW|", n, tuple(round(v,3) for v in p.inputs["Base Color"].default_value), [(x.name, x.operation if x.type=='MATH' else '', [round(i.default_value,3) for i in x.inputs if hasattr(i,'default_value') and isinstance(i.default_value,float)]) for x in nt.nodes if x.type in ('MATH','MAP_RANGE')])
w = bpy.context.scene.world; print("PW| world sun", [ (p, getattr(w,p)) for p in ("sun_threshold","sun_angle","use_sun_shadow","sun_shadow_maximum_resolution") if hasattr(w,p)])
print("PW| mapping rot", w.node_tree.nodes["Mapping"].inputs["Rotation"].default_value[:])
