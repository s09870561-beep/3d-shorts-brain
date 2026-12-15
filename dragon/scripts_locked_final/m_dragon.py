# the dragon: rig controls + skin
objs=append(AST+"european_dragon_ReginaCachoa_CCBY.blend","ALL")
for o in objs:
    if o.name.startswith(("Icosphere","Camera","Light")): D.objects.remove(o); continue
    link(o,"03_Dragon")
A=D.objects["Object_6"]; body=D.objects["Object_9"]; teethT,teethB,eyeL,eyeR=[D.objects[n] for n in("Object_179","Object_181","Object_183","Object_185")]
DR=D.objects["Sketchfab_model"]
act=D.actions["Idle Stand"]; ad=A.animation_data_create(); ad.action=None
for t in list(ad.nla_tracks): ad.nla_tracks.remove(t)
L0,L1=act.frame_range; st=ad.nla_tracks.new().strips.new("idle",1,act)
try: st.action_slot=act.slots[0]
except Exception as e: print("slot",e)
st.action_frame_start=L0; st.action_frame_end=L1; n=max(1,round(1190/((L1-L0)*1.6))); st.repeat=n; st.scale=1190/((L1-L0)*n); st.frame_start=1; print("IDLE",L0,L1,"repeat",n,"scale",st.scale,"end",st.frame_end)
P=A.pose.bones; pb=lambda k:next(b for b in P if b.name.startswith(k))
SK=pb("DEF-neck.004"); N3=pb("DEF-neck.003"); JAW=pb("DEF-Bone_014"); 
HT=empty("CTRL_HEAD","03_Dragon"); HR=empty("CTRL_HEAD_ROT","03_Dragon"); HR.parent=HT
C=M(((1,0,0),(0,0,-1),(0,1,0)))   # glTF Y-up rest -> world Z-up
PIT=66.   # rest head hangs this far below level (jaw bone line)
HR.rotation_mode="QUATERNION"; HR.rotation_quaternion=(M.Rotation(R(-PIT),3,'X')@C@SK.bone.matrix_local.to_3x3().normalized()).to_quaternion()
def skull_level():
    f=HR.rotation_quaternion.to_matrix()@SK.bone.matrix_local.to_3x3().normalized().inverted()@V((0,-.707,.707)); return f
print("skull fwd",skull_level())
k=N3.constraints.new("IK"); k.target=HT; k.chain_count=5; k.iterations=200
c_=SK.constraints.new("COPY_ROTATION"); c_.target=HR
# ---- region weights in rest space, for glow / soot / swelling
me=body.data
# smooth the silhouette once, in rest pose (a live subsurf costs 30 s a frame here)
for o in D.objects: o.select_set(False)
bpy.context.view_layer.objects.active=body; body.select_set(True)
try: bpy.ops.mesh.customdata_custom_splitnormals_clear()
except Exception as e: print("normals",e)
bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(me); bm.free()
x=body.modifiers.new("SUB","SUBSURF"); x.levels=x.render_levels=1; bpy.ops.object.modifier_move_to_index(modifier="SUB",index=0); bpy.ops.object.modifier_apply(modifier="SUB"); me=body.data; me.polygons.foreach_set("use_smooth",[True]*len(me.polygons)); print("subdivided",len(me.vertices))
co=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); MW=np.array(A.matrix_world.inverted()@body.matrix_world); co=(co@MW[:3,:3].T)+MW[:3,3]
gi={g.index:g.name for g in body.vertex_groups}
W={k:np.zeros(len(co)) for k in("head","neck","chest","wing","toe")}
for v in me.vertices:
    for g in v.groups:
        n=gi[g.group]
        if n.startswith(("DEF-neck.004","DEF-Bone","DEF-lid","DEF-eye","DEF-Teeth")): W["head"][v.index]+=g.weight
        elif n.startswith("DEF-neck"): W["neck"][v.index]+=g.weight
        elif "Wing" in n: W["wing"][v.index]+=g.weight
        elif n.startswith("DEF-Finger") : W["toe"][v.index]+=g.weight
        elif n.startswith(("DEF-Spine.005","DEF-Spine.004","DEF-Spine.003","DEF-collar")): W["chest"][v.index]+=g.weight
