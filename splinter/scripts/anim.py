# the whole reel: frame f (1..1078) -> one or two views (sets) with their own camera. Joins are blended in post (blend()).
NFR=1078
def lights(k=2.8,kc=(1,.95,.88),fi=.6,ri=1.5,kd=(-.6,-.75,.75),fd=(.8,-.7,.2),rd=(.5,.8,.45),rc=(.85,.93,1)): sun("KEY",kd,k,kc,10); sun("FILL",fd,fi,(.75,.88,1),30,False); sun("RIM",rd,ri,rc,10,False)
def path(f,ks,foc=None,fst=4.,sh=V((0,0,0)),roll=0):
    """ks: (frame, position, target, lens)"""
    v=spline(f,[(k[0],(*k[1],*k[2],k[3])) for k in ks]); p,t=V(v[:3])+sh,V(v[3:6])+sh*.6; d=(p-(V(foc) if foc is not None else t)).length; cam(p,t,float(v[6]),d,fst,roll); return p,t
# ---- A: hand scale (cm)
E1=(0,-3.,42.)
KA=[(1,(-13.0,-8.6,3.5),(-.1,.25,1.55),56),(33,(-10.8,-8.2,2.9),(0,-.9,1.35),58),(43,(-10.6,-8.6,3.0),(0,-1.0,1.6),58),(66,(-2.6,-18.,46.6),(0,-2.9,41.7),80),(86,(-1.5,-16.6,45.8),(0,-3.0,41.75),85),(104,(0,-6.3,42.46),(0,-3.,41.81),85),(129,(0,-6.,42.3),(0,-3.,41.8),85)]
def view_a(f):
    show("01_Hand_Wood"); lights(); world(BLUE,.42,(.85,.92,1.)); g=f
    if f>1000: g=f-1078+1
    frame_a(g); sh=shake(g,41,.16,9)+shake(g,34,.05,6)
    if f>1000:                                                # loop: out of the grain, back to frame 1 exactly
        p1,t1=V(KA[0][1]),V(KA[0][2]); g0=V((-2.2,-4.6,.1)); t=ss(f,1055,1078); p0=g0+V((-1.2,-1.0,2.2)); p=p0.lerp(p1,t); tt=g0.lerp(t1,t); cam(p,tt,lerp(85,KA[0][3],t),(p-g0.lerp(V((0,-1.2,1.0)),t)).length,lerp(7.,FSA,t)); return
    foc=V((0,-1.2,1.0)).lerp(V(E1),ss(g,42,62)); path(g,KA,foc,FSA,sh)
FSA=5.
# ---- B: finger cutaway (mm). Same camera as A during the join: P_B=(P_A-E1)*10
a2b=lambda p:tuple((np.array(p)-np.array(E1))*10)
_v=tubes[0][1].reshape(-1,12,3).mean(1); VT=_v[int(len(_v)*.80)]; print('vessel target',VT)
KB=[(66,a2b(KA[3][1]),a2b(KA[3][2]),80),(86,a2b(KA[4][1]),a2b(KA[4][2]),85),(104,(0,-33,4.6),(0,0,-1.9),85),(129,(0,-30,3.0),(0,0,-2.0),85),(140,(-.2,-27,1.6),(0,0,-1.7),80),(168,(-.5,-14.2,-4.3),(.1,0,-3.75),54),(180,(-.5,-14.2,-4.3),(.1,0,-3.75),50),(186,(-.6,-13,-4.2),(-.2,0,-3.8),50),(197,(VT[0]-.1,-1.15,VT[2]),(VT[0],0,VT[2]),50)]
KB2=[(698,(.25,-5.2,-3.9),(.25,0,-3.9),50),(706,(.2,-8.,-3.8),(.2,0,-3.8),50),(726,(.0,-17.2,-3.2),(.1,0,-2.6),50),(744,(0,-17.8,-3.),(0,0,-2.35),50),(771,(0,-18,-1.8),(0,0,-1.5),50),(792,(.3,-22,-4.4),(0,0,-1.25),52),(805,(.4,-20.5,-5.4),(0,0,-.75),60),(819,(.4,-20.3,-5.5),(0,0,-.7),61),(832,(.3,-19.5,-5.6),(0,0,.0),76),(853,(.3,-19.3,-5.5),(0,0,.15),78),(862,(.2,-20.5,-4.6),(0,0,.5),78),(886,(0,-25,-1.0),(0,0,1.0),80),(900,(0,-29,5.),(0,0,1.4),80),(912,(1.5,-33,23),(0,0,2.2),68),(924,(2.6,-26,24),(.1,-1.0,.4),52),(946,(2.8,-27,23),(.1,-1.6,.2),52),(954,(1.,-43,10),(.2,-8,-6.),50),(962,(0,-46,-40),(0,0,-46),50),(972,(0,-46,-80),(0,0,-84),50)]
PK=[(690,-4.05,.70,0.),(706,-4.0,.75,0.),(726,-3.75,.98,0.),(744,-3.45,1.18,.04),(755,-3.25,1.36,.50),(763,-3.15,1.44,.78),(790,-2.75,1.60,.95),(806,-2.25,1.84,1.35),(819,-2.2,1.88,1.42),(831,-1.9,2.10,1.80),(853,-1.86,2.16,1.92),(862,-1.86,2.10,2.35),(885,-1.9,2.0,2.9),(898,-1.95,1.9,3.6)]
def state_b(f):
    if f<600:
        g=.20*(1-ss(f,132,160)); return dict(c=(.3,0,-4.4),R=0.,gap=g,gd=1.45,gl=.55)
    v=spline(f,[(k[0],k[1:]) for k in PK]); dr=ss(f,900,924); R_=lerp(v[1],.95,dr); th=ss(f,786,800)*.45+ss(f,812,828)*.55; op=ss(f,853,860); gap=op*(.42+.5*ss(f,860,898))*(1-.55*ss(f,908,926)); return dict(c=(.12,0,lerp(v[0],-2.3,dr)),R=R_*(1+.012*sin(f*.22)),gap=gap,gd=2.3,gl=1.9,thin=th*(1-.6*op)+1e-3,lift=v[2],neck=.22*op*(1-dr))
