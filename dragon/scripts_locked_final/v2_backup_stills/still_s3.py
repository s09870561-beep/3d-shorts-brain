exec(open(ROOT+"dragon/scripts/v2/beetle2.py").read()); show("04_Beetle","05_Eye","05_Punch")
for o in O:
    if o.name.startswith(("BI_","EYE_f","EYE_k","EYE_r")): o.hide_render=True
for k,v in dict(beetle_xray=0.,beetle_glow=0.,pupil=.05,eye_glow=0.,eye_heat=0.,puff=70.,jet_em=.05).items(): S[k]=v
CAMP=P(-.010,.050,-.44); noz,bd=pose(28,10,-.004,-.0008,0.); EC_=(.008,.172,.44); eye(*EC_,.104,CAMP+UP*.02,0)
O["HLID_UP"].rotation_euler=(R(-46),0,0); O["HLID_LO"].rotation_euler=(R(36),0,0)
hit=P(*EC_)+(CAMP-P(*EC_)).normalized()*.104+UP*(-.030)+XC*.030; jet(noz,hit,.0020,.026,260.)
sun_to(84,17); S["sky"]=.22; S["sky_cam"]=0.; O["SUN"].data.energy=0.; S["puff"]=45.; S["jet_em"]=.004
area("V2_key",P(-.40,.48,-.30),P(0,.02,0),4.6,(1,.94,.88),.20); area("V2_up",P(.36,.26,.20),P(.02,.05,.05),9.,(1,.62,.33),.10); area("P_eye",P(-.30,.75,.02),P(*EC_),5.,(.85,.92,1.),.14); area("P_rim",P(-.30,.10,.26),P(0,.03,0),3.,(.50,.72,1.),.12)
LLC=D.collections.get("LL_front") or D.collections.new("LL_front")
for o in list(D.collections["04_Beetle"].objects)+list(D.collections["05_Punch"].objects):
    if o.type=="MESH" and o.name not in LLC.objects: LLC.objects.link(o)
for l in("V2_key","V2_up","P_rim"): O[l].light_linking.receiver_collection=LLC
area("P_eye2",P(.45,.30,.10),P(*EC_),2.2,(1,.62,.36),.10)
camu(CAMP,P(.004,.067,0),80,(P(0,.02,0)-CAMP).length,15.); vol(.33,.98,128); shot(*FIN("s3"))
