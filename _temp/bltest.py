import bpy,sys
from mathutils import Vector
p=r"D:\3d shorts\blister\scripts\bl_foot_anim.py";ns={"__name__":"bl","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);ns["build_all"]();ns["mx"]["settings"](33,10);ns["pose"](800.);S=bpy.context.scene;c=ns["G"]["cam"];dg=bpy.context.evaluated_depsgraph_get();fr=c.data.view_frame(scene=S);M=c.matrix_world
x0,x1=min(v.x for v in fr),max(v.x for v in fr);y0,y1=min(v.y for v in fr),max(v.y for v in fr);z=fr[0].z
for u,v in((.5,.60),(.52,.64),(.56,.64),(.4,.65),(.5,.655),(.5,.72),(.5,.8)):
    d=(M.to_3x3()@Vector((x0+(x1-x0)*u,y1-(y1-y0)*v,z))).normalized();h=S.ray_cast(dg,M.translation,d);print("HIT",u,v,h[4].name if h[0] else None,tuple(round(q,2) for q in h[1]),tuple(round(q,2) for q in h[2]))
for o in bpy.data.objects:
    if o.type=="MESH" and not o.hide_render and not o.name.startswith(("BL_Cr","BL_Bench","BL_Curtain")): print("VIS",o.name,o.visible_shadow)
def r(n): S.render.filepath=f"D:/3d shorts/blister/stills/tt/{n}.png";bpy.ops.render.render(write_still=True)
for n in("BL_Foot","BL_Foot2"):
    o=bpy.data.objects[n];o.visible_shadow=False;r("a_"+n);o.visible_shadow=True
g=ns["G"];o1=bpy.data.objects["BL_Foot"];o2=bpy.data.objects["BL_Foot2"];o1.visible_shadow=o2.visible_shadow=False;r("b_both")
for o in ns["G"]["wallobjs"]: o.visible_shadow=False
r("c_none")
