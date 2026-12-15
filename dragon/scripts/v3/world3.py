# the whole reel in one scene: dragon, engine, effects, beetle. Everything is driven by scene properties.
V2=ROOT+"dragon/scripts/v2/"; GASDIR=ROOT+"assets/dragon/vdb/gas/"; import glob
DEF=dict(flow=0.,lvl_w=9.,lvl_c=9.,climb=-9.,cham_g=1.,fire_r=9.,fire_z=1.2,pipe_f=9.,v2t=1.,fire_gain=42.,flap_hot=.35,cham_hot=.03,cav_glow=0.,jet_t=0.,jet_f=9.,puff=45.,jet_em=.004,beetle_xray=0.,bl_fl=1.,bl_d=1.,bl_g=2.,ns_t=0.,ns_d=0.,hole=0.,hole_g=0.,ember=1.)
for k,v in DEF.items(): S[k]=v
EYE_GLOW=1.5; GAZE=(0,0,0); CHC=(0,.40,4.47)
exec(open(V2+"wyvern.py").read()); exec(open(V2+"pose.py").read()); rest(); bpy.context.view_layer.update(); exec(open(V2+"inner2.py").read()); exec(open(V2+"breath.py").read())
def graft(m):
    n=NT.__new__(NT); n.m=m; n.t=m.node_tree; n.out=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); return n
# ---- everything in the chest follows the body
CB=O.get("CHEST_FOLLOW") or D.objects.new("CHEST_FOLLOW",None)
if CB.name not in D.collections[CN].objects: D.collections[CN].objects.link(CB)
CHS=O.get("CHEST_SCALE") or D.objects.new("CHEST_SCALE",None); CHS.parent=CB
if CHS.name not in D.collections[CN].objects: D.collections[CN].objects.link(CHS)
for o in list(D.collections[CN].objects):
    if o.parent is None and o is not CB: o.parent=CHS
# ---- chamber that grows from the ribs to the middle
gm=D.materials[BON2.name].copy(); gm.name="V3_BoneGrow"; n=graft(gm); sh=n.out.inputs[0].links[0].from_socket; P_=n.tc("Object"); x,y,z=n.sep(P_)[0:3]
gv=n.f("ADD",n.f("DIVIDE",n.f("ABSOLUTE",x),2.1),n.f("ADD",n.f("MULTIPLY",n.f("SUBTRACT",n.noise(P_,2.6,4,.65),.5),.62),n.mr(y,0.,2.,0.,.35))); n.t.links.new(n.mixs(n.f("GREATER_THAN",gv,n.f("SUBTRACT",1.45,n.f("MULTIPLY",n.prop("cham_g"),1.95))),n.transp(),sh),n.out.inputs[0]); gm.surface_render_method="DITHERED"
for i in range(len(O["CH_Chamber"].data.materials)): O["CH_Chamber"].data.materials[i]=gm
# ---- chamber fire: grows from a spark, keeps its own clock
n=graft(FM); sca_=next(x for x in n.t.nodes if x.type=="PRINCIPLED_VOLUME"); P_=n.tc("Object"); dd=n.vf("LENGTH",n.vf("SUBTRACT",P_,n.comb(0.,.3,n.prop("fire_z")))); gm_=n.mr(n.f("ADD",n.f("SUBTRACT",n.prop("fire_r"),dd),n.f("MULTIPLY",n.f("SUBTRACT",n.noise(n.vf("ADD",P_,n.comb(0.,0.,n.prop("v2t"))),1.6,4,.6),.5),n.f("MINIMUM",n.prop("fire_r"),2.2))),0.,.35,smooth=True)
for k in("Density","Emission Strength"): s0_=sca_.inputs[k].links[0].from_socket; n.put(sca_.inputs[k],n.f("MULTIPLY",s0_,gm_))
BOX=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
# ---- fire in the two fuel pipes, down to a front
n=NT("V3_PipeFire"); P_=n.tc("Object"); x,y,z=n.sep(P_)[0:3]; T_=n.prop("v2t"); wn=n.noise(n.vf("ADD",n.vf("MULTIPLY",P_,(1.,1.,.6)),n.comb(0.,0.,T_)),3.2,4,.62); ax_=n.f("SUBTRACT",n.f("ABSOLUTE",x),PX); rr=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",ax_,ax_),n.f("MULTIPLY",y,y))); fr_=n.mr(n.f("SUBTRACT",n.f("ADD",z,n.f("MULTIPLY",n.f("SUBTRACT",wn,.5),.55)),n.prop("pipe_f")),0.,.16,smooth=True); ms=n.f("MULTIPLY",fr_,n.f("MULTIPLY",n.mr(rr,.315,.26),n.mr(z,.72,.60))); h_=n.f("ADD",n.mr(wn,.30,.66,.25,1.),n.f("MULTIPLY",n.mr(n.f("SUBTRACT",z,n.prop("pipe_f")),.35,.02),.35)); dn=n.f("MULTIPLY",ms,70.); v=n.n("ShaderNodeVolumePrincipled"); n.put(v.inputs["Color"],(.02,.012,.01)); n.put(v.inputs["Density"],dn); n.put(v.inputs["Emission Color"],n.ramp(h_,[(.1,(1,.03,0)),(.4,(1,.12,.003)),(.7,(1,.30,.015)),(1.,(1,.58,.10))])); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",dn,n.f("MULTIPLY",n.f("POWER",h_,2.2),2.2))); PFM=n.fin(vol=v.outputs[0])
for s in(-1,1): a,b=s*PX-.34,s*PX+.34; ob(mesh(f"CH_PipeFire{s}",[(i,j,k) for i in(a,b) for j in(-.012,.34) for k in(-1.02,.74)],BOX,PFM,CN,False))
# ---- two streams climbing the throat, and two first drops
for s in(-1,1):
    m=LQ[s].copy(); m.name=f"V3_Climb{s}"
    for nd in m.node_tree.nodes:
        if nd.type=="ATTRIBUTE" and nd.attribute_name in("lvl_w","lvl_c"): nd.attribute_name="climb"
    pts=[]
    for zz in np.linspace(-.2,8.5,120): q=ss(zz,.2,1.6); a=zz*1.35+(0 if s>0 else pi); pts.append(V(((1-q)*s*PX+q*.27*cos(a),THY(zz)+.20+.14*q*sin(a),zz)))
    ob(tube(f"CH_Climb{s}",pts,lambda t:.20+.035*sin(t*50),m,CN,20))
