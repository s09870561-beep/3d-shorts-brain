def sub(fn,pairs):
    s=open(fn).read()
    for a,b in pairs:
        if a not in s: print("MISSING in",fn,":",a[:90]); continue
        s=s.replace(a,b)
    open(fn,"w").write(s)
sub("m_dragon.py",[
 ('n.f("MULTIPLY",heat,7.)),n.f("MULTIPLY",n.f("POWER",heat,3.),n.f("MULTIPLY",n.f("SUBTRACT",1.,bone),1.1)))','n.f("MULTIPLY",heat,2.3)),n.f("MULTIPLY",n.f("POWER",heat,3.),n.f("MULTIPLY",n.f("SUBTRACT",1.,bone),.42)))'),
 ('[(0,(1,.035,.002)),(.5,(1,.13,.010)),(.85,(1,.33,.055)),(1,(1,.60,.22))]','[(0,(1,.05,.0)),(.35,(1,.15,.004)),(.75,(1,.32,.02)),(1,(1,.50,.07))]')])
sub("m_inner.py",[
 ('[(0,(.5,.005,.0)),(.4,(1,.035,.001)),(.75,(1,.13,.008)),(1,(1,.42,.10))]','[(0,(.5,.02,.0)),(.4,(1,.09,.001)),(.75,(1,.20,.008)),(1,(1,.42,.05))]'),
 ('n.f("MULTIPLY",n.f("POWER",hz,1.8),1.1)','n.f("MULTIPLY",n.f("POWER",hz,1.8),.75)'),
 ('(.80,(1,.075,.002)),(1,(1,.24,.030))]),es=n.f("ADD",n.f("MULTIPLY",n.f("POWER",h,2.2),.75),n.f("MULTIPLY",n.f("MULTIPLY",crack,h),3.2))','(.80,(1,.15,.002)),(1,(1,.30,.015))]),es=n.f("ADD",n.f("MULTIPLY",n.f("POWER",h,3.2),.42),n.f("MULTIPLY",n.f("MULTIPLY",crack,h),1.5))'),
 ('n.mr(t,.25,.75,.60,1.12)','n.mr(t,.30,.70,.45,1.15)')])
