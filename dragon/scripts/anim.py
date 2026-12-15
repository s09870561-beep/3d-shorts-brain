# every frame of the reel, written as functions of the frame number, then baked to keyframes -> dragon.blend
exec(open("D:/3d shorts/dragon/scripts/rlib.py").read())
def sp(f,keys):
    """smooth path through keys [(frame,value)], gentle at both ends"""
    ks=[(a,V(b) if hasattr(b,"__len__") else float(b)) for a,b in keys]
    if f<=ks[0][0]: return ks[0][1]
    if f>=ks[-1][0]: return ks[-1][1]
    i=next(i for i in range(len(ks)-1) if ks[i][0]<=f<=ks[i+1][0]); (f0,a),(f1,b)=ks[i],ks[i+1]; h=f1-f0; t=(f-f0)/h; z=a*0
    m0=(b-ks[i-1][1])*(1/(f1-ks[i-1][0])) if i>0 else z; m1=(ks[i+2][1]-a)*(1/(ks[i+2][0]-f0)) if i+2<len(ks) else z
    t2,t3=t*t,t*t*t; return a*(2*t3-3*t2+1)+m0*(h*(t3-2*t2+t))+b*(-2*t3+3*t2)+m1*(h*(t3-t2))
def kf(f,keys,e="s"):
    """segment by segment, stops at every key"""
    if f<=keys[0][0]: r=keys[0][1]; return V(r) if hasattr(r,"__len__") else r
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if f<=b:
            t=(f-a)/(b-a) if b>a else 1; t=t*t*(3-2*t) if e=="s" else(t if e=="l" else(t*t if e=="i" else 1-(1-t)**2)); return V(x).lerp(V(y),t) if hasattr(x,"__len__") else x+(y-x)*t
    r=keys[-1][1]; return V(r) if hasattr(r,"__len__") else r
def wob(f,s,a): return V((NZ.noise(V((f*s,1.3,0))),NZ.noise(V((f*s,7.1,3))),NZ.noise(V((f*s,3.7,9)))))*a
def shake(f,f0,amp,dur): return wob(f,1.7,amp*max(0,1-(f-f0)/dur)**1.6) if f0<=f<f0+dur else V((0,0,0))
P0,PV=V((2.02,-6.55,.62)),V((-.0036,.0052,.0026))     # opening push: one straight line at constant speed, so the loop joins in speed too
T0=V((.68,-3.7,1.58))
HL=V((.70,-2.44,.36)); HD=V((-.50,-.80,-.30)).normalized()    # where the broken horn comes to rest
def horn(f):
    a,b=105,151; s0,s1=V((.62,-4.15,2.75)),HL
    if f<b: t=(f-a)/(b-a); p=s0.lerp(s1,t); p.z+=4*1.35*t*(1-t); q=Q(V((.3,.6,.74)).normalized(),(1-t)*R(920))@HD.to_track_quat('X','Z')
    else:
        u=f-b; h=.10*abs(sin(u*pi/8.))*exp(-u/5.); p=s1+V((0,0,h)); q=Q(V((0,0,1)),R(26)*exp(-u/5.)*cos(u*.8))@Q(V((1,0,0)),R(14)*exp(-u/4.)*sin(u*1.1))@HD.to_track_quat('X','Z')
    return p,q
def fwd(rot): return M.Rotation(rot[2],3,'Z')@M.Rotation(rot[1],3,'Y')@M.Rotation(rot[0],3,'X')
def walk(s,f): s["BLEG"]=(sin(f*1.15)*11,-sin(f*1.15)*11,sin(f*1.15)*9)
BASE=dict(sky=.50,sky_cam=.10,sunrise=0.,fog_off=0.,soot=0.,headless=0.,chest_open=0.,glow_head=0.,glow_neck=0.,glow_chest=0.,pupil=.35,beetle_xray=0.,beetle_glow=0.,heat=0.,heat_throat=0.,heat_wall=0.,heat_rib=0.,bone_crack=0.,grow=0.,lvl_w=0.,lvl_c=0.,fill_tube=0.,fill_seat=0.,flow=0.,flap_glow=0.,fi_on=0.,fi_lo=.75,fi_hi=2.,fi_t=0.,fi_fill=.1,fi_gain=2.,climb=0.,flare_on=0.,flare_r=0.,flare_t=0.,spark=0.,horn_hot=0.,bl_fl=0.,bl_d=0.,bl_g=0.,pf_t=0.,pf_d=0.,pf_e=0.,st_t=0.,st_d=0.,st_e=0.,fl_on=0.,fl_len=0.,fl_t=0.,hole=0.,hole_glow=0.,shaft=0.,cl_t=0.,wisp=0.,wisp_t=0.,ember=0.,eye_glow=0.,eye_heat=0.,river=0.,river_t=0.)
def base(f):
    s=dict(p=dict(BASE),set="EXT",wide=False,HT=V((.2,-3.5,2.6)),HR=V((12,0,25)),jaw=10.,lid=(40.,42.),swN=0.,swH=0.,DR=V((0,0,0)),cam=None,tgt=None,lens=35.,foc=0.,fst=4.,roll=0.,vol=(1.,14.),BE=(-.09,0.,0.,0.),BEt=0.,BLEG=(0,0,0),horn=None,blast=None,bl_loc=V((0,0,0)),bl_s=.014,LB=0.,LBp=V((0,0,0)),puf=None,stm=None,emb=None,LEM=0.,HLT=0.,sun=2.6,flap={},flapv=False,cham=(1,1,1),IN=dict(key=1350,fill=430,rim=420,top=560,fire=0,fuel=45),drops=None,flare=False,spk=0.,bdust=0.,climbv=False,lidH=(0.,0.),EY=(420,110,0),FLM=None,FL=0.,chips=(0.,0.,False),cav=False,bl_q=V((0,0,1)),HK=0.,HRM=0.,ems=1.); s["p"]["cl_t"]=f/30; return s
