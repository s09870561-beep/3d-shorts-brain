import bpy
from mathutils import Vector
p="D:/3d shorts/assets/human_base_meshes/human_base_meshes_bundle.blend"
with bpy.data.libraries.load(p) as (a,b): b.objects=["Hand  - Realistic"]; b.texts=["README"]
print(b.texts[0].as_string()[:1800])
H=b.objects[0]; sc=bpy.context.scene; sc.collection.objects.link(H)
for o in list(sc.objects):
    if o.name in("Cube","Light"): bpy.data.objects.remove(o)
if H.asset_data: print("ASSET",H.asset_data.author,H.asset_data.license,H.asset_data.copyright,H.asset_data.description)
H.location=(0,0,0); H.modifiers[0].levels=H.modifiers[0].render_levels=1; print("rot",H.rotation_euler[:],H.scale[:])
sc.render.engine="BLENDER_WORKBENCH"; sc.render.resolution_x=600; sc.render.resolution_y=800; cam=sc.camera; cam.data.type="ORTHO"; cam.data.ortho_scale=.3; cam.data.clip_start=.001
sc.display.shading.show_cavity=True
hc=sum((Vector(x) for x in H.bound_box),Vector())/8
for n,d in(("f",(0,-1,0)),("b",(0,1,0)),("s",(1,0,0)),("t",(.3,-.6,-.7))):
    d=Vector(d).normalized(); cam.location=hc+d; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"D:/3d shorts/_temp/splinter/i_{n}.png"; bpy.ops.render.render(write_still=True)
