# the dragon's inside: vertical cutaway. Fuel low, flap middle, chamber above, throat to the top. Section plane is y=0, camera looks along +Y.
IX=400.0; IN=empty("INNER_ROOT","05_Inner",(IX,0,0),1)     # 1 unit ~ 0.3 m inside the chest
def ob(o,par=None): o.parent=par or IN; return o
def prof(z,tab):
    for (z0,r0),(z1,r1) in zip(tab,tab[1:]):
        if z0<=z<=z1: t=(z-z0)/(z1-z0); t=t*t*(3-2*t); return r0+(r1-r0)*t
    return tab[0][1] if z<tab[0][0] else tab[-1][1]
def half(name,inner,thick,mats,z0,z1,K=90,S=64,nz=.04,nf=1.6,center=lambda z:(0,0),seed=0,cgroup="05_Inner",a0=0,a1=pi):
    """back half of a thick tube around a wandering centre line, with a clean cut face at y=0. mats=(inside, cut, outside)"""
    vs=[];fs=[];idx=[]; W_=S+1
    for q in(0,1):
        for k in range(K+1):
            z=z0+(z1-z0)*k/K; cx,cy=center(z); r=prof(z,inner) if not callable(inner) else inner(z); th=thick(z) if callable(thick) else thick
            for i in range(W_):
                a=a0+(a1-a0)*i/S; n_=NZ.fractal(V((cos(a)*nf+seed,sin(a)*nf,z*nf*.6+q*7)),1.,2.,4)*nz; rr=max(.002,r+q*th+n_*(1 if q else .7)); vs.append((cx+rr*cos(a),cy+rr*sin(a)*(1 if a1-a0<=pi+.01 else 1),z))
    N_=W_*(K+1)
    for q in(0,N_):
        for k in range(K):
            for i in range(S): a=q+k*W_+i; f=(a,a+1,a+W_+1,a+W_); fs.append(f if q else f[::-1]); idx.append(2 if q else 0)
    for k in range(K):
        for i in(0,S): a=k*W_+i; f=(a,a+W_,a+W_+N_,a+N_); fs.append(f if i==0 else f[::-1]); idx.append(1)
    for k in(0,K):
        for i in range(S): a=k*W_+i; f=(a,a+1,a+1+N_,a+N_); fs.append(f if k==0 else f[::-1]); idx.append(1)
    return ob(mesh(name,vs,fs,list(mats),cgroup,True,idx))
def flesh(name,ca,cb,rough=.34,scale=3.,wet=.5,heat=None,heatk=1.,stri=0.,blood=.6):
    n=NT(name); P_=n.tc("Object"); P2=n.mp(P_,sc=(1,1,.30)) if stri else P_; t=n.noise(P2,scale,3,.6,dist=.6); f=n.noise(P2,scale*7,2)
    vn=n.f("ABSOLUTE",n.f("SUBTRACT",n.noise(P_,scale*.55,2,dist=.9),.5)); vein=n.f("MULTIPLY",n.f("SUBTRACT",1.,n.mr(vn,.004,.022,smooth=True)),n.mr(f,.35,.6))
    c=n.ramp(n.f("ADD",n.f("MULTIPLY",t,.8),n.f("MULTIPLY",f,.2)),[(.28,ca),(.72,cb)]); c=n.mix(n.f("MULTIPLY",vein,blood),c,(.085,.008,.018)); kw={}
    if heat:
        h=n.prop(heat); hz=n.f("MULTIPLY",n.f("MULTIPLY",h,n.mr(t,.25,.75,.45,1.15)),heatk); kw=dict(ec=n.ramp(hz,[(0,(.5,.02,.0)),(.4,(1,.09,.001)),(.75,(1,.20,.008)),(1,(1,.42,.05))]),es=n.f("MULTIPLY",n.f("POWER",hz,1.8),.75))
    return n.fin(n.bsdf(col=c,rough=n.mr(f,.3,.7,rough*.6,rough*1.4),nrm=n.bump(n.f("ADD",t,n.f("MULTIPLY",f,.28)),.7,.09),coat=wet,coatr=.15,**kw))
