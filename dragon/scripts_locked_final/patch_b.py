import re
def sub(fn,pairs):
    s=open(fn).read()
    for a,b in pairs:
        if a not in s: print("MISSING in",fn,":",a[:90]); continue
        s=s.replace(a,b)
    open(fn,"w").write(s)
# ---------------- looks
sub("m_inner.py",[
 ('(.80,(1,.10,.004)),(1,(1,.36,.07))]),es=n.f("ADD",n.f("MULTIPLY",n.f("POWER",h,2.),1.5),n.f("MULTIPLY",n.f("MULTIPLY",crack,h),4.5))','(.80,(1,.075,.002)),(1,(1,.24,.030))]),es=n.f("ADD",n.f("MULTIPLY",n.f("POWER",h,2.2),.75),n.f("MULTIPLY",n.f("MULTIPLY",crack,h),3.2))'),
 ('[(.25,(.34,.27,.18)),(.75,(.68,.60,.46))]','[(.25,(.36,.26,.165)),(.75,(.72,.58,.41))]'),
 ('es=n.f("MULTIPLY",n.f("POWER",hz,1.8),2.2)','es=n.f("MULTIPLY",n.f("POWER",hz,1.8),1.1)'),
])
sub("m_fx.py",[
 ('FRAMP=[(0,(.45,.012,.0)),(.20,(1,.060,.002)),(.45,(1,.20,.012)),(.72,(1,.46,.075)),(1,(1,.80,.40))]','FRAMP=[(0,(.40,.010,.0)),(.25,(1,.045,.001)),(.55,(1,.14,.006)),(.82,(1,.33,.035)),(1,(1,.62,.18))]'),
 ('sc["fi_gain"]=5.','sc["fi_gain"]=2.'),
 ('n.f("MULTIPLY",n.prop("flare_on"),9.)','n.f("MULTIPLY",n.prop("flare_on"),3.4)'),
 ('n.mr(n2,.30,.62,.1,1.)','n.mr(n2,.36,.60,.03,1.)'),
 ('[(0,(1,.04,0)),(1,(1,.42,.08))]),es=n.f("MULTIPLY",em,9.)','[(0,(1,.03,0)),(1,(1,.26,.03))]),es=n.f("MULTIPLY",em,3.2)'),
 ('v.inputs["Color"].default_value=(.16,.145,.13,1)','v.inputs["Color"].default_value=(.30,.27,.24,1)'),
 ('puffmat("FX_Puff",(.62,.64,.66),"pf")','puffmat("FX_Puff",(.34,.33,.33),"pf")'),
 ('pts=[(thr(z)[0]+.34*cos(z*1.15+s),-.02+.30*sin(z*1.15+s)+.15,z)','pts=[(thr(z)[0]*ss(z,3.5,5)+(.13+.23*ss(z,.5,1.8))*cos(z*1.15+s),.17+(.06+.22*ss(z,.5,1.8))*sin(z*1.15+s),z)'),
 ('(.5,(1,.26,.022)),(.8,(1,.56,.16)),(1,(1,.86,.62))]); al=','(.5,(1,.19,.010)),(.8,(1,.42,.065)),(1,(1,.74,.36))]); al='),
 ('n.emis(colr,n.f("MULTIPLY",n.f("ADD",.25,I_),6.5))','n.emis(colr,n.f("MULTIPLY",n.f("ADD",.25,I_),3.6))'),
 ('w0=rw.uniform(.02,.07)','w0=rw.uniform(.10,.34)'),('for i in range(64):\n    a=rw.uniform(0,6.28); rr=rw.uniform(5,12)','for i in range(46):\n    a=rw.uniform(0,6.28); rr=rw.uniform(4,10)'),
 ('n.emis((.82,.88,.93),.95)','n.emis((.74,.80,.86),.75)'),('WISPM=n.fin(n.mixs(n.f("MULTIPLY",a,.34)','a=n.f("MULTIPLY",a,n.mr(n.f("ABSOLUTE",n.attr("sd")),1.,.0,smooth=True)); WISPM=n.fin(n.mixs(n.f("MULTIPLY",a,.30)'),
 ('for nm,a in(("along",al),("ph",ph)): at=WSP','for nm,a in(("along",al),("ph",ph),("sd",[-1.,1.]*(len(vs)//2))): at=WSP'),
 ('n2.f("ADD",.62,n2.f("MULTIPLY",rim,1.6))','n2.f("ADD",n2.f("ADD",.36,n2.f("MULTIPLY",n2.prop("sunrise"),.55)),n2.f("MULTIPLY",rim,.9))'),
 ('CAV=ball("CHEST_CAV",D.materials["IN_Wall"],.95,"03_Dragon",sub=5); CAV.location=(0,-1.72,2.95)','CAV=ball("CHEST_CAV",D.materials["IN_Wall"],.78,"03_Dragon",sub=5); CAV.location=(0,-1.62,2.95)'),
])
# wisps need a centre line: three verts across
s=open("m_fx.py").read()
s=s.replace("        for q in(-1,1): vs.append((p.x,p.y,p.z+q*w)); al.append(t); ph.append(h)\n    fs+=[(b+2*k,b+2*k+1,b+2*k+3,b+2*k+2) for k in range(24)]","        for q in(-1,0,1): vs.append((p.x,p.y,p.z+q*w)); al.append(t); ph.append(h)\n    fs+=[(b+3*k+j,b+3*k+j+1,b+3*k+j+4,b+3*k+j+3) for k in range(24) for j in(0,1)]").replace("[-1.,1.]*(len(vs)//2)","[-1.,0.,1.]*(len(vs)//3)")
open("m_fx.py","w").write(s)
sub("m_dragon.py",[('n.f("MULTIPLY",n.prop("chest_open"),.95)','n.f("MULTIPLY",n.prop("chest_open"),.72)'),('ec=c,es=.55','ec=c,es=.42')])
sub("m_world.py",[('f=n.f("MULTIPLY",n.f("MULTIPLY",f,lp)','f=n.f("MULTIPLY",n.f("MULTIPLY",n.f("MULTIPLY",f,.80),lp)'),('FOG=(.43,.50,.58)','FOG=(.36,.43,.51)'),('n.f("ADD",.78,n.f("MULTIPLY",n.prop("sunrise"),.25))','n.f("ADD",.52,n.f("MULTIPLY",n.prop("sunrise"),.30))'),('(1.0,.66,.42))','(.95,.62,.42))')])
# head lights that travel with the head control
s=open("m_fx.py").read()
if "HEAD_key" not in s: s+='''
HK=lamp("HEAD_key",(-2.3,-3.4,1.7),0,(1,.90,.78),1.1,HT,tgt=(0,-.7,0)); HRM=lamp("HEAD_rim",(.9,2.1,2.3),0,(.80,.90,1),.9,HT,tgt=(0,-.6,.1),shadow=False)
'''
open("m_fx.py","w").write(s)
# ---------------- animation
a=open("anim.py").read()
def r(x,y,n=1):
    global a
    if x not in a: print("MISSING anim:",x[:100]); return
    a=a.replace(x,y) if n==0 else a.replace(x,y,n)
