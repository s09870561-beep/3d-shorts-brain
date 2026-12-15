# INSIDE set: lengthwise cutaway through the inner-elbow vein. 1 unit = 1 mm. Cut plane y = 0, camera on -Y looking +Y.
# Layers (z): muscle < -3.05 < fascia < -2.9 < fat (vein inside) < 4.4 < dermis < 5.8 < epidermis < 6.0
exec(open("D:/3d shorts/veins/scripts/common.py").read())
setup_scene()
for o in list(coll("08_Asset_Anchors").objects):
    if not o.name.startswith("ANCHOR_"): D.objects.remove(o,do_unlink=True)
wipe("01_Tissue","02_Vein","03_Blood","04_Needle")
VRO,VRI=2.0,1.62                     # vein outer / inner radius, axis = X at y=z=0
NA=R(28.); ND=V((cos(NA),0,-sin(NA))) # needle direction (toward the heart and down), passes through the origin
NRO,NRI=.41,.27                      # 21 G needle
def npt(s): return ND*s               # point on the needle axis
S_TIP=2.78/sin(NA); S_HOLE=VRO/sin(NA)          # exit through the back (bottom) wall
X0,X1=-18.,18.; ZM,ZF,ZD,ZE,ZS=-3.85,-3.7,4.4,5.8,6.0
# ---------------------------------------------------------------- materials
def stain(q,p,pre,aspect=1.6,soft=.55):
    """1 where leaked blood has reached: ellipse round (<pre>_x, <pre>_z), radius <pre>_r (scene props, keyframeable), ragged edge"""
    s_=q.sep(p); d=q.vf("LENGTH",q.comb(q.f("SUBTRACT",s_[0],q.prop(pre+"_x")),0.,q.f("MULTIPLY",q.f("SUBTRACT",s_[2],q.prop(pre+"_z")),aspect)))
    d=q.f("ADD",d,q.f("MULTIPLY",q.f("SUBTRACT",q.noise(p,1.4,3,.6),.5),1.4)); return q.mr(d,q.prop(pre+"_r"),q.f("SUBTRACT",q.prop(pre+"_r"),soft),0.,1.)
BL_D,BL_M=(.26,.012,.018),(.40,.03,.03)
def m_fat():
    q=NT("Fat"); p=q.tc("Object"); x=q.n("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE"); q.put(x.inputs["Vector"],p); q.put(x.inputs["Scale"],1.1); e=x.outputs["Distance"]
    cid=q.rgb(q.vor(p,1.1,"F1",out="Color"))[0]; y_=q.n("ShaderNodeTexVoronoi",feature="DISTANCE_TO_EDGE"); q.put(y_.inputs["Vector"],p); q.put(y_.inputs["Scale"],8.5); sm=y_.outputs["Distance"]
    dome=q.mr(e,0.,.26,0.,1.,smooth=True); sep=q.mr(e,.012,.05,1.,0.); wall=q.mr(sm,0.,.07,1.,0.); n=q.noise(p,2.5,3); cap=q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",q.noise(p,1.8,2,.5,dist=.6),.5)),0.,.012,1.,0.)
    c=q.mix(cid,(.78,.52,.14),(.70,.40,.10)); c=q.mix(q.f("MULTIPLY",n,.4),c,(.68,.34,.10)); c=q.mix(q.f("MULTIPLY",wall,.30),c,(.80,.66,.36)); c=q.mix(sep,c,(.62,.36,.32)); c=q.mix(q.f("MULTIPLY",cap,q.f("MULTIPLY",sep,.9)),c,(.45,.04,.05))
    st=stain(q,p,"fat"); seep=q.f("MULTIPLY",st,q.f("ADD",q.f("MULTIPLY",sep,.95),q.f("MULTIPLY",q.f("SUBTRACT",1.,dome),.55))); c=q.mix(q.f("MULTIPLY",st,.22),c,(.55,.10,.05)); c=q.mix(seep,c,BL_D)
    h=q.f("SUBTRACT",q.f("MULTIPLY",dome,1.),q.f("MULTIPLY",wall,.10)); nrm=q.bump(h,.55,.10)
    return q.fin(q.bsdf(col=c,rough=q.mr(seep,0.,1.,q.mr(sep,0.,1.,.30,.46),.08),sss=.35,sssr=.25,coat=q.f("ADD",.3,q.f("MULTIPLY",seep,.6)),coatr=.1,nrm=nrm,spec=.5))