sub("m_fx.py",[
 ('FRAMP=[(0,(.40,.010,.0)),(.25,(1,.045,.001)),(.55,(1,.14,.006)),(.82,(1,.33,.035)),(1,(1,.62,.18))]','FRAMP=[(0,(.45,.03,.0)),(.20,(1,.10,.001)),(.50,(1,.22,.006)),(.80,(1,.42,.03)),(1,(1,.66,.15))]'),
 ('[(0,(1,.03,0)),(1,(1,.26,.03))]),es=n.f("MULTIPLY",em,3.2)','[(0,(1,.08,0)),(1,(1,.30,.02))]),es=n.f("MULTIPLY",em,1.5)'),
 # smoke that really is dark, fire only where it is hot
 ('v.inputs["Color"].default_value=(.30,.27,.24,1); v.inputs["Anisotropy"]','v.inputs["Color"].default_value=(.13,.115,.105,1); v.inputs["Anisotropy"]'),
 ('n.ramp(n.f("MULTIPLY",fl,.55),FRAMP)','n.ramp(n.mr(fl,.1,1.5),FRAMP)'),
 ('n.f("MULTIPLY",n.f("POWER",n.f("MINIMUM",fl,2.),1.3),n.prop(pre+"_g"))','n.f("MULTIPLY",n.f("POWER",n.f("MINIMUM",fl,1.6),2.2),n.prop(pre+"_g"))'),
 ('[(0,(.5,.015,0)),(.22,(1,.075,.003)),(.5,(1,.19,.010)),(.8,(1,.42,.065)),(1,(1,.74,.36))]','[(0,(.6,.06,0)),(.22,(1,.17,.003)),(.5,(1,.33,.015)),(.8,(1,.55,.08)),(1,(1,.80,.40))]'),
 ('n.f("ADD",.25,I_),3.6)','n.f("ADD",.22,n.f("POWER",I_,1.5)),2.0)'),
 ('for i in range(46):\n    a=rw','for i in range(22):\n    a=rw'),('n.f("MULTIPLY",a,.30),n.transp(),n.emis((.74,.80,.86),.75)','n.f("MULTIPLY",a,.15),n.transp(),n.emis((.74,.80,.86),.75)'),
 ('sw=V((rw.uniform(-2,2),rw.uniform(-1,1),rw.uniform(-1.6,1.6)))','sw=V((rw.uniform(-5,5),rw.uniform(-1,1),rw.uniform(-4,4)))'),
])
s=open("m_fx.py").read()
# broken horn gets a splintered end
if "splinter" not in s:
    s=s.replace('HLT=lamp("HORN_light"','''for i_ in range(24*3):      # splintered root
    k_=i_//24; HORN.data.vertices[i_].co.x+=(NZ.noise(V((cos(i_%24/24*6.283)*2.2,sin(i_%24/24*6.283)*2.2,4.)))*.085+(.03 if i_%5==0 else 0))*(1-k_/3)
HLT=lamp("HORN_light"''',1)
    s+='''
# ---- fresh fuel racing up the chamber walls (cools it): thin rivers along the egg's meridians
for nm,lq,o0 in(("W",(.86,.84,.78),0),("C",(.03,.50,.66),1)):
    n=NT("FX_River"+nm); al_=n.attr("along"); fl_=n.f("FRACT",n.f("ADD",n.f("SUBTRACT",n.f("MULTIPLY",al_,2.5),n.f("MULTIPLY",n.prop("river_t"),1.)),n.attr("ph"))); a=n.f("MULTIPLY",n.f("LESS_THAN",al_,n.prop("river")),n.mr(fl_,.0,.5,.35,1.)); a=n.f("MULTIPLY",a,n.mr(al_,1.,.65)); RM=n.fin(n.mixs(a,n.transp(),n.bsdf(col=lq,rough=.12,ec=lq,es=.35))); RM.surface_render_method="DITHERED"; vs=[];fs=[];al=[];ph=[]
    for i in range(o0,18,2):
        fi=R(6+i*168/17.)
        b=len(vs); h=(i*.37)%1
        for k in range(40):
            t=k/39; z=.95+3.1*t; r0=1.50*math.sqrt(max(.02,1-((z-2.45)/2.10)**2)); f2=fi+.10*sin(t*7+i); c=V((r0*cos(f2),r0*sin(f2),z)); w=.050*(1-.55*t)*(1+.3*sin(t*19+i*2))
            for j in range(6): q_=j/6*6.283; vs.append((c.x+w*cos(q_),c.y+w*sin(q_)*.6,c.z+w*.2*sin(q_))); al.append(t); ph.append(h)
        fs+=[(b+6*k+j,b+6*k+(j+1)%6,b+6*k+6+(j+1)%6,b+6*k+6+j) for k in range(39) for j in range(6)]
    o=mesh("RIVER_"+nm,vs,fs,RM,"06_FX_In"); o.parent=IN; o.visible_shadow=False
    for q,a_ in(("along",al),("ph",ph)): at=o.data.attributes.new(q,"FLOAT","POINT"); at.data.foreach_set("value",np.array(a_,np.float32))
'''
open("m_fx.py","w").write(s)
a=open("anim.py").read()
def r(x,y,n=1):
    global a
    if x not in a: print("MISSING anim:",x[:100]); return
    a=a.replace(x,y,n)