def view_b(f):
    show("02_Finger_Cutaway","06_FX"); dark=ss(f,134,172)*(f<600); lights(lerp(2.8,1.9,dark),(1,lerp(.95,.80,dark),lerp(.88,.70,dark)),.6,1.5); world(BLUE,lerp(.42,.30,dark),(1,.9,.9) if dark>.5 else (.85,.92,1.)); DROP.hide_render=True
    S_=state_b(f); P("wound",1-.75*ss(f,140,165)*(f<600) if f<600 else .5); P("infl",.95*ss(f,168,186) if f<600 else 1-.3*ss(f,905,940)); P("pulse_on",float(174<=f<=200)); P("pulse",max(0,(f-175)*.62)); P("daylight",ss(f,786,832)*(1-ss(f,858,880)) if f>600 else 0)
    front=34*(ss(f,92,107)**1.2) if f<600 else 34*(1-ss(f,901,919)); apply_b(S_,f,front)
    # splinter
    tip=SP_TIP.copy(); dr=SP_DIR.copy()
    if f>600:
        tip+=V((0,0,S_["lift"])); kick=.12*exp(-max(0,f-755)/5.)*sin((f-755)*.9) if f>=755 else 0; tip.z+=kick; dr=(dr+V((.02*sin(f*.15),0,0))).normalized()
        if f>=896:                                           # rides up on the fluid, slides out, tips over on "dead"
            z=float(np.interp(f,[896,900,904,908,912,915],[-1.15,-.55,.35,1.25,1.75,1.8])); z=lerp(SP_TIP.z+S_["lift"],z,ss(f,896,901)); t=ss(f,913,922)**1.5; bo=.10*sin(pi*min(1,max(0,(f-922)/6.)))*(f>922); tip=V((lerp(.25,-1.5,t),lerp(-.18,-1.1,t),z+lerp(0,-.72,t))); dr=V((-.10,0,1)).lerp(V((.93,-.36,.10+bo)),t).normalized()
    spl(tip,dr)
    h=1.05*ss(f,858,900)*(f>600); w_=.55+1.35*ss(f,870,905)+1.0*ss(f,900,930); global PUDB
    if f>600:
        sp=np.stack([GX,GY,SURF.reshape(GX.shape)],-1).reshape(-1,3); PUDB=deform(sp,dict(S_,gap=0),0.)[:,2]-SURF; puddle(h*(1-.35*ss(f,905,930)),w_,w_*1.15,0,-.5*ss(f,912,930),f,lerp(-.12,-7.,ss(f,914,924)))
    else: PUD.hide_render=True
    tweez(f)
    if 940<=f<=975:                                          # one drop leaves the fingertip
        t=max(0,(f-949)/30.); DROP.hide_render=False; s=.9*ss(f,940,950); DROP.scale=(s,s,s*(1+.35*min(1,t*3))); DROP.location=(0,-17.5,-4.5-340*t*t*.5-6*t)
    sh=shake(f,755,.10,8)+shake(f,176,.16,12)+shake(f,857,.10,9)
    if f<600: foc=V((0,0,0)).lerp(V((.1,-.2,-2.8)),ss(f,95,108)); path(f,KB,foc,lerp(FSA,9.,ss(f,86,106)) if f<150 else 11.,sh)
    else: path(f,KB2,V((0,-.2,-2)).lerp(V((0,-.3,1.4)),ss(f,890,910)),12.,sh)
