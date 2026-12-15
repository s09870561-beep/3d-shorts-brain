import bpy
from mathutils import Vector
D=bpy.data; sc=bpy.context.scene
exec(open(r"D:\3d shorts\meteor\scripts\m12_kids.py").read())
def zmax(name):
    dg=bpy.context.evaluated_depsgraph_get(); out={}
    for o in [o for o in D.objects[name].children_recursive if o.type=='MESH']:
        e=o.evaluated_get(dg); m=e.to_mesh(); z=[(e.matrix_world@v.co).z for v in m.vertices]; out[o.name[len(name)+1:]]=(round(min(z),2),round(max(z),2)); e.to_mesh_clear()
    return out
import math, random, time
def quick(fr, path, pct=50, spp=12, mb=False):
    r=sc.render; keep=(r.resolution_percentage, sc.eevee.taa_render_samples, r.use_motion_blur)
    r.resolution_percentage=pct; sc.eevee.taa_render_samples=spp; r.use_motion_blur=mb
    sc.camera=D.objects['CAM_Main']; sc.frame_set(fr); r.filepath=path; t=time.time()
    try: bpy.ops.render.render(write_still=True)
    finally: r.resolution_percentage, sc.eevee.taa_render_samples, r.use_motion_blur = keep
    print('render', fr, round(time.time()-t,1),'s')