# ---------------------------------------------------------------- the shots
def s01(f):
    s=base(f); p=s["p"]; fz=min(f,98) if f<103 else f
    s["HT"]=kf(fz,[(1,(.20,-3.50,2.22)),(46,(.12,-3.18,2.50)),(60,(.28,-3.62,2.20)),(76,(.28,-3.60,2.22)),(88,(.20,-3.45,2.34)),(99,(.20,-3.44,2.40))]); s["HR"]=kf(fz,[(1,(20,0,22)),(46,(8,0,20)),(60,(13,0,27)),(76,(13,0,27)),(88,(21,0,20)),(99,(19,0,18))]); s["jaw"]=kf(fz,[(1,8),(44,0),(50,2),(60,-23),(77,-21),(84,8),(88,11)]); s["lid"]=(kf(fz,[(1,38),(40,30),(52,22),(76,28),(86,72)]),kf(fz,[(1,42),(52,36),(84,40),(90,66)])); p["pupil"]=kf(fz,[(1,.36),(50,.22),(82,.25),(92,.03)])
    p["glow_chest"]=kf(fz,[(30,0),(48,.75),(66,.5),(86,.35)]); p["glow_neck"]=kf(fz,[(46,0),(60,.65),(80,.85),(90,.9)]); p["glow_head"]=kf(fz,[(80,0),(90,.45),(99,1.)]); s["swN"]=kf(fz,[(20,0),(46,.35),(62,.1),(84,.6),(98,.75)]); s["swH"]=kf(fz,[(78,0),(98,.95)])
    if 78<f<99: s["HT"]=s["HT"]+wob(f,1.9,.012*ss(f,78,97))
    s["cam"]=P0+PV*(f-1); s["tgt"]=T0.lerp(V((.62,-3.7,1.68)),ss(f,1,90)); s["foc"]=3.0; s["fst"]=1.8; s["vol"]=(.8,9.); s["HK"]=230; s["HRM"]=85
    if f>=103:
        u=f-103; p["headless"]=1.; p["soot"]=1.; p["glow_head"]=0; p["glow_neck"]=.55*exp(-u/9); p["glow_chest"]=.3*exp(-u/12); s["swN"]=.75*exp(-u/3); s["HT"]=V((.20,-3.44,2.40))+V((0,.55*ss(u,0,5)-.25*ss(u,6,30),-.15*ss(u,0,6)-.55*ss(u,10,40))); s["HR"]=V((19-40*ss(u,0,5)+30*ss(u,8,30),0,18)); s["HK"]=210*exp(-u/6); s["HRM"]=85*exp(-u/10); s["DR"]=V((-3.5*ss(u,0,5)*(1-ss(u,8,30)),0,0))
        s["blast"]=5+(u*2.1 if u<12 else 25.2+(u-12)*1.0); hc=V((.36,-3.72,2.42)); s["bl_s"]=.0165; s["bl_loc"]=hc-V((0,0,-188*.0165)); p["bl_fl"]=1.; p["bl_g"]=2.4*(1 if u<9 else exp(-(u-9)/6)); p["bl_d"]=1.1; s["LB"]=850*exp(-u/7.); s["puf"]=(s["HT"]+V((-.26,-.28,.34)),V((.85,.85,.80))*(.7+.3*ss(u,2,14))) if u>2 else None; p["pf_t"]=u*.05; p["pf_d"]=13.; s["LBp"]=hc; s["cam"]=s["cam"]+shake(f,103,.16,24); s["tgt"]=s["tgt"]+shake(f+9,112,.12,24)
    if f>=105: s["horn"]=horn(f); p["horn_hot"]=1.; s["HLT"]=2.
    return s
def s02(f):
    s=s01(f); p=s["p"]; hp=s["horn"][0]; C1=CP+V((.72,-.62,.34)); C2=CP+V((.62,-.46,.27)); k=ss(f,116,153)
    s["cam"]=(P0+PV*(min(f,128)-1)).lerp(C1,k).lerp(C2,ss(f,153,193)); s["tgt"]=s["tgt"].lerp(hp,ss(f,112,128)).lerp(CP+V((-.015,-.01,.005)),ss(f,148,166)); s["lens"]=35+80*ss(f,132,160); s["foc"]=(hp+V((0,0,.02))-s["cam"]).length; s["fst"]=4.5+4*ss(f,140,160); s["cam"]=s["cam"]+shake(f,151,.012,10); s["vol"]=(.3,9.); p["horn_hot"]=1-.35*ss(f,160,193); s["HLT"]=.25 if f>146 else 2.
    g=min(1,max(0,(f-156)/37)); s["BE"]=(-.085+.15*g,0.,0.,0.)
    bp=beetle(*s["BE"])[0]; kb=ss(f,154,170); s["tgt"]=s["tgt"].lerp(bp.lerp(hp,.30),kb); s["foc"]=s["foc"]+((s["cam"]-bp).length-s["foc"])*kb; s["fst"]=s["fst"]+6*kb
    if 156<f<193: walk(s,f)
    return s
def s03(f):
    if f<240:
        g=193-90*ss(f,194,209); s=s02(g) if g>116 else s01(max(g,103)); s["p"]["cl_t"]=f/30; c,t=s["cam"],s["tgt"]
        if f>=209: s=base(f); s["HT"]=V((.2,-3.44,2.4)); s["HR"]=V((19,0,18))
        p=s["p"]; k=ss(f,203,217); p["soot"]=.42 if f>=209 else p["soot"]; s["HT"]=s["HT"].lerp(V((0,-3.15,5.05)),k); s["HR"]=s["HR"].lerp(V((4,0,0)),k); s["lid"]=(60-20*ss(f,212,225),50); s["jaw"]=11; s["HK"]=120*k; s["HRM"]=90*k; s["LB"]*=.4
        if f>=209: p["glow_chest"]=.95*(1-ss(f,213,220)); p["glow_neck"]=.35*(1-ss(f,211,217))
        C3=V((.75,-6.1,2.55)); kk=ss(f,197,212); s["cam"]=V(c).lerp(C3,kk).lerp(V((.02,-3.05,2.95)),ss(f,221,240)**1.4); s["tgt"]=V(t).lerp(V((0,-2.3,2.95)),ss(f,198,211)); s["lens"]=s["lens"]+(50-s["lens"])*kk; s["foc"]=(s["cam"]-V((0,-2.55,2.95))).length; s["fst"]=4.; s["vol"]=(.5,10)
        p["chest_open"]=ss(f,217,236); s["chips"]=(ss(f,213,221),ss(f,219,240)**1.3,212<f); s["cav"]=f>212; s["BE"]=(-.09,0.,0.,0.); return s
    s=base(f); p=s["p"]; s["set"]="IN"; s["lens"]=sp(f,[(240,50),(262,50),(286,70),(308,75)]); s["cam"]=sp(f,[(240,(0,-3.2,-4.4)),(250,(-.6,-15.2,-4.7)),(265,(.3,-14.6,-4.6)),(285,(.5,-9.6,1.3)),(308,(-.1,-9.0,1.6))]); s["tgt"]=sp(f,[(240,(0,0,-4.5)),(250,(0,.3,-4.9)),(265,(0,.3,-4.6)),(285,(0,.2,1.25)),(308,(0,.2,1.6))]); s["foc"]=(s["cam"]-V((0,.1,s["tgt"].z))).length; s["fst"]=.35
    a=.25+.75*ss(f,240,246); s["IN"]=dict(key=1500*a,fill=480*a,rim=420*a,top=560,fire=0,fuel=20+140*ss(f,253,262)); p["lvl_w"]=.86*kf(f,[(245,0),(255,1.06),(260,.98),(264,1)]); p["lvl_c"]=.86*kf(f,[(251,0),(261,1.06),(266,.98),(270,1)]); p["flow"]=(f-240)*.03; p["fill_tube"]=ss(f,264,282)*1.02; p["fill_seat"]=.35*ss(f,278,286)
    if f>=278:
        t=ss(f,278,292)**1.3; s["drops"]=[(V((sx*.17,.16,-1.0)).lerp(V((sx*.16,.12,1.75)),t)+V((sx*.62*sin(pi*t),-.30*sin(pi*t),0)),(.35+.65*ss(f,278,284))*(1-ss(f,293,295)),1+.25*sin(f*.9)*(1-t)) for sx in(-1,1)]
    if f>=292:
        u=f-292; p["flare_on"]=1.1*exp(-max(0,u-7)/14); p["flare_r"]=1.75*(1-exp(-u/2.6)); p["flare_t"]=u*.09; s["flare"]=True; s["spk"]=4.4*(1-exp(-u/6)); p["spark"]=exp(-u/8); s["IN"]["fire"]=260*exp(-u/9)*(.3+.7*min(1,u/2)); s["cam"]=s["cam"]+shake(f,293,.05,10); s["IN"]["key"]=1500-1000*ss(f,292,296)
    return s
