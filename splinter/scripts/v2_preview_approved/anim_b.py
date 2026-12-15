# B: frames 65-193 and 698-955, finger cutaway in mm. Starts from the exact view that ends A.
JA=64; HQ=.075; PB1.hide_render=PB2.hide_render=True; PUD.data.materials.clear(); PUD.data.materials.append(PUS2); PLANK.hide_render=True
T_=frame_a(JA); c_,t_=camA(JA); cam(c_,t_,85); T3=np.array(T_.to_3x3()); Rq=RIG.rotation_quaternion.copy(); toB=lambda d:PB.T@(T3.T@np.array(d)); CP0=V(toB(np.array(c_)-np.array(T_.translation))*10); MB=M(((PB.T@T3.T).tolist())); Q0=(MB@Rq.to_matrix()).to_quaternion(); FB0=CP0.length; P("stretch",0)
for k_ in("KEY","FILL","RIM"): pass
LGA=[((-.25,-.85,.62),4.6,(1,.90,.76)),((-.7,.7,.30),1.25,(1,.93,.86)),((.85,-.25,.40),3.0,(.85,.93,1))]; LGB=[((-.50,.62,.85),3.9,(1,.92,.80)),((-.62,-.62,.62),1.8,(1,.95,.9)),((.85,.45,.40),2.8,(.85,.93,1))]; SBA=toB((-.6,.35,.72)); LGA=[(toB(d),e,c) for d,e,c in LGA]
def lights_b(f,dark=0.):
    u=ss(f,87,104)
    for n_,a,b,an,sh_ in zip(("KEY","FILL","RIM"),LGA,LGB,(5,18,8),(True,True,True)): sun(n_,V(a[0]).lerp(V(b[0]),u),lerp(a[1],b[1],u)*(1-.35*dark),tuple(lerp(np.array(a[2]),np.array(b[2]),u)),an,sh_ and(n_!="FILL" or u>.5))
    s=lerp(SBA,np.array((-.5,-.45,.75)),u); P("sbx",s[0]); P("sby",s[1]); P("sbz",s[2]); world(BLUE,.42,(.82,.91,1.)); P("bgk",1-.35*dark)
_v=tubes[0][1].reshape(-1,12,3).mean(1); VT=_v[int(len(_v)*.80)]
KB=[(104,(0,-34,5.0),(0,0,-2.1),85),(129,(0,-34,5.0),(0,0,-2.1),85),(149,(0,-33,4.6),(0,0,-2.1),85),(172,(-1.0,-15.5,-3.6),(.15,0,-3.9),56),(185,(-1.0,-15.5,-3.6),(.15,0,-3.9),56),(193,(VT[0]-.1,-1.0,VT[2]),(VT[0],0,VT[2]),50)]
KB2=[(698,(.2,-4.2,-3.9),(.2,0,-3.9),50),(706,(.2,-8.,-3.7),(.2,0,-3.7),50),(726,(-1.5,-20.5,.2),(.1,0,-2.2),50),(784,(-1.5,-20.5,.2),(.1,0,-2.0),50),(797,(-5.,-27,7.5),(0,0,-.75),86),(810,(-5.,-27,7.5),(0,0,-.7),86),(823,(-10.,-35,17.),(-.05,0,.62),158),(874,(-10.,-35,17.),(-.05,0,.62),164),(898,(-10.,-35,17.),(-.05,0,.70),164),(914,(-7.,-32,25.),(-.2,-.7,1.5),118),(946,(-7.,-32,25.),(-.2,-.9,1.1),118),(956,(-7.,-32,25.),(-.2,-1.0,1.0),118)]
PK=[(690,-4.05,.80,0.),(706,-4.0,.88,0.),(726,-3.75,1.05,0.),(744,-3.45,1.24,.05),(755,-3.2,1.40,.40),(763,-3.1,1.47,.55),(784,-2.8,1.60,.65),(797,-2.35,1.84,1.0),(810,-2.3,1.87,1.05),(823,-1.95,2.05,1.45),(853,-1.80,2.10,1.60),(857,-1.72,2.12,3.12),(861,-1.72,2.12,3.28),(885,-1.75,2.07,3.45),(898,-1.8,2.0,3.7)]
def state_b(f):
    if f<600: return dict(c=(.3,0,-4.4),R=0.,gap=.17*ss(f,87,98)*(1-ss(f,130,149)),gd=1.15,gl=.45,lift=0.)
    v=spline(f,[(k[0],k[1:]) for k in PK]); dr=ss(f,902,926); tr=.008*sin(f*1.9)*ss(f,824,838)*(f<841)+.012*sin(f*.22)*(f<824); op=ss(f,853,857); return dict(c=(lerp(.12,.10,op),0,lerp(v[0],-2.3,dr)),R=lerp(v[1],.95,dr)*(1+tr),gap=op*(.36+.20*ss(f,862,905))*(1-.75*ss(f,910,930)),gd=2.0,gl=lerp(.85,1.15,ss(f,862,905)),lift=v[2],thin=0)