def m_muscle():
    q=NT("Muscle"); p=q.tc("Object"); s_=q.sep(p); zw=q.f("ADD",s_[2],q.f("MULTIPLY",q.f("SUBTRACT",q.noise(q.mp(p,sc=(.25,1.,.4)),1.,2),.5),.7))
    b=q.f("DIVIDE",zw,q.mr(q.noise(q.mp(p,sc=(.08,1.,.1)),1.,1),.3,.7,.5,.8)); fr=q.f("FRACT",b); bid=q.f("FLOOR",b); edge=q.f("MINIMUM",fr,q.f("SUBTRACT",1.,fr)); bnd=q.mr(edge,.0,.07,1.,0.); dome=q.mr(edge,0.,.5,0.,1.,smooth=True)
    wn=q.n("ShaderNodeTexWhiteNoise",noise_dimensions="1D"); q.put(wn.inputs["W"],bid); rnd=wn.outputs[0]
    fib=q.noise(q.mp(p,sc=(.22,1.,9.)),2.5,3,.5); stri=q.f("SINE",q.f("MULTIPLY",s_[0],60.))
    c=q.mix(rnd,(.44,.06,.06),(.58,.13,.10)); c=q.mix(q.mr(fib,.36,.64),q.mix(.55,c,(.28,.03,.04)),c); c=q.mix(q.f("MULTIPLY",bnd,.75),c,(.56,.32,.30))
    st=stain(q,p,"mus",aspect=1.1,soft=.8); seep=q.f("MULTIPLY",st,q.f("ADD",bnd,q.f("MULTIPLY",q.mr(edge,.07,.16,1.,0.),.6))); c=q.mix(seep,c,BL_D)
    h=q.f("ADD",dome,q.f("ADD",q.f("MULTIPLY",fib,.2),q.f("MULTIPLY",stri,.012))); nrm=q.bump(h,.6,.10)
    return q.fin(q.bsdf(col=c,rough=q.mr(seep,0.,1.,.30,.08),sss=.3,sssr=.2,coat=q.f("ADD",.4,q.f("MULTIPLY",seep,.5)),coatr=.08,nrm=nrm))
def m_fascia():
    q=NT("Fascia"); p=q.tc("Object"); s=q.sep(p); x,z=s[0],s[2]
    d1=q.noise(q.mp(p,rot=(0.,R(24.),0.),sc=(.35,1.,9.)),2.,3,.6,dist=.4); d2=q.noise(q.mp(p,rot=(0.,R(-19.),0.),sc=(.35,1.,9.)),2.,3,.6,dist=.4)
    hatch=q.f("MAXIMUM",q.mr(d1,.45,.62),q.mr(d2,.47,.64)); thin=q.noise(q.mp(p,sc=(.3,1.,3.)),1.5,2)
    c=q.mix(hatch,(.40,.37,.44),(.64,.63,.68)); c=q.mix(q.mr(thin,.35,.6,.45,0.),c,(.48,.16,.16))                   # thin spots let the muscle show through
    ves=q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",q.noise(q.mp(p,sc=(.25,1.,1.)),1.3,2,.5,dist=.6),.5)),0.,.015,1.,0.); c=q.mix(q.f("MULTIPLY",ves,.85),c,(.50,.05,.07))
    return q.fin(q.bsdf(col=c,rough=.30,sss=.35,sssr=.15,coat=1.,coatr=.035,sheen=.4,nrm=q.bump(q.f("ADD",d1,d2),.35,.01),spec=.5))
def m_dermis():
    q=NT("Dermis"); p=q.tc("Object"); z=q.sep(p)[2]; w=q.noise(q.mp(p,sc=(1.,1.,2.5)),2.,4,.6,dist=1.2); pap=q.mr(z,ZE-.5,ZE,0.,1.,smooth=True)
    c=q.mix(q.mr(w,.4,.62),(.72,.50,.44),(.78,.60,.54)); c=q.mix(pap,c,(.74,.42,.40))
    return q.fin(q.bsdf(col=c,rough=.4,sss=.45,sssr=.3,coat=.2,nrm=q.bump(w,.3,.06)))
