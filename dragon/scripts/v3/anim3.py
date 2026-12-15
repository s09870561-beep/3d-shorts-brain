# every frame of the reel as a function of the frame number. A(f,view) sets the whole scene for frame f.
def sp(f,keys):
    """smooth path through keys, gentle at both ends"""
    ks=[(a,V(b) if hasattr(b,"__len__") else float(b)) for a,b in keys]
    if f<=ks[0][0]: return ks[0][1]
    if f>=ks[-1][0]: return ks[-1][1]
    i=next(i for i in range(len(ks)-1) if ks[i][0]<=f<=ks[i+1][0]); (f0,a),(f1,b)=ks[i],ks[i+1]; h=f1-f0; t=(f-f0)/h; z=a*0
    m0=(b-ks[i-1][1])*(1/(f1-ks[i-1][0])) if i>0 else z; m1=(ks[i+2][1]-a)*(1/(ks[i+2][0]-f0)) if i+2<len(ks) else z
    t2,t3=t*t,t*t*t; return a*(2*t3-3*t2+1)+m0*(h*(t3-2*t2+t))+b*(-2*t3+3*t2)+m1*(h*(t3-t2))
def kf(f,keys,e="s"):
    """segment by segment, rests at every key"""
    if f<=keys[0][0]: r_=keys[0][1]; return V(r_) if hasattr(r_,"__len__") else r_
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:
            t=(f-a)/(b-a) if b>a else 1; t=t*t*(3-2*t) if e=="s" else(t if e=="l" else(t*t if e=="i" else 1-(1-t)**2)); return V(x).lerp(V(y),t) if hasattr(x,"__len__") else x+(y-x)*t
    r_=keys[-1][1]; return V(r_) if hasattr(r_,"__len__") else r_
def wob(f,s,a): return V((NZ.noise(V((f*s,1.3,0))),NZ.noise(V((f*s,7.1,3))),NZ.noise(V((f*s,3.7,9)))))*a
def shake(f,f0,amp,dur): return wob(f,.9,amp*max(0,1-(f-f0)/dur)**1.6) if f0<=f<f0+dur else V((0,0,0))
def pop(f,f0,a,d): return a*exp(-(f-f0)/d) if f>=f0 else 0.
SHOTS=[("S01",1,128),("S02",129,193),("S03",194,308),("S04",309,385),("S05",386,458),("S06",459,537),("S07",538,671),("S08",672,795),("S09",796,943),("S10",944,1027),("S11",1028,1119),("S12",1120,1191)]
# a new viewpoint starts at each of these frames; post covers every join with motion, fire or steam
VIEWS=[(1,"A"),(145,"M"),(203,"B"),(963,"T"),(977,"W"),(1047,"N"),(1187,"L")]
def view(f): return [v for a,v in VIEWS if f>=a][-1]
PER=1191/30.
HIDE=set(); VOLR=[1.,8.,96]; GI=[None]; FLAP=[None]
TOG=["BREATH","BREATH2","FX3_BLAST","FX3_NOSE-1","FX3_NOSE1","FX3_EMBER","CH_Fire","CH_PipeFire-1","CH_PipeFire1","CH_Climb-1","CH_Climb1","CH_Drop-1","CH_Drop1","CH_Chamber","CH_Flap","CH_Hinge","CH_Collar","P_JetBox","P_Drops","EMB1","EMB2"]
JTH={b.name:b.head_local.copy() for b in RG.data.bones}
def hover(f,amp=1.,bt=1.):
    w=2*pi*f/PER; wing(22*bt*sin(w)+4,22*bt*sin(w-1.0),2*sin(w/2)); tail(4*sin(w/2),9,w/2); legs(3*sin(w-.6),2*sin(w/2)); RG.location=V((.035*sin(w/2),.02*sin(w+.5),-.085*sin(w-2.0)))*amp
def XF(k,e): p=V(JTH[k]); return M.Translation(p)@e.to_matrix().to_4x4()@M.Translation(-p)
def FK(upto="head"):
    m=M.Translation(RG.location)@XF("root",PB["root"].rotation_euler)
    if upto=="root": return m
    for k in("neck1","neck2","neck3","neck4","head","jaw"):
        m=m@XF(k,PB[k].rotation_euler)
        if k==upto: break
    return m
def mouth_frame(deg):
    Mx=FK(); a=R(deg*.46); d0=V((0,-.4,-.7)).normalized(); d=V((0,cos(a)*d0.y-sin(a)*d0.z,sin(a)*d0.y+cos(a)*d0.z)); return Mx@V((0,-1.16,5.36)),(Mx.to_3x3()@d).normalized(),Mx
def EP(x,y,z): return FK("root")@(IR0@V((x,y,z)))         # engine coordinates -> world, following the body
def show3(*names): HIDE.clear(); [HIDE.add(c.name) for c in D.collections if c.name not in names+("07_Camera_Light","06_FX3") and not c.name.startswith("LL_")]; HIDE.update(TOG)
def un(*n_): [HIDE.discard(k) for k in n_]
def PR(**k): [S.__setitem__(a,float(b)) for a,b in k.items()]
def lit(nm,loc,tgt,e,col_,size,rc=None): o=area(nm,loc,tgt,e,col_,size); o.light_linking.receiver_collection=rc; return o
def day(dark=0.,key=1.,wingl=1.):
    S["sky"]=.30-.15*dark; S["sky_cam"]=.02*(1-dark); b=RG.location
    lit("V2_key",V((-2.6,-4.8,6.6))+b,V((0,-.8,4.9))+b,270*key,(.80,.88,1),1.6).data.specular_factor=1.; lit("V2_w",V((2.6,3.2,6.5))+b,V((1.8,.8,5.))+b,1150*wingl,(1,.50,.22),2.2,LW_); O["SUN"].light_linking.receiver_collection=LB_
