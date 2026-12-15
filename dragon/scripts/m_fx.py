# fire, smoke, steam, liquids, sparks, horn, clouds
VDB=AST+"vdb/"; CLOUD=VDB+"cloud/CloudPack/CloudPackVDB/cloud_%02d_variant_0000.vdb"
FRAMP=[(0,(.45,.03,.0)),(.20,(1,.10,.001)),(.50,(1,.22,.006)),(.80,(1,.42,.03)),(1,(1,.66,.15))]
def volob(name,path,mat,c="06_FX",par=None):
    v=D.volumes.new(name); v.filepath=path; v.materials.append(mat); o=link(D.objects.new(name,v),c); o.parent=par; return o
def box(name,lo,hi,mat,c,par=None):
    lo,hi=V(lo),V(hi); vs=[(x,y,z) for x in(lo.x,hi.x) for y in(lo.y,hi.y) for z in(lo.z,hi.z)]; o=mesh(name,vs,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,c,False); o.parent=par; o.visible_shadow=False; return o
# ---- fire that fills chamber + throat, between two fronts fi_lo .. fi_hi; fi_t is its own clock, so it can freeze
n=NT("FX_InnerFire"); P_=n.tc("Object"); x,y,z=n.sep(P_)[0:3]; T_=n.prop("fi_t"); adv=n.comb(0.,0.,n.f("MULTIPLY",T_,-1.5)); q=n.vf("ADD",P_,adv)
cx=n.f("MULTIPLY",.35,n.f("SINE",n.f("MULTIPLY",n.f("SUBTRACT",z,4.6),.24))); r_=n.f("SQRT",n.f("ADD",n.f("POWER",n.f("SUBTRACT",x,n.f("MULTIPLY",cx,n.mr(z,4,5))),2.),n.f("POWER",y,2.)))
egg=n.f("SUBTRACT",1.,n.f("SQRT",n.f("ADD",n.f("POWER",n.f("DIVIDE",r_,1.72),2.),n.f("POWER",n.f("DIVIDE",n.f("SUBTRACT",z,2.45),2.15),2.)))); pipe=n.f("MINIMUM",n.f("SUBTRACT",1.,n.f("DIVIDE",r_,.92)),n.f("MULTIPLY",n.f("SUBTRACT",z,3.6),2.)); neck=n.f("MINIMUM",n.f("SUBTRACT",1.,n.f("DIVIDE",r_,.42)),n.f("MULTIPLY",n.f("SUBTRACT",1.6,z),2.)); reg=n.f("MAXIMUM",egg,n.f("MAXIMUM",pipe,neck))
w1=n.noise(q,1.1,2,w=n.f("MULTIPLY",T_,.35),out=1); qq=n.vf("ADD",q,n.vf("SCALE",n.vf("SUBTRACT",w1,(.5,.5,.5)),sc=1.5)); nn_=n.noise(n.vf("MULTIPLY",qq,(1,1,.62)),1.75,4,.62,w=n.f("MULTIPLY",T_,.5))
fr=n.f("MULTIPLY",n.f("SUBTRACT",nn_,.5),1.6); lo_=n.mr(n.f("SUBTRACT",n.f("ADD",z,fr),n.prop("fi_lo")),0,.45,smooth=True); hi_=n.mr(n.f("SUBTRACT",n.prop("fi_hi"),n.f("ADD",z,fr)),0,.9,smooth=True)
body_=n.mr(n.f("ADD",n.f("MULTIPLY",n.f("SUBTRACT",nn_,.5),2.6),n.f("ADD",n.mr(reg,0,.5,-.25,.42),n.prop("fi_fill"))),0.,.75,smooth=True); fl=n.f("MULTIPLY",n.f("MULTIPLY",body_,n.mr(reg,.0,.07)),n.f("MULTIPLY",lo_,hi_)); hot=n.f("MULTIPLY",fl,n.prop("fi_on"))
v=n.n("ShaderNodeVolumePrincipled"); n.put(v.inputs["Density"],n.f("MULTIPLY",hot,1.6)); v.inputs["Color"].default_value=(.05,.015,.005,1); n.put(v.inputs["Emission Color"],n.ramp(n.f("MULTIPLY",n.f("POWER",fl,1.5),1.),FRAMP)); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",n.f("POWER",hot,1.7),n.prop("fi_gain"))); sc["fi_gain"]=2.
INF=box("FX_INNERFIRE",(-1.8,-.35,.0),(1.8,1.8,19.5),n.fin(vol=v.outputs[0]),"06_FX_In",IN)
# ---- liquids climbing the throat (S04) and the two drops (S03)
CLM={}
for nm,s,lq in(("W",0,LW),("C",pi,LC)):
    pts=[(thr(z)[0]*ss(z,3.5,5)+(.13+.23*ss(z,.5,1.8))*cos(z*1.15+s),.17+(.06+.22*ss(z,.5,1.8))*sin(z*1.15+s),z) for z in np.linspace(-.6,20.5,190)]; o=tube("CLIMB_"+nm,pts,lambda t:.23+.05*sin(t*61),lq.copy(),"06_FX_In",20); o.parent=IN; at=o.data.attributes.new("along","FLOAT","POINT"); at.data.foreach_set("value",np.repeat(np.linspace(0,1,190),20).astype(np.float32)); m=o.data.materials[0]; m.name="CLIMB_"+nm; n=NT.__new__(NT); n.m=m; n.t=m.node_tree; o_=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); s_=o_.inputs[0].links[0].from_node.inputs[2].links[0].from_socket; n.t.links.new(n.mixs(n.f("LESS_THAN",n.f("ADD",n.attr("along"),n.f("MULTIPLY",n.noise(n.tc("Object"),3,2),.02)),n.prop("climb")),n.transp(),s_),o_.inputs[0]); CLM[nm]=o