# ---- C: cells
KC=[(188,(-47.6,-1.2,8.0),(-51.,-.2,7.9),50),(199,(-44.0,-4.2,8.0),(-51.,0.,7.6),42),(211,(-43.5,-7.4,7.2),(-50,0.,6.4),35),(220,(-46.5,-8.6,5.6),(-38,-1.,4.6),33),(236,(-41.5,-6.8,4.9),(-20,-.4,5.0),35),(250,(-30.6,-3.6,5.0),(-19,-.4,3.9),35),(269,(-29.6,-3.0,4.7),(-19,-.3,3.6),35),(285,(-33.5,-6.0,2.6),(-19,-.5,5.5),27),(296,(-35.5,-8.0,1.55),(-18,-.5,9),20),(328,(-35.8,-8.6,1.5),(-11,-.5,21.5),18),(351,(-35.2,-8.8,1.6),(-11,-.5,23),18),(368,(-33.5,-17.5,4.0),(-19.5,-5,4.5),28),(389,(-31.5,-15.5,5.0),(-19.5,-4,4.2),35),(420,(-31.8,7.5,5.0),(-19.5,5.5,4.4),35),(436,(-32.,9.5,5.1),(-18.,3.5,5.2),45),(468,(-32.2,9.2,5.1),(-18.,3.5,5.3),50),(486,(-34.,-14.,7.5),(-14,-28,8.5),50),(500,(-19.,-17.,9.5),(-8,-55,11.5),42),(535,(-14.5,-21.5,9.2),(-7.5,-55,11.0),47),(556,(-37.,-31.,9.5),(-27,-9,7.5),58),(590,(-74,-32,20),(-38,-3,9),38),(608,(-79,-31,23),(-40,-3.5,7),35),(617,(-78.5,-30.5,22.6),(-40,-3.5,6.8),35),(660,(-66.5,-17.,15.8),(-44,-4,6.6),48),(676,(-66.5,-17.,15.8),(-44,-4,6.6),48),(690,(-66.5,-17.,15.8),(-44,-4,6.6),48),(700,(-61,-13,12.6),(-44,-4,5.6),50),(710,(-53,-8,9.2),(-44,-4,4.6),50)]
def view_c(f):
    show("03_Cells"); frame_c(f); d=ss(f,545,650); g=ss(f,677,690); lights(lerp(2.05,1.75,d)+1.1*g,(1,.92,.85),.45,lerp(.65,.6,d)+1.0*g,(-.75,-.45,.65),(-.4,.8,.2),(.7,-.5,.5)); path(f,KC,None,14. if f<296 or f>360 else 22.,shake(f,411,.45,14)+shake(f,252,.10,8))
