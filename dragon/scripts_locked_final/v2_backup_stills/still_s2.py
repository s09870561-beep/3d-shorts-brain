for o_ in O:
    if o_.name.startswith(("B_L","BREATH")): o_.hide_render=True
for l in('V2_key','V2_up','P_rim','P_eye','P_eye2','V2_w'):
    if l in O: O[l].light_linking.receiver_collection=None; O[l].hide_render=True
EYE_GLOW=1.6; GAZE=(.5,-4.15,3.62); CHC=(0,.40,4.47)
exec(open(ROOT+"dragon/scripts/v2/wyvern.py").read()); exec(open(ROOT+"dragon/scripts/v2/pose.py").read()); rest(); exec(open(ROOT+"dragon/scripts/v2/inner2.py").read())
show("03_Wyvern","05_Chest"); sun_to(84,17); dawn(80,30,1.4,3.0); sun(84,26,15.,(1,.58,.30)); S["sky"]=.34; S["sky_cam"]=.02
for k,v in dict(wy_open=1.,wy_heat=0.,wy_head=0.,cav_glow=0.,cham_hot=.03,flap_hot=.35,v2t=1.,fire_gain=42.).items(): S[k]=v
if "EMB1" in O: O["EMB1"].hide_render=True
embers("EMB2",(.3,0,5),(2.2,1.2,2.4),120,.010,5)
cam((.50,-4.15,3.62),(.02,-.1,4.86),50,0); vol(3.4,5.4,128); area("V2_key",(-2.4,-3.6,5.0),(0,0,4.8),330,(1,.93,.86),1.6); area('V2_w',(2.6,3.2,6.5),(1.8,.8,5.),1150,(1,.50,.22),2.2); area("V2_up",(.05,-.95,4.35),(0,-1.25,5.2),7,(1,.36,.09),.35)
LW_=D.collections.get("LL_wing") or D.collections.new("LL_wing"); LB_=D.collections.get("LL_skin") or D.collections.new("LL_skin")
if not LW_.objects: LW_.objects.link(W_["WY_Wings"]); [LB_.objects.link(o) for o in W_.values()]
O["V2_w"].light_linking.receiver_collection=LW_; O["SUN"].light_linking.receiver_collection=LB_
cam((.52,-4.35,3.60),(.02,-.1,4.93),47,0); shot(*FIN("s2"))
if 1:
    O["EMB2"].hide_render=True; c=IR.matrix_world@V((0,0,.3)); cam(c-V((-.12,1,.30)).normalized()*2.2,c,95,0); vol(1.7,2.9,128); shot(*FIN("s2b"))