def ball(name,mat,r,c,par=None,sub=4,nz=0):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=r); m=D.meshes.new(name); bm.to_mesh(m); bm.free(); m.materials.append(mat); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); o=link(D.objects.new(name,m),c); o.parent=par; return o
def plain(src,name):   # liquid without the level clip
    m=src.copy(); m.name=name; n=NT.__new__(NT); n.m=m; n.t=m.node_tree; o_=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); s_=o_.inputs[0].links[0].from_node.inputs[2].links[0].from_socket; n.t.links.new(s_,o_.inputs[0]); return m
DW=ball("DROP_W",plain(LW,"DROP_White"),.30,"06_FX_In",IN); DC=ball("DROP_C",plain(LC,"DROP_Cyan"),.30,"06_FX_In",IN)
n=NT("FX_Flare"); P_=n.tc("Object"); r_=n.vf("LENGTH",P_); t_=n.prop("flare_t"); nn_=n.noise(n.vf("ADD",n.vf("NORMALIZE",P_),n.comb(0.,0.,n.f("MULTIPLY",t_,.4))),2.4,4,.6,w=t_); n2=n.noise(P_,3.2,3,w=n.f("MULTIPLY",t_,1.3)); rad=n.f("MULTIPLY",n.prop("flare_r"),n.mr(nn_,.25,.75,.55,1.2)); f_=n.mr(n.f("SUBTRACT",rad,r_),0,.40,smooth=True); f_=n.f("MULTIPLY",f_,n.mr(n2,.36,.60,.03,1.)); v=n.n("ShaderNodeVolumePrincipled"); n.put(v.inputs["Density"],f_); v.inputs["Color"].default_value=(.05,.015,.005,1); n.put(v.inputs["Emission Color"],n.ramp(f_,FRAMP)); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",n.f("POWER",f_,1.4),n.f("MULTIPLY",n.prop("flare_on"),3.4)))
FLR=box("FX_FLARE",(-2.2,-1.2,-2.2),(2.2,2.2,2.2),n.fin(vol=v.outputs[0]),"06_FX_In",IN); FLR.location=(0,.1,1.75)
def sparks(name,N,c,par,mat,seed=0,s0=.02,s1=.05):
    """one object per cloud of sparks; animated by scaling/positions through shape key 'go'"""
    r=random.Random(seed); bm=bmesh.new(); dirs=[]
    for i in range(N):
        s=r.uniform(s0,s1); vs0=len(bm.verts); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=s); bm.verts.ensure_lookup_table(); d=V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()*r.uniform(.25,1.); dirs.append((vs0,len(bm.verts),d))
    m=D.meshes.new(name); bm.to_mesh(m); bm.free(); m.materials.append(mat); o=link(D.objects.new(name,m),c); o.parent=par; o.visible_shadow=False; o.shape_key_add(name="Basis"); k=o.shape_key_add(name="go"); k.value=0; k.slider_max=20; co=np.array([v.co for v in m.vertices]); 
    for a,b,d in dirs: co[a:b]+=np.array(d)
    k.data.foreach_set("co",co.astype(np.float32).ravel()); return o
