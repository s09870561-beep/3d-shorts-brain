import bpy
from mathutils import Vector
sc=bpy.context.scene; w=sc.world
print("I| world nodes",[(n.type,n.name) for n in w.node_tree.nodes])
out=next(n for n in w.node_tree.nodes if n.type=="OUTPUT_WORLD"); print("I| world vol linked", out.inputs["Volume"].is_linked)
print("I| comp", [n.bl_idname for n in sc.compositing_node_group.nodes] if sc.compositing_node_group else None)
for n in ("Ground_Far","Lawn_Top","BG_Treeline_Near","BG_Hills_Far"):
    o=bpy.data.objects[n]; print("I|",n,o.data.materials[0].name, len(o.data.vertices), tuple(o.location), "vis_cam",o.visible_camera, [c.name for c in o.users_collection])
sc.frame_set(1800); cam=sc.camera; print("I| cam", tuple(round(v,2) for v in cam.matrix_world.translation), cam.data.lens, cam.data.clip_end)
for o in bpy.data.objects:
    if o.type=="MESH" and o.visible_camera and not o.hide_render:
        ps=[o.matrix_world @ Vector(c) for c in o.bound_box]; y0=min(p.y for p in ps); y1=max(p.y for p in ps); z1=max(p.z for p in ps); z0=min(p.z for p in ps)
        if y1>16 and z0 < 1.5 and o.name not in ("Ground_Far",): print("I| far obj", o.name, round(y0,1), round(y1,1), round(z0,2), round(z1,2))