def m_epi():
    q=NT("Epidermis"); p=q.tc("Object"); z=q.sep(p)[2]; t=q.mr(z,ZE,ZS,0.,1.)
    c=q.ramp(t,[(0.,(.36,.22,.16)),(.18,(.58,.40,.30)),(.8,(.70,.52,.40)),(1.,(.74,.62,.52))])
    return q.fin(q.bsdf(col=c,rough=.45,sss=.3,sssr=.15,nrm=q.bump(q.noise(p,9.,3),.2,.02)))
def m_vein():
    q=NT("VeinWall"); p=q.tc("Object"); s=q.sep(p); x=s[0]
    wob=q.f("ADD",1.,q.f("ADD",q.f("MULTIPLY",q.f("SINE",q.f("ADD",q.f("MULTIPLY",x,.42),1.)),.035),q.f("MULTIPLY",q.f("SINE",q.f("ADD",q.f("MULTIPLY",x,1.3),2.)),.015)))
    rr=q.f("DIVIDE",q.vf("LENGTH",q.comb(0.,s[1],s[2])),wob); t=q.mr(rr,VRI,VRO)
    gn=q.n("ShaderNodeNewGeometry"); cut=q.mr(q.sep(gn.outputs["Normal"])[1],-.85,-.97,0.,1.)          # 1 on the cut strip
    # cut face: lamellae run along the vessel (x), wobbling; t warped so the layers are not ruler-straight
    tw=q.f("ADD",t,q.f("MULTIPLY",q.f("SUBTRACT",q.noise(q.mp(p,sc=(.5,1.,1.)),2.,2),.5),.12))
    lam=q.noise(q.comb(q.f("MULTIPLY",x,.6),q.f("MULTIPLY",tw,26.),0.),1.5,3,.55,dist=.8)
    nuc=q.vor(q.mp(p,sc=(1.,3.,3.)),9.,"F1"); nucm=q.mr(nuc,.10,.04,0.,1.)
    fib=q.noise(q.comb(q.f("MULTIPLY",x,1.2),q.f("MULTIPLY",tw,14.),0.),2.,4,.6,dist=2.5)
    vas=q.mr(q.vor(p,3.,"F1"),.06,.03,0.,1.)
    med=q.mix(q.mr(lam,.35,.65),(.15,.12,.42),(.26,.20,.54)); med=q.mix(q.f("MULTIPLY",nucm,.7),med,(.32,.10,.36))
    adv=q.mix(q.mr(fib,.35,.65),(.12,.10,.26),(.40,.36,.52)); adv=q.mix(q.f("MULTIPLY",vas,q.mr(tw,.8,.9)),adv,(.48,.05,.07))
    cc=q.mix(q.mr(tw,.70,.82,0.,1.,smooth=True),med,adv)
    cc=q.mix(q.mr(tw,.09,.05,0.,1.),cc,(.62,.66,.84))                                            # intima, pale and glossy
    cc=q.mix(q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",tw,.11)),.018,.006,0.,1.),cc,(.78,.76,.86))      # internal elastic line
    hcut=q.f("ADD",q.f("MULTIPLY",lam,.6),q.f("ADD",q.f("MULTIPLY",fib,q.mr(tw,.7,.85)),q.f("MULTIPLY",nucm,.3)))
    # lumen side: endothelium cobbles stretched along the flow, soft longitudinal folds, cavity darkening
    endo=q.n("ShaderNodeTexVoronoi",feature="SMOOTH_F1"); q.put(endo.inputs["Vector"],q.mp(p,sc=(.30,1.,1.))); q.put(endo.inputs["Scale"],10.)
    fold=q.noise(q.mp(p,sc=(.08,1.,1.)),1.6,2); n=q.noise(q.mp(p,sc=(.4,1.,1.)),3.,3)
    ci=q.mix(q.mr(n,.35,.7),(.08,.09,.34),(.15,.17,.48)); ci=q.mix(q.f("MULTIPLY",q.mr(endo.outputs["Distance"],.0,.35),.25),ci,(.30,.32,.62))
    ci=q.mix(q.mr(s[1],.2,VRI,0.,.62,smooth=True),ci,(.03,.03,.13))                               # the far wall sinks into shadow
    hin=q.f("ADD",q.f("MULTIPLY",endo.outputs["Distance"],.5),q.f("MULTIPLY",fold,1.2))
    c=q.mix(cut,ci,cc); h=q.mix(cut,hin,hcut); nrm=q.bump(q.rgb(h)[0],q.mr(cut,0.,1.,.25,.35),.03)
    rough=q.mr(cut,0.,1.,.22,q.mr(tw,.1,.8,.18,.50))
    return q.fin(q.bsdf(col=c,rough=rough,sss=.3,sssr=.12,coat=q.mr(cut,0.,1.,.35,.15),coatr=.06,nrm=nrm,spec=.5))
def m_rbc():
    q=NT("RBC"); p=q.tc("Object"); n=q.noise(p,6.,2); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.35; fr=lw.outputs[1]
    c=q.mix(q.mr(n,.35,.65),(.58,.04,.04),(.70,.08,.06)); c=q.mix(q.f("MULTIPLY",fr,.5),c,(.78,.24,.20))
    return q.fin(q.bsdf(col=c,rough=.28,sss=.5,sssr=.12,coat=.5,coatr=.1,spec=.6))
def m_blood():
    q=NT("BloodPool"); p=q.tc("Object"); n=q.noise(p,2.,3); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.3; fr=lw.outputs[1]
    c=q.mix(q.mr(n,.3,.7),(.16,.006,.012),(.24,.012,.016)); c=q.mix(q.f("POWER",fr,1.3),c,(.58,.05,.04))
    rn=q.noise(p,4.,3); return q.fin(q.bsdf(col=c,rough=q.mr(rn,.35,.65,.10,.24),sss=.35,sssr=.25,coat=.7,coatr=q.mr(rn,.4,.6,.02,.07),spec=.55,nrm=q.bump(q.noise(p,7.,2),.12,.03)))
def m_steel():
    q=NT("Steel"); p=q.tc("Object"); n=q.noise(q.mp(p,sc=(30.,30.,.5)),4.,2)
    return q.fin(q.bsdf(col=(.76,.76,.78),metal=1.,rough=q.mr(n,0.,1.,.12,.2)))
def m_lumen():
    q=NT("NeedleLumen"); return q.fin(q.bsdf(col=(.20,.01,.01),rough=.1,coat=.8))
for k_,v_ in dict(fat_x=4.3,fat_z=-3.1,fat_r=1.9,fat2_x=-4.6,fat2_z=2.6,fat2_r=-1.,mus_x=4.6,mus_z=-3.9,mus_r=0.).items(): P(k_,v_)
MF,MM,MFa,MDe,MEp,MV,MR,MB,MS,ML=m_fat(),m_muscle(),m_fascia(),m_dermis(),m_epi(),m_vein(),m_rbc(),m_blood(),m_steel(),m_lumen()
# ---------------------------------------------------------------- vein: back half of a thick tube (y >= 0), solid and closed
nx,nt=360,56; xs=np.linspace(X0,X1,nx); th=np.linspace(0,pi,nt)       # th 0 = top, pi = bottom, y = r sin th
def ring(rad): X,T=np.meshgrid(xs,th,indexing="ij"); return np.stack([X,rad*np.sin(T),rad*np.cos(T)],-1).reshape(-1,3)
vo,vi=ring(VRO),ring(VRI); N=nx*nt; verts=np.vstack([vo,vi]); F=[]
I=lambda k,i,j: k*N+i*nt+j
for i in range(nx-1):
    for j in range(nt-1):
        F.append((I(0,i,j),I(0,i,j+1),I(0,i+1,j+1),I(0,i+1,j)))         # outer
        F.append((I(1,i,j),I(1,i+1,j),I(1,i+1,j+1),I(1,i,j+1)))         # inner
    F.append((I(0,i,0),I(0,i+1,0),I(1,i+1,0),I(1,i,0)))                 # top cut strip
    F.append((I(0,i,nt-1),I(1,i,nt-1),I(1,i+1,nt-1),I(0,i+1,nt-1)))     # bottom cut strip
for i,sg in((0,1),(nx-1,-1)):
    for j in range(nt-1):
        f=(I(0,i,j),I(1,i,j),I(1,i,j+1),I(0,i,j+1)); F.append(f if sg>0 else f[::-1])
wob=1+.035*np.sin(.42*verts[:,0]+1.)+.015*np.sin(1.3*verts[:,0]+2.); verts[:,1:]*=wob[:,None]
H_=np.array(npt(VRO/sin(NA))); E_=np.array(npt(-VRO/sin(NA))); nd_=np.array(ND)
for c_,amt,rad in((H_,.30,1.5),(E_,.16,1.2)):
    dd=np.linalg.norm(verts[:N]-c_,axis=1); w_=np.clip(1-dd/rad,0,1); w_=w_*w_*(3-2*w_); w_=np.concatenate([w_,w_]); verts+=nd_[None]*(amt*w_)[:,None]
    verts[:,1]=np.where(np.abs(verts[:,1])<1e-6,0.,np.maximum(verts[:,1],0.))   # cut strip stays in the plane
VEIN=nmesh("VEIN_WALL",verts,F,MV,"02_Vein")
# ---------------------------------------------------------------- needle: tube + bevel, full round, lying in the cut plane
NUP=ND.cross(V((0,1,0))).normalized(); NY=V((0,1,0)); BEVA=R(18.)   # NUP = up side of the needle (bevel opening faces the skin)
def needle_mesh(nm,s_tip,s_back=-60.,na=64):
    """analytic hollow needle with a flat bevel: point at the bottom, opening up; mat 0 steel, 1 lumen"""
    ph=np.linspace(0,2*pi,na,endpoint=False); vs=[]; fs=[]; idx=[]
    def pt(s_,r_,f): return np.array(ND*s_+(NUP*cos(f)+NY*sin(f))*r_)
    def s_end(r_,f): return s_tip-(NRO+r_*cos(f))/math.tan(BEVA)
    k=np.linspace(0,1,9)**.6                            # rings along the shaft, denser toward the tip
    for r_ in(NRO,NRI):
        for f in ph:
            e=s_end(r_,f)
            for t in k: vs.append(pt(s_back+(e-s_back)*t,r_,f))
    nk=len(k); O=lambda i,j:(i%na)*nk+j; I_=lambda i,j:na*nk+(i%na)*nk+j
    for i in range(na):
        for j in range(nk-1):
            fs.append((O(i,j),O(i+1,j),O(i+1,j+1),O(i,j+1))); idx.append(0)
            fs.append((I_(i,j),I_(i,j+1),I_(i+1,j+1),I_(i+1,j))); idx.append(1)
        fs.append((O(i,nk-1),O(i+1,nk-1),I_(i+1,nk-1),I_(i,nk-1))); idx.append(0)     # bevel face
        fs.append((O(i,0),I_(i,0),I_(i+1,0),O(i+1,0))); idx.append(0)                 # back ring
    o=nmesh(nm,vs,fs,[MS,ML],"04_Needle",smooth=True); o.data.polygons.foreach_set("material_index",idx)
    o.data.update(); sm=[abs(pl.normal.dot(ND))<.12 for pl in o.data.polygons]
    o.data.polygons.foreach_set("use_smooth",sm); o.data.update(); return o
NDL=needle_mesh("NEEDLE",S_TIP)
# ---------------------------------------------------------------- holes in the vein wall
HTOP=cyl("cut_top",npt(-VRO/sin(NA)-1.5),npt(-VRO/sin(NA)+1.5),NRO+.02,"08_Asset_Anchors",40)
HBOT=D.objects.new("cut_bot",D.meshes.new("cut_bot")); link(HBOT,"08_Asset_Anchors"); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1.); bm.to_mesh(HBOT.data); bm.free()
hv=np.array([v.co[:] for v in HBOT.data.vertices]); hv*=(1+.35*ns(hv*1.7,1.,3.)+.15*ns(hv*4.,1.,7.))[:,None]; setv(HBOT,hv)
HBOT.location=npt(S_HOLE)+ND*.30; HBOT.rotation_mode="QUATERNION"; HBOT.rotation_quaternion=ND.to_track_quat('Z','Y'); HBOT.scale=(NRO+.20,NRO+.24,1.1)
boolean(VEIN,HTOP); boolean(VEIN,HBOT); VEIN=evaluated_copy(VEIN,"VEIN_WALL")
# ---------------------------------------------------------------- leaked blood at the back hole (jet frame, about 0.15 s after it starts)
H=np.array(npt(S_HOLE)); lo=np.array([H[0]-2.6,-.9,ZF-.4]); hi=np.array([H[0]+4.,2.2,-1.3]); h=.05; G=grid3(lo,hi,h); Fp=G
jet_end=np.array([H[0]+.75,.25,ZF+.12])
mid=H+np.array([.42,.15,-.55])
d=smin(sd_cap(Fp,H+np.array([-.02,.12,.10]),mid,.28,.32),sd_cap(Fp,mid,jet_end+np.array([.25,0,0]),.32,.36),.15)   # jet curving down-right
d=smin(d,sd_ell(Fp,(H[0]+1.25,.5,ZF+.12),(1.45,.85,.15)),.30)             # thin pool on the fascia, running right
for cx,cz,rx,rz in((H[0]+2.5,ZF+.10,.7,.10),(H[0]-.55,ZF+.10,.6,.09),(H[0]+.9,ZF+.35,.35,.30)):
    d=smin(d,sd_ell(Fp,(cx,.45,cz),(rx,.6,rz)),.22)                       # fingers