n=NT("FX_Spark"); sparkM=n.fin(n.emis(n.mix(n.prop("spark"),(1,.05,.0),(1,.45,.08)),n.f("MULTIPLY",n.prop("spark"),14.)))
SPK=sparks("SPARKS_IN",70,"06_FX_In",IN,sparkM,3,.012,.035); SPK.location=(0,.1,1.75)
dustM=NT("FX_BoneDust"); dustM=dustM.fin(dustM.bsdf(col=(.55,.46,.34),rough=.9)); BDUST=sparks("BONEDUST",160,"06_FX_In",IN,dustM,5,.010,.045); BDUST.location=(0,.6,2.5)
# ---- broken horn
pts=[V((.0,0,0))+V((.62*t,.0,.16*sin(pi*t*.9)+.05*t)) for t in[k/40 for k in range(41)]]; n=NT("Horn"); P_=n.tc("Object"); tx=n.attr("tal","Vector"); u_=n.sep(tx)[0]; t=n.noise(n.mp(P_,sc=(3,1,1)),16,4); f=n.noise(P_,70,3); c=n.ramp(t,[(.3,(.20,.15,.09)),(.7,(.60,.51,.37))]); burn=n.mr(n.f("ADD",u_,n.f("MULTIPLY",t,.3)),.35,.06); c=n.mix(burn,c,(.016,.012,.010)); em=n.f("MULTIPLY",n.f("MULTIPLY",n.mr(u_,.20,.0,smooth=True),n.mr(f,.40,.62)),n.prop("horn_hot"))
HORN=tube("HORN",pts,lambda t:.070*(1-t**1.6)**.8+.004,n.fin(n.bsdf(col=c,rough=.5,nrm=n.bump(n.f("ADD",t,n.f("MULTIPLY",f,.4)),.8,.012),ec=n.ramp(em,[(0,(1,.14,0)),(1,(1,.36,.006))]),es=n.f("MULTIPLY",em,1.15))),"06_FX_Ext",24); at=HORN.data.attributes.new("tal","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",np.array([(k/40,i/24*6.28,0) for k in range(41) for i in range(24)],np.float32).ravel()); HORN.rotation_mode="QUATERNION"
for i_ in range(24*3):      # splintered root
    k_=i_//24; HORN.data.vertices[i_].co.x+=(NZ.noise(V((cos(i_%24/24*6.283)*2.2,sin(i_%24/24*6.283)*2.2,4.)))*.085+(.03 if i_%5==0 else 0))*(1-k_/3)