def blastg(at,s,idx,q=None,g=2.4,fl=1.,dens=1.,off=150.):
    un("FX3_BLAST"); GI[0]=int(min(len(GAS)-1,max(0,round(idx)))); q=q or Q(); BLA.rotation_quaternion=q; BLA.scale=(s,)*3; BLA.location=V(at)+q@V((0,0,off*s)); PR(bl_g=g,bl_fl=fl,bl_d=dens)
def camd(p,t,lens,foc=0,fst=4.,roll=0.): cam(V(p),V(t),lens,foc,fst,roll)
def fire_on(deg,f0,f1,f,v=.30,e=1.,name="BREATH",gain=16.,reach=1.):
    un(name); p,d,_=mouth_frame(deg); o=O[name]; o.location=p; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); PR(b_t=f/30,b_front=max(0,(f-f0)*v),b_tail=-1. if f<f1 else (f-f1)*v*1.1,b_gain=gain); k=e*min(1,max(0,(f-f0)/5))*(1 if f<f1 else max(0,1-(f-f1)/9))
    for i,(z_,en,rd) in enumerate(((.30,9,.06),(1.1,110,.25),(2.6,360,.6),(4.4,480,.9))): point(f"B_L{i}",p+d*z_*reach,en*k*(.9+.1*sin(f*2.1+i)),(1,.30,.055),rd).light_linking.receiver_collection=LN_
    return p,d
def mouth_light(e): p,d,_=mouth_frame(0); point("X_mouth",p+d*.10,e,(1,.30,.05),.05).light_linking.receiver_collection=LN_
def nose(f,k,size=.35):
    """two threads of smoke from the nostrils"""
    Mx=FK()
    for s in(-1,1):
        un(f"FX3_NOSE{s}"); p=Mx@V((s*.075,-1.555,5.09)); d=(Mx.to_3x3()@V((s*.35,-.75,-.25))).normalized(); d=(d+V((0,0,.55))).normalized(); o=NOS[s]; o.scale=(size*.8,size*.8,size); o.rotation_quaternion=d.to_track_quat("Z","Y"); o.location=p+d*size*.985
    PR(ns_t=f/22,ns_d=k*9/size)
def base(f):
    PR(**DEF); PR(wy_heat=0,wy_head=0,wy_open=0,wy_mouth=0,soot=0,headless=0,eye_lit=1.5,b_front=0,b_tail=-1,b_t=f/30,b_gain=16,v2t=f/30*.9,dawn_wide=1.5,dawn_core=3.,pupil=.05,eye_glow=0,eye_heat=0); hole_dir((0,0,1))
    for l in O:
        if l.type=="LIGHT" and l.name!="SUN" and not l.name.startswith("CHL_"): l.data.energy=0
    for b in PB: b.rotation_euler=(0,0,0); b.location=(0,0,0)
    GI[0]=None; FLAP[0]=None; hover(f); jaw(3); sun_to(84,17); dawn(80,28,1.4,3.); sun(82,26,15.,(1,.57,.29)); VOLR[:]=[1.,10.,64]
def chest(openk=1.,parts=()):
    PR(wy_open=openk); un("05_Chest",*parts)
    k=max(.02,openk); legs(0,0)
    for q in('L','R'): e1,e2=PB['wing1'+q].rotation_euler,PB['wing2'+q].rotation_euler; e2.y+=e1.y*.85; e1.y*=.12; e1.z=0      # shoulders still while the chest is open, the outer wing does the beating
    Sx=M((V((1,0,0)),IN_,U)).transposed().to_4x4(); CHS.matrix_basis=M.Translation(C0)@Sx@M.Diagonal((k,1,k,1))@Sx.inverted()@M.Translation(-C0)
def englight(k=1.):
    b=RG.location; lit("V2_key",V((-2.0,-3.6,5.0))+b,V((0,0,4.75))+b,300*k,(1,.94,.88),1.6).data.specular_factor=.35; lit("V2_w",V((2.6,3.2,6.5))+b,V((1.8,.8,5.))+b,1150,(1,.50,.22),2.2,LW_); S["sky"]=.30; S["sky_cam"]=.02; O["SUN"].light_linking.receiver_collection=LB_
# ------------------------------------------------------------------------------------------------ S01: the hook
C1A,C1B=V((.98,-4.80,4.22)),V((.60,-3.72,4.46))
def s01(f):
    show3("03_Wyvern"); un("EMB1","EMB2"); day()
    inh=ss(f,36,50)*(1-ss(f,50,56)); out=ss(f,50,57); bad=ss(f,78,98); tr=bad*(f<99)
    neck(6*sin(f/19)+16*inh+23*out,-4+3*sin(f/23)-6*out+10*bad,3*sin(f/17),(4*inh+15*out-4*bad,0,-8*out+6*bad))
    J=kf(f,[(1,3),(30,4),(40,8),(50,36),(80,37),(102,43)]); jaw(J); e=PB["head"].rotation_euler; q=wob(f,1.3,3.2*tr); bone("head",math.degrees(e.x)+q.x,math.degrees(e.y)+q.y,math.degrees(e.z)+q.z)
    PR(wy_heat=1.10+.25*ss(f,38,52)+.35*bad,wy_head=.70*(1-out*.4)+1.0*bad,wy_mouth=.2+1.2*ss(f,40,51)+3.2*bad,eye_lit=1.5+4*bad)
    k=(f-1)/101.; c=C1A.lerp(C1B,k); t=V((.05,-.98,5.10)).lerp(FK()@V((.0,-1.05,5.20))-RG.location*.6+V((-.10,0,-.22)),ss(f,40,60)); b=RG.location*.6
    if 51<=f<92: fire_on(J,51,77,f,.30,.8)
    if f>=78: mouth_light(7*bad)
    camd(c+b,t+b,50,(c-V((0,-1.4,5.2))).length,4.5); VOLR[:]=[.5,9.,64]