for k,w in W.items():
    a=me.attributes.new("w_"+k,"FLOAT","POINT"); a.data.foreach_set("value",np.clip(w,0,1).astype(np.float32))
# snout position 0 (skull base) .. 1 (nose tip)
d=co-np.array([0,6.6,1.4]); a=me.attributes.new("snout","FLOAT","POINT"); a.data.foreach_set("value",np.clip((d@np.array([0,-.707,.707]))/1.7,-.5,1.5).astype(np.float32))
# ---- bigger eyes (rest mesh), then smooth radial swelling as shape keys
MI=np.linalg.inv(MW[:3,:3]); EC={}
for sg,eo in((1,eyeL),(-1,eyeR)):
    ec=np.array([sg*.27,6.17,1.99]); EC[sg]=ec; r=np.linalg.norm(co-ec,axis=1); fo=np.clip(1-(r-.13)/.22,0,1); fo=fo*fo*(3-2*fo); co+= (co-ec)*(fo*.42)[:,None]
    k=np.array([v.co for v in eo.data.vertices]); c0=k.mean(0); k=c0+(k-c0)*1.42; eo.data.vertices.foreach_set("co",k.ravel().astype(np.float32))
me.vertices.foreach_set("co",((co-MW[:3,3])@MI.T).ravel().astype(np.float32)); me.update()
axN=np.array([[0,5.39,.56],[0,5.88,.29],[0,6.48,.35],[0,6.84,.72],[0,6.77,1.38]])
def radial(p,poly):
    best=np.full(len(p),1e9); out=np.zeros_like(p)
    for a_,b_ in zip(poly,poly[1:]):
        t=np.clip(((p-a_)@(b_-a_))/((b_-a_)@(b_-a_)),0,1); q=a_+t[:,None]*(b_-a_); d_=p-q; L=np.linalg.norm(d_,axis=1); m=L<best; best[m]=L[m]; out[m]=d_[m]
    return out/np.maximum(best,.12)[:,None]
body.shape_key_add(name="Basis")
sn=(co-np.array([0,6.6,1.4]))@np.array([0,-.914,.406])
for nm,w,poly in(("SW_NECK",W["neck"],axN),("SW_HEAD",W["head"]*np.clip(1-np.abs(sn-.45)/.75,0,1)*np.clip(1.15-(co[:,1]-6.25+.45*(sn-.3))/.35,0,1),np.array([[0,6.6,1.35],[0,5.5,1.8]]))):
    k=body.shape_key_add(name=nm); k.value=0; k.slider_max=2; p=co+radial(co,poly)*np.clip(w,0,1)[:,None]*.30; k.data.foreach_set("co",((p-MW[:3,3])@MI.T).ravel().astype(np.float32))
from mathutils.bvhtree import BVHTree
hi=W["head"]>.5; polys=[tuple(p.vertices) for p in me.polygons if all(hi[v] for v in p.vertices)]; bvh=BVHTree.FromPolygons([tuple(p) for p in co],polys); nn=np.empty(len(co)*3); me.vertex_normals.foreach_get("vector",nn); nn=nn.reshape(-1,3)@MW[:3,:3].T; inn=np.zeros(len(co))
for i in np.where(hi)[0]:
    nv=V(nn[i]).normalized(); h_=bvh.ray_cast(V(co[i])+nv*.012,nv,.45)
    if h_[0] is not None and abs(co[i][0])<.34 and sn[i]>-.1: inn[i]=1
ed=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2)
for _ in range(4):
    ac=inn.copy(); ct=np.ones(len(inn)); np.add.at(ac,ed[:,0],inn[ed[:,1]]); np.add.at(ac,ed[:,1],inn[ed[:,0]]); np.add.at(ct,ed[:,0],1); np.add.at(ct,ed[:,1],1); inn=ac/ct
