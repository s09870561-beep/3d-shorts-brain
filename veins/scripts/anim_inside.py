# INSIDE animation: every frame is a function of its number. exec after set_inside.py + look_inside.py (same namespace).
# Covers S01 (1-82, inside the closed vein) and S03 witness .. S04 (223-333). Frame numbers come from SHOT_TABLE_v1.md.
import math
for o in [o for o in D.objects if o.name.startswith("RBC_ESC_")]: D.objects.remove(o)
def ssf(f,a,b): return ss(f,a,b)
def damp(t,amp,period=6.,decay=3.):
    """spring settle: amp at t=0, rings out"""
    return 0. if t<0 else amp*math.exp(-t/decay)*math.cos(t*2*pi/period)
# ---------------------------------------------------------------- heartbeat and leak bookkeeping
BEATS=[224]+[246+22*k for k in range(20)]
def pulse(f):
    v=0.
    for b in BEATS:
        t=f-b
        if 0<=t<2: v=max(v,t/2)
        elif t>=2: v=max(v,math.exp(-(t-2)/5.))
    return v
def grow(f):
    """back-hole leak size: 0 before the jet, ~0.9 a few frames after it (hero), keeps building with every beat"""
    if f<246: return 0.
    g=.9*ss(f,246,252)+.004*(f-246)
    for b in BEATS:
        if b>246: g+=.18*ss(f,b,b+6)
    return g
def front_grow(f): return .8*ss(f,304,313)+.35*ss(f,312,320)+.25*ss(f,334-12,334)
# needle: tip position along its axis
def s_tip(f):
    if f<=38: return lerp(-2.8,2.6,ss(f,1,38)**.85 if f>1 else 0.)
    if f<=48: return lerp(2.6,3.25,(f-38)/10.)                       # resistance: the wall tents
    if f<=62: return lerp(3.25,S_TIP,1-math.exp(-(f-48)/2.6)) if f<62 else S_TIP
    if f<266: return S_TIP
    if f<=276: return lerp(S_TIP,-70.,ss(f,266,276)**1.6)             # fast withdrawal
    return -70.
def tent_b(f):
    if f<49: return max(0.,s_tip(f)-2.70)*.85
    if f<266: return .30-.18*math.exp(-(f-49)/3.)*math.cos((f-49)*.9)
    return .30+(.08-.30)*ss(f,266,274)+damp(f-274,.05)
def tent_t(f):
    if f<266: return .16
    if f<=272: return lerp(.16,-.22,ss(f,266,272))                   # dragged back up by the withdrawing shaft
    return damp(f-272,-.22,7.,2.5)                                      # snaps back, overshoots, settles flat
def hole_b(f):
    if f<49: return None
    s_=lerp(.45,1.,ss(f,49,53))*(1+.08*math.sin(f*1.7)*math.exp(-(f-49)/6.))
    return s_*(1+.15*ss(f,274,292))
def hole_t(f): return 1.+.35*ss(f,272,292)
# ---------------------------------------------------------------- vein wall builder (back half; front half too while we are inside, S01)
VNX,VNT=360,56
def _faces(nx,nt):
    I=lambda k,i,j: k*nx*nt+i*nt+j; F=[]
    for i in range(nx-1):
        for j in range(nt-1):
            F.append((I(0,i,j),I(0,i,j+1),I(0,i+1,j+1),I(0,i+1,j))); F.append((I(1,i,j),I(1,i+1,j),I(1,i+1,j+1),I(1,i,j+1)))
        F.append((I(0,i,0),I(0,i+1,0),I(1,i+1,0),I(1,i,0))); F.append((I(0,i,nt-1),I(1,i,nt-1),I(1,i+1,nt-1),I(0,i+1,nt-1)))
    for i,sg in((0,1),(nx-1,-1)):
        for j in range(nt-1):
            f_=(I(0,i,j),I(1,i,j),I(1,i,j+1),I(0,i,j+1)); F.append(f_ if sg>0 else f_[::-1])
    return F
