for o_ in O:
    if o_.name.startswith(("B_L","BREATH")): o_.hide_render=True
EYE_GLOW=1.5; GAZE=(1.12,-5.3,4.3)
for l in("V2_key","V2_up","P_rim","P_eye"):
    if l in O: O[l].light_linking.receiver_collection=None; O[l].hide_render=True
exec(open(ROOT+"dragon/scripts/v2/wyvern.py").read()); exec(open(ROOT+"dragon/scripts/v2/pose.py").read()); rest(); show("03_Wyvern")
if "BREATH" in O: O["BREATH"].hide_render=True
for k,v in dict(wy_open=0.,wy_heat=1.2,wy_head=.75,sky=.34,sky_cam=.02).items(): S[k]=v
sun_to(84,17); dawn(78,24,1.5,3.2); sun(80,26,17.,(1,.56,.28)); area("V2_key",(-2.6,-4.8,7.0),(0,-1.2,5.35),260,(.66,.80,1),1.6); area("V2_up",(.1,-1.15,3.9),(0,-1.1,5.2),9,(1,.36,.09),.35); area("V2_w",(2.6,3.2,6.5),(1.8,.8,5.),1150,(1,.50,.22),2.2)
LW_=D.collections.get("LL_wing") or D.collections.new("LL_wing"); LB_=D.collections.get("LL_skin") or D.collections.new("LL_skin")
if not LW_.objects: LW_.objects.link(W_["WY_Wings"]); [LB_.objects.link(o) for o in W_.values()]
O["V2_w"].light_linking.receiver_collection=LW_; O["SUN"].light_linking.receiver_collection=LB_
embers("EMB1",(.4,-2.2,4.9),(1.1,1.4,1.8),90,.005,3); embers("EMB2",(.3,0,5),(2.2,1.2,2.4),140,.008,5)
cam((1.12,-5.15,4.22),(.06,-.75,5.16),50,4.25,3.2); shot(*FIN("s1"))
