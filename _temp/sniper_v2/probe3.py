import bpy,sys
from mathutils import Vector as V
sc=bpy.context.scene; dg=lambda: bpy.context.evaluated_depsgraph_get()
sun=bpy.data.objects["SUN"]; sd=-(sun.matrix_world.to_quaternion()@V((0,0,1)));print("SUNDIR",tuple(round(x,2) for x in sd),sun.data.energy)
bu=bpy.data.objects.get("BULLET") or [o for o in bpy.data.objects if o.name.startswith("BULLET")][0]; print(bu.name)
for f in (195,197,198,200,204,212,224,240,262):
    sc.frame_set(f); c=sc.camera.matrix_world; p=c.translation; b=bu.matrix_world.translation
    print("F",f,"cam",[round(x,1) for x in p],"bul",[round(x,1) for x in b])
    for (sx,sy) in ((0,-.3),(0,-.1),(0,.02)):
        l=sc.camera.data; h=l.sensor_height if l.sensor_fit=="VERTICAL" else l.sensor_width
        d=(c.to_quaternion()@V((sx*h/l.lens,sy*h/l.lens,-1))).normalized()
        ok,loc,n,i,o,m=sc.ray_cast(dg(),p+d*.5,d)
        if ok:
            ok2,l2,n2,i2,o2,m2=sc.ray_cast(dg(),loc-sd*.3,-sd); print("  ",sy,o.name,[round(x,1) for x in loc],"NdotL",round(-n.dot(sd),2),"blocked by",o2.name if ok2 else None,[round(x) for x in l2] if ok2 else "")