VF=_faces(VNX,VNT); VXS=np.linspace(X0,X1,VNX)
HCUT=D.objects.get("cut_bot_anim")
if HCUT: D.objects.remove(HCUT)
HCUT=D.objects.new("cut_bot_anim",D.meshes.new("cut_bot_anim")); link(HCUT,"08_Asset_Anchors"); bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=40,v_segments=24,radius=1.); bm.to_mesh(HCUT.data); bm.free()
hv=np.array([v.co[:] for v in HCUT.data.vertices]); hv*=(1+.35*ns(hv*1.7,1.,3.)+.15*ns(hv*4.,1.,7.))[:,None]; setv(HCUT,hv); HCUT.hide_render=True; HCUT.hide_set(True)
TCUT=D.objects.get("cut_top_anim")
if TCUT: D.objects.remove(TCUT)
TCUT=cyl("cut_top_anim",npt(-VRO/sin(NA)-1.5),npt(-VRO/sin(NA)+1.5),NRO+.02,"08_Asset_Anchors",40); TCUT.hide_render=True; TCUT.hide_set(True); TCUT_L=TCUT.scale.z
def vein_half(nm,front,tb,tt,hb,ht,mat,cb=None,trad=1.5):
    th_=np.linspace(pi,2*pi,VNT) if front else np.linspace(0,pi,VNT)
    X,T=np.meshgrid(VXS,th_,indexing="ij"); verts=np.vstack([np.stack([X,r_*np.sin(T),r_*np.cos(T)],-1).reshape(-1,3) for r_ in(VRO,VRI)])
    wob=1+.035*np.sin(.42*verts[:,0]+1.)+.015*np.sin(1.3*verts[:,0]+2.); verts[:,1:]*=wob[:,None]; N_=VNX*VNT
    H_=np.array(npt(VRO/sin(NA))) if cb is None else np.array(cb); E_=np.array(npt(-VRO/sin(NA))); nd_=np.array(ND)
    for c_,amt,rad in((H_,tb,trad),(E_,tt,1.2)):
        if abs(amt)<1e-5: continue
        dd=np.linalg.norm(verts[:N_]-c_,axis=1); w_=np.clip(1-dd/rad,0,1); w_=w_*w_*(3-2*w_); w_=np.concatenate([w_,w_]); verts+=nd_[None]*(amt*w_)[:,None]
    verts[:,1]=np.where(np.abs(verts[:,1])<1e-6,0.,np.minimum(verts[:,1],0.) if front else np.maximum(verts[:,1],0.))
    m=D.meshes.new(nm+"_m"); m.from_pydata(verts.tolist(),[],VF); m.materials.append(mat); m.update()
    o=D.objects.get(nm)
    if o is None: o=D.objects.new(nm,m); link(o,"02_Vein")
    else:
        old=o.data; o.modifiers.clear(); o.data=m; D.meshes.remove(old)
    TCUT.scale=(ht,ht,TCUT_L); bt=o.modifiers.new("t","BOOLEAN"); bt.object=TCUT
    try: bt.solver="MANIFOLD"
    except TypeError: bt.solver="EXACT"
    if hb is not None:
        HCUT.location=npt(S_HOLE)+ND*(.30+tb*.5-.15); HCUT.rotation_mode="QUATERNION"; HCUT.rotation_quaternion=ND.to_track_quat('Z','Y'); HCUT.scale=((NRO+.20)*hb,(NRO+.24)*hb,1.1)
        bb=o.modifiers.new("b","BOOLEAN"); bb.object=HCUT
        try: bb.solver="MANIFOLD"
        except TypeError: bb.solver="EXACT"
    dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); old=o.data; o.modifiers.clear(); o.data=me; D.meshes.remove(old)
    me.polygons.foreach_set("use_smooth",[abs(p.normal.y)<.99 for p in me.polygons]); me.update(); return o