q=NT("Steel"); n1=q.noise(q.mp(q.tc("Object"),sc=(1,1,.08)),18.,2); q.fin(q.bsdf(col=(.58,.60,.64),metal=1.,rough=q.mr(n1,.3,.7,.20,.34))); TWZ=[]
for s in(-1,1):
    zt=np.linspace(0,1,70); Lz=46; cx=np.interp(zt,[0,.03,.12,.4,1],[.0,.12,.75,1.9,3.8]); wy=np.interp(zt,[0,.06,.2,1],[.55,.95,2.0,3.4]); th=np.interp(zt,[0,.08,.3,1],[.22,.48,.85,1.0]); v=[(s*(cx[i]+th[i]*.5+.5*th[i]*np.sign(cos(2*pi*a/12))*abs(cos(2*pi*a/12))**.5),.5*wy[i]*np.sign(sin(2*pi*a/12))*abs(sin(2*pi*a/12))**.5,zt[i]*Lz) for i in range(70) for a in range(12)]; fs=[(i*12+a,i*12+(a+1)%12,(i+1)*12+(a+1)%12,(i+1)*12+a) for i in range(69) for a in range(12)]+[tuple(range(12))]; TWZ.append(mesh("TWEEZER_"+("L" if s<0 else "R"),v,fs,q.m,"02_Finger_Cutaway"))
def tweez(f):
    on=90<f<133
    for o,s in zip(TWZ,(-1,1)):
        o.hide_render=not on
        if on: z=float(np.interp(f,[90,100,103,107,110,113,117,121,127,133],[34,2.4,.25,-.02,.10,.9,.05,.0,6,34])); cl=ss(f,103,107)*(1-ss(f,109,113))+ss(f,114,118)*(1-ss(f,121,127)); sl=.35*ss(f,110,114); o.location=(sl+s*.03,.9,z); o.rotation_euler=(R(-10),s*R(lerp(4.6,.5,cl))+R(2+3*sl),0)
g0=np.random.default_rng(11); DRO=[]
for i in range(26): a=g0.uniform(-1.2,1.2); DRO.append((np.array([sin(a)*.95,-.28+.5*g0.random(),cos(a)])*g0.uniform(.25,.72),.02+.06*g0.random()**2.,g0.integers(0,4)))
def splash(f,top):
    o=D.objects.get("PUS_drops")
    if not 856<=f<=890:
        if o: o.hide_render=True
        return
    L=[]
    for v,s,d in DRO:
        t=max(0,f-854.5-d*.5); p=np.array([0,0,top+.35])+v*1.05*t/(1+.10*t)+np.array([0,0,-.010*t*t]); vel=v*1.05/(1+.10*t)**2+np.array([0,0,-.02*t]); L.append((p,s,-vel*.35))
    pus_drops(L).hide_render=False