a=me.attributes.new("inner","FLOAT","POINT"); a.data.foreach_set("value",inn.astype(np.float32)); print("inner verts",(inn>.5).sum())
# ---- skin (maps baked by bake_skin.py)
n=NT("DRAGON_Skin"); uv=n.tc("UV"); colr=n.img(AST+"tex/dr_col.png",uv); leak,bone,fine=n.rgb(n.img(AST+"tex/dr_mask.png",uv,True))[0:3]
soot=n.f("MULTIPLY",n.prop("soot"),n.f("MINIMUM",1.,n.f("ADD",n.attr("w_head"),n.f("MULTIPLY",n.attr("w_neck"),.55)))); soot=n.f("MULTIPLY",n.mr(n.f("ADD",soot,n.f("MULTIPLY",n.f("SUBTRACT",fine,.5),.7)),.25,.55,smooth=True),n.f("MINIMUM",1.,n.f("MULTIPLY",n.prop("soot"),3.)))
colr=n.mix(n.f("MULTIPLY",soot,.93),colr,(.012,.011,.011)); nrm=n.nmap(n.img(AST+"tex/dr_nrm.png",uv,True),1.)
inn=n.mr(n.attr("inner"),.35,.6,smooth=True); colr=n.mix(inn,colr,n.ramp(fine,[(0,(.10,.018,.016)),(1,(.34,.085,.07))])); rough=n.mr(n.f("ADD",fine,n.f("MULTIPLY",soot,.4)),.3,.9,.42,.85); rough=n.f("SUBTRACT",rough,n.f("MULTIPLY",inn,.25)); leak=n.f("MULTIPLY",leak,n.f("SUBTRACT",1.,n.f("MULTIPLY",inn,.6)))
heat=n.f("MAXIMUM",n.f("MULTIPLY",n.attr("w_head"),n.prop("glow_head")),n.f("MAXIMUM",n.f("MULTIPLY",n.attr("w_neck"),n.prop("glow_neck")),n.f("MULTIPLY",n.attr("w_chest"),n.prop("glow_chest"))))
heat=n.f("MULTIPLY",heat,n.mr(fine,.35,.65,.55,1.)); es=n.f("ADD",n.f("MULTIPLY",n.f("POWER",leak,1.6),n.f("MULTIPLY",heat,2.3)),n.f("MULTIPLY",n.f("POWER",heat,3.),n.f("MULTIPLY",n.f("SUBTRACT",1.,bone),.42)))
ec=n.ramp(n.f("MULTIPLY",heat,n.mr(leak,0,1,.35,1.)),[(0,(1,.05,.0)),(.35,(1,.15,.004)),(.75,(1,.32,.02)),(1,(1,.50,.07))])
od=n.f("SUBTRACT",n.f("ADD",n.attr("chestd"),n.f("MULTIPLY",n.f("SUBTRACT",fine,.5),.55)),n.f("MULTIPLY",n.prop("chest_open"),.72)); rim=n.f("MULTIPLY",n.mr(od,.14,.0),n.f("GREATER_THAN",n.prop("chest_open"),.01)); colr=n.mix(n.f("MULTIPLY",rim,.9),colr,(.50,.10,.075))
gone=n.f("MAXIMUM",n.f("MULTIPLY",n.f("GREATER_THAN",n.f("ADD",n.attr("w_head"),n.f("MULTIPLY",n.f("SUBTRACT",fine,.5),.5)),.45),n.f("GREATER_THAN",n.prop("headless"),.5)),n.f("MULTIPLY",n.f("LESS_THAN",od,0.),n.f("GREATER_THAN",n.prop("chest_open"),.01)))
skinM=n.fin(n.mixs(gone,n.bsdf(col=colr,rough=rough,nrm=nrm,ec=ec,es=es,spec=.45),n.transp())); skinM.surface_render_method="DITHERED"
body.data.materials.clear(); body.data.materials.append(skinM)
# teeth, eyes
n=NT("DRAGON_Teeth"); gen=n.tc("Generated"); t=n.noise(gen,9,3); teeth=n.fin(n.bsdf(col=n.ramp(t,[(0,(.20,.14,.08)),(.5,(.48,.40,.28)),(1,(.68,.62,.50))]),rough=.32,sss=.15,sssr=.03))
for o in(teethT,teethB): o.data.materials.clear(); o.data.materials.append(teeth); [setattr(p,"use_smooth",True) for p in o.data.polygons]
n=NT("DRAGON_Eye"); rf=n.attr("eyefront","Vector"); ex,ey,ez=n.sep(rf)[0:3]; rr=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",ex,ex),n.f("MULTIPLY",ey,ey))); ang=n.f("ARCTAN2",ey,ex)
sl=n.f("MULTIPLY",n.prop("pupil"),.22); pup=n.mr(n.f("ADD",n.f("DIVIDE",n.f("ABSOLUTE",ex),n.f("ADD",sl,.035)),n.f("POWER",n.f("ABSOLUTE",n.f("DIVIDE",ey,.62)),3.)),.8,1.1,0,1,True)
fib=n.noise(n.comb(n.f("MULTIPLY",ang,5.),n.f("MULTIPLY",rr,1.6),0.),5,3); iris=n.ramp(n.f("ADD",n.f("MULTIPLY",rr,.95),n.f("MULTIPLY",n.f("SUBTRACT",fib,.5),.8)),[(0,(.95,.62,.10)),(.45,(.85,.36,.03)),(.75,(.32,.10,.012)),(1,(.02,.01,.006))])
c=n.mix(pup,(.003,.003,.003),iris); DE=n.fin(n.bsdf(col=c,rough=.12,coat=1.,coatr=.02,ec=c,es=.42))
# level the head numerically: jaw line must point along -Y when CTRL_HEAD has no rotation
HT.location=(0,-3.6,4.2)
for _ in range(3):
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update(); jt=pb("DEF-Bone.002"); dv=(A.matrix_world@jt.tail)-(A.matrix_world@JAW.head); an=math.atan2(dv.z,-dv.y); HR.rotation_quaternion=(M.Rotation(an,3,'X')@HR.rotation_quaternion.to_matrix()).to_quaternion(); print("jaw line",[round(x,2) for x in dv],"deg",round(math.degrees(an),1))
# paint iris and hang eyelids using the levelled head, in world space
dg=bpy.context.evaluated_depsgraph_get(); EYE={}
def wverts(o): e=o.evaluated_get(dg); m=e.to_mesh(); k=np.array([e.matrix_world@v.co for v in m.vertices]); e.to_mesh_clear(); return k
def to_skull(o):
    """rigid child of the skull bone, keeping its current world matrix"""
    mw=o.matrix_world.copy(); o.parent=A; o.parent_type="BONE"; o.parent_bone=SK.name; bpy.context.view_layer.update(); o.matrix_world=mw