# ---------------------------------------------------------------- leaked blood builder
H=np.array(npt(S_HOLE)); E=np.array(npt(-S_HOLE))
def leak_mesh(nm,g,jet,fg,f):
    parts=[]
    if g>.02:
        k=min(g,1.); r0=(.55+.45*k)*(1+.30*jet); lo=np.array([H[0]-2.6-.6*max(g-1,0),-.9,ZF-.4]); hi=np.array([H[0]+4.+1.2*max(g-1,0),2.2,-1.3]); h=.05; Fp=grid3(lo,hi,h)
        jet_end=np.array([H[0]+.75,.25,ZF+.12]); mid=H+np.array([.42,.15,-.55])
        a_=H+np.array([-.02,.12,.10]); b_=a_+(mid-a_)*min(1.,g*3.); c_=mid+(jet_end+np.array([.25,0,0])-mid)*min(1.,max(0.,g*3.-.6))
        d=smin(sd_cap(Fp,a_,b_,.20*r0,.25*r0),sd_cap(Fp,b_,c_,.25*r0,.32*r0),.18)
        for b in BEATS:                                                                       # each heartbeat pushes a bulge down the jet
            tb_=(f-b)/9.
            if 0<=tb_<=1 and b>=246:
                q_=path_pt(np.array([a_,mid,jet_end+np.array([.25,0,0]),np.array([H[0]+2.0,.45,ZF+.14])]),tb_); d=smin(d,sd_sph(Fp,q_,.34*(1-.4*tb_)*r0),.20)
        gp=max(0.,(g-.25)/.75)
        if gp>0:
            sp_=gp**.7; d=smin(d,sd_ell(Fp,(H[0]+1.25*min(1,sp_)**.5+.2*max(sp_-1,0),.5,ZF+.12),(1.45*sp_,.85,.15+.03*min(sp_,1.5))),.30)
            for i_,(cx,cz,rx,rz) in enumerate(((H[0]+2.5,ZF+.10,.7,.10),(H[0]-.55,ZF+.10,.6,.09),(H[0]+.9,ZF+.35,.35,.30))):
                fk=np.clip((g-.6-.15*i_)/.5,0,1.6)
                if fk>0: d=smin(d,sd_ell(Fp,(cx+(cx-H[0])*.25*max(fk-1,0),.45,cz),(rx*fk,.6,rz*min(fk,1.)+.001)),.22)
        d=smin(d,sd_ell(Fp,(H[0]+.15,.25,-2.16),np.array((.95,.58,.17))*min(1.,.25+g*1.2)*(1+.12*jet)),.18)
        d=d+(ns(Fp.reshape(-1,3),3.,1.+f*.02)*.05).reshape(d.shape); d=smax(d,ZF-.02-Fp[...,2],.05); d=smax(d,-.45-Fp[...,1],.25)
        if d.min()<0: parts.append(surface_nets(d.astype(np.float32),lo,h))
    if fg>.02:
        lo=np.array([E[0]-3.2,-.9,1.3]); hi=np.array([E[0]+1.2,2.2,4.3]); h=.05; Fp=grid3(lo,hi,h); up=-np.array(ND)
        a_=E+np.array([.0,.15,-.05]); b_=a_+up*(1.5*fg); d=sd_cap(Fp,a_,b_,.22+.10*fg,.30+.12*fg)
        d=smin(d,sd_ell(Fp,a_+up*(1.0*fg)+np.array([0,.4,.1]),(.95*fg+.01,.65,.45*fg+.01)),.25)
        d=smin(d,sd_ell(Fp,E+np.array([.1,.25,2.25-VRO]),(.55*fg+.01,.55,.22*fg+.01)),.18)
        d=d+(ns(Fp.reshape(-1,3),3.,7.+f*.02)*.05).reshape(d.shape); d=smax(d,VRO*.98-Fp[...,2],.05); d=smax(d,-.45-Fp[...,1],.25)
        if d.min()<0: parts.append(surface_nets(d.astype(np.float32),lo,h))
    o=D.objects.get(nm)
    if not parts:
        if o: o.hide_render=True; o.hide_viewport=True
        return o
    vs=[];fs=[];off=0
    for v_,f_ in parts: v_=relax(v_,f_,6); vs.append(v_); fs.append(f_+off); off+=len(v_)
    vs=np.vstack(vs); fs=np.vstack(fs); m=D.meshes.new(nm+"_m"); m.from_pydata(vs.tolist(),[],fs.tolist()); m.materials.append(MB); m.polygons.foreach_set("use_smooth",[True]*len(fs)); m.update()
    if o is None: o=D.objects.new(nm,m); link(o,"03_Blood")
    else: old=o.data; o.data=m; D.meshes.remove(old)
    o.hide_render=False; o.hide_viewport=False; return o