def plainliq(src,nm): m=src.copy(); m.name=nm; n=graft(m); mx=n.out.inputs[0].links[0].from_node; n.t.links.new(mx.inputs[2].links[0].from_socket,n.out.inputs[0]); return m
DROP={}
for s in(-1,1):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=.40); m=D.meshes.new(f"CH_Drop{s}"); bm.to_mesh(m); bm.free(); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); m.materials.append(plainliq(LQ[s],f"V3_Drop{s}")); DROP[s]=ob(link(D.objects.new(f"CH_Drop{s}",m),CN))
# ---- outside explosion (simulated gas), nostril smoke, ember
FXC="06_FX3"; coll(FXC)
for o in list(coll(FXC).objects): D.objects.remove(o)
GAS=sorted(glob.glob(GASDIR+"**/*.vdb",recursive=True),key=lambda p:int("".join(ch for ch in os.path.basename(p).rsplit(".",1)[0].split("_")[-1] if ch.isdigit()) or 0)); print("GAS",len(GAS))
BZ0=-193.
n=NT("V3_Blast"); P_=n.tc("Object"); pz_=n.sep(P_)[2]; nb_=n.noise(P_,.030,5,.62); foot=n.mr(n.f("ADD",pz_,n.f("MULTIPLY",n.f("SUBTRACT",nb_,.5),90.)),BZ0+4.,BZ0+52.,smooth=True)      # the gas was simulated on a floor: the flat underside is torn into billows
fl=n.f("MULTIPLY",n.f("MULTIPLY",n.attr("flames"),n.prop("bl_fl")),foot); thin=n.mr(n.attr("density"),.35,.05); wv=n.mr(n.noise(P_,.075,7,.72,dist=1.2),.36,.64,.04,1.5,smooth=True); brk=n.f("ADD",n.f("SUBTRACT",1.,thin),n.f("MULTIPLY",thin,wv))      # thin, even gas gets flame detail
v=n.n("ShaderNodeVolumePrincipled"); dn=n.f("MULTIPLY",n.f("MULTIPLY",n.attr("density"),n.prop("bl_d")),foot); dx=n.f("ADD",dn,n.f("MULTIPLY",n.f("MULTIPLY",n.f("GREATER_THAN",fl,.01),thin),.5)); n.put(v.inputs["Density"],dx); v.inputs["Color"].default_value=(.050,.043,.040,1); v.inputs["Anisotropy"].default_value=.2; ht_=n.f("MINIMUM",n.f("MULTIPLY",fl,.75),1.05); n.put(v.inputs["Emission Color"],n.ramp(ht_,[(.02,(1,.04,0)),(.22,(1,.13,.0)),(.45,(1,.27,.006)),(.70,(1,.44,.03)),(1,(1,.68,.16))])); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",n.f("MULTIPLY",brk,n.f("ADD",dn,n.f("MULTIPLY",fl,2.))),n.f("MULTIPLY",n.f("POWER",ht_,2.2),n.prop("bl_g"))))
vb=D.volumes.new("FX3_BLAST"); vb.filepath=GAS[20]; vb.materials.append(n.fin(vol=v.outputs[0])); BLA=link(D.objects.new("FX3_BLAST",vb),FXC); BLA.rotation_mode="QUATERNION"
def loose(o): o.rotation_mode="QUATERNION"; o.visible_shadow=False; return o
n=NT("V3_Smoke"); P_=n.tc("Object"); x,y,z=n.sep(P_)[0:3]; T_=n.prop("ns_t"); q=n.vf("ADD",P_,n.comb(0.,0.,n.f("MULTIPLY",T_,-1.))); wp=n.vf("ADD",P_,n.vf("SCALE",n.vf("SUBTRACT",n.noise(q,2.,3,out="Color"),(.5,.5,.5)),sc=n.mr(z,-1.,1.,.10,.9))); wx,wy,wz=n.sep(wp)[0:3]; rr=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",wx,wx),n.f("MULTIPLY",wy,wy))); wd=n.mr(z,-1.,1.,.06,.62); d_=n.f("MULTIPLY",n.mr(n.f("DIVIDE",rr,wd),1.,.1,smooth=True),n.mr(n.noise(q,4.,5,.65),.36,.66)); d_=n.f("MULTIPLY",d_,n.f("MULTIPLY",n.mr(z,.95,-.1),n.mr(n.f("ADD",z,1.),0.,.03))); v=n.n("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value=(.30,.29,.28,1); n.put(v.inputs["Density"],n.f("MULTIPLY",d_,n.prop("ns_d"))); SMK_=n.fin(vol=v.outputs[0])
NOS={s:loose(mesh(f"FX3_NOSE{s}",[(i,j,k) for i in(-1,1) for j in(-1,1) for k in(-1,1)],BOX,SMK_,FXC,False)) for s in(-1,1)}
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.)
for q in bm.verts: q.co*=1+.35*NZ.noise(V(q.co)*1.6)
m=D.meshes.new("FX3_EMBER"); bm.to_mesh(m); bm.free(); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); n=NT("V3_Ember"); m.materials.append(n.fin(n.emis(n.ramp(n.noise(n.tc("Object"),2.6,4,.65),[(.32,(.25,.012,.0)),(.50,(1,.12,.002)),(.68,(1,.38,.03))]),n.f("MULTIPLY",n.prop("ember"),2.6)))); EMBR=loose(link(D.objects.new("FX3_EMBER",m),FXC))
# ---- the flame opens the clouds: a burnt hole in the painted sky with morning light behind it
if not sc.world.get("hole3"):
    w=NT.__new__(NT); w.m=sc.world; w.t=sc.world.node_tree; w.out=next(x for x in w.t.nodes if x.type=="OUTPUT_WORLD"); sc.world["hole3"]=1; bgn=w.out.inputs[0].links[0].from_node; c0=bgn.inputs[0].links[0].from_socket; G_=w.vf("NORMALIZE",w.tc("Generated")); HD=w.n("ShaderNodeCombineXYZ"); HD.name="HOLE_DIR"; an=w.f("ARCCOSINE",w.f("MINIMUM",w.vf("DOT_PRODUCT",G_,HD.outputs[0]),.99999)); nz=w.noise(G_,5.,8,.66); nf=w.noise(G_,17.,8,.70); ho=w.prop("hole"); on=w.f("GREATER_THAN",ho,.002); hg=w.prop("hole_g")
    an2=w.f("ADD",an,w.f("MULTIPLY",w.f("ADD",w.f("MULTIPLY",w.f("SUBTRACT",nz,.5),1.25),w.f("MULTIPLY",w.f("SUBTRACT",nf,.5),.55)),w.f("MINIMUM",w.f("MULTIPLY",ho,1.5),.42))); dd=w.f("SUBTRACT",an2,ho)      # <0 inside the hole
    inn=w.f("MULTIPLY",w.mr(dd,.03,-.045,smooth=True),on); puff=w.mr(nf,.40,.66,smooth=True)
    lin=w.f("MULTIPLY",w.f("MULTIPLY",w.f("POWER",w.mr(dd,.26,0.),2.2),w.f("ADD",.22,w.f("MULTIPLY",puff,.95))),on)      # torn cloud around it, lit from behind
    rim=w.f("MULTIPLY",w.f("MULTIPLY",w.mr(w.f("ABSOLUTE",dd),.035,0.,smooth=True),hg),on); hal=w.f("MULTIPLY",w.f("POWER",w.mr(an,.95,0.),3.),w.f("MULTIPLY",hg,.40))
    inc=w.mix(w.mr(an,.27,.02),w.mix(puff,(.62,.30,.16),(1.35,.60,.19)),(4.6,2.5,.85))      # open morning sky, bright in the middle
    c1=w.mix(inn,c0,inc); c1=w.vf("ADD",c1,w.vf("SCALE",w.comb(1.15,.50,.15),sc=lin)); c1=w.vf("ADD",c1,w.vf("SCALE",w.comb(1.,.40,.08),sc=w.f("MULTIPLY",rim,1.1))); c1=w.vf("ADD",c1,w.vf("SCALE",w.comb(.62,.28,.10),sc=hal)); w.put(bgn.inputs[0],c1)