HT4,HR4=V((0,-3.45,3.10)),V((6,0,14))
def s04(f):
    if f<333:
        s=base(f); p=s["p"]; s["set"]="IN"; t=ss(f,309,334); z=1.5+17.4*(t**1.15); p["climb"]=(z+.9+.6)/21.1; s["climbv"]=True; s["cam"]=V((.1+.8*sin(f*.14),-5.4+1.6*ss(f,309,325),z-.6)); s["tgt"]=V((.1,.2,z+1.1+1.0*t)); s["lens"]=75-45*ss(f,308,318); s["roll"]=7*sin((f-309)*.13); p["lvl_w"]=p["lvl_c"]=.86-.16*t; p["fill_tube"]=1.05; p["fill_seat"]=1.; p["flow"]=2+(f-309)*.16; p["sky_cam"]=1.2*ss(f,322,333); s["IN"]=dict(key=900,fill=420,rim=400,top=1300,fire=0,fuel=80); p["flare_on"]=.45*(1-ss(f,309,314)); p["flare_r"]=1.7; p["flare_t"]=1.5; s["flare"]=f<314; return s
    s=base(f); p=s["p"]; s["HT"]=HT4.copy(); s["HR"]=HR4.copy(); p["soot"]=.42; CM=V((1.42,-6.95,2.98)); s["HK"]=200; s["HRM"]=70; MO=HT4+V((.16,-.62,-.10))
    s["cam"]=sp(f,[(333,MO+V((.06,-1.12,-.02))),(336,MO+V((.22,-1.45,-.02))),(342,CM),(362,CM),(385,CM+V((-.05,.22,.02)))]); s["tgt"]=sp(f,[(333,MO+V((-.02,.3,-.05))),(337,MO),(342,HT4+V((.12,-.62,.02))),(362,HT4+V((.12,-.62,.02))),(385,HT4+V((.10,-.55,.04)))]); s["lens"]=sp(f,[(333,24),(342,52),(362,55),(385,60)]); s["foc"]=max(.2,(s["cam"]-(HT4+V((.25,-.75,.1)))).length); s["fst"]=3.2; s["vol"]=(.3,7)
    s["jaw"]=kf(f,[(333,-26),(339,-24),(342,15),(345,11),(364,12)]); s["HR"]=s["HR"]+V((kf(f,[(340,0),(343,6),(348,0),(358,-5),(364,-8)]),0,0)); s["lid"]=(kf(f,[(333,40),(344,40),(349,78)]),kf(f,[(333,42),(346,42),(351,72)])); p["pupil"]=kf(f,[(333,.35),(347,.35),(353,.02)]); b=ss(f,343,363); puls=.5+.5*sin((f-343)*.85); s["swN"]=.25+.75*b*(.75+.25*puls); s["swH"]=1.15*ss(f,347,363); p["glow_neck"]=.75*b; p["glow_head"]=.62*ss(f,350,364); p["glow_chest"]=.2*b
    if 349<f<365: s["HT"]=s["HT"]+wob(f,2.1,.014*b); n_=HT4+V((.30,-1.42,.28)); s["puf"]=(n_+V((.12,-.18,.14+.012*(f-349))),V((.20,.20,.34+.006*(f-349)))); p["pf_t"]=(f-349)*.09; p["pf_d"]=9.*ss(f,349,353)
    if f>=365:
        u=f-365; s["jaw"]=kf(f,[(365,12),(367,-30),(374,-12),(381,6)]); s["swN"]=.9*exp(-u/2.); s["swH"]=1.1*exp(-u/1.5); s["HT"]=HT4+V((0,.34,.12))*(ss(u,0,4)*(1-ss(u,6,15))); s["HR"]=HR4+V((-22*ss(u,0,3)*(1-ss(u,6,15)),0,0)); p["soot"]=1.; p["glow_head"]=.5*exp(-u/3); p["glow_neck"]=.4*exp(-u/4); s["blast"]=13+u*2.4 if u<9 else 34.6+(u-9)*4.2; s["bl_s"]=.0092; mc=HT4+V((.26,-1.02,-.06)); dv=V((-.10,-.93,.36)).normalized(); s["bl_q"]=dv; s["bl_loc"]=mc+dv*(190*.0092); p["bl_fl"]=1.; p["bl_g"]=2.4*exp(-max(0,u-4)/3.); p["bl_d"]=1.4*(1-ss(f,371,380)); s["LB"]=480*exp(-u/4.); s["LBp"]=mc+V((.3,-.6,.2)); s["cam"]=s["cam"]+shake(f,365,.07,12); s["lid"]=(kf(f,[(365,70),(367,-4),(373,-4),(376,62),(379,62),(380.5,-4),(382,60)]),kf(f,[(365,60),(367,-2),(373,-2),(376,55)])); p["pupil"]=.22
        if f>=371: s["puf"]=(HT4+V((.18,-1.55,.25+.02*(f-371))),V((.34,.30,.5+.01*(f-371)))); p["pf_t"]=u*.06; p["pf_d"]=3.2*(1-.5*ss(f,374,385))
    return s