for sg,eo,nm in((1,eyeL,"L"),(-1,eyeR,"R")):
    k=wverts(eo); sg=1 if k[:,0].mean()>0 else -1; c0=(k.max(0)+k.min(0))/2; rad=(k.max(0)-k.min(0)).max()/2; f=np.array([sg*.78,-.60,.10]); f/=np.linalg.norm(f); up=np.array([0,0,1.]); rt=np.cross(up,f); rt/=np.linalg.norm(rt); up=np.cross(f,rt); kk=(k-c0)/rad; z=kk@f; q=np.stack([kk@rt,kk@up,z],1); q[z<0]*=3; q[:,:2]*=1.2
    at=eo.data.attributes.new("eyefront","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",q.ravel().astype(np.float32)); eo.data.materials.clear(); eo.data.materials.append(DE); [setattr(p,"use_smooth",True) for p in eo.data.polygons]
    mw=M(((rt[0],up[0],f[0],c0[0]),(rt[1],up[1],f[1],c0[1]),(rt[2],up[2],f[2],c0[2]),(0,0,0,1))); EYE[nm]=(V(c0),V(f),rad)
    if nm=="L":
        n=NT("DRAGON_Lid"); oc=n.tc("Object"); e_=n.vor(oc,26,"DISTANCE_TO_EDGE",.9); lidM=n.fin(n.bsdf(col=n.mix(n.mr(e_,0,.1),(.035,.022,.016),n.ramp(n.noise(oc,30,2),[(0,(.13,.08,.05)),(1,(.30,.19,.11))])),rough=.5,nrm=n.bump(n.mr(e_,0,.15,smooth=True),.6,.006)))
    for part in("UP","LO"):
        vs=[];fs=[];S,T_=20,9
        for rr_ in(1.10,1.02):
            for i in range(S+1):
                for j in range(T_+1):
                    u=-pi/2+pi*i/S; el=(pi*.5)*j/T_; y,zz=cos(el),sin(el)      # el=0 at the pole "up", grows to the front edge
                    vs.append((rad*rr_*sin(u),rad*rr_*cos(u)*cos(el-pi/2)*1.,rad*rr_*cos(u)*sin(el-pi/2)*-1.))
        N_=(S+1)*(T_+1)
        for q_ in(0,N_):
            for i in range(S):
                for j in range(T_): a_=q_+i*(T_+1)+j; fs.append((a_,a_+1,a_+T_+2,a_+T_+1) if q_ else (a_,a_+T_+1,a_+T_+2,a_+1))
        for i in range(S):
            for j in(0,T_): a_=i*(T_+1)+j; b_=a_+T_+1; fs.append((a_,b_,b_+N_,a_+N_))
        o=mesh(f"LID_{part}_{nm}",vs,fs,lidM,"03_Dragon"); hold=empty(f"LIDH_{part}_{nm}","03_Dragon",s=.05); hold.matrix_world=mw@(M.Rotation(pi,4,'Z') if part=="LO" else M.Identity(4)); bpy.context.view_layer.update(); to_skull(hold); o.parent=hold
        # local +Z = eye front; rotation_euler.x = opening angle (0 = edge at the eye's middle)