HLT=lamp("HORN_light",(0,0,.03),0,(1,.33,.07),.05,HORN,"POINT")
# ---- exterior explosion (simulation) ; filled in when the pack is there
import glob
GAS=sorted(glob.glob(VDB+"gas/**/*.vdb",recursive=True),key=lambda p:int("".join(ch for ch in os.path.basename(p).rsplit(".",1)[0].split("_")[-1] if ch.isdigit()) or 0)); print("GAS frames",len(GAS))
def blastmat(name,pre):
    n=NT(name); fl=n.f("MULTIPLY",n.attr("flames"),n.prop(pre+"_fl")); v=n.n("ShaderNodeVolumePrincipled"); n.put(v.inputs["Density"],n.f("MULTIPLY",n.attr("density"),n.prop(pre+"_d"))); v.inputs["Color"].default_value=(.075,.065,.060,1); v.inputs["Anisotropy"].default_value=.3; n.put(v.inputs["Emission Color"],n.ramp(n.mr(fl,.1,1.3),[(0,(.7,.10,0)),(.3,(1,.20,.003)),(.7,(1,.36,.02)),(1,(1,.60,.10))])); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",n.f("POWER",n.f("MINIMUM",fl,1.6),2.2),n.prop(pre+"_g"))); return n.fin(vol=v.outputs[0])
BL=volob("FX_BLAST",GAS[20] if GAS else "",blastmat("FX_Blast","bl"),"06_FX_Ext")
LBL=lamp("BLAST_light",(0,0,0),0,(1,.48,.16),.5,None,"POINT"); LBL.data.volume_factor=.06
# ---- nostril smoke / breath (soft analytic puffs)
def puffmat(name,col_,pre):
    n=NT(name); P_=n.tc("Object"); r_=n.vf("LENGTH",P_); T_=n.prop(pre+"_t"); nn_=n.noise(n.vf("ADD",P_,n.comb(0.,0.,n.f("MULTIPLY",T_,-.6))),2.1,4,.6,w=n.f("MULTIPLY",T_,.4)); d=n.mr(n.f("ADD",n.f("SUBTRACT",.62,r_),n.f("MULTIPLY",n.f("SUBTRACT",nn_,.5),1.7)),.0,.45,smooth=True); v=n.n("ShaderNodeVolumePrincipled"); n.put(v.inputs["Density"],n.f("MULTIPLY",d,n.prop(pre+"_d"))); v.inputs["Color"].default_value=(*col_,1); v.inputs["Anisotropy"].default_value=.35; n.put(v.inputs["Emission Color"],col_); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",d,n.prop(pre+"_e"))); return n.fin(vol=v.outputs[0])