MUS=flesh("IN_Muscle",(.085,.013,.013),(.27,.060,.048),stri=1,scale=2.2); CUT=flesh("IN_CutEdge",(.52,.23,.17),(.74,.43,.33),.45,5.,.3,blood=.12); GULL=flesh("IN_Throat",(.15,.028,.026),(.40,.12,.095),scale=2.6,heat="heat_throat")
n=NT("IN_Bone"); P_=n.tc("Object"); t=n.noise(P_,2.4,3); f=n.noise(P_,18,2); pore=n.vor(P_,20,"F1"); cr=n.vor(n.vf("ADD",P_,n.vf("SCALE",n.noise(P_,2,3,out="Color"),sc=.5)),1.5,"DISTANCE_TO_EDGE"); crack=n.f("MULTIPLY",n.f("SUBTRACT",1.,n.mr(cr,.0,.022)),n.prop("bone_crack"))
c=n.ramp(t,[(.25,(.36,.26,.165)),(.75,(.72,.58,.41))]); c=n.mix(n.mr(pore,.10,.22,.6,0),c,(.16,.10,.06)); c=n.mix(crack,c,(.02,.008,.005)); h=n.f("MULTIPLY",n.prop("heat"),n.mr(t,.30,.70,.45,1.15)); h=n.f("MULTIPLY",h,n.mr(n.sep(P_)[2],.2,2.2,.8,1.))
BONE=n.fin(n.bsdf(col=c,rough=n.mr(f,.3,.7,.42,.75),nrm=n.bump(n.f("ADD",n.f("MULTIPLY",t,.7),n.f("ADD",n.f("MULTIPLY",f,.35),0.)),.7,.06),ec=n.ramp(h,[(0,(.5,.004,0)),(.4,(1,.035,.001)),(.80,(1,.15,.002)),(1,(1,.30,.015))]),es=n.f("ADD",n.f("MULTIPLY",n.f("POWER",h,3.2),.42),n.f("MULTIPLY",n.f("MULTIPLY",crack,h),1.5))))
RIBM=BONE.copy(); RIBM.name="IN_Rib"; _a=next(x for x in RIBM.node_tree.nodes if x.type=="ATTRIBUTE" and x.attribute_name=="heat"); _a.attribute_name="heat_rib"; sc["heat_rib"]=0.0

def membr(name,tint,alpha=.22,prp=None):
    n=NT(name); P_=n.tc("Object"); t=n.noise(P_,3.5,4); vein=n.f("SUBTRACT",1.,n.mr(n.f("ABSOLUTE",n.f("SUBTRACT",n.noise(P_,1.1,3,dist=1.1),.5)),.004,.020,smooth=True)); lw=n.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.4; a=n.f("ADD",alpha,n.f("ADD",n.f("MULTIPLY",n.f("POWER",lw.outputs["Facing"],1.6),.75),n.f("MULTIPLY",vein,.35)),clamp=True)
    sh=n.bsdf(col=n.mix(vein,tint,(.30,.03,.03)),rough=.16,nrm=n.bump(t,.4,.05),coat=1.,coatr=.05); return n.fin(n.mixs(a,n.transp(),sh),blend=True)
def liquid(name,ca,cb,em):
    n=NT(name); P_=n.tc("Object"); t=n.noise(n.vf("ADD",P_,n.comb(0.,0.,n.f("MULTIPLY",n.prop("flow"),-1.))),2.2,3,dist=1.2); c=n.ramp(t,[(.3,ca),(.7,cb)]); return n.fin(n.bsdf(col=c,rough=.08,coat=1.,coatr=.02,ec=c,es=em,nrm=n.bump(t,.2,.06)))
LW=liquid("FUEL_White",(.62,.60,.55),(.86,.85,.80),.55); LC=liquid("FUEL_Cyan",(.005,.23,.34),(.02,.55,.66),1.15)
# ---- body wall (big concave back wall with muscle bands) and rib arches
vs=[];fs=[];KX,KZ=150,260
for k in range(KZ+1):
    z=-11+34*k/KZ
    for i in range(KX+1):
        x=-8.5+17*i/KX; y=3.4-1.9*(abs(x)/5.2)**2.2+.30*NZ.fractal(V((x*.5,z*.18,2)),1.,2.,5)+.16*sin(x*3.1+1.4*NZ.noise(V((x*.4,z*.25,5)))*3)-.25*exp(-((z*.55+abs(x)*.25)%1.9-.95)**2/.10); vs.append((x,y,z))
