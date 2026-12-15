import bpy, bmesh
from mathutils import Vector
sc = bpy.context.scene
print("IN2| markers", sorted([(m.frame, m.name) for m in sc.timeline_markers]))
w = sc.world.node_tree
for l in w.links: print("IN2| wlink", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
st = w.nodes["StormTint"]; print("IN2| stormtint", st.data_type, st.blend_type, [tuple(round(x,3) for x in i.default_value) for i in st.inputs if i.name in("A","B") and hasattr(i.default_value,"__len__")])
from bpy_extras.anim_utils import action_get_channelbag_for_slot
def keys(idb):
    ad = idb.animation_data
    if not ad or not ad.action: return []
    cb = action_get_channelbag_for_slot(ad.action, ad.action_slot)
    return [(fc.data_path, fc.array_index, [(int(k.co[0]), round(k.co[1],3), k.interpolation) for k in fc.keyframe_points]) for fc in cb.fcurves] if cb else []
for n in ("Mud_Slump_L","Mud_Slump_R"):
    o = bpy.data.objects[n]; me = o.data
    print("IN2|", n, "verts", len(me.vertices), "faces", len(me.polygons), "scale", tuple(o.scale), "rot", tuple(round(r,2) for r in o.rotation_euler))
    xs=[v.co for v in me.vertices]; print("IN2|   local bounds", [round(min(c[i] for c in xs),2) for i in range(3)], [round(max(c[i] for c in xs),2) for i in range(3)])
    for k in keys(o): print("IN2|   key", k)
    if me.shape_keys: print("IN2|   shapekeys", [kb.name for kb in me.shape_keys.key_blocks]); [print("IN2|   skanim", k) for k in keys(me.shape_keys)]
    m = o.material_slots[0].material; p = next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
    print("IN2|   mudmat", [(x.type,x.name) for x in m.node_tree.nodes], "rough", p.inputs["Roughness"].default_value, [l.from_node.name for l in p.inputs["Roughness"].links])
# couch
m = bpy.data.materials["sofa_02"]
for l in m.node_tree.links: print("IN2| sofa link", l.from_node.type, l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
for n in m.node_tree.nodes:
    if n.type=="TEX_IMAGE": print("IN2| sofa img", n.name, n.image.name if n.image else None)
# jars
m = bpy.data.materials["initialShadingGroup"]
for l in m.node_tree.links: print("IN2| jar link", l.from_node.type, l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
p = next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED")
print("IN2| jar bsdf", [(i.name, i.default_value if not hasattr(i.default_value,"__len__") else tuple(round(v,3) for v in i.default_value)) for i in p.inputs if i.name in ("Base Color","Roughness","Metallic","Transmission Weight","Alpha","IOR")])
for n in m.node_tree.nodes:
    if n.type=="TEX_IMAGE": print("IN2| jar img", n.name, n.image.name if n.image else None, n.image.size[:] if n.image else None)
j = bpy.data.objects["PROP_JamJar_01"]; me = j.data
print("IN2| jar mesh", me.name, "users", me.users, "verts", len(me.vertices), "uv", [u.name for u in me.uv_layers], "mats", len(j.material_slots), "scale", tuple(round(s,3) for s in j.scale))
bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
seen=set(); isl=[]
for v in bm.verts:
    if v.index in seen: continue
    st=[v]; seen.add(v.index); comp=[]
    while st:
        x=st.pop(); comp.append(x)
        for e in x.link_edges:
            y=e.other_vert(x)
            if y.index not in seen: seen.add(y.index); st.append(y)
    zs=[c.co.z for c in comp]; rs=[ (c.co.x**2+c.co.y**2)**.5 for c in comp]
    isl.append((len(comp), round(min(zs),3), round(max(zs),3), round(max(rs),3)))
print("IN2| jar islands", sorted(isl, key=lambda t:-t[0])[:12], "n", len(isl))
for n in ("PROP_JamJar_01","PROP_JamJar_06","PROP_JamJar_09"):
    o=bpy.data.objects[n]; print("IN2|", n, [ (int(k[2][0][0]) if k[2] else None, k[0]) for k in keys(o)][:3], keys(o)[:1])
# strata
m = bpy.data.materials["Mat_Soil_Strata"]
for n in m.node_tree.nodes:
    if n.type=="VALTORGB": print("IN2| ramp", n.name, [(round(e.position,3), tuple(round(c,3) for c in e.color)) for e in n.color_ramp.elements])
for l in m.node_tree.links: print("IN2| strata link", l.from_node.name, l.from_socket.name, "->", l.to_node.name, l.to_socket.name)
# grass masters
for o in bpy.data.objects:
    if o.name.startswith("grass_medium_01_"): print("IN2| gm", o.name, o.hide_render, o.hide_viewport, o.data.name, o.data.users, len(o.data.vertices))
print("IN2| clump001 mesh", bpy.data.objects["Grass_Clump_001"].data.name, bpy.data.objects["Grass_Clump_001"].scale[:], bpy.data.objects["Grass_Clump_001"].rotation_euler[:])
for k in keys(bpy.data.objects["Grass_Clump_001"]): print("IN2| clump001 key", k)
# objects in strip near y 0-2.6 above ground outside pit
sc.frame_set(171)
dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type not in ("MESH","CURVE") or o.name.startswith("Grass_Clump") : continue
    if o.hide_render: continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=[min(c[i] for c in bb) for i in range(3)]; mx=[max(c[i] for c in bb) for i in range(3)]
    if mx[1] > -0.1 and mn[1] < 2.6 and mx[2] > 0.0 and mn[2] < 1.0 and (mx[0]>4.0 or mn[0]<-4.0) and (mx[0]-mn[0])<30:
        print("IN2| strip", o.name, [round(v,2) for v in mn], [round(v,2) for v in mx])
# pit interior at 171
for o in bpy.data.objects:
    if o.type!="MESH" or o.hide_render: continue
    bb=[o.matrix_world @ Vector(c) for c in o.bound_box]
    mn=[min(c[i] for c in bb) for i in range(3)]; mx=[max(c[i] for c in bb) for i in range(3)]
    if mx[0]-mn[0]>0.01 and abs((mn[0]+mx[0])/2)<4 and mn[2] < -1.5 and mx[2] < 0.5 and mn[1] < 5 and mx[1]-mn[1]>0.01:
        print("IN2| pit171", o.name, [round(v,2) for v in mn], [round(v,2) for v in mx])
