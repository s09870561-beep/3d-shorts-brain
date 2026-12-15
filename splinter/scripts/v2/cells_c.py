# C part 1: floor, vessel, per-cell materials, instanced see-through cells, hero shapes, packed pile. Needs common2, sdf, set_c2.
def floor_z(x,y):
    p=np.stack([x,y,x*0],-1).reshape(-1,3); z=1.3*ns(p,.055).reshape(x.shape)+.55*ns(p,.17,2.).reshape(x.shape)+.2*ns(p,.5,4.).reshape(x.shape); d=np.hypot(x,y/.8); return z+2.2*np.exp(-((d-21.)/5.)**2)-1.2
fz1=lambda x,y:float(floor_z(np.array([[x]],float),np.array([[y]],float))[0,0])
s_=np.linspace(-1,1,420); s_=np.sign(s_)*(.35*abs(s_)+.65*abs(s_)**2.4); Fx,Fy=np.meshgrid(-25+190*s_,170*s_); FLO=nmesh("FLOOR",np.stack([Fx,Fy,floor_z(Fx,Fy)],-1).reshape(-1,3),grid_faces(420,420),STR,"03_Cells"); attrf(FLO.data,"cuv",np.stack([Fx*.25,Fy*.6,Fx*0],-1).reshape(-1,3),"FLOAT_VECTOR")
gs_=np.random.default_rng(200)
for i in range(60):                           # wet strands crossing the space, kept off the road and the camera side
    x0,y0=gs_.uniform(-85,75),gs_.uniform(-100,110); a=gs_.uniform(0,pi); L_=gs_.uniform(60,140); t=np.linspace(-.5,.5,60); X_=x0+cos(a)*L_*t+2*np.sin(t*9+i); Y_=y0+sin(a)*L_*t
    if np.any((np.hypot(X_,Y_)<31)|((X_<24)&(Y_>-48)&(Y_<24))|((Y_<-25)&(X_<60))): continue
    strand(f"str{i}",np.stack([X_,Y_,gs_.uniform(0,45)+25*(2*t)**2*gs_.uniform(-.3,.8)+2*np.sin(t*9+i)],-1),gs_.uniform(.5,1.8),14)