r("sky=.62,sky_cam=.12","sky=.50,sky_cam=.10"); r("fi_gain=5.","fi_gain=2.")
r("chips=(0.,0.,False),cav=False)","chips=(0.,0.,False),cav=False,bl_q=V((0,0,1)),HK=0.,HRM=0.)")
r("IN=dict(key=620,fill=260,rim=380,top=420,fire=0,fuel=45),drops","IN=dict(key=1350,fill=430,rim=420,top=560,fire=0,fuel=45),drops")
# S01: lower head, claw in frame, eyes visible when it is about to blow
r("[(1,(.20,-3.50,2.60)),(46,(.12,-3.18,2.86)),(60,(.28,-3.62,2.56)),(76,(.28,-3.60,2.58)),(88,(.20,-3.42,2.72)),(99,(.20,-3.40,2.80))]","[(1,(.20,-3.50,2.22)),(46,(.12,-3.18,2.50)),(60,(.28,-3.62,2.20)),(76,(.28,-3.60,2.22)),(88,(.20,-3.45,2.34)),(99,(.20,-3.44,2.40))]")
r("[(1,(12,0,25)),(46,(2,0,24)),(60,(12,0,27)),(76,(12,0,27)),(88,(4,0,24)),(99,(-3,0,23))]","[(1,(20,0,22)),(46,(8,0,20)),(60,(13,0,27)),(76,(13,0,27)),(88,(21,0,20)),(99,(19,0,18))]")
r('T0=V((.60,-3.7,1.92))','T0=V((.68,-3.7,1.58))'); r("V((.55,-3.7,2.0)),ss(f,1,90)","V((.62,-3.7,1.68)),ss(f,1,90)")
r('s["foc"]=3.2; s["fst"]=2.2; s["vol"]=(.8,9.)','s["foc"]=3.0; s["fst"]=1.8; s["vol"]=(.8,9.); s["HK"]=210; s["HRM"]=330')
r('s["HT"]=V((.20,-3.40,2.80))+V((0,.55','s["HT"]=V((.20,-3.44,2.40))+V((0,.55'); r('s["HR"]=V((-3-25*ss(u,0,5)+20*ss(u,8,30),0,23))','s["HR"]=V((19-40*ss(u,0,5)+30*ss(u,8,30),0,18)); s["HK"]=210*exp(-u/6); s["HRM"]=330*exp(-u/10)')
r('hc=V((.45,-3.95,2.85)); s["bl_s"]=.0165; s["bl_loc"]=hc-V((0,0,-165*.0165)); p["bl_fl"]=1.; p["bl_g"]=9.*(1 if u<10 else exp(-(u-10)/14)); p["bl_d"]=.30; s["LB"]=5200*exp(-u/7.)','hc=V((.36,-3.72,2.42)); s["bl_s"]=.0165; s["bl_loc"]=hc-V((0,0,-188*.0165)); p["bl_fl"]=1.; p["bl_g"]=2.6*(1 if u<10 else exp(-(u-10)/14)); p["bl_d"]=.85; s["LB"]=1900*exp(-u/7.); s["puf"]=(s["HT"]+V((.05,-.12,.12)),V((.62,.62,.62))) if u>2 else None; p["pf_t"]=u*.05; p["pf_d"]=7.')
r('s0,s1=V((.62,-4.15,3.05)),HL','s0,s1=V((.62,-4.15,2.75)),HL')
r('HL=V((.80,-2.56,.315)); HD=V((-.22,-.88,-.30)).normalized()','HL=V((.70,-2.44,.36)); HD=V((-.50,-.80,-.30)).normalized()')
# S02: look down on the claw so the beetle crosses in front of the hot horn
r("C1=CP+V((.66,-.66,.20)); C2=CP+V((.50,-.60,.13))","C1=CP+V((.72,-.62,.34)); C2=CP+V((.62,-.46,.27))"); r("CP+V((-.10,.03,.035)),ss(f,148,166)","CP+V((-.07,.00,.01)),ss(f,148,166)"); r('s["BE"]=(-.115+.17*g,0.,0.,0.)','s["BE"]=(-.085+.15*g,0.,0.,0.)'); r('s["HLT"]=2.2 if f>146 else 4.','s["HLT"]=.9 if f>146 else 2.'); r('p["horn_hot"]=1.; s["HLT"]=4.','p["horn_hot"]=1.; s["HLT"]=2.')
# S03
r('a=ss(f,240,248); s["IN"]=dict(key=620*a,fill=260*a,rim=380*a,top=420,','a=.25+.75*ss(f,240,246); s["IN"]=dict(key=1500*a,fill=480*a,rim=420*a,top=560,')
r("(251,(-.5,-12.4,-4.5)),(265,(.3,-12.0,-4.5))","(250,(-.6,-15.2,-4.7)),(265,(.3,-14.6,-4.6))"); r("(251,(0,.3,-4.6)),(265,(0,.3,-4.3))","(250,(0,.3,-4.9)),(265,(0,.3,-4.6))"); r("V((sx*.95*sin(pi*t),-.25*sin(pi*t),0))","V((sx*.62*sin(pi*t),-.30*sin(pi*t),0))"); r('s["IN"]["fire"]=620*exp(-u/9)','s["IN"]["fire"]=260*exp(-u/9)'); r('s["IN"]["key"]=620-330*ss(f,292,296)','s["IN"]["key"]=1500-1000*ss(f,292,296)')
r('s["HT"]=V((.2,-3.4,2.8)); s["HR"]=V((-3,0,23))','s["HT"]=V((.2,-3.44,2.4)); s["HR"]=V((19,0,18))'); r('s["lid"]=(60-20*ss(f,212,225),50); s["jaw"]=11','s["lid"]=(60-20*ss(f,212,225),50); s["jaw"]=11; s["HK"]=120*k; s["HRM"]=200*k; s["LB"]*=.4')
# S04
r('s["IN"]=dict(key=420,fill=260,rim=300,top=900,fire=0,fuel=80)','p["sky_cam"]=1.2*ss(f,322,333); s["IN"]=dict(key=900,fill=420,rim=400,top=1300,fire=0,fuel=80)')
r('CM=V((1.30,-6.55,3.0))','CM=V((1.42,-6.95,2.98)); s["HK"]=190; s["HRM"]=300'); r("(333,MO+V((.02,-.18,-.02))),(336,MO+V((.16,-.75,-.02)))","(333,MO+V((.06,-1.12,-.02))),(336,MO+V((.22,-1.45,-.02)))"); r("(333,MO+V((-.05,.6,.0))),(337,MO)","(333,MO+V((-.02,.3,-.05))),(337,MO)"); r("[(333,24),(342,58),(362,62),(385,66)]","[(333,24),(342,52),(362,55),(385,60)]")
r('mc=HT4+V((.30,-1.15,-.02)); s["bl_loc"]=mc-V((0,0,-165*.0092)); p["bl_fl"]=1.; p["bl_g"]=10.*exp(-max(0,u-3)/3.2); p["bl_d"]=.42*(1-ss(f,371,379)); s["LB"]=1500*exp(-u/4.)','mc=HT4+V((.26,-1.02,-.06)); dv=V((-.10,-.93,.36)).normalized(); s["bl_q"]=dv; s["bl_loc"]=mc+dv*(190*.0092); p["bl_fl"]=1.; p["bl_g"]=3.0*exp(-max(0,u-4)/3.2); p["bl_d"]=.9*(1-ss(f,370,379)); s["LB"]=620*exp(-u/4.)')
# fire levels inside
r('fire=520*min(1,(u+1)/2)*(.85+.15*sin(f*2.3))','fire=170*min(1,(u+1)/2)*(.85+.15*sin(f*2.3))'); r("key=620-400*ss(f,466,470),fill=200,rim=300,top=420-300*ss(f,488,505)","key=1350-900*ss(f,466,470),fill=330,rim=340,top=560-300*ss(f,488,505)")
r('s["IN"]=dict(key=260,fill=230,rim=300,top=120,fire=520,fuel=110)','s["IN"]=dict(key=420,fill=330,rim=320,top=160,fire=150,fuel=110)'); r('key=260*a+20,fill=230*a+25,rim=300*a,top=120*a,fire=(520+400*ss(f,612,625))*a','key=420*a+20,fill=330*a+25,rim=320*a,top=160*a,fire=(150+130*ss(f,612,625))*a')
# S07: from below, light through the membrane
r("(552,(1.25,-6.4,1.05)),(594,(.15,-6.2,1.0)),(614,(.12,-5.8,.92)),(656,(0,-2.55,.47)),(671,(0,-2.40,.45))","(552,(1.5,-6.3,.35)),(594,(.2,-6.0,.02)),(614,(.12,-5.6,-.15)),(656,(0,-2.75,-.66)),(671,(0,-2.55,-.60))"); r("(552,(0,.2,.62)),(594,(0,.2,.60)),(614,(0,.2,.52)),(656,(0,.2,.345)),(671,(0,.2,.345))","(552,(0,.2,.58)),(594,(0,.2,.54)),(614,(0,.2,.48)),(656,(0,.2,.33)),(671,(0,.2,.33))")
# S08B / S09 levels
r('s["IN"]=dict(key=120*a,fill=70*a,rim=140*a,top=50*a,fire=(120+230*h)*a,fuel=40)','s["IN"]=dict(key=330*a*(1-.5*h),fill=150*a,rim=200*a,top=90*a,fire=(40+70*h)*a,fuel=40)'); r('key=120+520*a,fill=70+260*a,rim=140+240*a,top=50+300*a,fire=350*(1-a)+(60+620*(bang*(1-hum)+.55*hum))*a','key=165+1000*a,fill=150+270*a,rim=200+200*a,top=90+400*a,fire=110*(1-a)+(20+200*(bang*(1-hum)+.5*hum))*a')
r('s["EY"]=(420*(.25+.75*ss(f,671,680))*(1-.55*ss(f,708,730)),110,900*ss(f,708,726))','s["EY"]=(420*(.25+.75*ss(f,671,680))*(1-.55*ss(f,708,730)),110,330*ss(f,708,726))'); r('p["eye_heat"]=.9*ss(f,712,735)','p["eye_heat"]=.32*ss(f,712,735)')
# S10: closer, then the big crane back
r("(944,(2.3,-14.2,.75)),(976,(2.5,-15.2,.8)),(1009,(3.3,-20.5,1.3)),(1027,(3.35,-20.9,1.35))","(944,(2.1,-10.6,.95)),(976,(2.3,-11.6,.95)),(1009,(3.3,-19.5,1.4)),(1027,(3.35,-19.9,1.45))"); r("(944,(0,-2.2,4.9)),(976,(0,-2.2,5.5))","(944,(0,-2.2,4.5)),(976,(0,-2.2,5.6))"); r('p["soot"]=.55\n    s["cam"]=sp(f,[(944','p["soot"]=.30; s["HK"]=260*(1-ss(f,977,980)); s["HRM"]=420\n    s["cam"]=sp(f,[(944'); r("p[\"sky\"]=.62-.12*ss(f,977,981)+.18*ss(f,1006,1024)","p[\"sky\"]=.46-.10*ss(f,977,981)+.30*ss(f,1006,1024)")
r('(2200,4500,6500,9000)[k]','(1500,3200,4800,6500)[k]')
# S11/S12: beetle body centred, dragon eye behind it
r("EP=beetle(.145,0)[0]+uT*.004","EP=beetle(.135,0)[0]+uT*.004\n_p,_q=beetle(0,0); BC=_p+_q@V((0,-.26*K['BS'],.30*K['BS']))"); r("bc=CP+V((0,0,.016))\n    s[\"cam\"]=e[\"cam\"]","bc=BC.copy()\n    s[\"cam\"]=e[\"cam\"]"); r("bc=CP+V((0,0,.016)); p[\"sunrise\"]","bc=BC.copy(); p[\"sunrise\"]"); r('bc+V((0,-.02,0)),ss(f,1054,1066)','bc+V((0,-.006,0)),ss(f,1054,1066)'); r('M1=CP+V((.40,-.13,.060)); M2=CP+V((.66,-.40,.17)); M3=CP+V((.37,-.06,.085))','M1=CP+V((.36,-.12,.055)); M2=CP+V((.68,-.46,.20)); M3=CP+V((.30,-.05,.085))'); r('p["soot"]=.55\n    for q in("hole"','p["soot"]=.30\n    for q in("hole"')
r('p["soot"]=.55; H1,R1=V((-.62,-2.45,.88)),V((8,0,62))','p["soot"]=.30; C1=CP+V((.40,-.02,.004)); EYT=C1+V((-1.18,.03,.235)); R1=V((4,0,40)); H1=EYT-fwd([R(x) for x in R1])@V((.19,-.79,.14)); s["HK"]=0; s["HRM"]=0; s["HFILL"]=ss(f,1124,1148)'); r("C1=CP+V((.44,-.02,.012)); s[\"cam\"]=C0","s[\"cam\"]=C0"); r('CP+V((0,0,.052)),ss(f,1119,1136)','CP+V((0,0,.050)),ss(f,1119,1136)'); r('s["fst"]=9.; yaw','s["fst"]=7.; yaw'); r('p["pupil"]=kf(f,[(1120,.2),(1150,.55),(1170,.60)])','p["pupil"]=kf(f,[(1120,.2),(1150,.75),(1170,.85)])')
r('a(O["FX_BLAST"],"scale",(s["bl_s"],)*3)','a(O["FX_BLAST"],"scale",(s["bl_s"],)*3); O["FX_BLAST"].rotation_mode="QUATERNION"; a(O["FX_BLAST"],"rotation_quaternion",s["bl_q"].to_track_quat("Z","Y") if s["bl_q"].z<.99 else Q()); a(O["HEAD_key"].data,"energy",s["HK"]+60*s.get("HFILL",0)); a(O["HEAD_rim"].data,"energy",s["HRM"])')
r('if s["set"]=="IN": s["p"]["sky"]=.04','if s["set"]=="IN": s["p"]["sky"]=.09; s["p"]["sky_cam"]=s["p"]["sky_cam"] if s["p"]["sky_cam"]>.3 else -.09')
r('for q in("tgt","lens","foc","fst","vol","HT","HR","jaw","lid"): s[q]=o[q]','for q in("tgt","lens","foc","fst","vol","HT","HR","jaw","lid","HK","HRM"): s[q]=o[q]')
open("anim.py","w").write(a); print("patched")
