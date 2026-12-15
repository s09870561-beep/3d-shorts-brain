import bpy,numpy as np
from mathutils import Vector as V
sc=bpy.context.scene; T=bpy.data.objects["TERRAIN"]; print("P verts",len(T.data.vertices),"mods",[m.type for m in T.modifiers],"dim",tuple(T.dimensions),"scale",tuple(T.scale),T.data.shape_keys)
co=np.empty(len(T.data.vertices)*3,np.float32); T.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); print("P x",np.unique(np.round(co[:,0],2)).size,"y",np.unique(np.round(co[:,1],2)).size)
dg=bpy.context.evaluated_depsgraph_get()
for f,pts in ((446,((.02,.447),(.1,.45),(.2,.463),(.3,.472),(.35,.49),(.5,.54),(.7,.463))),(462,((.05,.495),(.6,.527),(.8,.547),(.95,.58)))):
    sc.frame_set(f); dg=bpy.context.evaluated_depsgraph_get(); cam=sc.camera; c=cam.matrix_world; p=c.translation; l=cam.data; print("P F",f,[round(x,1) for x in p],l.lens,l.sensor_fit,l.sensor_width,l.sensor_height)
    fr=l.view_frame(scene=sc); x0=min(v.x for v in fr);x1=max(v.x for v in fr);y0=min(v.y for v in fr);y1=max(v.y for v in fr);z=fr[0].z
    for sx,sy in pts:
        for dy in (0,.01,.02):
            d=(c.to_quaternion()@V((x0+(x1-x0)*sx,y1-(y1-y0)*(sy+dy),z))).normalized(); ok,loc,n,i,o,m=sc.ray_cast(dg,p+d*5,d,distance=1e6)
            if ok:
                q=o.data.polygons[i] if i<len(o.data.polygons) else None; e=[round((o.matrix_world@o.data.vertices[v].co).x) for v in q.vertices] if q else None; e2=[round((o.matrix_world@o.data.vertices[v].co).y) for v in q.vertices] if q else None
                print("P  ",sx,round(sy+dy,3),o.name,[round(v) for v in loc],"quad",e,e2)
