# one-time build: weights + armature + baked smoothing, so a frame no longer pays for live subdivision
# run after wyvern.py and jaw.py with the jaw shut. Every bone lies along +Y, so its pose axes are the world axes.
JT={"root":((0,1.1,4.6),None),
 "neck1":((0,.45,5.86),"root"),"neck2":((0,.05,6.08),"neck1"),"neck3":((0,-.35,6.10),"neck2"),"neck4":((0,-.70,6.00),"neck3"),"head":((0,-.98,5.85),"neck4"),
 "jaw":(tuple(JW["H"]),"head"),"fangU":(tuple(JW["H"]),"head"),"fangL":(tuple(JW["H"]),"jaw"),"eyeL":((.176,-1.344,5.48),"head"),"eyeR":((-.179,-1.344,5.48),"head"),
 "tail1":((0,1.62,3.35),"root"),"tail2":((0,1.50,2.55),"tail1"),"tail3":((0,1.15,1.85),"tail2"),"tail4":((0,.62,1.25),"tail3"),"tail5":((0,-.10,.75),"tail4")}
for s_,n_ in((1,"L"),(-1,"R")):
    JT["wing1"+n_]=((.50*s_,.75,5.32),"root"); JT["wing2"+n_]=((1.60*s_,.35,5.75),"wing1"+n_); JT["wing3"+n_]=((2.45*s_,-.9,6.45),"wing2"+n_); JT["wing4"+n_]=((3.7*s_,-1.6,6.1),"wing3"+n_); JT["leg"+n_]=((.36*s_,.95,4.15),"root")
if "WY_RIG" in O: D.objects.remove(O["WY_RIG"])
ar=D.armatures.new("WY_RIG"); RG=D.objects.new("WY_RIG",ar); D.collections["03_Wyvern"].objects.link(RG); bpy.context.view_layer.objects.active=RG
with bpy.context.temp_override(active_object=RG,object=RG,selected_objects=[RG]): bpy.ops.object.mode_set(mode="EDIT")
for k,(h,p) in JT.items(): b=ar.edit_bones.new(k); b.head=h; b.tail=V(h)+V((0,.15,0)); b.roll=0
for k,(h,p) in JT.items():
    if p: ar.edit_bones[k].parent=ar.edit_bones[p]
bpy.ops.object.mode_set(mode="OBJECT")
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def chain(v,names,pts,wd):
    """share of each bone by position along a polyline; pts[i] is where bone i takes over"""
    pts=np.array(pts); s0=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]; best=np.full(len(v),1e9); S_=np.zeros(len(v))
    for i,(A,B) in enumerate(zip(pts[:-1],pts[1:])):
        d=B-A; L2=d@d; t=((v[:,1:]-A)@d)/L2; lo=0 if i else -9; t=np.clip(t,lo,1 if i<len(pts)-2 else 9); q=np.linalg.norm(v[:,1:]-(A+np.clip(t,0,1)[:,None]*d),axis=1); m=q<best; best[m]=q[m]; S_[m]=(s0[i]+t*np.sqrt(L2))[m]
    c=[sm((S_-s0[i+1])/wd[i]+.5) for i in range(len(names))]; W={}
    for i,k in enumerate(names): W[k]=c[i]-(c[i+1] if i+1<len(names) else 0)
    W["_rest"]=1-c[0]; return W
def wings(v):
    x=abs(v[:,0]); s=v[:,0]>0; c=[sm((x-a)/(b-a)) for a,b in((.36,1.0),(1.25,2.0),(2.1,2.9),(3.2,4.3))]; W={}
    for i in range(4): w=c[i]-(c[i+1] if i<3 else 0); W[f"wing{i+1}L"]=w*s; W[f"wing{i+1}R"]=w*~s
    W["_rest"]=1-c[0]; return W