d=smin(d,sd_ell(Fp,(H[0]+.05,.25,-2.2),(.66,.62,.30)),.20)                # cuff round the hole
d=d+(ns(Fp.reshape(-1,3),3.,1.)*.05).reshape(d.shape)
d=smax(d,ZF-.02-Fp[...,2],.05)                                            # sits on the fascia
d=smax(d,-.45-Fp[...,1],.25)                                              # bulges a little out of the cut face, no further
v,fa=surface_nets(d.astype(np.float32),lo,h); v=relax(v,fa,6); POOL=nmesh("BLOOD_POOL",v,fa,MB,"03_Blood")
# ---------------------------------------------------------------- tissue blocks (cut face = y 0)
FAT=box("FAT",(X0,0.,ZF),(X1,9.,ZD),[MF,MF],"01_Tissue"); VC=cyl("cut_vein",(X0-1,0,0),(X1+1,0,0),VRO+.005,"08_Asset_Anchors",96)
NC=cyl("cut_ndl",npt(-60.),npt(S_TIP+.4),NRO+.02,"08_Asset_Anchors",40)
PC=nmesh("cut_pool",v,fa,MB,"08_Asset_Anchors")
for c_ in(VC,NC,PC): boolean(FAT,c_)
FAT=evaluated_copy(FAT,"FAT")
DER=box("DERMIS",(X0,0.,ZD),(X1,9.,ZE),[MDe,MDe],"01_Tissue"); boolean(DER,NC); DER=evaluated_copy(DER,"DERMIS")
EPI=box("EPIDERMIS",(X0,0.,ZE),(X1,9.,ZS),[MEp,MEp],"01_Tissue"); boolean(EPI,NC); EPI=evaluated_copy(EPI,"EPIDERMIS")
FAS=box("FASCIA",(X0,0.,ZM),(X1,9.,ZF),[MFa,MFa],"01_Tissue"); MUS=box("MUSCLE",(X0,0.,-14.),(X1,9.,ZM),[MM,MM],"01_Tissue")
for o in(VC,NC,PC,HTOP,HBOT): D.objects.remove(o)
for o in(FAT,DER,EPI,FAS,MUS,VEIN): o.data.polygons.foreach_set("use_smooth",[False]*len(o.data.polygons))
VEIN.data.polygons.foreach_set("use_smooth",[abs(p.normal.y)<.99 for p in VEIN.data.polygons]); VEIN.data.update()
# ---------------------------------------------------------------- red cells (biconcave), instanced on points in the lumen
def rbc_mesh(rad=.18,nr=14,na=28):
    rho=np.sin(np.linspace(0,pi/2,nr+1)); ang=np.linspace(0,2*pi,na,endpoint=False); tz=rad*np.sqrt(np.maximum(1-rho**2,0))*(.12+1.1*rho**2-.9*rho**4)
    tz[-1]=0; vs=[];fs=[]
    for sgn in(1,-1):
        base=len(vs)
        for i in range(nr+1):
            for a in ang: vs.append((rad*rho[i]*cos(a),rad*rho[i]*sin(a),sgn*tz[i]))
    vs=np.array(vs); top=lambda i,k:i*na+k%na; bot=lambda i,k:(nr+1)*na+i*na+k%na
    for i in range(nr):
        for k in range(na):
            fs.append((top(i,k),top(i,k+1),top(i+1,k+1),top(i+1,k))); fs.append((bot(i,k),bot(i+1,k),bot(i+1,k+1),bot(i,k+1)))
    o=nmesh("RBC_SRC",vs,fs,MR,"08_Asset_Anchors"); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(o.data); bm.free(); return o