PUF=box("FX_PUFF",(-1,-1,-1),(1,1,1),puffmat("FX_Puff",(.12,.112,.105),"pf"),"06_FX_Ext"); STM=box("FX_STEAM",(-1,-1,-1),(1,1,1),puffmat("FX_Steam",(.88,.90,.92),"st"),"06_FX_Ext"); STM.rotation_mode=PUF.rotation_mode="QUATERNION"
# ---- the one perfect flame: a billboard whose axis is the flame axis
FW,FL=7.,90.; n=NT("FX_Flame"); uv=n.attr("fuv","Vector"); u_,v_=n.sep(uv)[0:2]; T_=n.prop("fl_t"); s_=n.f("MULTIPLY",v_,FL); x_=n.f("MULTIPLY",u_,FW)
wv=n.f("SUBTRACT",n.noise(n.comb(3.,n.f("SUBTRACT",n.f("MULTIPLY",s_,.22),n.f("MULTIPLY",T_,2.6)),0.),1.,2),.5); x2=n.f("ADD",x_,n.f("MULTIPLY",n.f("MULTIPLY",wv,n.mr(s_,0,60,0,1.5)),1.))
wd=n.f("ADD",.16,n.f("MULTIPLY",n.f("POWER",n.f("MINIMUM",n.f("MULTIPLY",s_,.03),1.),.8),.95)); ed=n.noise(n.comb(n.f("MULTIPLY",x2,1.5),n.f("SUBTRACT",n.f("MULTIPLY",s_,.50),n.f("MULTIPLY",T_,7.)),n.f("MULTIPLY",T_,.6)),1.1,5,.62,dist=.5); e2_=n.noise(n.comb(n.f("MULTIPLY",x2,4.5),n.f("SUBTRACT",n.f("MULTIPLY",s_,1.4),n.f("MULTIPLY",T_,11.)),T_),1.,4,.6)
dd=n.f("DIVIDE",n.f("ABSOLUTE",x2),wd); core=n.mr(dd,1.0,.12,smooth=True); out=n.mr(n.f("ADD",n.f("MULTIPLY",dd,.40),n.f("MULTIPLY",n.f("SUBTRACT",.5,ed),2.0)),.95,.05,smooth=True); lick=n.f("MULTIPLY",out,n.mr(e2_,.25,.65,.35,1.))
dia=n.f("POWER",n.f("ABSOLUTE",n.f("SINE",n.f("MULTIPLY",n.f("SUBTRACT",s_,n.f("MULTIPLY",T_,.15)),1.45))),5.); dia=n.f("MULTIPLY",n.f("MULTIPLY",dia,n.mr(dd,.75,.0,smooth=True)),n.mr(s_,26,2,0,1)); tipm=n.mr(n.f("ADD",s_,n.f("MULTIPLY",n.f("SUBTRACT",ed,.5),7.)),n.f("SUBTRACT",n.prop("fl_len"),4.),n.prop("fl_len"),1.,0.,True); base_=n.mr(s_,0,.5)
I_=n.f("ADD",n.f("MULTIPLY",lick,.55),n.f("ADD",n.f("MULTIPLY",core,.75),n.f("MULTIPLY",dia,1.3))); I_=n.f("MULTIPLY",n.f("MULTIPLY",I_,tipm),n.f("MULTIPLY",base_,n.prop("fl_on"))); colr=n.ramp(n.f("MULTIPLY",I_,.62),[(0,(.6,.06,0)),(.22,(1,.17,.003)),(.5,(1,.33,.015)),(.8,(1,.55,.08)),(1,(1,.80,.40))]); al=n.mr(I_,.02,.50,smooth=True); m=n.fin(n.mixs(al,n.transp(),n.emis(colr,n.f("MULTIPLY",n.f("ADD",.22,n.f("POWER",I_,1.5)),2.0))),blend=True)
K=80; vs=[((2*i-1)*FW/2,0,FL*k/K) for k in range(K+1) for i in(0,1)]; FLM=mesh("FX_FLAME",vs,[(2*k,2*k+1,2*k+3,2*k+2) for k in range(K)],m,"06_FX_Wide"); at=FLM.data.attributes.new("fuv","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",np.array([(i-.5,k/K,0) for k in range(K+1) for i in(0,1)],np.float32).ravel()); FLM.visible_shadow=False; FLM.rotation_mode="QUATERNION"
FLL=[lamp(f"FLAME_light{k}",(0,0,0),0,(1,.46,.15),.6,None,"POINT",shadow=k==0) for k in range(4)]
# ---- cloud layer (simulated clouds) with a hole burned through it, and the light that falls in
CZ=46.; n=NT("FX_Cloud"); pw=n.n("ShaderNodeNewGeometry").outputs["Position"]; hx,hy,_=n.sep(n.vf("SUBTRACT",pw,n.attr("x","Vector")) if 0 else pw)[0:3]
n2=NT("FX_CloudCard"); uv=n2.tc("Object"); x,y,z=n2.sep(uv)[0:3]; T_=n2.prop("cl_t"); w_=n2.vf("SCALE",n2.vf("SUBTRACT",n2.noise(uv,.035,3,out=1),(.5,.5,.5)),sc=16.); P2=n2.vf("ADD",n2.vf("ADD",uv,w_),n2.comb(n2.f("MULTIPLY",T_,.6),0.,0.)); a_=n2.noise(P2,.050,6,.58); b_=n2.noise(P2,.16,4,.6); dn=n2.f("ADD",n2.f("MULTIPLY",a_,.8),n2.f("MULTIPLY",b_,.25)); R_=n2.f("SQRT",n2.f("ADD",n2.f("MULTIPLY",x,x),n2.f("MULTIPLY",y,y))); ang=n2.noise(n2.vf("NORMALIZE",n2.comb(x,y,0.)),1.6,3); hr=n2.f("MULTIPLY",n2.prop("hole"),n2.mr(ang,.3,.7,.75,1.3)); hole=n2.mr(n2.f("ADD",n2.f("SUBTRACT",R_,hr),n2.f("MULTIPLY",n2.f("SUBTRACT",b_,.5),9.)),-1.,5.,smooth=True)
fadeR=n2.mr(R_,60,150,1,0,True); op=n2.f("MULTIPLY",n2.f("MULTIPLY",n2.mr(dn,.36,.56,.55,1.,True),hole),fadeR); shade=n2.ramp(dn,[(.38,(.34,.39,.45)),(.50,(.50,.55,.61)),(.64,(.78,.81,.84))]); rim=n2.f("MULTIPLY",n2.f("MULTIPLY",n2.mr(n2.f("SUBTRACT",R_,hr),18,0,0,1,True),hole),n2.prop("hole_glow")); cc=n2.mix(n2.f("MINIMUM",rim,1.),shade,n2.ramp(b_,[(.3,(1,.36,.12)),(.7,(1,.72,.42))])); cm=n2.fin(n2.mixs(op,n2.transp(),n2.emis(cc,n2.f("ADD",n2.f("ADD",.36,n2.f("MULTIPLY",n2.prop("sunrise"),.55)),n2.f("MULTIPLY",rim,.9)))),blend=True)
CLD=mesh("CLOUDS",[(-160,-160,0),(160,-160,0),(160,160,0),(-160,160,0)],[(0,1,2,3)],cm,"06_FX_Wide",False); CLD.location=(0,4,CZ); CLD.visible_shadow=False
n=NT("FX_Shaft"); uvv=n.attr("fuv","Vector"); u_,v_=n.sep(uvv)[0:2]; st=n.noise(n.comb(n.f("MULTIPLY",u_,7.),.3,n.f("MULTIPLY",n.prop("cl_t"),.05)),1.6,3); a=n.f("MULTIPLY",n.f("MULTIPLY",n.mr(n.f("ABSOLUTE",n.f("MULTIPLY",u_,2.)),1.,.15,smooth=True),n.mr(st,.3,.7,.45,1.)),n.f("MULTIPLY",n.mr(v_,0,.5,.0,1.),n.prop("shaft"))); SHF=mesh("FX_SHAFT",[(-13,0,0),(13,0,0),(6.5,0,1),(-6.5,0,1)],[(0,1,2,3)],n.fin(n.mixs(n.f("MULTIPLY",a,.5),n.transp(),n.emis((1,.80,.56),1.15)),blend=True),"06_FX_Wide",False); at=SHF.data.attributes.new("fuv","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",np.array([(-.5,0,0),(.5,0,0),(.5,1,0),(-.5,1,0)],np.float32).ravel()); SHF.visible_shadow=False
# ---- inhale: wisps pulled towards the mouth (tubes with a travelling dash)
n=NT("FX_Wisp"); al_=n.attr("along"); ph=n.attr("ph"); p_=n.f("FRACT",n.f("ADD",n.f("SUBTRACT",al_,n.f("MULTIPLY",n.prop("wisp_t"),1.)),ph)); a=n.f("MULTIPLY",n.f("MULTIPLY",n.mr(p_,0,.45,0,1,True),n.mr(p_,1.,.88,0,1)),n.f("MULTIPLY",n.prop("wisp"),n.mr(al_,0,.25))); a=n.f("MULTIPLY",a,n.mr(n.f("ABSOLUTE",n.attr("sd")),1.,.0,smooth=True)); WISPM=n.fin(n.mixs(n.f("MULTIPLY",a,.15),n.transp(),n.emis((.74,.80,.86),.75)),blend=True)
# ---- ember
EMB=ball("EMBER",(lambda n:n.fin(n.emis(n.ramp(n.noise(n.tc("Object"),70,3),[(.35,(1,.14,.0)),(.65,(1,.48,.04))]),n.f("MULTIPLY",n.prop("ember"),1.7))))(NT("FX_Ember")),.0085,"06_FX_Ext",sub=4); LEM=lamp("EMBER_light",(0,0,0),0,(1,.42,.12),.02,EMB,"POINT")
for v in EMB.data.vertices: v.co*=1+.35*NZ.noise(V(v.co)*160)
# beetle's insides: the same machine, tiny. Axis along the body, chamber at the tail
BI=empty("B_INNER","04_Beetle",s=.1); BI.parent=BE
def inst(o,nm): q=D.objects.new(nm,o.data); link(q,"04_Beetle"); q.parent=BI; q.matrix_basis=o.matrix_basis.copy(); return q
def glowm(nm,c,s): n=NT(nm); return n.fin(n.mixs(n.f("MULTIPLY",n.prop("beetle_xray"),1.),n.transp(),n.emis(c,n.f("MULTIPLY",s,n.mr(n.n("ShaderNodeLayerWeight").outputs["Facing"],0,1,1.15,.30)))),blend=False)
for o,c,s in((S1,(.95,.93,.86),1.3),(S2,(.03,.62,.80),1.6),(CHAM,(1,.50,.16),1.0),(D.objects["TUBE_W"],(.95,.93,.86),1.2),(D.objects["TUBE_C"],(.03,.62,.80),1.4)):
    q=inst(o,"BI_"+o.name); q.data=o.data.copy(); q.data.materials.clear(); [q.data.materials.append(glowm("BIM_"+o.name,c,s)) for _ in range(3)]
