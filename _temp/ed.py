import re
def ed(f,*P):
    s=open(f,encoding='utf-8').read()
    for a,b in P:
        if a not in s: print('MISSING',f,a[:70])
        s=s.replace(a,b)
    open(f,'w',encoding='utf-8').write(s)
ed('f1d_color.py',("sh=sst(.55,1.,sea)[...,None]; c=c*(1-sh)+sc_*sh; w=np.maximum(w,sea)","sh=(sst(.1,.95,G(sea,130))*np.maximum(w,sst(.55,1.,sea)))[...,None]; sh=np.maximum(sh,(sst(.02,.5,G(miss,50))*sst(.55,1.,sea))[...,None]); c=c*(1-sh)+sc_*sh; w=np.maximum(w,sea)"))
ed('f10_airman.py',("c=mixc(nt,1.,boxtex(nt,LE['d'],sc_,'sRGB'),tint,'MULTIPLY');","h_=N('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value=.55; L(boxtex(nt,LE['d'],sc_,'sRGB'),h_.inputs['Color']); c=mixc(nt,1.,h_.outputs[0],tint,'MULTIPLY');"),
 ("(.50,.50,.44,1)","(.46,.44,.40,1)"),("le=mixc(nt,1.,boxtex(nt,LE['d'],4.,'sRGB'),(.26,.25,.22,1),'MULTIPLY')","h_=N('ShaderNodeHueSaturation'); h_.inputs['Saturation'].default_value=.5; L(boxtex(nt,LE['d'],4.,'sRGB'),h_.inputs['Color']); le=mixc(nt,1.,h_.outputs[0],(.22,.205,.185,1),'MULTIPLY')"),
 ("cloth('M_Web',(.36,.33,.24,1)","cloth('M_Web',(.17,.145,.095,1)"),("cloth('M_Scarf',(.74,.68,.56,1),LI,5.,.7,.35)","cloth('M_Scarf',(.60,.53,.42,1),LI,5.,.75,.18)"),
 ("L(nm.outputs[0],b.inputs['Normal']); L(mixc(nt,.5","wv=N('ShaderNodeTexNoise'); wv.inputs['Scale'].default_value=9; wv.inputs['Detail'].default_value=3; wv.inputs['Distortion'].default_value=.8; ms=N('ShaderNodeMapping'); ms.inputs['Scale'].default_value=(3.2,.55,1); L(u.outputs[0],ms.inputs[0]); L(ms.outputs[0],wv.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Distance'].default_value=.02; bp.inputs['Strength'].default_value=.8 if trans else .15; L(wv.outputs[0],bp.inputs['Height']); L(nm.outputs[0],bp.inputs['Normal']); L(bp.outputs[0],b.inputs['Normal']); L(mixc(nt,.5"))
ed('f11_look.py',("Z0,Z1=1500.,1900.","Z0,Z1=1500.,1800."),("th=.10+.62*q**.8","th=.10+.50*q**2.4"),
 ("return 5+26/(1+math.exp((z+24)/2.2))","return 7+125/(1+math.exp((z+24)/1.6))"),("while z>-95","while z>-58"),("radius=random.uniform(.010,.024)","radius=random.uniform(.007,.015)"),("ns.noise_dimensions='4D'; L(tc.outputs['Object']","ns.noise_dimensions='4D'; L(tc.outputs['Object']"))
ed('f13_assets.py',("mr(nt,M(nt,'SUBTRACT',sp.outputs[0],sp.outputs[2]),.10,.18),mr(nt,sp.outputs[0],.16,.26)","mr(nt,M(nt,'SUBTRACT',sp.outputs[0],sp.outputs[2]),.02,.06),mr(nt,sp.outputs[0],.12,.20)"),
 ("mr(nt,vo.outputs['Distance'],.0,.05,1.,0.)","mr(nt,vo.outputs['Distance'],.0,.022,1.,0.)"),("(.74,.77,.80,1); b.inputs['Roughness'].default_value=.75","(.40,.46,.54,1); b.inputs['Roughness'].default_value=.75"),("random.uniform(.035,.11)","random.uniform(.018,.045)"),("range(9): o=D.objects.new(f'PINE_B","range(16): o=D.objects.new(f'PINE_B"),("i/9*6.28+.4; R_=random.uniform(16,55)","i/16*6.28+.4; R_=random.uniform(12,48)"),
 ("+.28,cl=True),g1.inputs[0])","+.42,cl=True),g1.inputs[0])"))