def inner(f):
    s=base(f); p=s["p"]; s["set"]="IN"; p["grow"]=1.; p["lvl_w"]=p["lvl_c"]=.78; p["fill_tube"]=1.05; p["fill_seat"]=.86; p["flow"]=f*.02; s["fst"]=.35; return s
def s05(f):
    s=inner(f); p=s["p"]; k=ss(f,386,447); a=R(34-54*k); s["cam"]=V((10.2*sin(a),.5-10.2*cos(a),3.5-1.0*k)); s["tgt"]=V((0,.5,2.45)); s["lens"]=50+4*k; s["foc"]=9.9
    p["grow"]=kf(f,[(402,0),(414,.30),(418,.31),(429,.62),(433,.63),(443,1.)],"i"); u=f-443; s["cham"]=(1.+.045*exp(-u/2.5)*cos(u*1.5) if u>=0 else 1.,)*3; s["bdust"]=3.*(1-exp(-max(0,u)/7)) if u>=0 else 0; s["cam"]=s["cam"]+shake(f,443,.06,9); return s
def s06(f):
    s=inner(f); p=s["p"]; e5=s05(458); s["cam"]=sp(f,[(456,e5["cam"]),(466,(-1.0,-5.4,1.5)),(476,(-.6,-5.0,5.2)),(487,(-.2,-4.9,9.9)),(491,(.0,-4.9,10.1)),(506,(.4,-4.7,4.8)),(521,(.5,-4.5,.25)),(537,(.55,-4.55,.30))]); s["tgt"]=sp(f,[(456,(0,.5,2.45)),(466,(0,.3,2.5)),(476,(0,.3,7.0)),(487,(0,.3,12.2)),(491,(0,.3,12.0)),(506,(0,.3,6.8)),(521,(0,.25,1.05)),(537,(0,.25,1.0))]); s["lens"]=54-30*ss(f,457,467); s["roll"]=sp(f,[(459,0),(487,-5),(506,6),(521,0)]); s["vol"]=(2.2,12)
    if f>=466:
        u=f-466; p["fi_on"]=min(1,u/2+.4); p["fi_hi"]=2.6+kf(f,[(466,0),(486,15.)],"o"); p["fi_lo"]=kf(f,[(466,.75),(474,1.2),(487,6.4),(490,6.6),(505,3.6),(521,.60)],"s"); p["fi_fill"]=kf(f,[(466,.45),(472,.12),(490,.12),(521,.2)]); p["fi_t"]=kf(f,[(466,0),(487,3.4)],"o") if f<488 else 3.4-kf(f,[(488,0),(521,3.6)],"o"); s["IN"]=dict(key=1350-900*ss(f,466,470),fill=330,rim=340,top=560-300*ss(f,488,505),fire=170*min(1,(u+1)/2)*(.85+.15*sin(f*2.3)),fuel=45+60*ss(f,505,521)); p["heat"]=.20*ss(f,466,480); p["heat_throat"]=.5*ss(f,470,486); amp=.05+.14*ss(f,490,520); s["cam"]=s["cam"]+(wob(f,1.6,amp) if f<521 else V((0,0,0))); s["LFz"]=kf(f,[(466,2.4),(486,9.),(490,9.5),(521,1.9)])
    return s
def s07(f):
    s=s06(521); p=s["p"]; s["cam"]=sp(f,[(521,(.5,-4.5,.25)),(537,(.55,-4.55,.30)),(552,(1.5,-6.3,.35)),(594,(.2,-6.0,.02)),(614,(.12,-5.6,-.15)),(656,(0,-2.75,-.66)),(671,(0,-2.55,-.60))]); s["tgt"]=sp(f,[(521,(0,.25,1.05)),(537,(0,.25,1.0)),(552,(0,.2,.58)),(594,(0,.2,.54)),(614,(0,.2,.48)),(656,(0,.2,.33)),(671,(0,.2,.33))]); s["lens"]=sp(f,[(521,24),(537,24),(552,78),(594,86),(656,100)]); s["roll"]=0; s["foc"]=(s["cam"]-V((0,.02,.4))).length; s["fst"]=.22; s["flapv"]=f>=552; s["vol"]=(max(.8,-s["cam"].y-1.2),max(.8,-s["cam"].y-1.2)+5.); p["cl_t"]=f/30
    k7=ss(f,538,552); p["fi_gain"]=2.-1.05*k7; p["fi_fill"]=.2-.20*k7; p["heat"]=.2*(1-k7); s["IN"]=dict(key=420+700*k7,fill=330,rim=320,top=160,fire=150-95*k7,fuel=110); p["flow"]=521*.02
    if f<597:
        g=ss(f,554,575); s["flap"]=dict(seed=(1-g) if f<576 else 0,half=g)
        if f>=576: u=f-576; w=.5*exp(-u/7)*sin(u*1.25); s["flap"].update(waveA=max(0,w)*.6,waveB=max(0,-w)*.6,half=1-.6*abs(w))
        p["flap_glow"]=.75*ss(f,556,572)
    else:
        u=f-597; p["fi_t"]=p["fi_t"]-u*.045; p["fi_lo"]=kf(f,[(597,.60),(612,.42),(622,.34),(671,.36)]); p["fi_fill"]=.0+.22*ss(f,600,622); p["flow"]=521*.02+u*.03; q=kf(f,[(608,0),(622,.62),(632,.55),(645,.86),(650,.80),(656,1.0)]); bw=kf(f,[(608,0),(620,.9),(636,.5),(652,.75),(656,0),(660,.18),(664,0)]); wv=.28*sin(f*1.5)*ss(f,612,626)*(1-ss(f,650,656)); bb=min(.8,max(0,bw)); s["flap"]=dict(half=1-q,shut=q*(1-bb),bowed=bb*q,waveA=max(0,wv)*(1-q),waveB=max(0,-wv)*(1-q)); p["flap_glow"]=.75+.25*ss(f,612,640)-.75*ss(f,657,668); s["cam"]=s["cam"]+wob(f,1.4,.016*ss(f,612,622)*(1-ss(f,650,657)))+shake(f,656,.035,9); a=1-ss(f,657,668); s["IN"]=dict(key=1120*a+8,fill=330*a+8,rim=320*a,top=160*a,fire=(55+45*ss(f,612,625))*a*(.9+.1*sin(f*2.1)),fuel=110*a); p["fi_on"]=1-ss(f,657,667)
    return s