for k in range(KZ):
    for i in range(KX): a=k*(KX+1)+i; fs.append((a,a+1,a+KX+2,a+KX+1))
WALL=ob(mesh("IN_Wall",vs,fs,flesh("IN_Wall",(.050,.008,.009),(.20,.040,.034),stri=1,scale=1.5,heat="heat_wall",heatk=.8),"05_Inner"))
RIBS=[]
for j,z in enumerate(np.arange(-8.6,16.,2.45)):
    for s in(-1,1):
        pts=[]; 
        for k in range(45): t=k/44; a=.10+1.35*t; pts.append((s*(.35+5.0*sin(a)),3.05-3.3*(1-cos(a))+.0,z+.9-1.9*t+.35*sin(pi*t)))
        o=tube(f"RIB_{j}_{s}",pts,lambda t:.30*(1-.35*t)*(.92+.08*sin(t*22)),RIBM,"05_Inner",18,lambda t:(.72,1.15)); ob(o); RIBS.append(o)
# spine knuckles down the back
for j,z in enumerate(np.arange(-9.,16.,1.22)): o=tube(f"VERT_{j}",[(0,3.05,z-.42+.84*k/12) for k in range(13)],lambda t:.40+.17*abs(2*t-1)**2,RIBM,"05_Inner",20); ob(o)
# ---- throat: chamber outlet (z=4.6) up to z=20
thr=lambda z:(.35*sin((z-4.6)*.24),.10*sin((z-4.6)*.4))
TT=[(4.2,.70),(5.2,.80),(7,.92),(12,.98),(20,1.1)]; half("IN_Throat",TT,.34,(GULL,CUT,MUS),4.35,21,180,48,.05,2.,thr)
for j,z in enumerate(np.arange(5.4,20.5,.62)):       # cartilage rings showing in the cut face
    cx,cy=thr(z); r=prof(z,TT); pts=[(cx+(r+.17)*cos(a),cy+(r+.17)*sin(a)+.0,z) for a in[pi*k/30 for k in range(31)]]; ob(tube(f"RING_{j}",pts,lambda t:.105,RIBM,"05_Inner",12))
# ---- chamber: bone egg, grown from the ribs
CH=[(.55,.46),(.9,.95),(1.6,1.52),(2.5,1.72),(3.4,1.45),(4.1,.95),(4.6,.70)]; CHAM=half("IN_Chamber",CH,lambda z:.42+.10*sin(z*2.2),(BONE,BONE,BONE),.45,4.65,120,96,.07,2.4); CHAM["c"]=1
# growth mask: plates knit together
at=CHAM.data.attributes.new("grow","FLOAT","POINT"); gv=[]
for v in CHAM.data.vertices:
    p=v.co; a=math.atan2(max(p.y,0),p.x)/pi; d=min(a,1-a)*2; gv.append(min(1,max(0,.55*d+.30*(1-abs(p.z-2.5)/2.1)+.28*(NZ.fractal(V((p.x*1.2,p.y*1.2,p.z*1.2+3)),1.,2.,4)))))