def viewA(f):
    if f<103: return s01(f)
    # the head is gone: simulated blast, neck stump inside the smoke, then we fall with one ember
    s01(102); HIDE.add("BREATH"); hover(f); u=f-103; neck(23*exp(-u/9)-14*ss(f,103,108)-18*ss(f,108,140),0,0,(0,0,0)); RG.location=RG.location+V((0,.35,-.25))*ss(f,103,109)*(1-.4*ss(f,112,140)); day(); O["X_mouth"].data.energy=0
    HC=FK()@V((0,-1.25,5.4)); blastg(HC,.0125+.002*ss(u,0,14),4+(u*2.4 if u<12 else 28.8+(u-12)*1.1),None,5.5*(1 if u<7 else exp(-(u-7)/8)),1.,1.3); point("X_flash",HC+V((.2,-.8,0)),2600*exp(-u/6.),(1,.46,.15),.35); PR(headless=1.,wy_heat=.9*exp(-u/30),wy_head=0,wy_mouth=0); HIDE.update(("WY_Eyes","WY_TeethLo","WY_TeethUp"))
    c=C1B+V((.0,-.75,-.1))*ss(f,103,110)+shake(f,103,.16,26); t=V((.03,-1.1,5.3)); k=ss(f,131,146)**1.6; c=c+V((-.15,-.2,-2.6))*k; t=t+V((.25,0,-6.4))*k; camd(c,t+shake(f+9,112,.10,26),50,0); VOLR[:]=[1.2,9.,96]
    if f>=119: un("FX3_EMBER"); EMBR.location=V((.16,-2.35,5.2)).lerp(c+(t-c).normalized()*1.4,ss(f,122,134)); EMBR.scale=(.011,)*3
# ------------------------------------------------------------------------------------------------ S03-S09: one camera on chest and face
def PULSE(f):
    """same clock as the sound: phase counted in explosions, and how far they have merged into a hum"""
    if not PULSE.t:
        ph=0.
        for q4 in range(800*4,1000*4): q=q4/4; PULSE.t[q4]=ph; ph+=(0 if q<806 else(1/20 if q<826 else 1/(15-12.2*ss(q,826,868))))/4
    x=f*4; a=int(math.floor(x)); p0=PULSE.t.get(a,0.); p1=PULSE.t.get(a+1,p0); return (p0+(p1-p0)*(x-a) if f>=806 else .999),ss(f,852,880)