def s08(f):
    if f<736:
        s=base(f); p=s["p"]; s["set"]="EYE"; o=ss(f,672,684); p["sky"]=.22; s["lidH"]=(-34*o-2*sin(pi*ss(f,684,692)),25*o); p["pupil"]=kf(f,[(676,.95),(692,.42),(708,.40),(716,.06),(735,.05)]); p["eye_glow"]=kf(f,[(706,0),(716,.55),(722,.5),(735,1.)])*(.9+.1*sin(f*1.7)); p["eye_heat"]=.32*ss(f,712,735); p["fi_t"]=f*.07; s["EY"]=(420*(.25+.75*ss(f,671,680))*(1-.55*ss(f,708,730)),110,170*ss(f,708,726)); s["cam"]=sp(f,[(672,(.25,-9.4,.10)),(720,(.10,-8.9,.06)),(728,(.02,-6.0,.02)),(736,(0,-1.32,0))]); s["tgt"]=V((0,0,0)); s["lens"]=sp(f,[(672,100),(720,104),(736,60)]); s["foc"]=max(.3,-s["cam"].y-.97); s["fst"]=.5; return s
    s=inner(f); p=s["p"]; s["flapv"]=True; s["flap"]=dict(shut=1.); k=ss(f,736,795); s["cam"]=V((.25*sin(f*.05),-3.3-1.5*k**1.2,2.35))+wob(f,.9,.03+.05*ss(f,757,790)); s["tgt"]=V((0,.5,2.4)); s["lens"]=35-10*k; s["vol"]=(.8,8); h=kf(f,[(736,.30),(754,.42),(760,.72),(772,.85),(792,1.)]); p["heat"]=h; p["heat_throat"]=.55*h; p["heat_wall"]=.55*ss(f,768,790); p["heat_rib"]=.45*ss(f,772,792); p["bone_crack"]=ss(f,769,776); a=ss(f,736,742); s["IN"]=dict(key=90*a*(1-.4*h)+160*ss(f,775,792),fill=60*a,rim=160*a,top=50*a,fire=(9+16*h)*a,fuel=40); p["fi_gain"]=2.6; p["fi_on"]=.50+.12*sin(f*.9); p["fi_fill"]=-.22; p["fi_hi"]=12.; p["fi_lo"]=.8; p["fi_t"]=f*.05; s["cham"]=(1-.07*k,1-.07*k,1-.04*k); return s
PH=[0.]
for q in range(796,944): PH.append(PH[-1]+(0 if q<806 else(1/20 if q<826 else 1/(15-12.2*ss(q,826,868)))))
def s09(f):
    s=inner(f); p=s["p"]; e8=s08(795); k=ss(f,792,811); s["cam"]=e8["cam"].lerp(V((.0,-21.,.35)),k).lerp(V((0,-21.,-.55)),ss(f,811,930)); s["tgt"]=V((0,.5,2.4)).lerp(V((0,.3,.35)),k).lerp(V((0,.3,-.55)),ss(f,811,930)); s["lens"]=25+45*k-21*ss(f,813,925); s["flapv"]=True; s["vol"]=(17.,24.) if f>806 else(max(.8,-s["cam"].y-2.5),-s["cam"].y+4)
    ph=PH[f-796]; c=ph%1 if f>=806 else .99; hum=ss(f,858,876); bang=exp(-c*7.) if f>=806 else 0; shut=1-ss(c,.42,.58)*(1-ss(c,.90,1.0)); seat=.86+.50*ss(c,.55,.85)*(1-ss(c,.93,1.)); wv=1 if f%2 else -1
    s["flap"]=dict(shut=shut*(1-hum)+.35*hum,half=(1-shut)*(1-hum),waveA=hum*(.32 if wv>0 else 0),waveB=hum*(.32 if wv<0 else 0),bowed=.25*bang*(1-hum)); p["fi_on"]=.02+(.98*bang+.10)*(1-hum)+hum*(.74+.05*sin(f*1.9)); p["fi_fill"]=.30*bang*(1-hum)+.04*hum; p["fi_lo"]=.75; p["fi_hi"]=2.6+kf(c,[(0,1.5),(.5,17)],"o")*(1-hum)+17*hum; p["fi_t"]=(f-796)*.06+ph*.5; p["fill_seat"]=seat*(1-hum)+1.0*hum; fl=ss(f,880,900)
    cool=ss(f,884,926); p["heat"]=(.95-.12*ss(f,810,880))*(1-cool)+.10*cool+.12*bang*(1-hum); p["heat_throat"]=.5*(1-cool)+.18*cool; p["heat_wall"]=.50*(1-ss(f,800,830)*.5)*(1-cool); p["heat_rib"]=.40*(1-cool)*(1-.5*ss(f,800,830)); p["bone_crack"]=1-ss(f,890,925); p["flow"]=f*.02+ph*.22+sum(ss(q,880,900)*.10 for q in range(880,int(f)+1)); p["lvl_w"]=p["lvl_c"]=.78-.16*ss(f,826,940); p["river"]=1.02*ss(f,878,902); p["river_t"]=(f-878)*.075
    a=ss(f,796,812); s["IN"]=dict(key=205+960*a,fill=60+330*a,rim=160+200*a,top=50+400*a,fire=25*(1-a)+(6+90*(bang*(1-hum)+.45*hum))*a,fuel=40+50*a+170*fl); s["cham"]=(.93+.07*a,.93+.07*a,.96+.04*a); s["cam"]=s["cam"]+V((0,0,.04*bang*(1-hum)))*(.6 if f>=806 else 0); return s