gv=np.array(gv); gv=(gv-gv.min())/np.ptp(gv); at.data.foreach_set("value",gv.astype(np.float32))
m=BONE.copy(); m.name="IN_BoneGrow"; n=NT.__new__(NT); n.m=m; n.t=m.node_tree; o_=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); s_=o_.inputs[0].links[0].from_socket; g_=n.prop("grow"); d_=n.f("SUBTRACT",n.f("MULTIPLY",g_,1.12),n.attr("grow")); vis=n.f("GREATER_THAN",d_,0.); rim=n.f("MULTIPLY",n.f("SUBTRACT",1.,n.mr(d_,0,.07)),n.f("LESS_THAN",g_,.995)); n.t.links.new(n.mixs(vis,n.transp(),n.adds(s_,n.emis((1,.55,.28),n.f("MULTIPLY",rim,1.6)))),o_.inputs[0]); m.surface_render_method="DITHERED"; CHAM.data.materials.clear(); [CHAM.data.materials.append(m) for _ in range(3)]
# ---- neck below the chamber (valve seat) and the two feed tubes to the sacs
VS=[(-1.2,.50),(-.35,.46),(.05,.40),(.30,.40),(.62,.50)]; half("IN_Seat",VS,.30,(GULL,CUT,MUS),-1.25,.58,50,48,.03,2.)
SACX=1.50; SACZ=-5.0
def sac(name,s,tint,liq):
    vs=[];fs=[];K,S=48,56; pr=lambda t:1.42*(sin(pi*min(1,max(0,t))**.80))**.62*(1-.12*t)+.02
    for k in range(K+1):
        t=k/K; z=SACZ-2.5+4.6*t
        for i in range(S): a=2*pi*i/S; r=pr(t)*(1+.13*NZ.fractal(V((cos(a)*1.3+s*5,sin(a)*1.3,z*.5)),1.,2.,3)+.022*sin(9*a+z*.6)*sin(pi*t)); vs.append((s*SACX+r*cos(a)*.98-s*.25*t*t,.75+r*sin(a)*.85,z))
    for k in range(K):
        for i in range(S): a=k*S+i; b=k*S+(i+1)%S; fs.append((a,b,b+S,a+S))
    o=ob(mesh(name,vs,fs,membr("MEM_"+name,tint),"05_Inner")); l=ob(mesh("LIQ_"+name,[((x-s*SACX)*.93+s*SACX,(y-.75)*.93+.75,z) for x,y,z in vs],fs,liq,"05_Inner")); return o,l
S1,L1_=sac("SAC_W",-1,(.62,.38,.32),LW); S2,L2_=sac("SAC_C",1,(.42,.36,.40),LC)
# liquid level: clip above prop in world z, flat surface tinted the same
for mt,pn in((LW,"lvl_w"),(LC,"lvl_c")):
    n=NT.__new__(NT); n.m=mt; n.t=mt.node_tree; o_=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); s_=o_.inputs[0].links[0].from_socket; z=n.sep(n.tc("Object"))[2]; x_=n.sep(n.tc("Object"))[0]; lv=n.mr(n.prop(pn),0,1,SACZ-2.6,SACZ+2.0); wv=n.f("MULTIPLY",n.f("SINE",n.f("ADD",n.f("MULTIPLY",x_,3.),n.f("MULTIPLY",n.prop("flow"),6.))),.035); keep=n.f("MAXIMUM",n.f("LESS_THAN",z,n.f("ADD",lv,wv)),n.f("GREATER_THAN",z,SACZ+2.25)); n.t.links.new(n.mixs(keep,n.transp(),s_),o_.inputs[0]); mt.surface_render_method="DITHERED"
TUBEM=membr("MEM_Tube",(.60,.34,.28),.18); FT={}
for nm,s,lq in(("W",-1,LW),("C",1,LC)):
    P0,P1,P2,P3_=V((s*(SACX-.25),.75,SACZ+2.0)),V((s*(SACX-.25),.75,SACZ+3.2)),V((s*.55,.35,-2.5)),V((s*.17,.16,-1.0)); pts=[((1-t)**3*P0+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*P3_) for t in[k/50 for k in range(51)]]; FT[nm]=pts; ob(tube("TUBE_"+nm,pts,lambda t:.30-.06*t,TUBEM,"05_Inner",24)); q=ob(tube("FLOW_"+nm,pts,lambda t:.235-.055*t,None or lq.copy(),"05_Inner",20)); 
    at=q.data.attributes.new("along","FLOAT","POINT"); at.data.foreach_set("value",np.repeat(np.linspace(0,1,51),20).astype(np.float32)); m=q.data.materials[0]; m.name="FLOW_"+nm; n=NT.__new__(NT); n.m=m; n.t=m.node_tree; o_=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); mixn=o_.inputs[0].links[0].from_node; s_=mixn.inputs[2].links[0].from_socket; n.t.links.new(n.mixs(n.f("LESS_THAN",n.attr("along"),n.prop("fill_tube")),n.transp(),s_),o_.inputs[0])
