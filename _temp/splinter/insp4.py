import bpy
from mathutils import Vector
p="D:/3d shorts/assets/human_base_meshes/human_base_meshes_bundle.blend"
with bpy.data.libraries.load(p) as (a,b): b.objects=["GEO-body_male_realistic","Hand  - Realistic"]
sc=bpy.context.scene
for o in list(sc.objects):
    if o.name in("Cube","Light"): bpy.data.objects.remove(o)
for o in b.objects:
    sc.collection.objects.link(o); print(o.name,len(o.data.vertices),o.dimensions[:],[(m.type,getattr(m,"total_levels",0)) for m in o.modifiers],o.location[:])
    for m in o.modifiers:
        if m.type=="MULTIRES": m.levels=m.render_levels=m.total_levels
B,H=b.objects; H.location=(0,0,3); B.location=(0,0,0)
dg=bpy.context.evaluated_depsgraph_get(); me=B.evaluated_get(dg).to_mesh(); vs=[v.co.copy() for v in me.vertices]; tip=max(vs,key=lambda v:v.x); print("tip",tip,len(vs))
sc.render.engine="BLENDER_WORKBENCH"; sc.render.resolution_x=700; sc.render.resolution_y=700; cam=sc.camera; cam.data.type="ORTHO"; cam.data.clip_start=.001; sc.display.shading.show_cavity=True
hv=[v for v in vs if (v-tip).length<.2]; hc=sum(hv,Vector())/len(hv)
for n,d,s,c in(("a",(0,-1,0),.25,hc),("b",(0,1,0),.25,hc),("c",(0,0,1),.25,hc),("d",(0,0,-1),.25,hc),("e",(0,-.3,1),.08,tip)):
    d=Vector(d).normalized(); cam.data.ortho_scale=s; cam.location=c+d; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"D:/3d shorts/_temp/splinter/i_{n}.png"; bpy.ops.render.render(write_still=True)