# ---- vessel
VX,VZ,VR=-64.,9.,13.; nth,nyv=170,260; Th,Yv=np.meshgrid(np.linspace(pi,3*pi,nth,endpoint=False),np.linspace(-95,95,nyv)); q=NT("Vessel_C"); p=q.attr("vuv","Vector"); pd=q.vf("ADD",q.mp(p,sc=(1,.42,1)),q.vf("SCALE",q.noise(p,.45,2,out=1),sc=1.6)); v=q.vor(pd,.42,"DISTANCE_TO_EDGE"); n1=q.noise(p,.25,3); c=q.mix(q.mr(n1,.35,.65),(.42,.008,.010),(.60,.035,.028)); c=q.mix(q.mr(v,.05,.0),c,(.20,.002,.005)); q.fin(fog(q,q.bsdf(col=c,rough=.28,spec=.5,coat=.4,coatr=.12,nrm=q.bump(q.f("ADD",q.mr(v,.0,.30,smooth=True),q.f("MULTIPLY",n1,.5)),.35,.12),ec=(.9,.03,.02),es=.06)))
VES=nmesh("VESSEL",np.stack([VX+VR*np.cos(Th),Yv,VZ+VR*np.sin(Th)],-1).reshape(-1,3),grid_faces(nyv,nth,True),q.m,"03_Cells"); attrf(VES.data,"vuv",np.stack([Th*VR,Yv,Yv*0],-1).reshape(-1,3),"FLOAT_VECTOR")
# ---- cell materials. Per cell: glow (bleach), dead. Scene: win (lit windows), creamy (turning to pus)
for n_ in("win","creamy","hero_glow","hero_dead","hero_dim"): P(n_,0)
CRM=(.84,.67,.32)
def ins(q,n): return q.n("ShaderNodeAttribute",attribute_type="INSTANCER",attribute_name=n).outputs["Fac"]
def jelly2(nm,body,rimc,rs,a0,inst=True):
    q=NT(nm); glow,dead=(ins(q,"glow"),ins(q,"dead")) if inst else (q.prop("hero_glow"),q.prop("hero_dead")); cr=q.prop("creamy"); p=q.attr("rp","Vector"); n1=q.noise(p,5.,2); nb=q.bump(n1,.45,.06); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; q.put(lw.inputs["Normal"],nb); e=q.f("POWER",lw.outputs[1],2.2); gr=q.mr(q.vor(p,15.),.26,.08); cl=q.mr(n1,.42,.68); live=q.f("SUBTRACT",1.,dead)
    c=q.mix(cl,body,tuple(.45*x+.36 for x in body)); c=q.mix(q.f("MULTIPLY",e,.8),c,(.80,.80,.80)); c=q.mix(q.f("MULTIPLY",glow,.8),c,(.22,.62,.12)); c=q.mix(dead,c,q.mix(n1,(.20,.17,.19),(.40,.36,.36))); c=q.mix(cr,c,CRM)
    em=q.mix(q.f("MINIMUM",glow,1.),q.mix(e,q.mix(.5,body,rimc),rimc),q.mix(gr,(.10,.75,.08),(.55,1.,.25))); es=q.f("ADD",q.f("MULTIPLY",live,q.f("ADD",.05,q.f("MULTIPLY",e,rs))),q.f("MULTIPLY",glow,q.f("ADD",.16,q.f("MULTIPLY",gr,.35))))
    al=q.f("ADD",q.f("ADD",a0,q.f("MULTIPLY",cl,.10)),q.f("ADD",q.f("MULTIPLY",gr,.16),q.f("MULTIPLY",e,.78)),clamp=True); al=q.f("MAXIMUM",al,q.f("MULTIPLY",dead,.74)); al=q.f("MAXIMUM",al,cr); bf=q.n("ShaderNodeNewGeometry").outputs["Backfacing"]; al=q.f("MULTIPLY",al,q.f("SUBTRACT",1.,bf))
    q.fin(q.mixs(al,q.transp(),fog(q,q.bsdf(col=c,rough=q.mix(dead,(.18,)*3,(.42,)*3),nrm=nb,spec=.75,ec=em,es=es)))); q.m.surface_render_method="DITHERED"; q.m.use_transparent_shadow=False; return q.m
def nuc2(nm,c0,c1,es,inst=True,we=1.):
    q=NT(nm); dead=ins(q,"dead") if inst else q.prop("hero_dead"); n=q.noise(q.tc("Object"),5.,2); c=q.mix(q.mr(n,.35,.65),c0,c1); c=q.mix(dead,c,(.085,.065,.075)); c=q.mix(q.prop("creamy"),c,CRM); li=q.f("SUBTRACT",1.,dead); li=li if inst else q.f("MULTIPLY",li,q.f("SUBTRACT",1.,q.f("MULTIPLY",q.prop("hero_dim"),.6))); w_=q.f("MULTIPLY",q.prop("win"),we)
    q.fin(fog(q,q.bsdf(col=c,rough=.35,spec=.4,ec=q.mix(q.f("MINIMUM",w_,1.),c1,(.10,.36,1.)),es=q.f("MULTIPLY",li,q.f("ADD",es,w_))))); return q.m
JI=jelly2("JellyI",(.40,.28,.50),(.74,.74,1.),.26,.40); JH=jelly2("JellyH",(.16,.46,.90),(.40,.82,1.),.80,.26,False); NI=nuc2("NucI",(.12,.025,.30),(.28,.085,.52),.14); NH=nuc2("NucH",(.001,.035,.62),(.004,.16,1.),.62,False,.5)
q=NT("GrI"); q.fin(fog(q,q.bsdf(col=(.60,.48,.70),rough=.4,ec=(.5,1.,.25),es=q.f("ADD",.05,q.f("MULTIPLY",ins(q,"glow"),.9))))); GI_=q.m
q=NT("GrH"); hg=q.prop("hero_glow"); q.fin(fog(q,q.bsdf(col=q.mix(hg,(.60,.80,.95),(.35,.90,.18)),rough=.3,ec=q.mix(hg,(.25,.65,1.),(.45,1.,.18)),es=q.f("MULTIPLY",q.f("SUBTRACT",1.,q.prop("hero_dead")),q.f("ADD",.30,q.f("MULTIPLY",hg,1.1)))))); GH_=q.m
def beads(lod):
    v0,f0=ICO[lod]; d=None
    for c_,r_ in zip(np.array([(-.30,.12,.10),(.02,-.16,-.04),(.30,.10,.02)])*1.05,(.27,.29,.26)): b=(v0*c_).sum(1); k=b*b-(c_@c_)+r_*r_; t=np.where(k>0,b+np.sqrt(np.maximum(k,0)),0); d=t if d is None else smax(d,t,.10)
    return v0*np.maximum(d,.12)[:,None],f0
