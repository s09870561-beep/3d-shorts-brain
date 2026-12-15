load("common","set_a")
show("01_Hand_Wood"); world(BLUE,.55,(.85,.92,1.)); sun("KEY",(-.75,-.45,.75),3.0,(1,.95,.88),10); sun("FILL",(.8,-.7,.2),.5,(.75,.88,1),30,False); sun("RIM",(.5,.8,.45),1.8,(.85,.93,1),10,False)
for d in(("f",(0,0,0)),): pass
for f in(1,24,36,43,50,58,86):
    frame_a(f)
    if f<50: cam((-13,-8.5,4.0),(0,-.2,2.2),50)
    else: cam((-3,-24,17),(0,-1,10),50)
    print(f,shot(TMP+f"a_{f:03d}.png",30,8))