SRC=rbc_mesh(); SRC.hide_render=False; SRC.hide_set(True); SRC.location=(0,0,-500)
rg=np.random.default_rng(7); NCELL=1700; pts=[]
while len(pts)<NCELL:
    x=rg.uniform(-14,14); y=rg.uniform(.12,VRI-.2); z=rg.uniform(-(VRI-.2),VRI-.2)
    if y*y+z*z<(VRI-.2)**2: pts.append((x,y,z))
pts=np.array(pts); rot=rg.uniform(0,2*pi,(NCELL,3)); spin=rg.normal(0,.6,(NCELL,3)); scl=rg.normal(1.,.07,NCELL).clip(.82,1.18)
sp_=[];sr_=[];ss_=[]                                        # rouleaux: short coin stacks, slow and coherent
for k_ in range(34):
    while True:
        c0=np.array([rg.uniform(-13,13),rg.uniform(.35,VRI-.45),rg.uniform(-(VRI-.45),VRI-.45)])
        if c0[1]**2+c0[2]**2<(VRI-.45)**2: break
    dv=np.array([1.,rg.normal(0,.35),rg.normal(0,.35)]); dv/=np.linalg.norm(dv); e_=V(dv).to_track_quat('Z','Y').to_euler(); n_=rg.integers(3,7)
    for i_ in range(n_): sp_.append(c0+dv*(i_-(n_-1)/2)*.085); sr_.append((e_.x,e_.y,e_.z+i_*.4)); ss_.append(1.)