# liquid column standing in the valve seat below the flap
vs=[];fs=[];
COL={}
for nm,s,lq in(("W",-1,LW),("C",1,LC)):
    m=lq.copy(); m.name="SEAT_"+nm; n=NT.__new__(NT); n.m=m; n.t=m.node_tree; o_=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); mixn=o_.inputs[0].links[0].from_node; s_=mixn.inputs[2].links[0].from_socket; oc=n.tc("Object"); z=n.sep(oc)[2]; n.t.links.new(n.mixs(n.f("LESS_THAN",n.f("ADD",z,n.f("MULTIPLY",n.noise(oc,5,2),.25)),n.mr(n.prop("fill_seat"),0,1,-1.35,.35)),n.transp(),s_),o_.inputs[0]); vs=[];fs=[];K,S=30,24
    for k in range(K+1):
        z=-1.25+1.45*k/K; r=prof(z,VS)*.93
        for i in range(S+1): a=(pi/2+pi*i/S) if s<0 else(-pi/2+pi*i/S); vs.append((r*cos(a),max(r*sin(a),.012),z))
    for k in range(K):
        for i in range(S): a=k*(S+1)+i; fs.append((a,a+1,a+S+2,a+S+1))
    o=ob(mesh("SEATLIQ_"+nm,vs,fs,m,"05_Inner")); b0=len(vs); COL[nm]=o
# front faces of that column (section): two flat strips meeting in the middle
for nm,s in(("W",-1),("C",1)):
    o=COL[nm]; bm=bmesh.new(); bm.from_mesh(o.data); K=30; row=[]
    for k in range(K+1): z=-1.25+1.45*k/K; r=prof(z,VS)*.93; row.append([bm.verts.new((s*r*j/6,.012,z)) for j in range(7)])
    for a,b in zip(row,row[1:]):
        for j in range(6): bm.faces.new((a[j],a[j+1],b[j+1],b[j]) if s>0 else(a[j+1],a[j],b[j],b[j+1])).smooth=True
    bm.to_mesh(o.data); bm.free()
# ---- the flap: a soft leaf hinged on the left of the seat, at z=.38. FLAP prop: 0 = folded down the wall (open), 1 = shut. FBEND bows it
FN,FM=40,18; flapM=NT("IN_Flap"); n=flapM; P_=n.tc("Object"); uvw=n.attr("fl","Vector"); t=n.noise(uvw,7,4); vein=n.f("SUBTRACT",1.,n.mr(n.f("ABSOLUTE",n.f("SUBTRACT",n.noise(uvw,3.2,3,dist=1.2),.5)),.006,.030,smooth=True)); c=n.mix(n.f("MULTIPLY",vein,.8),n.ramp(t,[(.3,(.62,.24,.19)),(.7,(.85,.46,.36))]),(.34,.03,.035)); flapM=n.fin(n.bsdf(col=c,rough=.2,coat=1.,coatr=.06,sss=.6,sssr=.15,nrm=n.bump(n.f("ADD",t,n.f("MULTIPLY",vein,.5)),.5,.03),ec=n.mix(n.f("MULTIPLY",n.prop("flap_glow"),1.),(.9,.18,.10),(1,.42,.12)),es=n.f("ADD",.05,n.f("MULTIPLY",n.prop("flap_glow"),n.mr(vein,0,1,1.5,.35)))))
FLW=.80; vs=[(0,0,0)]*(2*(FN+1)*(FM+1)); fs=[]; N_=(FN+1)*(FM+1)
for q in(0,N_):
    for k in range(FN):
        for i in range(FM): a=q+k*(FM+1)+i; f=(a,a+1,a+FM+2,a+FM+1); fs.append(f if q else f[::-1])
for k in range(FN):
    for i in(0,FM): a=k*(FM+1)+i; fs.append((a,a+FM+1,a+FM+1+N_,a+N_))