TAILP=[(1.70,3.95),(1.62,3.35),(1.50,2.55),(1.15,1.85),(.62,1.25),(-.10,.75),(-1.0,.40)]; TN=["tail1","tail2","tail3","tail4","tail5"]
NECKP=[(.85,5.70),(.45,5.86),(.05,6.08),(-.35,6.10),(-.70,6.00),(-.98,5.85),(-1.5,4.98)]; NN=["neck1","neck2","neck3","neck4","head"]
def weights(k,v,jw):
    z=np.zeros(len(v)); o=np.ones(len(v))
    if k=="WY_head":
        W=chain(v,NN,NECKP,[.42,.38,.38,.34,.22]); W["root"]=W.pop("_rest"); h=W["head"]; W["jaw"]=jw*h; W["head"]=h*(1-jw); return W
    if k=="WY_Eyes": return {"eyeL":(v[:,0]>0)*1.,"eyeR":(v[:,0]<0)*1.}
    if k=="WY_TeethUp": return {"fangU":o}
    if k=="WY_TeethLo": return {"fangL":o}
    if k=="WY_Body": W=chain(v,TN,TAILP,[.7,.6,.5,.45,.4]); up=v[:,2]>3.9; 
    if k=="WY_Body":
        for q in TN: W[q]=np.where(up,0,W[q])
        W["root"]=np.where(up,1,W.pop("_rest")); return W
    W=wings(v); rest=W.pop("_rest")
    if k=="WY_Wings":
        T=chain(v,TN,TAILP,[.7,.6,.5,.45,.4]); lo=v[:,2]<3.9
        for q in TN: W[q]=np.where(lo,T[q],0)*rest
        W["root"]=rest-sum(W[q] for q in TN); return W
    leg=(abs(v[:,0])<.85)&(v[:,2]<4.75)   # limbs mesh: legs hang from the hips, arms belong to the wings
    for q in list(W): W[q]=np.where(leg,0,W[q])
    d=np.linalg.norm(v[:,1:]-np.array((1.0,4.15)),axis=1); lw=sm((d-.15)/.55)
    W["legL"]=np.where(leg&(v[:,0]>0),lw,0); W["legR"]=np.where(leg&(v[:,0]<0),lw,0); W["root"]=1-sum(W.values()); return W
LVL={"WY_Body":2,"WY_head":2,"WY_Membres":1,"WY_Wings":2}
jaw(0); hm=W_["WY_head"].data; a_=hm.attributes.get("jw") or hm.attributes.new("jw","FLOAT","POINT"); a_.data.foreach_set("value",JW["W1"].astype("f"))
for k,l in LVL.items():
    for m in W_[k].modifiers:
        if m.type=="SUBSURF": m.levels=m.render_levels=l
dg=bpy.context.evaluated_depsgraph_get(); dg.update(); new={k:D.meshes.new_from_object(W_[k].evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg) for k in LVL}
for nm in("WY_TeethLo","WY_TeethUp"): W_[nm]=O[nm]
for k,o in W_.items():
    if k in new: o.modifiers.clear(); old=o.data; o.data=new[k]; D.meshes.remove(old); o.data.name=k+"_HR"; o.data.polygons.foreach_set("use_smooth",[True]*len(o.data.polygons))
    if k in("WY_TeethLo","WY_TeethUp"): o.location=JW["H"]; o.rotation_euler=(0,0,0); bpy.context.view_layer.update()
    me=o.data; nv=len(me.vertices); b=np.empty(nv*3,"f"); me.vertices.foreach_get("co",b); mw=np.array(o.matrix_world); v=b.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]; jw=np.zeros(nv,"f")
    if k=="WY_head": me.attributes["jw"].data.foreach_get("value",jw)
    W=weights(k,v,jw); tot=sum(W.values()); o.vertex_groups.clear(); cnt=0
    for q,w in W.items():
        g=o.vertex_groups.new(name=q); w=np.round(np.clip(w/np.maximum(tot,1e-6),0,1),3); one=np.where(w>=.999)[0]
        if len(one): g.add(one.tolist(),1.,"REPLACE")
        mid=np.where((w>.002)&(w<.999))[0]
        for u in np.unique(w[mid]): g.add(mid[w[mid]==u].tolist(),float(u),"REPLACE")
        cnt+=len(one)+len(mid)
    m=o.modifiers.new("RIG","ARMATURE"); m.object=RG; print(k,nv,"verts; weights/vert",round(cnt/nv,2),"sum range",round(float(tot.min()),3),round(float(tot.max()),3))
for p in RG.pose.bones: p.rotation_mode="XYZ"
RG.hide_render=True
RG["nn"]=[float(x) for x in JW["nn"]]
print("RIG ok",len(ar.bones))