pts=np.vstack([pts,sp_]); rot=np.vstack([rot,sr_]); spin=np.vstack([spin,np.zeros((len(sp_),3))]); scl=np.concatenate([scl,ss_])
CEL=nmesh("RBC_FLOW",pts,[],[],"03_Blood")
rr=np.hypot(pts[:,1],pts[:,2])/VRI; attrf(CEL.data,"spd",(1-np.clip(rr,0,1)**2)*.9+.1); attrf(CEL.data,"rot",rot,"FLOAT_VECTOR"); attrf(CEL.data,"spin",spin,"FLOAT_VECTOR"); attrf(CEL.data,"scl",scl); attrf(CEL.data,"keep",rg.uniform(0,1,len(pts)))
def flow_tree():
    t=D.node_groups.get("RBC_FLOW") or D.node_groups.new("RBC_FLOW","GeometryNodeTree"); t.nodes.clear()
    for it in list(t.interface.items_tree): t.interface.remove(it)
    t.interface.new_socket("Geometry",in_out="INPUT",socket_type="NodeSocketGeometry"); s_tr=t.interface.new_socket("Travel",in_out="INPUT",socket_type="NodeSocketFloat")
    t.interface.new_socket("Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry"); N_=t.nodes.new; L=t.links.new
    gi,go=N_("NodeGroupInput"),N_("NodeGroupOutput")
    def na_(a,ty): x=N_("GeometryNodeInputNamedAttribute"); x.data_type=ty; x.inputs["Name"].default_value=a; return x.outputs[0]
    def mth(op,a,b):
        x=N_("ShaderNodeMath"); x.operation=op
        for i,v in enumerate((a,b)):
            if hasattr(v,"links"): L(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[0]
    pos=N_("GeometryNodeInputPosition"); sp=N_("ShaderNodeSeparateXYZ"); L(pos.outputs[0],sp.inputs[0])
    xx=mth("ADD",sp.outputs[0],mth("MULTIPLY",na_("spd","FLOAT"),gi.outputs["Travel"])); xx=mth("ADD",mth("FLOORED_MODULO",mth("ADD",xx,14.),28.),-14.)
    cb=N_("ShaderNodeCombineXYZ"); L(xx,cb.inputs[0]); L(sp.outputs[1],cb.inputs[1]); L(sp.outputs[2],cb.inputs[2])
    m2p=N_("GeometryNodeMeshToPoints"); L(gi.outputs[0],m2p.inputs[0]); stp=N_("GeometryNodeSetPosition"); L(m2p.outputs[0],stp.inputs[0]); L(cb.outputs[0],stp.inputs["Position"])
    ip=N_("GeometryNodeInstanceOnPoints"); L(stp.outputs[0],ip.inputs["Points"]); oi=N_("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value=SRC; L(oi.outputs["Geometry"],ip.inputs["Instance"])
    vm=N_("ShaderNodeVectorMath"); vm.operation="MULTIPLY_ADD"; L(na_("spin","FLOAT_VECTOR"),vm.inputs[0]); L(gi.outputs["Travel"],vm.inputs[1]); L(na_("rot","FLOAT_VECTOR"),vm.inputs[2])
    er=N_("FunctionNodeEulerToRotation"); L(vm.outputs[0],er.inputs[0]); L(er.outputs[0],ip.inputs["Rotation"])
    # cells part round the lens: scale falls to 0 inside a bubble round CAM_RIG_MASTER (only matters when the camera is inside the vein)
    rigo=D.objects.get("CAM_RIG_MASTER") or empty("CAM_RIG_MASTER","07_Camera_Light"); ri=N_("GeometryNodeObjectInfo"); ri.inputs["Object"].default_value=rigo; ri.transform_space="ORIGINAL"
    eb=D.objects.get("CELL_CLEAR_B") or empty("CELL_CLEAR_B","07_Camera_Light"); bi=N_("GeometryNodeObjectInfo"); bi.inputs["Object"].default_value=eb; bi.transform_space="ORIGINAL"
    def vm2(op,a,b=None,sc_=None):
        x=N_("ShaderNodeVectorMath"); x.operation=op; L(a,x.inputs[0])
        if b is not None: L(b,x.inputs[1])
        if sc_ is not None:
            if hasattr(sc_,"links"): L(sc_,x.inputs["Scale"])
            else: x.inputs["Scale"].default_value=sc_
        return x.outputs["Value"] if op in("LENGTH","DOT_PRODUCT","DISTANCE") else x.outputs[0]
    A_=ri.outputs["Location"]; B_=bi.outputs["Location"]; ab=vm2("SUBTRACT",B_,A_); ap=vm2("SUBTRACT",cb.outputs[0],A_)
    tt_=mth("DIVIDE",vm2("DOT_PRODUCT",ap,ab),mth("MAXIMUM",vm2("DOT_PRODUCT",ab,ab),1e-6)); cl=N_("ShaderNodeClamp"); L(tt_,cl.inputs[0])
    dseg=vm2("DISTANCE",cb.outputs[0],vm2("ADD",A_,vm2("SCALE",ab,None,cl.outputs[0])))
    rad=mth("ADD",.85,mth("MULTIPLY",cl.outputs[0],-.40))                                   # corridor widens toward the subject
    mr_=N_("ShaderNodeMapRange"); mr_.interpolation_type="SMOOTHSTEP"; L(dseg,mr_.inputs[0]); L(rad,mr_.inputs[1]); L(mth("ADD",rad,.55),mr_.inputs[2])
    s_de=t.interface.new_socket("Density",in_out="INPUT",socket_type="NodeSocketFloat"); s_de.default_value=1.
    keep=mth("LESS_THAN",na_("keep","FLOAT"),gi.outputs["Density"])
    L(mth("MULTIPLY",mth("MULTIPLY",na_("scl","FLOAT"),mr_.outputs[0]),keep),ip.inputs["Scale"])
    L(ip.outputs[0],go.inputs[0]); return t,s_tr.identifier
FT,TR_ID=flow_tree(); md=CEL.modifiers.new("flow","NODES"); md.node_group=FT
print("inside set built:",{o.name:len(o.data.polygons) for c in("01_Tissue","02_Vein","03_Blood","04_Needle") for o in coll(c).objects if o.type=="MESH"},"travel socket",TR_ID)
# ---------------------------------------------------------------- plasma: absorption only, so cells deeper in the lumen sink into red-blue
q=NT("Plasma"); ab=q.n("ShaderNodeVolumeAbsorption"); ab.inputs[0].default_value=(.80,.36,.42,1); ab.inputs[1].default_value=.55; q.fin(vol=ab.outputs[0]); MPL=q.m
th2=np.linspace(0,pi,40); X2,T2=np.meshgrid(np.array([-15.,15.]),th2,indexing="ij"); rp_=VRI-.01
pv=np.stack([X2,rp_*np.sin(T2),rp_*np.cos(T2)],-1).reshape(-1,3); nt2=len(th2); pf=[(0,nt2-1,2*nt2-1,nt2)]
for j in range(nt2-1): pf.append((j,j+1,nt2+j+1,nt2+j))
pf.append(tuple(range(nt2))[::-1]); pf.append(tuple(nt2+j for j in range(nt2)))
PL=nmesh("PLASMA",pv,pf,MPL,"03_Blood",smooth=False)

exec(open(VD+"scripts/relief.py",encoding="utf-8").read())