# ---- D: ten years
KD=[(958,(0,-38,40),(0,0,39),50),(966,(0,-38,14),(0,0,11.5),50),(984,(-1.5,-31,-13.2),(.2,0,-13.8),50),(1004,(-7.,-28.5,-12.6),(.2,0,-14.2),52),(1030,(7.0,-27.,-12.8),(.2,0,-14.4),60),(1044,(8.2,-22.5,-13.2),(.25,0,-14.4),70),(1062,(.75,-2.6,-13.75),(.45,-.6,-13.9),85),(1068,(.7,-2.2,-13.8),(.45,-.6,-13.9),85)]
def view_d(f):
    show("04_Old_Splinter","06_FX"); world(BLUE,.30,(1,.9,.88)); P("infl",0); P("daylight",0); yr=ss(f,1004,1010)*(1-ss(f,1046,1054)); u=(f-1004)/13.5; a=2*pi*(u%1.); warm=.5+.5*sin(2*pi*u/3.); kd=V((-1.6*cos(pi*(u%1.)),-.85,.75*sin(pi*(u%1.))+.12)); k0=V((-.6,-.8,.6)); kd=k0.lerp(kd,yr); st=lerp(2.1,.25+3.0*sin(pi*(u%1.))**1.2,yr); lights(st,(1,lerp(.88,.72+.25*warm,yr),lerp(.80,.48+.5*warm,yr)),.35,.9,tuple(kd)); DROP.hide_render=not f<=975
    if f<=975: t=(f-949)/30.; z=KDz(f); DROP.scale=(.45,.45,.62); DROP.location=(0.,-6.,max(z,.3)); DROP.hide_render=f>969
    path(f,KD,V((.2,-.6,-14)),9.)
    if f<=969:                                               # the drop keeps its place on screen through the join, then lands on the new skin
        v=spline(min(f,963),[(k[0],(*k[1],*k[2],k[3])) for k in KB2]); g=min(f,963); tb=(g-949)/30.; mb_=M.LocRotScale(V(v[:3]),aim(v[:3],v[3:6]),V((1,1,1))); pc=mb_.inverted()@V((0,-17.5,-4.5-340*tb*tb*.5-6*tb)); md_=M.LocRotScale(RIG.location,RIG.rotation_quaternion,V((1,1,1))); k=ss(f,963,969); DROP.location=(md_@pc).lerp(DROP.location,k); s=lerp(.9,.45,k); DROP.scale=(s,s,s*1.35)
KDz=lambda f:float(np.interp(f,[958,962,966,969],[39.5,27,12,.6]))
# ---- tweezers (simple stand-in; ANCHOR_TWEEZERS marks where a downloaded pair goes)
q=NT("Steel"); n1=q.noise(q.mp(q.tc("Object"),sc=(1,1,.08)),18.,2); q.fin(q.bsdf(col=(.50,.53,.57),metal=1.,rough=q.mr(n1,.3,.7,.22,.36),ec=(.35,.5,.7),es=.10)); TWZ=[]
for s in(-1,1):
    zt=np.linspace(0,1,70); Lz=46; cx=np.interp(zt,[0,.03,.12,.4,1],[.0,.12,.75,1.9,3.8]); wy=np.interp(zt,[0,.06,.2,1],[.55,.95,2.0,3.4]); th=np.interp(zt,[0,.08,.3,1],[.22,.48,.85,1.0]); v=[];fs=[]
    for i in range(70):
        for a in range(12): b_=2*pi*a/12; v.append((s*(cx[i]+th[i]*.5+.5*th[i]*np.sign(cos(b_))*abs(cos(b_))**.5),.5*wy[i]*np.sign(sin(b_))*abs(sin(b_))**.5,zt[i]*Lz))
    fs=[(i*12+a,i*12+(a+1)%12,(i+1)*12+(a+1)%12,(i+1)*12+a) for i in range(69) for a in range(12)]+[tuple(range(12))]; TWZ.append(mesh("TWEEZER_"+("L" if s<0 else "R"),v,fs,q.m,"02_Finger_Cutaway"))
empty("ANCHOR_TWEEZERS","08_Asset_Anchors",(0,0,.1),2.)
def tweez(f):
    on=90<f<138
    for o,s in zip(TWZ,(-1,1)):
        o.hide_render=not on
        if not on: continue
        z=float(np.interp(f,[90,102,105,108,111,114,118,122,130,138],[34,2.2,.35,.05,.10,.25,.05,.6,9,34])); cl=ss(f,103,108)*(1-ss(f,120,127)); sl=.25*ss(f,110,113)*(1-ss(f,113,117)); o.location=(sl+s*.03,.9,z); o.rotation_euler=(R(-10),s*R(lerp(4.6,.5,cl))+R(2+3*sl),0)
# ---- joins: first frame, last frame, from, to
JOIN=[(88,92,"A","B"),(189,196,"B","C"),(700,708,"C","B"),(962,963,"B","D"),(1057,1063,"D","A")]
VIEW=dict(A=view_a,B=view_b,C=view_c,D=view_d)
def views(f):
    """[(set, weight)] for frame f"""
    cur="A"
    for a,b,x,y in JOIN:
        if f<a: return [(x,1.)]
        if f<=b: w_=(f-a+1)/(b-a+2); return [(x,1-w_),(y,w_)]
        cur=y
    return [(cur,1.)]
def render_frame(f,out,pct=50,spp=12,mb=False):
    vs_=views(f); ps=[]
    for s,w_ in vs_: VIEW[s](f); p=f"{out}_{s}.png" if len(vs_)>1 else f"{out}.png"; shot(p,pct,spp,mb); ps.append((p,w_))
    return ps
print("ANIM ok")