PULSE.t={}
W0=(V((.52,-4.35,3.60)),V((.02,-.1,4.93)))        # dragon + window
def ev(x,z,dist,yaw=-.12,pit=.30): return EP(x,0,z)-V((yaw,1,pit)).normalized()*dist,EP(x,0,z)
def viewB(f):
    show3("03_Wyvern"); un("EMB2"); englight(); b=RG.location*.8; jaw(3); sw=V((sin(f/37)*1.6,0,sin(f/29)*2.2)); so=0.; foc=0; parts=[]
    op=ss(f,218,242); nod=turn=hx=hz=0.; PR(flow=f*.012,cham_g=0.,fire_r=0.,flap_hot=.10,cham_hot=0.,lvl_w=.22,lvl_c=.22)
    if f<309:      # S03: time runs back, the chest opens, two liquids
        PR(lvl_w=kf(f,[(246,-5.2),(262,-2.95),(266,-2.95),(284,.22)]),lvl_c=kf(f,[(252,-5.2),(268,-2.95),(271,-2.95),(288,.22)]))
        k=ss(f,203,216); c=V((.75,-4.2,1.2)).lerp(W0[0],k)+b; t=V((.10,-.6,2.7)).lerp(W0[1],k)+b; k2=ss(f,234,268); c2,t2=ev(0,-.6,2.75,-.12,.10); c=c.lerp(c2,k2)+V((-.10,0,.03))*ss(f,268,308); t=t.lerp(t2,k2); lens=47+18*k2; PR(wy_heat=1.15*ss(f,206,212)*(1-ss(f,214,224)),wy_head=.5*(1-ss(f,208,220))); so=.35*ss(f,207,212); hx=-10*ss(f,222,240)
        if f<214:
            u=213-f; HC=FK()@V((0,-1.25,5.4)); blastg(HC,.0125+.002*ss(u,0,9),4+u*4.6,None,4.5*exp(-u/5.),1.,1.3); PR(headless=float(f<209)); point("X_flash",HC+V((.2,-.8,0)),900*exp(-u/4.),(1,.46,.15),.35)
            if f<209: HIDE.update(("WY_Eyes","WY_TeethLo","WY_TeethUp"))
        if 270<=f<297:      # two drops rise out of the ports and meet on "touch"
            parts+=["CH_Drop-1","CH_Drop1"]; k=ss(f,272,292.5)
            for s in(-1,1): q=(.15+.85*ss(f,272,280))*(1 if f<293 else max(.02,1-(f-293)/3)); DROP[s].location=V((s*(PX*(1-k**2.2)+.20*k**2.2),.20,.30+1.30*sin(pi*.5*k))); DROP[s].scale=V((1-.12*k,1-.12*k,1+.22*sin(pi*k)))*q
        if f>=293: parts.append("CH_Fire"); u=f-293; PR(fire_z=1.65,fire_r=1.15*ss(u,0,5)*(1-.95*ss(u,9,22)),v2t=f/30*2.2); point("X_flash",EP(0,-1.6,1.6),46*exp(-u/5.),(1,.46,.15),.1)
    elif f<386:    # S04: up the throat, jaw clamps, pop
        c0,t0=ev(0,-.6,2.75,-.12,.10); c0=c0+V((-.10,0,.03)); FC=V((.34,-3.70,4.98))+b; FT=V((.0,-1.25,5.16))+b; k=ss(f,312,341); t=t0.lerp(EP(0,0,4.8),ss(f,309,328)).lerp(FT,ss(f,318,340)); c=c0.lerp(FC,k)+V((.30,-.75,-.05))*sin(pi*k); lens=65-5*k; parts+=["CH_Climb-1","CH_Climb1"]; PR(climb=-.3+9.2*ss(f,309,332)**1.2); op=1-ss(f,330,341); hold=ss(f,340,363)*(f<365); so=.35; q=wob(f,1.5,4.5*hold); nod=5*ss(f,334,343)-3*hold; hx=9*ss(f,334,343)+q.x; hz=q.z
        jaw(kf(f,[(309,3),(328,12),(337,14),(342,2),(363,6.5),(365,8),(367,42),(373,30),(382,7),(385,6)])); el=1.5; foc=(c-FT).length; un("EMB1")
        PR(wy_mouth=.2+7*ss(f,341,363)*(f<365)+pop(f,365,4,4),wy_head=1.9*ss(f,345,364)*(f<365)+pop(f,365,1.5,4),wy_heat=.7*ss(f,338,360)*(f<365)); mouth_light(34*hold)
        if 346<=f<365: nose(f,ss(f,348,356),.42)
        if f>=365:
            u=f-365; so=1.; nod+=20*ss(u,0,3)*(1-ss(u,5,15)); hx+=10*ss(u,0,3)*(1-ss(u,5,15)); el=0. if 371<=f<379 else(1.5 if f<371 else 1.9*ss(f,378.5,380)); c=c+shake(f,365,.09,16)
            p_,d_,_m=mouth_frame(20); HC=p_+d_*.35; dv=V((-.12,-.93,.30)).normalized(); blastg(HC,.0062,6+u*2.6 if u<9 else 29.4+(u-9)*5.2,dv.to_track_quat("Z","Y"),5.*exp(-u/3.5),1.,1.6*(1-.97*ss(u,4,11)),185.); point("X_flash",HC+V((0,-.5,0)),700*exp(-u/3.),(1,.46,.15),.2)
            if f>=372: nose(f,.7*ss(f,372,378),.50)
        PR(eye_lit=el)
    elif f<466:    # S05: bone grows
        so=1-.35*ss(f,386,440); op=ss(f,384,396); an=-.34+.50*ss(f,398,458); c1,t1=ev(0,1.6,2.75,an,.18); k=ss(f,386,404); c=(V((.34,-3.70,4.98))+b).lerp(c1,k)+shake(f,443,.022,12); t=(V((0,-1.25,5.22))+b).lerp(t1,ss(f,386,402)); lens=60+2*k; parts+=["CH_Chamber","CH_Collar"]; hx=-14*ss(f,390,405); PR(lvl_w=-.35,lvl_c=-.35,cham_g=.36*ss(f,402,414)+.30*ss(f,417,429)+.34*ss(f,432,443))
        if f<402: parts=[]
        if f<392: nose(f,.5*(1-ss(f,386,392)),.5)
    elif f<538:    # S06: blast up, turn, race down the pipes, stop a hand's width above the fuel
        parts+=["CH_Chamber","CH_Collar","CH_Fire"]; u=f-466; c0,t0=ev(0,1.6,2.75,.16,.18); kb=ss(f,466,474); c1,t1=ev(0,2.2,3.6,.10,.22); kd=ss(f,486,517); c2,t2=ev(0,-.55,1.45,-.05,.28); c=c0.lerp(c1,kb).lerp(c2,kd); t=t0.lerp(t1,kb).lerp(t2,kd); lens=62-20*kb+10*kd; lv=kf(f,[(466,-.35),(490,-.35),(521,-.82)])
        PR(cham_g=1.,fire_z=1.8,fire_r=kf(f,[(466,0),(472,3.2),(480,9)],"o"),v2t=min(f,521)/30*2.4,pipe_f=kf(f,[(488,.75),(503,.10),(518,-.47),(521,-.50)]),lvl_w=lv,lvl_c=lv,cham_hot=.10*kb,wy_heat=.5*pop(f,466,1,7)); q=ss(f,466,470)*(1-ss(f,474,500)); hx=-14+26*q; nod=12*q; so=.65
        if f>=487: parts+=["CH_PipeFire-1","CH_PipeFire1"]
        if f<521: c=c+shake(f,466,.085,20)+wob(f,.9,.016*ss(f,490,516))
        point("X_flash",EP(0,-2.2,2.),70*exp(-max(0,u)/5.)+14*ss(f,490,515),(1,.40,.10),.12)
    elif f<672:    # S07: time stands still, a flap grows, the blast shuts it
        parts+=["CH_Chamber","CH_Collar","CH_Fire","CH_PipeFire-1","CH_PipeFire1"]; c0,t0=ev(0,-.55,1.45,-.05,.28); c1,t1=ev(0,.55,1.75,-.22,.20); c2,t2=ev(0,.55,1.18,-.05,.22); k=ss(f,538,575); k2=ss(f,610,656); c=c0.lerp(c1,k).lerp(c2,k2)+shake(f,656,.028,13); t=t0.lerp(t1,k).lerp(t2,k2); lens=52+22*k+6*k2; rt=max(0,f-597)
        lv=kf(f,[(538,-.82),(575,-.45),(597,-.45),(618,-.62),(656,-.05),(671,.10)]); PR(cham_g=1.,v2t=521/30*2.4-.5*ss(f,538,560)+rt/30*2.4,fire_z=1.8,fire_r=9.,cham_hot=.10+.1*ss(f,600,650),flap_hot=.15+.5*ss(f,600,650),pipe_f=-.50+1.32*ss(f,540,562) if f<597 else kf(f,[(597,.82),(612,.10),(624,-.15),(640,.15),(654,.82)]),lvl_w=lv,lvl_c=lv)
        shu=kf(f,[(597,.0),(612,.10),(628,.45),(644,.80),(652,.96),(656,1.0)]); tr=.035*sin(f*1.9)*exp(-abs(f-582)/12.) if f<597 else(.02*sin(f*2.3)*exp(-(f-656)/5.) if f>=656 else 0); grow=ss(f,553,577)+.06*sin(pi*ss(f,570,584)); FLAP[0]=(max(0.,min(1.,shu+(tr if f<597 else 0))),ss(f,636,656)*(1+(6*tr if f>=656 else 0)),max(.04,grow)); so=.6
        if 597<=f<656: c=c+wob(f,.9,.006)
        if f>=553: parts.append("CH_Flap")
        if f>=548: parts.append("CH_Hinge")
        point("X_flash",EP(0,-2.2,2.),10+pop(f,656,26,6),(1,.42,.12),.12)
    elif f<796:    # S08: calm, then it cooks from the inside
        parts+=["CH_Chamber","CH_Collar","CH_Fire","CH_Flap","CH_Hinge"]; c0,t0=ev(0,.55,1.18,-.05,.22); k=ss(f,672,706); k3=ss(f,738,795); c=c0.lerp(W0[0]+b,k)+V((-.10,.75,.22))*k3; t=t0.lerp(W0[1]+b,ss(f,672,704))+V((0,-.25,.12))*k3; lens=80-33*k; FLAP[0]=(1.,1.+.12*sin(f*.35),1.); so=.6-.35*ss(f,690,740)
        hk=ss(f,740,790); nl=ss(f,708,718); up=ss(f,752,768); hx=4*ss(f,676,696)-24*nl+16*up; nod=3*ss(f,676,696)-5*nl+6*up; hz=wob(f,1.1,3.5*ss(f,755,790)).z; PR(cham_g=1.,fire_r=9.,v2t=f/30*1.3,fire_gain=42+26*hk,cham_hot=.15*ss(f,690,736)+.60*hk,flap_hot=.6+.5*hk,wy_heat=.30*ss(f,708,736)+1.9*ss(f,738,786),wy_head=2.0*ss(f,758,795),wy_mouth=2.5*ss(f,756,795),cav_glow=.34*hk,lvl_w=.10,lvl_c=.10,flow=f*.012+.03*sin(f*1.7)*hk,eye_lit=1.5+3.2*ss(f,752,792)); jaw(3+3*ss(f,676,690)*(1-ss(f,704,712))+15*ss(f,756,785))
        if 680<=f<712: nose(f,.55*ss(f,680,686)*(1-ss(f,698,712)),.55)
        w=2*pi*f/PER; q=wob(f,1.2,7*ss(f,755,790)).x; wing(22*sin(w)*(1-.5*ss(f,755,780))+4+q,22*sin(w-1.),2*sin(w/2))
    else:          # S09: pulse. then (944+) into the throat
        parts+=["CH_Chamber","CH_Collar","CH_Flap","CH_Hinge"]; c0,t0=W0[0]+V((-.10,.75,.22))+b,W0[1]+V((0,-.25,.12))+b; c1,t1=ev(0,.75,1.95,-.10,.22); k=ss(f,794,807); kw=ss(f,878,940); c=c0.lerp(c1,k).lerp(W0[0]+V((-.06,.30,.06))+b,kw); t=t0.lerp(t1,k).lerp(W0[1]+V((0,-.05,.02))+b,kw); lens=47+20*k-18*kw
        ph,hum=PULSE(f); x=ph%1.; bang=exp(-x*5.)*(1-hum)+.62*hum; shut=1-ss(x,.42,.60)*(1-ss(x,.90,1.)); shut=shut*(1-hum)+(.5+.46*sin(f*2.6))*hum; FLAP[0]=(shut,shut*(.4+.6*(1-hum)),1.); cool=ss(f,826,935); fr=9. if hum>.5 else(.2+9*ss(x,0,.10) if x<.45 else (lambda q_:q_ if q_>1.25 else 0.)(2.6*(1-(x-.45)/.3))); lv=.12+.22*ss(x,.5,.95)*(1-hum)+.1*hum
        PR(cham_g=1.,v2t=f/30*2.6,fire_z=1.9,fire_r=fr,fire_gain=26+34*bang,cham_hot=.70*(1-cool)+.18*bang,flap_hot=.2+.7*bang,wy_heat=2.2*(1-ss(f,850,925)),wy_head=2.*(1-ss(f,806,868)),wy_mouth=2.5*(1-ss(f,806,860))+.5*hum,cav_glow=.34*(1-cool)+.10*bang,flow=f*.010+.55*int(ph)+.55*ss(x,.5,.95)+.05*max(0,f-880),lvl_w=lv,lvl_c=lv,eye_lit=4.7-3.0*ss(f,806,900)); hx=-4+10*ss(f,884,925); nod=1+4*ss(f,884,925); so=.25; c=c+wob(f,.9,.012*bang*(1-.6*kw)); point("X_flash",EP(0,-2.4,2.),8+26*bang,(1,.42,.12),.12); jaw(18*(1-ss(f,800,850))+3)
        if fr>.05: parts.append("CH_Fire")
        if f>=944:
            kk=ss(f,943,955); k2=ss(f,950,963); c=c.lerp(EP(0,-5.5,3.4),kk).lerp(EP(0,1.15,6.7),k2); t=t.lerp(EP(0,.8,6.6),kk).lerp(EP(0,2.6,8.9),ss(f,951,962)); O['V2_key'].data.specular_factor=0.; PR(sky_cam=.02); lens=49-21*ss(f,943,962)**1.3; PR(fire_r=9*(1-ss(f,944,950)),fire_gain=42*(1-ss(f,944,950)))
            if f>=948 and "CH_Fire" in parts: parts.remove("CH_Fire")
    if op>.01: chest(op,parts)
    PR(soot=so); bone("neck1"); bone("neck2"); bone("neck3",-nod*.5+sw.x*.3,0,turn*.5+sw.z*.4); bone("neck4",-nod*.5+sw.x*.3,0,turn*.5+sw.z*.4); bone("head",-hx+sw.x*.4,sw.z*.3,hz+sw.z*.5)
    camd(c,t,lens,foc,5.); q=(c-t).length
    if f>=944: z=(c-t).normalized(); x=V((1,0,0)); x=(x-z*x.dot(z)).normalized(); x=x.lerp(RIG.rotation_quaternion@V((1,0,0)),1-ss(f,943,950)).normalized(); y=z.cross(x).normalized(); RIG.rotation_quaternion=M((y.cross(z),y,z)).transposed().to_quaternion()      # one clean pitch over, no roll
    VOLR[:]=[max(.2,q-1.5),q+1.7,256 if 365<=f<386 else 64]
