import bpy,sys
from mathutils import Vector as V
E=float(sys.argv[sys.argv.index("--")+1]); out=sys.argv[-1]; sc=bpy.context.scene
li=D=bpy.data.lights.new("BOUNCE_S03","SUN"); li.color=(1,.80,.62); li.use_shadow=False; li.angle=.5; li.energy=E; li.specular_factor=.25
o=bpy.data.objects.new("BOUNCE_S03",li); bpy.data.objects["SUN"].users_collection[0].objects.link(o); o.rotation_mode="QUATERNION"; o.rotation_quaternion=V((-.35,.90,-.22)).to_track_quat('-Z','Y')
r=sc.render; r.resolution_percentage=30; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; ng=sc.compositing_node_group.nodes; ng["SHIMRES"].inputs[1].default_value=.3; ng["SHIMERODE"].inputs["Size"].default_value=-4
for f in (198,200,204,212,224,250):
    sc.eevee.motion_blur_steps=8; sc.eevee.taa_render_samples=16; sc.frame_set(f); r.filepath=f"{out}/f_{f:04d}.png"; bpy.ops.render.render(write_still=True)
print("DONE")