ed('f12_shots.py',("(-.40+.07*n1(320,t*1.5),.62+.06*n1(321,t*1.5),.30+.10*n1(322,t*1.6))","(-.245+.05*n1(320,t*1.5),.70+.05*n1(321,t*1.5),.20+.10*n1(322,t*1.6))"),("(.47+.08*n1(323,t*1.5),.46+.08*n1(324,t*1.6),.06+.13*n1(325,t*1.5))","(.315+.05*n1(323,t*1.5),.60+.06*n1(324,t*1.6),.08+.12*n1(325,t*1.5))"),
 ("[(288,9.5),(299,3.6),(306,1.95),(314,1.75),(337,2.35)],3)","[(288,7.5),(299,1.9),(306,.62),(314,.50),(337,1.15)],3)"),("SUN((.45,.55,-.70),(-.5,-.4,-.6),sky=1.35)","SUN((.45,.55,-.70),(-.5,-.4,-.6),sky=1.35,amb=.85)"),
 ("a=S(f,478,482.5)","a=S(f,472,481)"),("glow=(1.25*math.exp(-k/17)+.12)","glow=(.95*math.exp(-k/12)+.10)"),
 ("SUN((.50,.50,-.70),(-.6,-.6,-.3),sky=1.15,amb=.6)","SUN((.50,.50,-.70),(-.6,-.6,-.3),sky=.95,amb=.40,key=5.)"),("C['glint']=.25+1.7*math.exp(-((f-758.5)/2.4)**2)+.45*S(f,757,760)","C['glint']=.08+.55*math.exp(-((f-758.5)/2.4)**2)+.14*S(f,757,760)"),
 ("(1979 ","(1979 ") if False else ("(979,1.5),(1042,3.6),(1100,5)])","(979.45,1.5),(979.55,9.),(1100,12)])"),
 ("min(.62,T*26)*(1-.45*S(T,.2,.6))","min(.36,T*22)*(1-.70*S(T,.12,.5))"),("a=.14):","a=.06):"),("floordust(f,20,.10)","floordust(f,20,.05)"),("floordust(f,26,.13)","floordust(f,26,.06)"),("floordust(f,26,.13*","floordust(f,26,.06*"),
 ("SUN(SD,(-.2,.9,-.3),amb=.75,sky=1.5,key=9)","SUN(SD,(-.2,.9,-.3),amb=.65,sky=1.7,key=9)"),("SUN(SD,(-.2,.9,-.3),amb=.75,sky=1.5,key=10,rime=4.)","SUN(SD,(-.2,.9,-.3),amb=.65,sky=2.0,key=10,rime=4.)"),
 ("SUN(SD,(.1,.9,-.35),amb=.55,sky=1.5,key=11,rime=2.2)","SUN(SD,(.1,.9,-.35),amb=.30,sky=.75,key=6.,rime=1.4)"),("SUN(SD,(.1,.9,-.35),amb=.55,sky=1.6,key=11,rime=2.2)","SUN(SD,(.1,.9,-.35),amb=.30,sky=lerp(.75,1.9,S(f,992,1026)),key=6.,rime=1.4)"),("sky=lerp(1.6,1.1,S(f,1050,1066)),key=8)","sky=lerp(1.9,1.1,S(f,1050,1066)),key=8)"),
 ("C.update(sat=.74,shaft=.25,fill=.8)","C.update(sat=.74,shaft=.25,fill=.35)"),("C.update(sat=.74,shaft=.34,fill=.8)","C.update(sat=.74,shaft=.30,fill=.45)"),("118-14*u","84-12*u"),
 ("2.2+age*9+g.random(),(.075,.07,.07),(1-age)**1.3*.95","2.8+age*13+g.random()*1.5,(.17,.16,.16),(1-age)**.8*1.0"))
ed('f12_bake.py',("if s==584: return (*A_,*GND,'W_Outline'),('RB_Hose','RB_Scarf2')","if s==584: return (*A_,*GND,'W_Outline'),('RB_',)"),("if s in(894,917): return (*A_,'ST_','SUNDISC'","if s==894: return (*A_,'ST_','SUNDISC','PUFF_','L_StFill'),('RB_Scarf','ST_Shards')\n    if s==917: return (*A_,'ST_','SUNDISC'"),("'L_StFill'),('RB_Scarf',)","'L_StFill'),('RB_Scarf','ST_Intact')"),
 ("if s in(950,980): return ('AIRMAN','HELMET','NECK','ST_','SUNDISC','SHAFT','PUFF_','L_StFill'),()","if s in(950,980): return ('AIRMAN','HELMET','NECK','ST_','SUNDISC','SHAFT','PUFF_','L_StFill'),('ST_Intact',)"),("if s==1043: return (*A_,'ST_','SHAFT','PUFF_','L_StFill'),()","if s==1043: return (*A_,'ST_','SHAFT','PUFF_','L_StFill'),('ST_Intact',)"),
 ("a((sc,'[\"glint\"]',0,C['glint']))","a((WN,'nodes[\"SKYROT\"].inputs[2].default_value',2,math.pi if 893.6<f<1071.5 else 0.)); a((sc,'[\"glint\"]',0,C['glint']))"))