# ------------------------------------------------------------------------------------------------ S10: out of the mouth, one perfect flame
def viewT(f):
    show3("03_Wyvern"); bone("root",-40); wing(30,24,2); neck(38,14,0,(16,0,0)); J=8+30*ss(f,963,972); jaw(J); day(.75,.4); p,d,Mx=mouth_frame(J); k=ss(f,963,976); up=(Mx.to_3x3()@V((0,-.87,.5))).normalized(); c=p-d*.12+d*.20*k+up*.02; t=c+d; PR(wy_mouth=.5*ss(f,969,976)); mouth_light(1.2); camd(c,t,18,0); z=(c-t).normalized(); x=up.cross(z).normalized(); RIG.rotation_quaternion=M((x,z.cross(x),z)).transposed().to_quaternion(); VOLR[:]=[.05,3.,32]; sun_to(140,8); dawn(146,2,1.1,1.5); point("B_L0",p-d*.25,3.*ss(f,972,976.9),(1,.36,.08),.05)
WH=(.5,-.86); WL=11.5; WP_=(-64,66,40)
def viewW(f):
    show3("03_Wyvern"); un("EMB1"); w=2*pi*f/PER; bone("root",WP_[0]+3*sin(w/2)); wing(30+10*sin(w),24+10*sin(w-1),2); neck(WP_[1],10,0,(WP_[2],0,0)); J=36.; jaw(J); tail(6,8,w/2); day(.80,.5,1.1); sun_to(140,8); dawn(146,2,1.1,1.5); sun(120,14,7.,(1,.56,.28)); p,d=fire_on(J,976,9999,f,1.3,1.15,"BREATH2",17.); PR(wy_heat=.75,wy_head=.25,wy_mouth=1.5,eye_lit=1.1); RG.location=RG.location-d*.12*ss(f,977,981)*(1-ss(f,981,992))
    k=ss(f,977,1012); HF=V((WH[0],WH[1],0)).normalized(); c=V((p.x*.5,p.y,p.z-RG.location.z))+HF*(4.0+2.6*k)+V((0,0,-2.0-2.2*k))+shake(f,977,.10,16)+wob(f,.8,.010)+shake(f,1009,.09,16); el=R(28+26*k); t=c+(-HF*cos(el)+V((0,0,sin(el))))*8+V((d.x*1.5,0,0)); lens=30-WL*k; km=ss(f,1032,1047)**1.5; hole_dir(p+d*36-c); c=c+V((-1.1,1.2,-2.2))*km; t=t+V((.6,0,-9.5))*km; camd(c,t,lens+14*km,0); u=f-1009
    PR(hole=.25*ss(f,1004,1020)+.0012*max(0,u),hole_g=ss(f,1006,1010)*(.45+.55*exp(-max(0,u)/10.))); S["sky"]=.15+.16*ss(f,1009,1024); VOLR[:]=[2.2,48.,160]
    if u>-2: lit("V2_key",p+d*9+V((1,-1,0)),p,2400*ss(f,1009,1022),(1,.80,.56),3.)
    if f>=1020: un("FX3_EMBER"); EMBR.location=(p+d*5).lerp(c+(t-c).normalized()*1.6,ss(f,1022,1038)); EMBR.scale=(.012,)*3