# ---------------------------------------------------------------- cells carried out through the holes (continuous stream, no flicker)
rgS=np.random.default_rng(21); NESC=18; ESC=[]
for k_ in range(NESC):
    o=D.objects.get(f"ESC_{k_:02d}") or D.objects.new(f"ESC_{k_:02d}",SRC.data)
    if not o.users_collection: link(o,"03_Blood")
    o.rotation_mode="XYZ"; ESC.append((o,rgS.uniform(0,1),rgS.uniform(-.3,.3),rgS.uniform(0,2*pi,3),rgS.normal(0,.25,3),k_%3==2))
def path_pt(pts,t):
    seg=np.linalg.norm(np.diff(pts,axis=0),axis=1); L_=seg.sum(); d_=t*L_
    for i_,sl in enumerate(seg):
        if d_<=sl: return pts[i_]+(pts[i_+1]-pts[i_])*(d_/sl)
        d_-=sl
    return pts[-1]
def escapees(f,g,fg,jet):
    back=np.array([H+np.array([-.02,-.05,.05]),H+np.array([.42,-.12,-.55]),np.array([H[0]+1.0,-.30,ZF+.20]),np.array([H[0]+2.4,-.38,ZF+.16])])
    up=-np.array(ND); front=np.array([E+np.array([0,-.05,0]),E+up*.8+np.array([0,-.15,0]),E+up*1.5+np.array([.1,-.28,.15])])
    for (o,ph,yo,r0,rs,isfront) in ESC:
        on=(fg>.15) if isfront else (g>.1)
        if not on: o.hide_render=True; o.hide_viewport=True; continue
        spd=.022*(1+1.6*jet); t=(ph+f*spd)%1.; pts=front if isfront else back; p_=path_pt(pts,t); grow_=min(1.,(fg if isfront else g)*1.4)
        if t>grow_: o.hide_render=True; o.hide_viewport=True; continue
        o.hide_render=False; o.hide_viewport=False; o.location=V(p_)+V((0,yo*.3,yo*.25)); e_=r0+rs*f*.6; o.rotation_euler=tuple(e_); sc_=.92*min(1.,t*8)*(1-.5*ss(t,.8,1.)); o.scale=(sc_,sc_,sc_)
# ---------------------------------------------------------------- the closed vein for S01: front half wall, front cells, front plasma, inside lights
def front_cells():
    o=D.objects.get("RBC_FLOW_FRONT")
    if o: return o
    src=D.objects["RBC_FLOW"]; me=src.data.copy(); o=D.objects.new("RBC_FLOW_FRONT",me); link(o,"03_Blood")
    co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3); co[:,1]*=-1; setv(o,co)
    rg_=np.random.default_rng(9); attrf(me,"rot",rg_.uniform(0,2*pi,(len(co),3)),"FLOAT_VECTOR")
    md_=o.modifiers.new("flow","NODES"); md_.node_group=D.node_groups["RBC_FLOW"]; return o
CELF=front_cells()
PLF=D.objects.get("PLASMA_FRONT") or D.objects.new("PLASMA_FRONT",D.objects["PLASMA"].data)
if not PLF.users_collection: link(PLF,"03_Blood")
PLF.scale=(1,-1,1)
def inside_lights(on):
    light("S01_far","POINT",(-6.,-.3,-.75),300.*on,kelvin(8500),rad=.4,shadow=True)
    light("S01_tip","POINT",(1.2,-.6,.9),22.*on,kelvin(3600),rad=.3,shadow=True)
    light("S01_cam","POINT",(8.5,-.6,-.2),110.*on,kelvin(4200),rad=.5,shadow=False)
DEN_ID=[it.identifier for it in D.node_groups["RBC_FLOW"].interface.items_tree if getattr(it,"name","")=="Density"][0]
def set_travel(o,v,den=1.):
    md_=o.modifiers.get("flow"); getattr(md_.properties.inputs,TR_ID).value=v; getattr(md_.properties.inputs,DEN_ID).value=den