# tongue, rigid to the jaw
jh=A.matrix_world@JAW.head; jt=A.matrix_world@pb("DEF-Bone.002").tail; ln=(jt-jh).length; vs=[];fs=[]; S,K=14,24
for k in range(K+1):
    t=k/K; w_=.155*(1-.35*t)*min(1,((1-t)*9)**.5 if t<1 else 0)+.004; h_=.055*(1-.5*t)*min(1,((1-t)*9)**.5 if t<1 else 0)+.003
    for i in range(S): u=2*pi*i/S; vs.append((w_*cos(u),-(.12+ln*.74*t),.075+.05*sin(pi*t)+h_*sin(u)-.028*exp(-(cos(u)/.25)**2)*(sin(u)>0)))
for k in range(K):
    for i in range(S): a_=k*S+i; b_=k*S+(i+1)%S; fs.append((a_,b_,b_+S,a_+S))
n=NT("DRAGON_Tongue"); oc=n.tc("Object"); t=n.noise(oc,40,3); tongue=mesh("TONGUE",vs,fs,n.fin(n.bsdf(col=n.ramp(t,[(0,(.20,.045,.045)),(1,(.46,.15,.13))]),rough=.28,sss=.3,sssr=.05,nrm=n.bump(t,.35,.01),coat=.5)),"03_Dragon")
tongue.location=jh; bpy.context.view_layer.update(); mw=tongue.matrix_world.copy(); tongue.parent=A; tongue.parent_type="BONE"; tongue.parent_bone=JAW.name; bpy.context.view_layer.update(); tongue.matrix_world=mw
for k in("Finger_1.002.L","Finger_2.002.L","Finger_3.002.L","Finger_1.002.R","Finger_2.002.R","Finger_3.002.R"):
    b_=pb("DEF-"+k); print("CLAW",k,[round(x,2) for x in A.matrix_world@b_.head],[round(x,2) for x in A.matrix_world@b_.tail])
print("eyes",[(k,[round(x,2) for x in v[0]],round(v[2],3)) for k,v in EYE.items()])
A.update_tag(); print("DRAGON ok",len(me.vertices),[o.name for o in(eyeL,eyeR)],[tuple(round(x,3) for x in o.dimensions) for o in(eyeL,eyeR)])