HDN=sc.world.node_tree.nodes["HOLE_DIR"]
def hole_dir(d):
    d=V(d).normalized()
    for i in range(3): HDN.inputs[i].default_value=d[i]
# ---- beetle scene
exec(open(V2+"beetle2.py").read())
LLC=D.collections.get("LL_front") or D.collections.new("LL_front")
for o in list(D.collections["04_Beetle"].objects)+list(D.collections["05_Punch"].objects):
    if o.type=="MESH" and o.name not in LLC.objects: LLC.objects.link(o)
LW_=D.collections.get("LL_wing") or D.collections.new("LL_wing"); LB_=D.collections.get("LL_skin") or D.collections.new("LL_skin")
if not LW_.objects: LW_.objects.link(W_["WY_Wings"]); [LB_.objects.link(o) for o in W_.values()]; [LB_.objects.link(O[k]) for k in("WY_TeethLo","WY_TeethUp")]
embers("EMB1",(.2,-2.0,5.0),(1.3,1.6,2.0),70,.007,3); embers("EMB2",(.3,0.4,5),(2.8,1.6,2.8),90,.011,5)
print("WORLD3 ok")

# ---- skin follows the rig object (an armature modifier alone ignores the armature's own location)
for o_ in O:
    if o_.parent is None and any(m_.type=="ARMATURE" and m_.object is RG for m_ in o_.modifiers): o_.parent=RG; o_.matrix_parent_inverse=M.Translation(-RG.location); o_.matrix_parent_inverse=M(); print("follow",o_.name)

# ---- the skin around the big eye: the face curves away at its border, so no straight edge shows when it moves in
import numpy as np
me_=O["HSKIN"].data
if not me_.get("curved"):
    me_["curved"]=1; a_=np.empty(len(me_.vertices)*3,np.float32); me_.vertices.foreach_get("co",a_); a_=a_.reshape(-1,3); c_=(a_.max(0)+a_.min(0))/2; h_=(a_.max(0)-a_.min(0))/2; q_=(a_-c_)/h_; r_2=(abs(q_[:,0])**3+abs(q_[:,2])**3)**(1/3.); k_=np.clip((r_2-.45)/.55,0,None); a_[:,1]+=h_[0]*1.25*k_**2; a_[:,0]-=q_[:,0]*h_[0]*.22*k_**2; a_[:,2]-=q_[:,2]*h_[2]*.22*k_**2; me_.vertices.foreach_set("co",a_.ravel()); me_.update()