TRV=np.cumsum([.030*(1+1.4*pulse(f)) for f in range(0,1200)])
# ---------------------------------------------------------------- camera per frame
def cam_at(f):
    if f<=82:                                                           # S01: inside the vein, 24 mm, backing away with the flow
        t=ss(f,1,46)**.6 if f<=46 else 1.
        tipf=V(npt(s_tip(min(f,46))))-NUP*NRO; cont=V((2.75,.05,-1.62))
        gap=lerp(1.9,.95,t)                                                                         # the tip gains on the lens
        p=V((tipf.x+gap,-1.08,max(-.95,tipf.z*.45-.15))); tg=tipf.lerp(cont,.15+.45*ss(f,28,46))
        rc=ss(f,49,52)-.18*math.exp(-max(0,f-52)/3.)*math.sin(max(0,f-52)*1.2)                  # recoil: kicked back in 3 frames, small settle
        p+=V((1.3*rc,-.08*rc,.45*rc)); tg+=V((.25*rc,0,-.05*rc))
        if 49<=f<=55: k_=damp(f-49,.06,3.,1.4); p+=V((0,k_,k_*.5))                                 # jolt
        if f>=75: dip=ss(f,75,82); p+=V((.15*dip,0,-.18*dip)); tg+=V((0,0,-.35*dip))           # anticipation before the whip-up
        tip=V(npt(s_tip(f)))-NUP*NRO; return p,tg,24.,(tip-p).length,1.2,0.
    if f<=234:                                                          # S03: sinks down the cut face into the witness
        t=ss(f,223,234); p=W_POS+V((0,0,4.2*(1-t))); tg=W_TGT+V((0,0,4.0*(1-t))); return p,tg,85.,(W_TGT-W_POS).length,.05,0.
    if f<=280:
        br=V((.02*math.sin(f*.11),0,.015*math.sin(f*.07+1.))); return W_POS+br,W_TGT,85.,(W_TGT-W_POS).length,.05,0.
    t=ss(f,281,303)                                                     # S04: pull back and rise to frame both walls
    T2=V((.4,-.1,-.3)); d2=V((math.sin(R(20)),-math.cos(R(20)),.14)).normalized(); P2=T2+d2*15.5
    push=.06*ss(f,300,333); p=W_POS.lerp(P2,t); p=p.lerp(T2,push); tg=W_TGT.lerp(T2,t); lens=lerp(85.,35.,t); dist=(tg-p).length
    return p,tg,lens,dist,lerp(.05,.12,t),26.*ss(f,283,306)
# ---------------------------------------------------------------- one frame
def state(f):
    sc.frame_set(f); inside=f<=82
    p,tg,lens,fd,fs,roll=cam_at(f); cam(p,tg,lens,foc=fd,fst=fs,roll=roll)
    tip=V(npt(s_tip(f)))-NUP*NRO; Hax=V(npt(S_HOLE)); cb=(tip+V((0,0,.25))) if f<49 else Hax.lerp(tip,0.)          # tent follows the tip until it breaks through
    trad=.85 if f<49 else lerp(.85,1.5,ss(f,49,54))
    vein_half("VEIN_WALL",False,tent_b(f),tent_t(f),hole_b(f),hole_t(f),MV,cb,trad)
    if inside: vein_half("VEIN_FRONT",True,tent_b(f),tent_t(f),hole_b(f),hole_t(f),MV,cb,trad)
    vf=D.objects.get("VEIN_FRONT")
    if vf: vf.hide_render=not inside; vf.hide_viewport=not inside
    for o in(CELF,PLF): o.hide_render=not inside; o.hide_viewport=not inside
    inside_lights(1. if inside else 0.)
    for nm in("KEY_warm","FILL_cool","RIM_top","RIM_lumen"): D.objects[nm].hide_render=inside
    kw=D.objects["KEY_warm"].data; kw.spot_size=R(lerp(19.,42.,ss(f,281,303))); kw.energy=lerp(9000.,14000.,ss(f,281,303))
    s=s_tip(f); NDL.location=ND*(s-S_TIP); NDL.hide_render=s<-40
    g=grow(f); fg=front_grow(f); jet=pulse(f) if f>=246 else 0.
    leak_mesh("BLOOD_POOL",g,jet,fg,f); escapees(f,g,fg,jet)
    P("fat_r",-1. if g<.05 else 1.9*min(g,1.)**.6+.6*max(g-1.,0.)); P("fat2_r",-1. if fg<.05 else 1.6*fg**.6)
    trv=float(TRV[f]); den=.72 if inside else 1.; set_travel(D.objects["RBC_FLOW"],trv,den); set_travel(CELF,trv,den)
    D.objects["CELL_CLEAR_B"].location=(V(npt(s))-NUP*NRO) if inside else D.objects["CAM_RIG_MASTER"].location.copy()
    sc.update_tag(); bpy.context.view_layer.update()
print("anim_inside ready")