q=tube("BI_flap",[(-.62+1.24*k/10,0.,.38+.10*sin(pi*k/10)) for k in range(11)],lambda t:.11,glowm("BIM_flap",(1,.95,.9),2.2),"04_Beetle",10,lambda t:(3.,1.)); q.parent=BI
BI.rotation_euler=(R(90),0,0); BI.scale=(.088,)*3; BI.location=(0,-.74,.23)   # local +Z (chamber) -> -Y (tail)

# wisps
MTH=V((0,-3.7,5.3)); rw=random.Random(21); vs=[];fs=[];al=[];ph=[]
for i in range(22):
    a=rw.uniform(0,6.28); rr=rw.uniform(4,10); p0=MTH+V((rr*cos(a),-abs(rr*sin(a))*.8-1.,rw.uniform(-4.9,5))); sw=V((rw.uniform(-5,5),rw.uniform(-1,1),rw.uniform(-4,4))); w0=rw.uniform(.10,.34); h=rw.random(); b=len(vs)
    for k in range(25):
        t=k/24; e=t**1.5; p=p0.lerp(MTH,e)+sw*sin(pi*t)*(1-t); w=w0*(1-t*.8)
        for q in(-1,0,1): vs.append((p.x,p.y,p.z+q*w)); al.append(t); ph.append(h)
    fs+=[(b+3*k+j,b+3*k+j+1,b+3*k+j+4,b+3*k+j+3) for k in range(24) for j in(0,1)]
