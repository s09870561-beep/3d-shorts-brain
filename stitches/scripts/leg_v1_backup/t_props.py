exec(open("D:/3d shorts/stitches/scripts/leg/common_l.py").read()); setup_scene()
obs=append(VD+"stitches.blend",["ORANGE","ORANGE_STEM","SCI_A","SCI_B","SCI_PIN","NH_A","NH_B","NH_PIN","GHAND","GHAND_RIG","GSLEEVE"])
for o in obs:
    if not o.users_collection: link(o,"05_Props")
    o.hide_render=False; o.hide_viewport=False
bpy.context.view_layer.update()
for o in obs:
    if o.type=="MESH": bb=[o.matrix_world@V(c) for c in o.bound_box]; print(o.name,len(o.data.vertices),"par",o.parent and o.parent.name,[m.type for m in o.modifiers],[c.type for c in o.constraints],"min",[round(min(b[i] for b in bb),3) for i in range(3)],"max",[round(max(b[i] for b in bb),3) for i in range(3)],"loc",[round(x,3) for x in o.matrix_world.translation],[m.name for m in o.data.materials])
    else: print(o.name,[b.name for b in o.pose.bones],o.matrix_world.translation)
for o in D.objects:
    if o not in obs and o.type=="MESH": o.hide_render=True
def see(names,fn,d=(1,-.2,.3)):
    P=[]
    for o in obs: o.hide_render=o.name not in names
    for n in names:
        o=D.objects[n]; 
        if o.type=="MESH": P+=[o.matrix_world@V(c) for c in o.bound_box]
    c=sum(P,V())/len(P); rr=max((p-c).length for p in P); d=V(d).normalized(); cam(c+d*rr*6,c,60); E=c; light("SUN","SUN",E+V((1,-.5,1)),14.,kelvin(5600),1.6,aim_at=E); still(TMP+fn,40,8)
see(["GHAND","GSLEEVE"],"p_hand1.png"); see(["GHAND","GSLEEVE"],"p_hand2.png",(-.2,-1,.3)); see(["SCI_A","SCI_B","SCI_PIN"],"p_sci.png",(0,-.2,1)); see(["NH_A","NH_B","NH_PIN"],"p_nh.png",(0,-.2,1)); see(["ORANGE","ORANGE_STEM"],"p_or.png")