# ------------------------------------------------------------------------------------------------ S02, S11, S12: the beetle on the claw
BCAM=P(-.010,.050,-.44)
def walk(f,a=1.):
    for i,s in((1,1),(2,-1),(3,.8)): b=O[f"BLEG{i}"]; b.rotation_euler=(b.rotation_euler.x,0,R(s*sin(f*1.15)*11*a))
def macro(): show3("04_Beetle","05_Punch"); S["sky_cam"]=0.; O["SUN"].data.energy=0; HIDE.update(o.name for o in O if o.name.startswith("TALON_")); VOLR[:]=[.2,1.2,32]
def xray(v): S["beetle_xray"]=v; HIDE.update(o.name for o in O if o.name.startswith("BI_") and v<.02)
def ember_at(f,f0,f1,x,d,e=1.):
    """falls from far above, bounces once, glows on the claw"""
    un("FX3_EMBER"); g=P(x,top(x)+.0045,d)
    if f<f1: k=(f-f0)/(f1-f0); EMBR.location=g+UP*(1.15*(1-k)**1.15)+XC*(-.06*(1-k))
    else: u=f-f1; EMBR.location=g+UP*(.020*abs(sin(u*pi/7.))*exp(-u/5.))
    EMBR.scale=(.0038,)*3; EMBR.rotation_quaternion=Q((.3,.6,.7),f*.25 if f<f1 else f1*.25+.5*(1-exp(-(f-f1)/4))); PR(ember=(1.1+.25*sin(f*.7)+.15*sin(f*1.9))*e); point("X_emb",EMBR.location+UP*.010,.10*e*(1+.2*sin(f*.7)),(1,.36,.07),.006).light_linking.receiver_collection=None