def s10(f):
    s=base(f); p=s["p"]; s["wide"]=True; up=ss(f,971,977); HA,RA=V((0,-3.5,4.35)),V((6,0,0)); HB,RB=V((0,-2.75,5.0)),V((-22,0,0)); HC,RC=V((0,-2.35,5.72)),V((-80,0,0)); i=ss(f,944,968); s["HT"]=HA.lerp(HB,i).lerp(HC,up); s["HR"]=RA.lerp(RB,i).lerp(RC,up); s["jaw"]=kf(f,[(944,8),(962,-9),(970,-6),(975,10),(978,-26)]); s["swN"]=kf(f,[(944,0),(968,.75),(976,.9),(982,.25)]); s["lid"]=(kf(f,[(944,40),(966,16),(976,22)]),38.); p["glow_chest"]=kf(f,[(944,.15),(970,.55),(977,.8)]); p["glow_neck"]=kf(f,[(962,0),(976,.65)])*(.9+.1*sin(f*1.8)); s["DR"]=V((-5*i-4*up,0,0)); p["soot"]=.30; s["HK"]=300*(1-ss(f,977,980)); s["HRM"]=45
    s["cam"]=sp(f,[(944,(2.1,-10.6,.95)),(976,(2.3,-11.6,.95)),(1009,(3.3,-19.5,1.4)),(1027,(3.35,-19.9,1.45))]); s["tgt"]=sp(f,[(944,(0,-2.2,4.5)),(976,(0,-2.2,5.6)),(1005,(0,-2,14.3)),(1027,(0,-2,14.8))]); s["lens"]=sp(f,[(944,30),(976,28),(1009,24)]); s["vol"]=(2,60)
    p["wisp"]=ss(f,945,952)*(1-ss(f,970,976)); p["wisp_t"]=((f-944)/30)**1.7*1.5
    if f>=977:
        u=f-977; m=fwd([R(x) for x in s["HR"]]); mp=s["HT"]+m@V((0,-1.02,-.20)); p["fl_on"]=1.; p["fl_len"]=3+kf(f,[(977,0),(1009,56)],"o")+(f-1009)*1.2*(f>1009); p["fl_t"]=u*.11; s["FLM"]=(mp,s["cam"]); s["FL"]=min(1,(u+1)/3)*(.92+.08*sin(f*2.2)); s["cam"]=s["cam"]+wob(f,1.5,.03*exp(-u/14)+.008); p["hole"]=15.*(1-exp(-(f-1004)/6.5)) if f>1004 else 0; p["hole_glow"]=ss(f,998,1008); p["shaft"]=ss(f,1008,1024); p["sunrise"]=.65*ss(f,1005,1025); s["sun"]=2.6+2.6*ss(f,1005,1025); p["sky"]=.46-.10*ss(f,977,981)+.30*ss(f,1006,1024)
    return s
EP=beetle(.026,0)[0]+uT*.004
_p,_q=beetle(0,0); BC=_p+_q@V((0,-.68*K['BS'],.30*K['BS']))
def s11(f):
    s=base(f); p=s["p"]; e=s10(1027); s["wide"]=f<1042; k=ss(f,1030,1062); s["HT"]=e["HT"].lerp(V((0,-3.2,4.7)),k); s["HR"]=e["HR"].lerp(V((4,0,0)),k); s["jaw"]=-26+36*ss(f,1030,1040); s["DR"]=e["DR"]*(1-k); p["soot"]=.30
    for q in("hole","hole_glow","sunrise"): p[q]=e["p"][q]
    p["shaft"]=e["p"]["shaft"]*(1-ss(f,1030,1042)); s["sun"]=e["sun"]; p["sky"]=e["p"]["sky"]
    if f<1034: p["fl_on"]=1-ss(f,1027,1033); p["fl_len"]=e["p"]["fl_len"]+30; p["fl_t"]=(f-977)*.11; s["FLM"]=e["FLM"]; s["FL"]=e["FL"]*p["fl_on"]
    zz=sp(f,[(1028,15.5),(1040,9.2),(1050,2.4),(1057,.80),(1064,EP.z)]); u=f-1064; ep=V((1.9,-5.8,0)).lerp(V((EP.x,EP.y,0)),ss(f,1030,1060)); ep.z=zz+(.022*abs(sin(u*.55))*exp(-u/5.) if u>0 else 0); ep+=V((.10*sin(f*.33),.08*cos(f*.27),0))*(1-ss(f,1050,1062)); s["emb"]=ep; s["ems"]=kf(f,[(1028,7.),(1040,4.),(1050,2.2),(1060,.8)]); p["ember"]=1-.45*ss(f,1070,1119); s["LEM"]=.05*(1-ss(f,1066,1072)*.35)*(.85+.15*sin(f*1.9)) if f>1050 else .8
    M1=CP+V((.36,-.12,.055)); M2=CP+V((.54,-.34,.15)); M3=CP+V((.36,-.06,.090)); off=sp(f,[(1028,(1.6,-2.9,-.5)),(1040,(.9,-1.5,.25)),(1050,(.60,-.62,.42)),(1057,(.45,-.35,.22)),(1064,M1-EP)]); bc=BC.copy()
    s["cam"]=e["cam"].lerp(ep+off,ss(f,1027,1034)) if f<1064 else sp(f,[(1064,M1),(1072,M1),(1088,M2),(1094,M2),(1106,M3),(1119,M3)]); s["tgt"]=e["tgt"].lerp(ep,ss(f,1026,1032)).lerp(bc+V((0,-.006,0)),ss(f,1054,1066)); s["lens"]=24+76*ss(f,1034,1062); s["foc"]=(s["cam"]-ep.lerp(bc,ss(f,1054,1066))).length; s["fst"]=2.8+8*ss(f,1046,1064); s["BE"]=(0.,0.,0.,0.); s["BEt"]=1.5*sin(f*.35); p["beetle_xray"]=ss(f,1091,1099)*(1-ss(f,1113,1120)); p["beetle_glow"]=.6*p["beetle_xray"]; s["vol"]=(.2,20); return s
