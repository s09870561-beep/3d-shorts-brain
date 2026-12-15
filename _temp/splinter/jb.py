load("common","set_a","set_b")
show("02_Finger_Cutaway"); world(BLUE,  .42,(.85,.92,1.)); sun("KEY",(-.6,-.75,.75),2.8,(1,.95,.88),10); sun("FILL",(.8,-.7,.2),.6,(.75,.88,1),30,False); sun("RIM",(.5,.8,.45),1.5,(.85,.93,1),10,False)
PUD.hide_render=True
S0=dict(c=(.3,0,-4.4),R=0.,gap=.22,gd=1.6,gl=.5); spl(SP_TIP,SP_DIR)
tt=time.time(); apply_b(S0,1,0.); print("apply",time.time()-tt); P("wound",1); cam((0,-90,28),(0,0,-3),85); print(shot(TMP+"b_1.png",40,8))
apply_b(S0,1,14.); cam((0,-62,12),(0,0,-3),85); print(shot(TMP+"b_2.png",40,8)); cam((0,-30,2.5),(0,0,-2.6),85); print(shot(TMP+"b_3.png",40,8))
S1=dict(c=(.2,0,-3.4),R=1.0,gap=0,gd=1.6,gl=.5); apply_b(S1,1,14.); print(shot(TMP+"b_4.png",40,8)); S1=dict(c=(.0,0,-1.9),R=2.1,gap=0,gd=1.6,gl=.5,thin=1); P("infl",1); P("daylight",1); apply_b(S1,1,14.); spl(SP_TIP+V((0,0,1.6)),SP_DIR); cam((0,-34,-4),(0,0,-1.6),85);  print(shot(TMP+"b_5.png",40,8))
