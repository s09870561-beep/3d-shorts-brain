# A: frames 1-64 and the loop tail 1063-1078. Finger drags on to the splinter, skin dents, gives way, wood snaps, hand lifts with its pad to the lens.
F0=V((0,-.70,-.71)); N0=V((.0,-.71,.70)); CDIR=V((-.70,.70,.10)).normalized(); TA=TIP_S+V((-.02,-.26,.20)); CA=TIP_S+CDIR*10.8
FE=V((.06,-.06,-1.)).normalized(); EP=TIP_S+V((.0,-1.2,12.5)); NE=-(CDIR+V((0,0,.12))).normalized(); JA=64
# camera at the end of A, kept in pad coordinates: B starts from the very same view
def camA(f):
    k=spline(f,[(-16,(5.5,)),(1,(1.9,)),(22,(.1,)),(26,(0.,)),(90,(0.,))])[0]; u=ss(f,42,60); c=CA+CDIR*k+V((0,0,-.12*k)); t=TA+V((0,0,.05*k)); c1=EP+CDIR*9.6; t1=EP+V((0,0,.28)); return c.lerp(c1,u),t.lerp(t1,u)
def frame_a(f):
    snap=f>=41; x=V((0,0,0)); y=-3.1*(1-min(1,(f+17)/40.)) if f<23 else 0.; push=.30*min(1,max(0,(f-23)/11.)); dep=push if f<34 else lerp(.30,.13,ss(f,34,36)); pen=0. if f<34 else lerp(.05,.36,ss(f,34,40)); adv=dep+pen                     # dent + how far the wood is inside
    if f>=34: adv=max(adv,.30)
    p=TIP_S-DIR_S*adv; p=p+V((0,y,.02*sin(f*.9)*(f<23))); fd,nl=F0,N0; u=ss(f,42,58); re=ss(f,41,43)*(1-ss(f,44,52)); lift=V((0,0,0)); ex=dict(index3=-4+6*ss(f,24,34)*(1-ss(f,35,40)),index2=-4*ss(f,41,44)*(1-ss(f,48,60)))
    if f>=41: p=p.lerp(EP,u)+V((.1,-.35,.55))*re*(1-u)+V((0,-1.2,0))*sin(pi*u)*.5; fd=F0.lerp(FE,u).normalized(); nl=N0.lerp(NE,u).normalized(); dep=.13*(1-ss(f,42,50))
    hpose(**ex); T=hand_to(p,fd,nl); ds=T.to_3x3().inverted()@DIR_S if not snap else V((-.05,0,1.))
    hole=.026*ss(f,33,35)*(1-.6*ss(f,42,56)); dent(dep,ds,hole=hole,pinch=.014*ss(f,33,35)*(1-ss(f,42,50)),a=.10); P("wound",ss(f,33,36)); P("blanch",ss(f,23,30)*(1-.35*ss(f,42,60))); P("under",ss(f,40,46)); P("throb",.5+.5*sin((f-41)*.42)*ss(f,44,56))
    SPW.hide_render=snap; SPT.hide_render=True; SPR.hide_render=not snap
    if not snap: fl=10*ss(f,23,33)*(1-.5*ss(f,34,36))+5*ss(f,36,40.9); bend_spl(SPW,TIP_S,DIR_S,s0=.9,s1=2.4,flat=V((.03,-.90,.43)),flex=2.+.5*fl)
    else: w=9*exp(-(f-41)/5.)*cos((f-41)*1.5); bend_spl(SPR,TIP_S,DIR_S,s0=.9,s1=2.4,flat=V((.03,-.90,.43)),flex=2.+w)
    t=max(0,f-41)/30.; c=np.array(TIP_S-DIR_S*SPL_L*.1); vel=dp0*np.array([3.4,3.,2.8])+np.array([0,1.,3.5]); pos=c+vel*t*.6+np.array([0,0,-18.])*t*t; pos[:,2]=np.maximum(pos[:,2],.1); setv(DUST,(pos[:,None]+np.einsum("ij,njk->nik",CUBE,drt)*dsz[:,None,None]).reshape(-1,3)); DUST.hide_render=not 41<=f<66; return T
rgd=np.random.default_rng(3); ND=80; dp0=rgd.normal(0,1,(ND,3)); dsz=rgd.uniform(.002,.010,ND); drt=rgd.normal(0,1,(ND,3,3))*.6+np.eye(3)*[[6.],[.6],[.5]]; CUBE=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float); CF=np.array([(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
DUST=nmesh("DUST",np.zeros((ND*8,3)),(CF[None]+np.arange(ND)[:,None,None]*8).reshape(-1,4),D.materials["Fibres"],"01_Hand_Wood",False)
LA=lambda:(sun("KEY",(-.25,-.85,.62),4.6,(1,.90,.76),5),sun("FILL",(-.7,.7,.30),1.25,(1,.93,.86),30,False),sun("RIM",(.85,-.25,.40),3.0,(.85,.93,1),8,True),P("sbx",-.6),P("sby",.35),P("sbz",.72),world(BLUE,.42,(.80,.90,1.)))
def view_a(f):
    g=f-1077 if f>1000 else f; show("01_Hand_Wood"); LA(); T=frame_a(g); c,t=camA(g); sh=shake(g,41,.05,9)+shake(g,34,.015,6)
    if f>1000:                                   # loop: out of the grain, exactly on frame 1 at the end
        u=ss(f,1062,1078); c1,t1=camA(1); g0=V((-.35,.9,.06)); c=(g0+V((-.75,.75,.55))).lerp(c1,u); t=g0.lerp(t1,u); cam(c,t,85,(c-g0.lerp(TIP_S,u)).length-.15*u,lerp(12,5.,u)); return
    foc=(c-TIP_S-V((0,0,.05))).length-.15 if g<42 else lerp((c-TIP_S).length-.15,(c-V(T.translation)).length,ss(g,41,46)); cam(c+sh,t+sh*.5,85,foc,5.)
print("ANIM A ok")