WSP=mesh("FX_WISPS",vs,fs,WISPM,"06_FX_Wide"); WSP.visible_shadow=False
for nm,a in(("along",al),("ph",ph),("sd",[-1.,0.,1.]*(len(vs)//3))): at=WSP.data.attributes.new(nm,"FLOAT","POINT"); at.data.foreach_set("value",np.array(a,np.float32))
# chest cavity and the scales that lift off it
CAV=ball("CHEST_CAV",D.materials["IN_Wall"],.78,"03_Dragon",sub=5); CAV.location=(0,-1.62,2.95)
for v in CAV.data.vertices: v.co*=1+.10*NZ.fractal(V(v.co)*2.5,1.,2.,4)
CAV.data.flip_normals()
r=random.Random(4); bm=bmesh.new(); tgt=[]
idx=np.where((np.linalg.norm(BV-np.array([0,-2.55,2.95]),axis=1)<.72)&(BV[:,1]<-2.1))[0]; L=list(idx); r.shuffle(L)
for i in L[:230]:
    p=V(BV[i]); d=(p-V((0,-1.7,2.95))).normalized(); b=len(bm.verts); m4=M.Translation(p+d*.012)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@M.Rotation(r.uniform(0,6),4,'Z')@M.Diagonal((1,.72,.22,1)); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=r.uniform(.035,.06),matrix=m4); far=(p-V((0,-2.55,2.95))).length; tgt.append((b,len(bm.verts),p,d,far,r.uniform(.5,1.6),V((r.gauss(0,1),r.gauss(0,1),r.gauss(0,1))).normalized()))
m=D.meshes.new("CHIPS"); bm.to_mesh(m); bm.free(); m.materials.append(D.materials["DRAGON_Lid"]); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); CHIPS=link(D.objects.new("CHIPS",m),"03_Dragon"); CHIPS.shape_key_add(name="Basis"); c0=np.array([v.co for v in m.vertices])
for nm,amt,ro_ in(("lift",.16,50),("fly",1.9,260)):
    k=CHIPS.shape_key_add(name=nm); k.value=0; k.slider_max=2; c1=c0.copy()
    for a,b,p,d,far,sp,ax in tgt:
        Rm=np.array(M.Rotation(R(ro_*sp),3,ax)); pp=np.array(p); dv=np.array((d+V((p.x,0,p.z-2.95))*1.3).normalized())*amt*sp; c1[a:b]=(c0[a:b]-pp)@Rm.T+pp+dv
    k.data.foreach_set("co",c1.astype(np.float32).ravel())

HK=lamp("HEAD_key",(-2.3,-3.4,1.7),0,(1,.90,.78),1.1,HT,tgt=(0,-.7,0)); HK.data.volume_factor=.25; HRM=lamp("HEAD_rim",(.9,2.1,2.3),0,(.80,.90,1),.9,HT,tgt=(0,-.6,.1),shadow=False)

# ---- fresh fuel racing up the chamber walls (cools it): thin rivers along the egg's meridians
for nm,lq,o0 in(("W",(.86,.84,.78),0),("C",(.03,.50,.66),1)):
    n=NT("FX_River"+nm); al_=n.attr("along"); fl_=n.f("FRACT",n.f("ADD",n.f("SUBTRACT",n.f("MULTIPLY",al_,2.5),n.f("MULTIPLY",n.prop("river_t"),1.)),n.attr("ph"))); a=n.f("MULTIPLY",n.f("LESS_THAN",al_,n.prop("river")),n.mr(fl_,.0,.5,.35,1.)); a=n.f("MULTIPLY",a,n.mr(al_,1.,.65)); RM=n.fin(n.mixs(a,n.transp(),n.bsdf(col=lq,rough=.12,ec=lq,es=.35))); RM.surface_render_method="DITHERED"; vs=[];fs=[];al=[];ph=[]
    for i in range(o0,18,2):
        fi=R(6+i*168/17.)
        b=len(vs); h=(i*.37)%1
        for k in range(40):
            t=k/39; z=.95+3.1*t; r0=1.50*math.sqrt(max(.02,1-((z-2.45)/2.10)**2)); f2=fi+.10*sin(t*7+i); c=V((r0*cos(f2),r0*sin(f2),z)); w=.050*(1-.55*t)*(1+.3*sin(t*19+i*2))
            for j in range(6): q_=j/6*6.283; vs.append((c.x+w*cos(q_),c.y+w*sin(q_)*.6,c.z+w*.2*sin(q_))); al.append(t); ph.append(h)
        fs+=[(b+6*k+j,b+6*k+(j+1)%6,b+6*k+6+(j+1)%6,b+6*k+6+j) for k in range(39) for j in range(6)]
    o=mesh("RIVER_"+nm,vs,fs,RM,"06_FX_In"); o.parent=IN; o.visible_shadow=False
    for q,a_ in(("along",al),("ph",ph)): at=o.data.attributes.new(q,"FLOAT","POINT"); at.data.foreach_set("value",np.array(a_,np.float32))
