# hero setups, run inside v2_hero.py
def cs(c,t,x,y,z): return V(c)+aim(c,t)@V((x,y,-z))   # camera-space offset -> world
def s1():
    pose(STAND); foot(0); bs=3.0; c=V((SX+6.6,-.22,H+.72)); S=V((SX+.1,0,H+.22)); l=85; t=lookat_screen(c,S,l,.70,.27); B,d=place(c,t,l,.45,.455,.86,(.20,.66),-30)
    dustvol("DV_muz",(SX+1.6,1.5,H+.65),(2.4,1.6,1.0),1.5,1.5,2.0); dustvol("DV_gnd",(SX+2.3,.2,H+.05),(2.6,2.4,.26),1.8,1.8,5.0); motes("GR1",(SX+4.6,0,H+.35),(1.8,.7,.5),200,.0012,.005,4); only({"DV_muz","DV_gnd","GR1"})
    for o in D.objects["Sketchfab_model.001"].children_recursive: o.visible_shadow=False   # boxy rifle shadow smears into stair-steps here
    card("SFILL",(SX+3,-1.6,H+1.4),(SX,0,H+.3),1.2,28,(1,.88,.74),[o for o in D.objects if o.type=="MESH" and (o.name.startswith("SNIPER_") or o.name in col("04_Props").objects)]); card("KEYC",c+V((-.1,-.55,.45)),B,.5,3.0,(1,.86,.70),[bu]); shot(1,B,d,bs,(.55,0,0),c,t,l,(c-B).length-.06,36,(.54,0,0),spin=.4)
def s55():
    pose(STAND); foot(0); bs=3.0; only(set()); [setattr(o,"hide_render",True) for o in shock]; c=V((-27.4,.2,1.75)); l=135; P=V((0,0,.95)); t=lookat_screen(c,P,l,.36,.40); B,d=place(c,t,l,.735,.512,1.80,(.36,.34),36)
    card("KEYC",cs(c,t,-.7,.75,1.1),B,.9,9.0,(1,.83,.62),[bu]); card("KEY2",cs(c,t,.9,.1,1.2),B,.5,2.2,(.65,.80,1),[bu]); shot(55,B,d,bs,(.16,0,0),c,t,l,3.6,64,(.16,0,0),spin=1.1)
def s1068():
    pose(STAND); foot(0); g=ghost(); pose(STEP); foot(.90); motes("GR68",(.3,-.4,1.3),(1.2,1.4,.9),200,.0005,.0016,8); only({"GHOST","GR68"})
    bs=5.6; B=V((-.05,-.06,1.36)); c=V((1.22,-2.15,1.36)); t=lookat_screen(c,V((.0,.30,1.36)),50,.47,.43); you_m=[o for o in D.objects if o.name.startswith("YOU_") and o.type=="MESH"]
    card("FILL",c+V((1.2,-.6,1.0)),(0,.8,1.2),1.8,75,(1,.90,.78),you_m); card("RIM",(-1.5,2.6,2.3),(0,.8,1.35),.6,700,(1,.78,.52),you_m); card("KEYC",c+V((-.5,.2,.5)),B,.6,16,(1,.86,.7),[bu]); shot(1068,B,(1,0,-.03),bs,(.010,0,0),c,t,50,(c-B).length,5.6,(0,0,0),spin=.7)
setup={1:s1,55:s55,1068:s1068}
