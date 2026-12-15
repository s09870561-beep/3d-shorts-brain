F0=V((0,-.70,-.71)); N0=V((.0,-.71,.70)); hpose(index3=-4); T=hand_to(TIP_S,F0,N0); ds=T.to_3x3().inverted()@DIR_S
dent(.25,ds,hole=.026,pinch=.014,a=.10); P("wound",1); P("blanch",1); IN=.25+.09; bend_spl(SPW,TIP_S+DIR_S*IN,DIR_S,s0=.9,s1=2.4,flat=V((.03,-.90,.43)),flex=2.); SPT.hide_render=SPR.hide_render=True
show("01_Hand_Wood"); world(BLUE,.42,(.80,.90,1.)); sun("KEY",(-.25,-.85,.62),4.6,(1,.90,.76),5); sun("FILL",(-.7,.7,.30),1.25,(1,.93,.86),30,False); sun("RIM",(.85,-.25,.40),3.0,(.85,.93,1),8,True); P("sbx",-.6); P("sby",.35); P("sbz",.72)
cp=TIP_S+V((-.70,.70,.10)).normalized()*10.8; tg=TIP_S+V((-.02,-.26,.20)); cam(cp,tg,85,(cp-TIP_S-V((0,0,.05))).length-.15,5.)