def s12(f):
    s=base(f); p=s["p"]; e=s11(1119); C0=e["cam"]; bc=BC.copy(); p["sunrise"]=.65*(1-ss(f,1124,1160)); p["hole"]=15; s["sun"]=5.2-2.6*ss(f,1122,1146); p["sky"]=.68-.20*ss(f,1124,1146); p["soot"]=.30; C1=CP+V((.40,-.02,-.018)); EYT=CP+V((-.78,.01,.079)); R1=V((4,0,40)); H1=EYT-fwd([R(x) for x in R1])@V((.19,-.79,.14)); s["HK"]=0; s["HRM"]=0; s["HFILL"]=ss(f,1124,1148); kk=ss(f,1120,1146); s["HT"]=e["HT"].lerp(V((-.9,-3.3,2.6)),ss(f,1119,1136)).lerp(H1,ss(f,1126,1150)); s["HR"]=e["HR"].lerp(R1,kk); s["jaw"]=11.; s["lid"]=(kf(f,[(1120,40),(1148,46),(1153,46),(1155,-4),(1158,50),(1176,50),(1178,-4)]),kf(f,[(1120,42),(1176,42),(1178,0)])); p["pupil"]=kf(f,[(1120,.2),(1150,.75),(1170,.85)])
    s["cam"]=C0.lerp(C1,ss(f,1119,1136)); s["tgt"]=bc.lerp(CP+V((0,0,.031)),ss(f,1119,1136)); s["lens"]=100.; s["foc"]=(s["cam"]-bc).length; s["fst"]=11.; yaw=90*ss(f,1134,1150)-8*sin(pi*ss(f,1150,1165)); s["BE"]=(0.,yaw,0.,0.); s["vol"]=(.15,2.6)
    if 1134<f<1152: walk(s,f)
    an=ss(f,1166,1173); s["BEt"]=-9*an+14*(ss(f,1174,1176)-ss(f,1178,1184)); s["emb"]=e["emb"]+V((.01,-.10,-.16))*ss(f,1121,1133)**1.5 if f<1133 else None; s["ems"]=.8; p["ember"]=.55*(1-ss(f,1125,1160)); s["LEM"]=.03*p["ember"]
    if f>=1175:
        u=f-1175; L=.10+.62*(1-exp(-u/5.)); d=V((-1,.05,.30)).normalized(); a0=CP+V((-.045,0,.035)); w=.05+.30*(1-exp(-u/7.)); s["stm"]=(a0+d*L*.80,V((w,w,L)),d); p["st_t"]=u*.16; p["st_d"]=16.*min(1,(u+1)/2); p["st_e"]=.9; s["cam"]=s["cam"]+shake(f,1175,.004,9); s["HT"]=s["HT"]+V((-.55,-.1,.55))*ss(f,1177,1183); s["HR"]=s["HR"]+V((-30,0,0))*ss(f,1177,1183)
    if f>=1185:
        o=s01(1); s=base(f); s["cam"]=P0+PV*(f-1191)      # same straight line, same speed, arriving exactly on frame 1
        for q in("tgt","lens","foc","fst","vol","HT","HR","jaw","lid","HK","HRM"): s[q]=o[q]
        s["p"].update({q:o["p"][q] for q in o["p"]}); s["p"]["cl_t"]=1/30-(1191-f)/30
    return s
CUTS=[240,333,386,672,736,944,1185]      # first frame of each new set-up (hidden joins except 944)
def state(f): return s01(f) if f<116 else s02(f) if f<194 else s03(f) if f<309 else s04(f) if f<386 else s05(f) if f<457 else s06(f) if f<522 else s07(f) if f<672 else s08(f) if f<796 else s09(f) if f<944 else s10(f) if f<1028 else s11(f) if f<1120 else s12(f)
# ---------------------------------------------------------------- bake
LIGHTS=dict(key="IN_key",fill="IN_fill",rim="IN_rim",top="IN_top",fire="IN_fire",fuel="IN_fuel"); DRO=O["Sketchfab_model"]; DRO.rotation_mode="XYZ"; DR0=DRO.rotation_euler.copy()
def channels(f,s):
    """(datablock, data path, values)"""
    out=[]; a=lambda i,p,v: out.append((i,p,tuple(v) if hasattr(v,"__len__") else(v,))); off=V((IX if s["set"]=="IN" else EX if s["set"]=="EYE" else 0,0,0))
    if s["set"]=="IN": s["p"]["sky"]=.09; s["p"]["sky_cam"]=s["p"]["sky_cam"] if s["p"]["sky_cam"]>.3 else -.09
    a(RIG,"location",V(s["cam"])+off); a(RIG,"rotation_quaternion",aim(s["cam"],s["tgt"],s["roll"])); a(cd,"lens",s["lens"]); a(cd,"dof.focus_distance",s["foc"] or 6.); a(cd,"dof.aperture_fstop",s["fst"] if s["foc"] else 64.)
    a(HT,"location",s["HT"]); a(HT,"rotation_euler",[R(x) for x in s["HR"]]); a(A,f'pose.bones["{JAW.name}"].rotation_euler',(R(s["jaw"]),0,0)); a(DRO,"rotation_euler",(DR0[0]+R(s["DR"][0]),DR0[1],DR0[2]))
    for S_ in "LR": a(O["LID_UP_"+S_],"rotation_euler",(R(-s["lid"][0]),0,0)); a(O["LID_LO_"+S_],"rotation_euler",(R(-s["lid"][1]),0,0))
    KS=body.data.shape_keys; a(KS,'key_blocks["SW_NECK"].value',s["swN"]); a(KS,'key_blocks["SW_HEAD"].value',s["swH"])
    for k,v in s["p"].items(): a(sc,f'["{k}"]',float(v))
    p,q=beetle(*s["BE"]); a(BE,"location",p); a(BE,"rotation_quaternion",q@Q((1,0,0),R(s["BEt"])))
    for i,v in enumerate(s["BLEG"]): a(O[f"BLEG{i+1}"],"rotation_euler",(0,0,R(v)))
    hp,hq=s["horn"] or(V((0,0,-50)),Q()); a(O["HORN"],"location",hp); a(O["HORN"],"rotation_quaternion",hq); a(O["HORN_light"].data,"energy",s["HLT"])
    a(O["FX_BLAST"],"location",s["bl_loc"] if s["blast"] is not None else V((0,0,-80))); a(O["FX_BLAST"],"scale",(s["bl_s"],)*3); O["FX_BLAST"].rotation_mode="QUATERNION"; a(O["FX_BLAST"],"rotation_quaternion",s["bl_q"].to_track_quat("Z","Y") if s["bl_q"].z<.99 else Q()); a(O["HEAD_key"].data,"energy",s["HK"]+60*s.get("HFILL",0)); a(O["HEAD_rim"].data,"energy",s["HRM"]); a(O["BLAST_light"],"location",s["LBp"]); a(O["BLAST_light"].data,"energy",s["LB"])
    pp=s["puf"] or(V((0,0,-60)),V((.1,.1,.1))); a(O["FX_PUFF"],"location",pp[0]); a(O["FX_PUFF"],"scale",pp[1]); st=s["stm"] or(V((0,0,-70)),V((.1,.1,.1)),V((0,0,1))); a(O["FX_STEAM"],"location",st[0]); a(O["FX_STEAM"],"scale",st[1]); a(O["FX_STEAM"],"rotation_quaternion",st[2].to_track_quat('Z','Y'))
    a(O["EMBER"],"scale",(s["ems"],)*3); a(O["EMBER"],"location",s["emb"] if s["emb"] is not None else V((0,0,-40))); a(O["EMBER_light"].data,"energy",s["LEM"]); a(O["SUN"].data,"energy",s["sun"])
    for k,n in LIGHTS.items(): a(O[n].data,"energy",s["IN"][k])
    a(O["IN_fire"],"location",(0,.1,s.get("LFz",2.4))); a(O["EYE_key"].data,"energy",s["EY"][0]); a(O["EYE_rim"].data,"energy",s["EY"][1]); a(O["EYE_fire"].data,"energy",s["EY"][2])
    FKS=O["FLAP"].data.shape_keys
    for k in("shut","half","bowed","open","seed","waveA","waveB"): a(FKS,f'key_blocks["{k}"].value',float(s["flap"].get(k,0)))
    a(O["IN_Chamber"],"scale",s["cham"]); dr=s["drops"] or[(V((0,0,-30)),.01,1)]*2
    for n,(p,r_,z) in zip(("DROP_W","DROP_C"),dr): w=max(.001,r_/math.sqrt(z)); a(O[n],"location",p); a(O[n],"scale",(w,w,max(.001,r_*z)))
    a(O["SPARKS_IN"].data.shape_keys,'key_blocks["go"].value',s["spk"]); a(O["BONEDUST"].data.shape_keys,'key_blocks["go"].value',s["bdust"]); a(O["HLID_UP"],"rotation_euler",(R(s["lidH"][0]),0,0)); a(O["HLID_LO"],"rotation_euler",(R(s["lidH"][1]),0,0)); CK=O["CHIPS"].data.shape_keys; a(CK,'key_blocks["lift"].value',s["chips"][0]); a(CK,'key_blocks["fly"].value',s["chips"][1])
    if s["FLM"]: mp,cp=s["FLM"]; fq=Q((0,0,1),math.atan2(cp[0]-mp[0],-(cp[1]-mp[1])))
    else: mp,fq=V((0,0,-200)),Q()
    a(O["FX_FLAME"],"location",mp); a(O["FX_FLAME"],"rotation_quaternion",fq)
    for k in range(4): l=O[f"FLAME_light{k}"]; a(l,"location",V(mp)+V((0,-.7,1.2+k*7))); a(l.data,"energy",(1500,3200,4800,6500)[k]*s["FL"])
    return out