r('eye_glow=0.,eye_heat=0.)','eye_glow=0.,eye_heat=0.,river=0.,river_t=0.)'); r('HK=0.,HRM=0.); s["p"]','HK=0.,HRM=0.,ems=1.); s["p"]')
r('s["HK"]=210; s["HRM"]=330','s["HK"]=230; s["HRM"]=150'); r('s["HRM"]=330*exp(-u/10)','s["HRM"]=150*exp(-u/10)')
# blast 1: bigger smoke that stays over the missing head
r('p["bl_g"]=2.6*(1 if u<10 else exp(-(u-10)/14)); p["bl_d"]=.85; s["LB"]=1900','p["bl_g"]=1.5*(1 if u<9 else exp(-(u-9)/6)); p["bl_d"]=1.9; s["LB"]=1500')
r('V((.62,.62,.62))) if u>2 else None; p["pf_t"]=u*.05; p["pf_d"]=7.','V((.85,.85,.80))*(.7+.3*ss(u,2,14))) if u>2 else None; p["pf_t"]=u*.05; p["pf_d"]=13.')
# S02 closer on the beetle
r('s["lens"]=35+50*ss(f,132,160)','s["lens"]=35+80*ss(f,132,160)'); r('CP+V((-.07,.00,.01)),ss(f,148,166)','CP+V((-.015,-.01,.005)),ss(f,148,166)')
# blast 2
r('p["bl_g"]=3.0*exp(-max(0,u-4)/3.2); p["bl_d"]=.9*(1-ss(f,370,379)); s["LB"]=620','p["bl_g"]=1.5*exp(-max(0,u-3)/2.4); p["bl_d"]=2.6*(1-ss(f,371,380)); s["LB"]=480')
r('s["HK"]=190; s["HRM"]=300','s["HK"]=200; s["HRM"]=150'); r('s["HRM"]=200*k','s["HRM"]=90*k')
# macro of the flap: fire has shape, flap is lit
r('s["IN"]=dict(key=420,fill=330,rim=320,top=160,fire=150,fuel=110); p["flow"]=521*.02','k7=ss(f,538,552); p["fi_gain"]=2.-1.05*k7; p["fi_fill"]=.2-.20*k7; p["heat"]=.2*(1-k7); s["IN"]=dict(key=420+700*k7,fill=330,rim=320,top=160,fire=150-95*k7,fuel=110); p["flow"]=521*.02')
r('p["fi_fill"]=.2+.35*ss(f,600,622)','p["fi_fill"]=.0+.22*ss(f,600,622)'); r('s["IN"]=dict(key=420*a+20,fill=330*a+25,rim=320*a,top=160*a,fire=(150+130*ss(f,612,625))*a','s["IN"]=dict(key=1120*a+8,fill=330*a+8,rim=320*a,top=160*a,fire=(55+45*ss(f,612,625))*a')
# S08
r('330*ss(f,708,726))','170*ss(f,708,726))'); r('s["IN"]=dict(key=330*a*(1-.5*h),fill=150*a,rim=200*a,top=90*a,fire=(40+70*h)*a,fuel=40)','s["IN"]=dict(key=90*a*(1-.4*h)+160*ss(f,775,792),fill=60*a,rim=160*a,top=50*a,fire=(9+16*h)*a,fuel=40); p["fi_gain"]=2.6')
r('key=165+1000*a,fill=150+270*a,rim=200+200*a,top=90+400*a,fire=110*(1-a)+(20+200*(bang*(1-hum)+.5*hum))*a','key=205+960*a,fill=60+330*a,rim=160+200*a,top=50+400*a,fire=25*(1-a)+(6+90*(bang*(1-hum)+.45*hum))*a')
r('s["climbv"]=fl>0; p["climb"]=(.03+.14*fl)+.012*sin(f*.7)*fl','p["river"]=1.02*ss(f,878,902); p["river_t"]=(f-878)*.075')
r('FX_FLARE=not s["flare"]','RIVER_W=s["p"]["river"]<.01,RIVER_C=s["p"]["river"]<.01,FX_FLARE=not s["flare"]')
# S10
r('s["HK"]=260*(1-ss(f,977,980)); s["HRM"]=420','s["HK"]=300*(1-ss(f,977,980)); s["HRM"]=45')
# S11: ember big while far, seen from above, beetle body centred
r('s["emb"]=ep; p["ember"]','s["emb"]=ep; s["ems"]=kf(f,[(1028,7.),(1040,5.),(1060,1.15)]); p["ember"]'); r('(1052,(.62,-.6,.16)),(1064,M1-EP)','(1050,(.60,-.62,.42)),(1057,(.45,-.35,.22)),(1064,M1-EP)')
r("V((0,-.26*K['BS'],.30*K['BS']))","V((0,-.68*K['BS'],.30*K['BS']))"); r('a(O["EMBER"],"location"','a(O["EMBER"],"scale",(s["ems"],)*3); a(O["EMBER"],"location"'); r('M3=CP+V((.30,-.05,.085))','M3=CP+V((.36,-.06,.090))')
# S12
r('EYT=C1+V((-1.18,.03,.235))','EYT=C1+V((-1.18,.03,.130))'); r('CP+V((0,0,.050)),ss(f,1119,1136)','CP+V((0,0,.031)),ss(f,1119,1136)'); r('s["fst"]=7.; yaw','s["fst"]=11.; yaw')
open("anim.py","w").write(a); print("patched")
