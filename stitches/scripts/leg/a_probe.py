exec(open("D:/3d shorts/stitches/scripts/leg/a_base.py").read()); setup_scene(); w=load_w(); hpose()
obs=append(VD+"stitches.blend",["ORANGE","ORANGE_STEM","GHAND","GHAND_RIG"])
for o in obs:
    if not o.users_collection: link(o,"05_Props")
    o.hide_render=o.hide_viewport=False
bpy.context.view_layer.update()
co,tip,kn,lk,wr,fa=hand_prep(); print("bb",co.min(0),co.max(0))
for b in D.objects["GHAND_RIG"].pose.bones: print(b.name,[round(x,3) for x in b.head],[round(x,3) for x in b.tail])
o=D.objects["ORANGE"]; c=co_of(o.data); print("orange",c.min(0),c.max(0),o.scale[:],[m.name for m in D.meshes if "ORANGE" in m.name])
b=orange_local(); print("BEST",b)
HB=(co,tip,kn,lk,wr,fa); calf_prep(w); skin_uv(); skin_material_b("leg"); skin_material_b("far")
o.location=b; o.rotation_euler=(0,0,0)
for x in D.objects:
    if x.name.startswith("SUT_"): x.hide_render=True
st=dict(front=HL,amp=0.,rag=0.,ridge=.5); wound_set(w,st); sc["w_open"]=0.; sc["w_red"]=.5; sc["w_white"]=0.; sc["w_holes"]=1.; sc["w_line"]=1.; hole_attr(w,NL)
WC=V(to_world(w,(0,0,0))); print("WC",WC); tgt=V((.14,-.165,.27)); d=V((1.,.13,.10)).normalized(); cam(tgt+d*1.42,tgt,60,0)
for i,(hp,fd,ro) in enumerate([((.065,.065,-.06),(-.25,-.95,.15),0.),((.065,.065,-.06),(-.15,-.8,.45),-25.),((.065,.065,-.06),(-.5,-.8,.3),330.),((.065,.065,-.06),(-.3,-.8,-.3),0.)]):
    hp=WC+V(hp); thread_set(w,thread_path(w,st,[.0012]*NL,from_world(w,hp)),0.); hand_set(w,hp,fd,ro); print(still(TMP+"h%d.png"%i,50,12))
