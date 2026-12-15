S_=dict(c=(.10,0,-1.72),R=2.12,gap=.36,gd=2.0,gl=.85,thin=1.,lift=2.4,neck=0.)
apply_b(S_,857,40.); PB1.hide_render=PB2.hide_render=PUD.hide_render=True; LIN.hide_render=True; P("stretch",1.); P("infl",1.); P("daylight",0.); P("wound",0.); P("blanch",0); P("pulse_on",0)
for o,v,s in tubes:
    if o.name.startswith("cap") and abs(v[:,0].mean())<1.6: o.hide_render=True
top=S_["c"][2]+S_["R"]*KZ; sdr=V((-.10,.07,1)).normalized(); stp=V((.30,-.06,top+.62-SPL_L)); spl(stp,sdr); wallmesh(S_)
g0=np.random.default_rng(11); dr_2=[]
for i in range(22):
    a=g0.uniform(-1.25,1.25); s_=g0.uniform(.5,1.75); dd=np.array([sin(a)*.95,-.28+.5*g0.random(),cos(a)]); dr_2.append((np.array([0,0,top+.45])+dd*s_,.018+.055*g0.random()**2.2,-dd*g0.uniform(.02,.16)))
PUSO=pus_mesh(S_,stp,sdr,.40,.92,trick=[([(-.5,.3),(-1.0,.55),(-1.5,.62)],.17),([(.5,.2),(.95,.45)],.14)],h=.034); pus_drops(dr_2); PUSO.hide_render=False; print("pus",len(PUSO.data.vertices),"top",top)
show("02_Finger_Cutaway"); world(BLUE,.42,(.85,.92,1.)); sun("KEY",(-.50,.62,.85),3.9,(1,.92,.80),5); sun("FILL",(-.62,-.62,.62),1.8,(1,.95,.9),16,True); sun("RIM",(.85,.45,.40),2.8,(.85,.93,1),8,True); P("sbx",-.5); P("sby",-.45); P("sbz",.75)
cp=V((-10.,-35,17.)); tg=V((-.05,0,.62)); cam(cp,tg,172,(cp-V((0,-.2,1.3))).length,5.)
