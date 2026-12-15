import bpy,math
from mathutils import Vector
bpy.ops.wm.stl_import(filepath="D:/3d shorts/assets/tweezers_nih/Tweezers_V8.stl")
T=bpy.data.objects[-1]
p="D:/3d shorts/assets/human_base_meshes/human_base_meshes_bundle.blend"
with bpy.data.libraries.load(p) as (a,b): b.objects=["Hand  - Realistic"]; b.texts=["License"]
print(b.texts[0].as_string()[:600])
H=b.objects[0]; sc=bpy.context.scene; sc.collection.objects.link(H)
for o in list(sc.objects): 
    if o.name in("Cube","Light"): bpy.data.objects.remove(o)
T=[o for o in sc.objects if o.type=="MESH" and o!=H][0]
print("T",T.dimensions[:],len(T.data.vertices)); print("H",H.location[:],[ (round(min(v.co[i] for v in H.data.vertices),3),round(max(v.co[i] for v in H.data.vertices),3)) for i in range(3)], H.data.attributes.keys(),H.vertex_groups.keys(),H.data.uv_layers.keys())
T.scale=[.11/max(T.dimensions)]*3; T.location=(.2,0,.1); H.location=(0,0,0)
H.modifiers[0].levels=H.modifiers[0].render_levels=1
sc.render.engine="BLENDER_WORKBENCH"; sc.render.resolution_x=700; sc.render.resolution_y=700; cam=sc.camera; cam.data.type="ORTHO"; cam.data.ortho_scale=.45; cam.data.clip_start=.001
sc.display.shading.light="STUDIO"; sc.display.shading.show_cavity=True
for n,d in(("f",(0,-1,0)),("b",(0,1,0)),("s",(1,0,0)),("t",(.3,-.6,-.7))):
    d=Vector(d).normalized(); c=Vector((.08,0,.1)) ; bb=[H.matrix_world@Vector(x) for x in H.bound_box]; hc=sum(bb,Vector())/8; T.location=hc+Vector((.12,0,0)); c=hc+Vector((.04,0,0)); cam.location=c+d; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"D:/3d shorts/_temp/splinter/i_{n}.png"; bpy.ops.render.render(write_still=True)