def vis(s):
    h=dict(FX_BLAST=s["blast"] is None,FX_PUFF=s["puf"] is None,FX_STEAM=s["stm"] is None,HORN=s["horn"] is None,EMBER=s["emb"] is None,FX_INNERFIRE=s["p"]["fi_on"]<.03,RIVER_W=s["p"]["river"]<.01,RIVER_C=s["p"]["river"]<.01,FX_FLARE=not s["flare"],CLIMB_W=not s["climbv"],CLIMB_C=not s["climbv"],DROP_W=s["drops"] is None,DROP_C=s["drops"] is None,SPARKS_IN=s["p"]["spark"]<.02,BONEDUST=s["bdust"]<=0,FLAP=not s["flapv"],CHIPS=not s["chips"][2],CHEST_CAV=not s["cav"],FX_FLAME=s["FLM"] is None,FX_SHAFT=s["p"]["shaft"]<.01,FX_WISPS=s["p"]["wisp"]<.01,IN_Chamber=s["p"]["grow"]<=0)
    hd=s["p"]["headless"]>.5
    for n in("Object_179","Object_181","Object_183","Object_185","TONGUE","LID_UP_L","LID_UP_R","LID_LO_L","LID_LO_R"): h[n]=hd
    h["B_INNER*"]=s["p"]["beetle_xray"]<.02; return dict(set=s["set"],wide=s["wide"],hide=[k for k,v in h.items() if v],vol=list(s["vol"]),blast=s["blast"],foc=s["foc"]>0)
if "--bake" in sys.argv:
    from bpy_extras import anim_utils
    t0=time.time(); F=list(range(1,1192)); rows={}; info={}
    for f in F:
        s=state(f); info[f]=vis(s)
        for i,p,v in channels(f,s):
            if p=="rotation_quaternion":
                pq=rows.get((i,p))
                if pq and sum(x*y for x,y in zip(pq[-1],v))<0: v=tuple(-x for x in v)
            rows.setdefault((i,p),[]).append(v)
    json.dump(info,open(ROOT+"dragon/scripts/frames.json","w")); cut={c-2 for c in CUTS}      # last frame before a join is held, so motion blur never smears across it
    nk=0
    for (i,p),vals in rows.items():
        a=np.array(vals,float); const=np.ptp(a,axis=0).max()<1e-9
        if p.startswith('["'): i[p[2:-2]]=float(a[0,0])
        else:
            tgt,attr=(i,p) if "." not in p else(i.path_resolve(p.rsplit(".",1)[0]),p.rsplit(".",1)[1]); setattr(tgt,attr,a[0] if a.shape[1]>1 else float(a[0,0]))
        if const: continue
        i.keyframe_insert(p,frame=1); ad=i.animation_data; cb=anim_utils.action_get_channelbag_for_slot(ad.action,ad.action_slot)
        for j in range(a.shape[1]):
            fc=next(c for c in cb.fcurves if c.data_path==p and c.array_index==j); fc.keyframe_points.add(len(F)-1); co=np.empty(2*len(F)); co[0::2]=F; co[1::2]=a[:,j]; fc.keyframe_points.foreach_set("co",co)
            for k,kp in enumerate(fc.keyframe_points): kp.interpolation="CONSTANT" if k in cut else "LINEAR"
            fc.update(); nk+=1
    for n,a_ in dict(S01=1,S02=129,S03=194,S04=309,S05=386,S06=459,S07A=538,S07B=595,S08A=672,S08B=736,S09=796,S10=944,S11=1028,S12=1120).items(): sc.timeline_markers.new(n,frame=a_)
    try: se=sc.sequence_editor or sc.sequence_editor_create(); se.strips.new_sound("AUDIO_SYNC",ROOT+"dragon/dragon_vo_v2_LOCKED.wav",1,1)
    except Exception as x: print("audio strip",x)
    cd.dof.use_dof=True; sc.frame_set(1); bpy.ops.wm.save_as_mainfile(filepath=ROOT+"dragon/dragon.blend"); print("BAKED",nk,"curves",round(time.time()-t0),"s")