VARC=D.collections.new("cell_shapes"); VARC.use_fake_user=True; SHP=[]; gv,gf=ICO[1]; NG=13
def unlink_to(o,c): coll("08_Asset_Anchors").objects.unlink(o); c.objects.link(o); o.visible_shadow=False
for kk in range(10):                      # 0-4 for the crowd, 5-9 the same five shapes with a fine mesh for cells near the lens
    k=kk%5; iv,ifc=ICO[4 if kk<5 else 6]; nv_,nf_=beads(3 if kk<5 else 5); gv,gf=ICO[1 if kk<5 else 3]; rg=np.random.default_rng(50+k); d=rg.normal(0,1,(NG,3)); d/=np.linalg.norm(d,axis=1)[:,None]; gc_=d*rg.uniform(.45,.8,NG)[:,None]; g_v=(gc_[:,None]+gv[None]*(.030*rg.uniform(.7,1.4,NG))[:,None,None]).reshape(-1,3); g_f=(gf[None]+np.arange(NG)[:,None,None]*len(gv)).reshape(-1,3); RR=rotm(rg,1)[0]; A0=np.vstack([iv,nv_@RR.T,g_v])
    o=nmesh(f"cs{kk}",A0,np.vstack([ifc,nf_+len(iv),g_f+len(iv)+len(nv_)]),[JI,NI,GI_],"08_Asset_Anchors"); o.data.polygons.foreach_set("material_index",np.concatenate([np.zeros(len(ifc)),np.ones(len(nf_)),np.full(len(g_f),2)]).astype(np.int32)); attrf(o.data,"rp",A0*.5+k*1.7,"FLOAT_VECTOR"); unlink_to(o,VARC); SHP.append((o,A0,iv))
def wobble(t):
    for k,(o,A0,iv) in enumerate(SHP): s=(k%5)*7.3; d=.09*ns(iv,1.5,s+t*.045)+.06*ns(iv,3.4,s*2-t*.06)+.03*np.abs(ns(iv,7.5,s+t*.05)); B=A0.copy(); B[:len(iv)]*=(1+d*1.2)[:,None]; setv(o,B)