for i in range(FM): a=FN*(FM+1)+i; fs.append((a,a+1,a+1+N_,a+N_))
FLAP=ob(mesh("FLAP",vs,fs,flapM,"05_Inner")); at=FLAP.data.attributes.new("fl","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",np.array([(k/FN,i/FM,q*.1) for q in(0,1) for k in range(FN+1) for i in range(FM+1)],np.float32).ravel())
FLAP.shape_key_add(name="Basis")
def flap_shape(shut,bend=0.,size=1.,wave=0.):
    """leaf from hinge (-.42) toward +x. returns verts"""
    out=[]; L=.88*size
    for q in(0,1):
        for k in range(FN+1):
            u=k/FN; s=L*u; a0=R(-80+80*shut); x=0;z=0; st=14
            for j in range(st): uu=u*(j+.5)/st; a=a0+(1-shut)*R(34)*uu+bend*(1.-2.*uu)*1.1+wave*sin(uu*7.)*.35; x+=cos(a)*s/st; z+=sin(a)*s/st
            th=.085*(1-.62*u)+.014
            for i in range(FM+1):
                v=i/FM; y=.43*v; hw=math.sqrt(max(0,1-((u-.5)*2)**2*.0)); out.append((-.43+x+.0,y*(1-.0*u)+.004,.34+z-.10*bend*(1-(2*v-1)**2)*sin(pi*u)*0+ (th if q else 0)-.5*th))
    return np.array(out,np.float32)
for nm,kw in(("shut",dict(shut=1.)),("half",dict(shut=.5)),("bowed",dict(shut=1.,bend=.30)),("open",dict(shut=0.)),("seed",dict(shut=.25,size=.04)),("waveA",dict(shut=.62,wave=.9)),("waveB",dict(shut=.62,wave=-.9))):
    k=FLAP.shape_key_add(name=nm); k.value=0; k.slider_min=-1; k.slider_max=2; k.data.foreach_set("co",flap_shape(**kw).ravel())
FLAP.data.shape_keys.key_blocks["Basis"].data.foreach_set("co",flap_shape(0.).ravel()); FLAP.data.vertices.foreach_set("co",flap_shape(0.).ravel())
COLL=[ob(tube(f"COLLAR_{k}",[((r+d)*cos(a),(r+d)*sin(a)+y_,z) for a in[pi*j/40 for j in range(41)]],lambda t,w=w:w*(1+.03*sin(t*17)),CUT,"05_Inner",14)) for k,(z,r,d,w,y_) in enumerate(((4.50,.74,.16,.19,-.004),(.50,.50,.13,.165,-.004),(-1.22,.50,.11,.15,-.004)))]
LIP=ob(tube("SEAT_LIP",[(.43*cos(a),.43*sin(a)+.004,.30) for a in[pi*k/30 for k in range(31)]],lambda t:.055,CUT,"05_Inner",12))
# ---- inside lighting
def lamp(nm,loc,e,col_,size,par=IN,typ="AREA",tgt=None,shadow=True):
    l=D.lights.new(nm,typ); l.energy=e; l.color=col_; l.use_shadow=shadow
    if typ=="AREA": l.shape="DISK"; l.size=size
    else: l.shadow_soft_size=size
    o=link(D.objects.new(nm,l),"07_Camera_Light"); o.parent=par; o.location=loc
    if tgt is not None: o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
LK=lamp("IN_key",(-6,-9,9),1500,(1,.86,.74),3.5,tgt=(0,1,1)); LF=lamp("IN_fill",(7,-9,-3),480,(.62,.78,1),5,tgt=(0,1,-2),shadow=False); LR1=lamp("IN_rim",(3.8,1.2,7.5),420,(1,.55,.35),1.5,tgt=(0,1,2)); LT=lamp("IN_top",(0,-6,17),900,(1,.82,.7),3,tgt=(0,1,12),shadow=False); LFIRE=lamp("IN_fire",(0,.1,2.4),0,(1,.42,.12),.5,typ="POINT"); LFUEL=lamp("IN_fuel",(1.4,-1.9,-5),60,(.25,.85,1),.8,typ="POINT",shadow=False)
