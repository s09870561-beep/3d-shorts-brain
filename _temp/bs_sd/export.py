import bpy,json,math
from mathutils import Vector
p=r"D:\3d shorts\beesting\scripts\bs_anim.py";ns={"__name__":"bs","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);ns["build_all"]();G=ns["G"];R=[]
def cs(I,o,loc=None):
    w=loc if loc is not None else o.matrix_world.translation;v=I@w;k=G["cam"].data.lens/36*1920;z=max(.05,-v.z);return [round(v.x/z*k/540,3),round(-v.y/z*k/960,3),round(v.length,3),int(not o.hide_render)]
prev=None
for q in range(2,2203):
    f=q/2;ns["pose"](f);bpy.context.view_layer.update();c=G["cam"];M=c.matrix_world.copy();I=M.inverted();d=dict(f=f)
    d["bees"]=[]
    for b in G["bees"]:
        pts=[b["mesh"].matrix_world@Vector(x) for x in b["mesh"].bound_box];rg=b["rig"]
        try: w=rg.matrix_world@rg.pose.bones[0].head
        except Exception: w=sum(pts,Vector())/8
        d["bees"].append(cs(I,b["mesh"],w))
    d["sting"]=cs(I,G["root"]);d["card"]=cs(I,G["card"],G["card"].matrix_world@Vector((sum(x[0] for x in G["card"].bound_box)/8,sum(x[1] for x in G["card"].bound_box)/8,sum(x[2] for x in G["card"].bound_box)/8)))
    d["hand"]=cs(I,G["hand"]);d["mini"]=[cs(I,o) for o in G["mini"]]
    aim=max(1.,d["sting"][2]) 
    if prev is not None:
        dl=(M.translation-prev.translation).length;qa=prev.to_quaternion().rotation_difference(M.to_quaternion()).angle;h=max(.2,M.translation.z);d["trv"]=round(dl*2,4);d["ang"]=round(math.degrees(qa)*2,3);d["rel"]=round(dl*2/aim,4)
    d["lens"]=round(c.data.lens,1);d["stroke"]=round(ns["stroke"](f),3);prev=M;R.append(d)
json.dump(R,open(r"D:\3d shorts\beesting\audio\v3\motion.json","w"));print("EXPORTED",len(R))