def instancer(nm,n,coll_):
    m=D.meshes.new(nm); m.from_pydata([(0,0,0)]*n,[],[]); o=D.objects.new(nm,m); link(o,"03_Cells")
    for a,t in(("rot","FLOAT_VECTOR"),("scl","FLOAT_VECTOR"),("glow","FLOAT"),("dead","FLOAT"),("vid","INT")): m.attributes.new(a,t,"POINT")
    m.attributes["vid"].data.foreach_set("value",np.arange(n,dtype=np.int32)%max(1,min(5,len(coll_.objects)))); t=D.node_groups.new(nm,"GeometryNodeTree"); t.interface.new_socket("Geometry",in_out="INPUT",socket_type="NodeSocketGeometry"); t.interface.new_socket("Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry"); N_=t.nodes.new; gi,go=N_("NodeGroupInput"),N_("NodeGroupOutput"); ip=N_("GeometryNodeInstanceOnPoints"); ci=N_("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value=coll_; ci.inputs["Separate Children"].default_value=True; ci.inputs["Reset Children"].default_value=True
    def na_(a,ty): x=N_("GeometryNodeInputNamedAttribute"); x.data_type=ty; x.inputs["Name"].default_value=a; return x.outputs[0]
    L=t.links.new; mp=N_("GeometryNodeMeshToPoints"); mp.inputs["Radius"].default_value=.01; dl=N_("GeometryNodeDeleteGeometry"); cm=N_("FunctionNodeCompare"); cm.data_type="FLOAT"; cm.operation="LESS_THAN"; ln=N_("ShaderNodeVectorMath"); ln.operation="LENGTH"; L(na_("scl","FLOAT_VECTOR"),ln.inputs[0]); L(ln.outputs["Value"],cm.inputs[0]); cm.inputs[1].default_value=.01
    L(gi.outputs[0],mp.inputs[0]); L(mp.outputs[0],dl.inputs[0]); L(cm.outputs[0],dl.inputs["Selection"]); L(dl.outputs[0],ip.inputs["Points"]); L(ci.outputs[0],ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value=True; L(na_("vid","INT"),ip.inputs["Instance Index"]); er=N_("FunctionNodeEulerToRotation"); L(na_("rot","FLOAT_VECTOR"),er.inputs[0]); L(er.outputs[0],ip.inputs["Rotation"]); L(na_("scl","FLOAT_VECTOR"),ip.inputs["Scale"]); L(ip.outputs[0],go.inputs[0]); md=o.modifiers.new("inst","NODES"); md.node_group=t; return o
def seti(o,pos,rot,scl,glow=0.,dead=0.):
    m=o.data; n=len(m.vertices)
    if o.name=="CELLS": m.attributes["vid"].data.foreach_set("value",(np.arange(n)%5+5*(np.linalg.norm(np.asarray(pos)-np.array(RIG.location),axis=1)<9.5*np.sqrt(50/np.clip(50 if cd.lens>50 else cd.lens,30,50)))).astype(np.int32))
    setv(o,pos); A_=m.attributes; A_["rot"].data.foreach_set("vector",np.asarray(rot,np.float32).ravel()); A_["scl"].data.foreach_set("vector",np.asarray(scl,np.float32).ravel()); A_["glow"].data.foreach_set("value",np.broadcast_to(np.asarray(glow,np.float32),(n,)).copy()); A_["dead"].data.foreach_set("value",np.broadcast_to(np.asarray(dead,np.float32),(n,)).copy()); m.update(); o.update_tag()
NR,NC=430,1150; NCELL=NR+NC; CEL=instancer("CELLS",NCELL,VARC)
# ---- hero
HA=pi+.02; HZ=6.2; O_=np.array([-tower_r(np.array([HA]),np.array([HZ]))[0],tower_p(np.array([HA]),np.array([HZ]))[0,1],HZ]); rgH=np.random.default_rng(3); ARMS=[(2*pi*(i+.5)/12+rgH.normal(0,.14),rgH.uniform(1.75,2.45),rgH.uniform(.28,.42),rgH.normal(0,.35)) for i in range(12)]
hH=.044; loH=np.array([-2.7,-2.9,-3.1]); hiH=np.array([1.1,2.9,3.1]); GH=grid3(loH,hiH,hH); YZ=GH[0,:,:,1:]
def hero_mesh(op,slip,f,bulge=0.,hang=0.):
    """op 0..1.1: how far the film is spread over the wood"""
    O2=O_+np.array([0,0,-slip]); q=GH; dw=wood_d(GH+O2.astype(np.float32)); d=smin(sd_ell(q,(-1.20-.10*bulge,0,.05-.35*hang),np.array((1.06,.98,1.06))*(1+.10*bulge)),sd_ell(q,(-.40,0,-.1*hang),(.78,.55+.57*op,.60+.62*op)),.35); y,z=YZ[...,0],YZ[...,1]; s2=np.sqrt(y**2+(z/1.12)**2)-1.42*(.35+.65*op)
    for i,(a,L_,w_,bd) in enumerate(ARMS):
        L_=(1.45+(L_-1.45)*abs(cos(a))**.7)*max(.35,min(1.15,op*(1+.10*sin(f*.35+i*2.)))); pr=None
        for k in range(8):
            t=k/7; an=a+bd*t*t+.05*sin(f*.2+i); c_=np.array([cos(an),sin(an)*1.08])*(.5+(L_-.5)*t)
            if pr is not None: wa=w_*(1-.86*(t-.07))+.07*exp(-((t-1.)/.10)**2); dd=c_-pr; u=np.clip(((YZ-pr)@dd)/(dd@dd+1e-9),0,1); s2=smin(s2,np.sqrt(((YZ-pr-u[...,None]*dd)**2).sum(-1))-wa*min(1,op*1.3+.1),.40)
            pr=c_
    th_=.13*np.clip(-s2/.50,0,1)**.6+.05*np.exp(-((s2+.14)/.09)**2)+.105; d=smin(d,smax(np.broadcast_to(s2[None],dw.shape),dw-th_[None],.10),.38); d=d+(ns(q.reshape(-1,3),2.6,1.+f*.03)*.045).reshape(d.shape)
    if op>.3: d=smax(d,-sd_ell(q,(-.05,0,0),(.50*op,.55*op,.62*op)),.12)
    v,fa=surface_nets(smax(d,.02-dw,.05).astype(np.float32),loH,hH); v=relax(v,fa,9); o=remesh_obj("HERO",v+O2,fa,JH,"03_Cells"); attrf(o.data,"rp",v*.5,"FLOAT_VECTOR"); o.visible_shadow=False; return O2+np.array([-1.22-.1*bulge,0,.05-.35*hang])
hb,hbf=ICO[5]; hnv,hnf=beads(4); rg=np.random.default_rng(4); d=rg.normal(0,1,(90,3)); d/=np.linalg.norm(d,axis=1)[:,None]; hg0=d*rg.uniform(.35,.85,90)[:,None]; hgs=.034*rg.uniform(.6,1.4,90); gv2,gf2=ICO[2]; RN0=rotm(np.random.default_rng(2),1)[0]
HN=nmesh("HERO_nuc",hnv,hnf,NH,"03_Cells"); HG=nmesh("HERO_gr",np.zeros((90*len(gv2),3)),(gf2[None]+np.arange(90)[:,None,None]*len(gv2)).reshape(-1,3),GH_,"03_Cells"); HB=nmesh("HERO_ball",hb,hbf,JH,"03_Cells"); attrf(HB.data,"rp",hb*.5,"FLOAT_VECTOR"); HG.visible_shadow=HB.visible_shadow=False
def hero_inside(c,sq=(1,1,1),gather=0.,f=0,spin=0.):
    sq=np.array(sq,float); Rz=np.array(M.Rotation(spin,3,"Y")); setv(HN,(hnv@RN0.T@Rz.T)*sq*1.05+c); g=hg0*(1-.40*gather)+.03*np.sin(f*.15+hg0*9); setv(HG,(((g@Rz.T)*sq)[:,None]+gv2[None]*(hgs*(1+1.1*gather))[:,None,None]+c).reshape(-1,3))
def ball(c,sq,f,amp=1.): d=amp*(.10*ns(hb,1.5,f*.05)+.055*ns(hb,3.6,-f*.06)+.03*np.abs(ns(hb,8.,f*.04))); setv(HB,hb*(1+d)[:,None]*1.10*np.array(sq)+c)
def plight(nm,loc,e,col_,rad):
    o=D.objects.get(nm)
    if not o: l=D.lights.new(nm,"POINT"); o=D.objects.new(nm,l); link(o,"07_Camera_Light"); l.use_shadow=False
    o.location=loc; o.data.energy=e; o.data.color=col_; o.data.shadow_soft_size=rad; o.hide_render=e<=.01; return o
# ---- packed pile: every body really rests on the ones below it
PX,PY=-37.,-3.; gp=np.random.default_rng(31); bsz=gp.uniform(.60,.82,NCELL); CXYZ=np.zeros((NCELL,3))
for i in range(NCELL):
    best=None
    for _ in range(7):
        s=9.2 if i<1000 else 6.0; x,y=PX+gp.normal(0,1)*s*.80,PY+gp.normal(0,1)*s*.85
        if x>-25.5 and abs(y)<18: x=-25.5-gp.random()*4
        z=fz1(x,y)+bsz[i]*.7
        if i:
            dx=np.hypot(CXYZ[:i,0]-x,CXYZ[:i,1]-y); rr=.86*(bsz[:i]+bsz[i]); m=dx<rr
            if m.any(): z=max(z,float((CXYZ[:i,2][m]+np.sqrt(rr[m]**2-dx[m]**2)).max()))
        if best is None or z<best[2]: best=(x,y,z)
    CXYZ[i]=best
itop=int(np.argmax(CXYZ[:,2]-.15*np.hypot(CXYZ[:,0]-PX,CXYZ[:,1]-PY))); HTOP=CXYZ[itop]+np.array([0,0,bsz[itop]*.80+.85]); print("pile top",HTOP)