LDA,LDE=math.degrees(math.atan2(LD.y,LD.x)),math.degrees(math.asin(LD.z))
def backdawn(k=1.): sun_to(LDA+6,4); dawn(LDA+4,LDE+7,1.5*k,2.2*k); S["sky"]=.10
def viewM(f):      # first visit: only an outline against the dawn
    macro(); xray(0); ember_at(f,145,160,.046,.020); pose(4,2,kf(f,[(160,-.090),(184,.006),(193,.012)],"l" if f<184 else "s"),-.0008,-.010); walk(f,1 if f<186 else 0); k=ss(f,143,160.5); h=1.10*(1-k); kz=ss(f,164,193); back=ss(f,194,206)**1.7*1.35; lw=P(-.004,.016,-.44); c=lw+UP*(h+1.5*back)+LD*.07*kz; t=P(.004,.026,0)+UP*(h+1.9*back); e_=EMBR.location; t=t.lerp(e_+UP*.0,(1-ss(f,158,168))*.8) if f<168 else t; camu(c,t,66+20*kz,(P(0,0,0)-c).length,9.); backdawn(1.15)
def blight(k=1.): lit("V2_key",P(-.40,.48,-.30),P(0,.02,0),4.2*k,(1,.94,.88),.20,LLC); lit("V2_up",P(.36,.26,.20),P(.02,.05,.05),7.5*k,(1,.62,.33),.10,LLC); lit("P_rim",P(-.30,.10,.26),P(0,.03,0),3.*k,(.50,.72,1.),.12,LLC); S["sky"]=.10+.12*k
def viewN(f):
    macro(); backdawn(.75*(1-.6*ss(f,1118,1140))); blight(.12+.88*ss(f,1060,1074)); ember_at(f,1047,1062,.052,.016,1-.6*ss(f,1090,1140)); pose(-24+52*ss(f,1134,1152),2+8*ss(f,1152,1166),-.004,-.0008,0.); walk(f,1 if 1134<=f<1152 else 0.); xray(ss(f,1090,1098)*(1-ss(f,1112,1122)))
    k=ss(f,1045,1062.5); h=1.10*(1-k); kz=ss(f,1070,1104); k3=ss(f,1112,1130); c=(BCAM+UP*h).lerp(P(-.010,.042,-.275),kz).lerp(BCAM,k3); t=(P(.004,.034,0)+UP*(h-.10*(1-k))); t=t.lerp(EMBR.location,(1-ss(f,1060,1070))*.85); t=t.lerp(P(.004,.013,0),kz).lerp(P(.004,.067,0),k3)
    if f>=1112:
        un("05_Eye"); ke=ss(f,1116,1146); EC_=V((.008,.172,.44)); e_=V((-.42,.40,.80)).lerp(EC_,ke)+V((0,.05,.16))*ss(f,1177,1187); eye(e_.x,e_.y,e_.z,.104,BCAM+UP*(.02-.05*(1-ss(f,1150,1160))),0); O["HLID_UP"].rotation_euler=(R(-30-8*ss(f,1150,1160)-pop(f,1173,12,8)),0,0); O["HLID_LO"].rotation_euler=(R(28+pop(f,1173,10,8)),0,0); PR(pupil=.30-.12*ss(f,1150,1165)-.14*ss(f,1172,1174)); lit("P_eye",P(-.30,.75,.02),P(*EC_),5.*ke,(.85,.92,1.),.14); lit("P_eye2",P(.45,.30,.10),P(*EC_),2.2*ke,(1,.62,.36),.10)
    if f>=1171: un("P_JetBox","P_Drops"); PR(jet_t=(f-1171)/30,jet_f=.15+(f-1171)*.40,puff=45*ss(f,1173,1182)); c=c+shake(f,1171,.004,10); VOLR[:]=[.33,.98,96]
    camu(c,t,76+4*ss(f,1100,1130),(P(0,.02,0)-c).length,15. if f>1112 else 10.)