DR0=None; bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1.); dv2=np.array([x.co[:] for x in bm.verts]); df2=np.array([[x.index for x in y.verts] for y in bm.faces]); bm.free(); DROP=nmesh("DROP",dv2*(1+.06*ns(dv2,1.3)[:,None]),df2,PUS2,"02_Finger_Cutaway")
CAPS=[o for o,v,s in tubes if o.name.startswith("cap") and abs(v[:,0].mean())<1.6]
def view_b(f):
    global PUDB
    show("02_Finger_Cutaway"); dark=ss(f,140,172)*(f<600); lights_b(f,dark); S_=state_b(f); late=f>600
    P("wound",0. if late else 1-ss(f,132,149)); P("blanch",0. if late else .65*(1-ss(f,132,149))); P("under",0. if late else 1-ss(f,87,104)*.7); P("throb",.5+.5*sin((f-41)*.42)); P("stretch",0. if not late else (.55*ss(f,784,800)+.45*ss(f,810,826))*(1-.75*ss(f,904,940)))
    P("infl",.95*ss(f,160,180) if not late else 1-.3*ss(f,905,940)); P("pulse_on",2.6*float(174<=f<=200)); P("pulse",max(0,(f-174)*.62)); P("daylight",0.)
    front=34*(ss(f,90,104)**1.2) if not late else 34*(1-ss(f,902,918)); apply_b(S_,f,front); PB1.hide_render=PB2.hide_render=True; tweez(f)
    tip=SP_TIP.copy(); dr=SP_DIR.copy(); DROP.hide_render=True
    for o in CAPS: o.hide_render=f>780
    if late:
        LIN.hide_render=True; pop=ss(f,790,850); tip+=V((-.05*pop,lerp(0,.30,ss(f,730,800)),S_["lift"])); dr=dr.lerp(V((-.10,.07,1)),pop).normalized()
        if f>=755: tip.z+=.14*exp(-(f-755)/5.)*sin((f-755)*.9)*(f<790)
        if f>=896:
            z=float(np.interp(f,[896,900,904,908,912,915],[-1.05,-.5,.25,.85,1.10,1.15])); z=lerp(SP_TIP.z+S_["lift"],z,ss(f,896,901)); t=ss(f,913,922)**1.5; bo=.10*sin(pi*min(1,max(0,(f-922)/6.)))*(f>922); tip=V((lerp(.30,-1.7,t),lerp(-.06,-1.5,t),z+lerp(0,.10,t))); dr=V((-.10,.07,1)).lerp(V((.93,-.30,.10+bo)),t).normalized()
        spl(tip,dr); top=S_["c"][2]+S_["R"]*KZ; wallmesh(S_); D.objects["POCKET"].hide_render=f>=919
        mo=.40*ss(f,853,858)+.14*ss(f,862,900); wd=lerp(.55,.92,ss(f,853,859))+.40*ss(f,862,900); k=ss(f,856,880); trk=[([(-.5,.3),(lerp(-.6,-1.0,k),.55),(lerp(-.65,-1.6-.4*ss(f,875,900),k),.62)],.17),([(.5,.2),(lerp(.55,1.0,k),.45)],.14)] if f>=856 else ()
        if f<922:
            o=pus_mesh(S_,tip,dr,mo if 853<f<912 else 0.,wd,trick=trk,h=HQ if S_["R"]>1.2 else .05,f=f*1.); o.hide_render=False
        else: D.objects["PUS2"].hide_render=True
        splash(f,top); sp=np.stack([GX,GY,SURF.reshape(GX.shape)],-1).reshape(-1,3)
        if f>=900: PUDB=deform(sp,dict(S_,gap=0),0.)[:,2]-SURF; puddle(.75*ss(f,900,910)*(1-.30*ss(f,916,935)),1.35+1.1*ss(f,904,932),1.3+1.3*ss(f,904,932),0,-.6*ss(f,912,935),f,lerp(-.12,-7.,ss(f,905,917)))
        else: PUD.hide_render=True
        if f>=926:                                               # one drop leaves the puddle and runs at the lens
            a=V((-.3,-3.2,.6)); b=V((-.9,-6.0,-.4)); t=ss(f,926,944); p=a.lerp(b,t); c=V(KB2[-1][1]); u=max(0,(f-942)/13.)**1.8; p=p.lerp(c+(V(KB2[-1][2])-c).normalized()*2.0,u); DROP.hide_render=False; s=.55*ss(f,926,934); DROP.location=p; DROP.scale=(s*lerp(.8,1.,u),s*lerp(1.7,1.,u),s*lerp(.42,1.,u))
    else:
        spl(tip,dr); PUD.hide_render=True; D.objects["B_lining"].hide_render=False
        for n_ in("PUS2","POCKET","PUS_drops"):
            if D.objects.get(n_): D.objects[n_].hide_render=True
    sh=shake(f,755,.10,8)+shake(f,176,.12,12)+shake(f,856,.07,9)
    if late: v=spline(f,[(k[0],(*k[1],*k[2],k[3])) for k in KB2]); p,t=V(v[:3])+sh,V(v[3:6])+sh*.6; cam(p,t,float(v[6]),(p-V((0,-.2,-2.)).lerp(V((0,-.3,1.3)),ss(f,790,823))).length,lerp(9.,5.,ss(f,800,823)))
    elif f<=104:
        k=KB[0]; u=ss(f,87,104); p1,t1=V(k[1]),V(k[2]); q1=aim(p1,t1); q0=Q0 if Q0.dot(q1)>0 else -Q0; d=lerp(CP0.length,p1.length,u); p=CP0.normalized().slerp(p1.normalized(),u)*d if CP0.angle(p1)>.01 else CP0; RIG.location=p; RIG.rotation_quaternion=q0.slerp(q1,u); cd.lens=85; cd.dof.use_dof=True; cd.dof.focus_distance=(p-V((0,0,0)).lerp(V((0,-.3,-2.5)),u)).length; cd.dof.aperture_fstop=lerp(5.,8.,u)*(1.)
    else: v=spline(f,[(k[0],(*k[1],*k[2],k[3])) for k in KB]); p,t=V(v[:3])+sh,V(v[3:6])+sh*.6; cam(p,t,float(v[6]),(p-V((.1,-.2,-2.6))).length if f<180 else (p-V(VT)).length,9.)
print("ANIM B ok")