def viewL(f): s01(1); hover(f-1190); b=RG.location*.6; camd(C1A+b,V((.05,-.98,5.10))+b,50,(C1A-V((0,-1.4,5.2))).length,4.5)
FN=dict(A=viewA,M=viewM,B=viewB,T=viewT,W=viewW,N=viewN,L=viewL)
def A(f,v=None): base(f); FN[v or view(f)](f)
# ------------------------------------------------------------------------------------------------ apply + render
IR0=globals().get("IR0") or IR.matrix_world.copy()
if "BREATH" not in O: breath()
if "BREATH2" not in O: breath(L=42.,w0=.085,w1=.042,speed=7.,name="BREATH2",calm=True)
for nm in("BREATH","BREATH2","EMB1","EMB2"):
    if nm in D.collections["03_Wyvern"].objects: D.collections["06_FX3"].objects.link(O[nm]); D.collections["03_Wyvern"].objects.unlink(O[nm])
if "P_JetBox" not in O: base(1); macro(); noz,bd=pose(28,10,-.004,-.0008,0.); _ec=P(.008,.172,.44); jet(noz,_ec+(BCAM-_ec).normalized()*.104+UP*(-.030)+XC*.030,.0020,.026,260.)
MOV=[(RG,"location",3),(RIG,"location",3),(RIG,"rotation_quaternion",4),(cd,"lens",1),(cd,"dof.focus_distance",1),(CB,"location",3),(CB,"rotation_quaternion",4),(O["BREATH"],"location",3),(O["BREATH2"],"location",3),(EMBR,"location",3),(O["BEETLE"],"location",3),(O["BEETLE"],"rotation_quaternion",4)]+[(O[f"BLEG{i}"],"rotation_euler",3) for i in(1,2,3)]
CB.rotation_mode="QUATERNION"; RIG.rotation_mode="QUATERNION"; _lastflap=[None]
from bpy_extras import anim_utils
SHRES=dict(CHL_fire=.012,X_flash=.012,V2_key=.004,V2_w=.004,SUN=.002)      # 1 mm maps cost 80 % of the frame time and look the same
def snap():
    for l in O:
        if l.type=="LIGHT" and l.name in SHRES: l.data.shadow_maximum_resolution=SHRES[l.name]
        if l.type=="LIGHT": l.data.volume_factor=.04 if l.name.startswith(("X_","B_L")) else(0. if l.name=="V2_w" else .22)
    m=FK("root"); CB.location=m.to_translation(); CB.rotation_quaternion=m.to_quaternion(); r_=[]
    for i,p,n_ in MOV: v=i.path_resolve(p); r_.append([v] if n_==1 else list(v))
    for b in PB: r_.append(list(b.rotation_euler)+list(b.location))
    return r_
def setframe(f,blur=True,v=None):
    for i in {x[0] for x in MOV}: i.animation_data_clear()
    v=v or view(f)
    if blur: A(f-.5,v); a_=snap(); A(f+.5,v); b_=snap()
    A(f,v); snap()
    if blur:      # two keys half a frame either side: exactly what the shutter needs
        for j,(i,p,n_) in enumerate(MOV):
            x,q=a_[j],b_[j]
            if max(abs(s-t) for s,t in zip(x,q))<1e-7: continue
            if "quaternion" in p and sum(s*t for s,t in zip(x,q))<0: q=[-s for s in q]
            for t_,val in((f-.5,x),(f+.5,q)): tg,at_=(i,p) if "." not in p else(i.path_resolve(p.rsplit(".",1)[0]),p.rsplit(".",1)[1]); setattr(tg,at_,val if n_>1 else val[0]); i.keyframe_insert(p,frame=t_)
        for j,b in enumerate(PB):
            x,y=a_[len(MOV)+j],b_[len(MOV)+j]
            if max(abs(s-t) for s,t in zip(x,y))<1e-6: continue
            for t_,val in((f-.5,x),(f+.5,y)): b.rotation_euler=val[:3]; b.location=val[3:]; b.keyframe_insert("rotation_euler",frame=t_); b.keyframe_insert("location",frame=t_)
        for i in {x[0] for x in MOV}:
            ad=i.animation_data
            if ad and ad.action:
                for fc in anim_utils.action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
                    for kp in fc.keyframe_points: kp.interpolation="LINEAR"
    if GI[0] is not None and BLA.data.filepath!=GAS[GI[0]]: BLA.data.filepath=GAS[GI[0]]
    if FLAP[0] and "CH_Flap" not in HIDE:
        key=tuple(round(x,3) for x in FLAP[0])
        if key!=_lastflap[0]: old=O["CH_Flap"]; me=old.data; D.objects.remove(old); D.meshes.remove(me); fl=flap(key[0],key[1]); g=key[2]; fl.matrix_basis=M.Translation((-1.16*(1-g),0,.50*(1-g)))@M.Diagonal((g,max(g,.3),g,1)); _lastflap[0]=key
    for c in D.collections:
        if not c.name.startswith("LL_"): c.hide_render=c.name in HIDE
    for o in O:
        if o.type in("MESH","VOLUME"): o.hide_render=o.name in HIDE
        elif o.type=="LIGHT": o.hide_render=o.data.energy<=1e-6
    vol(*VOLR); sc.frame_set(int(f)); sc.update_tag()
def rend(f,out,pct=50,spp=12,blur=True,tile="4",v=None):
    setframe(f,blur,v); e=sc.eevee; r.resolution_percentage=pct; e.taa_render_samples=spp; e.volumetric_tile_size=tile; r.use_motion_blur=blur; r.motion_blur_shutter=.5; r.filepath=out; t=time.time(); bpy.ops.render.render(write_still=True); print("F",f,view(f),round(time.time()-t,1),flush=True)
print("ANIM3 ok")
