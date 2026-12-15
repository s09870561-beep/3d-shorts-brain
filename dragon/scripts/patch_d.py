exec(open("patch_c.py").read().split("sub(\"m_dragon.py\"")[0])
sub("m_fx.py",[
 ('LBL=lamp("BLAST_light",(0,0,0),0,(1,.48,.16),.5,None,"POINT")','LBL=lamp("BLAST_light",(0,0,0),0,(1,.48,.16),.5,None,"POINT"); LBL.data.volume_factor=.06'),
 ('(.13,.115,.105,1); v.inputs["Anisotropy"]','(.075,.065,.060,1); v.inputs["Anisotropy"]'),
 ('puffmat("FX_Puff",(.34,.33,.33),"pf")','puffmat("FX_Puff",(.12,.112,.105),"pf")'),
 ('n.ramp(n.mr(fl,.1,1.5),FRAMP)','n.ramp(n.mr(fl,.1,1.3),FRAMP)'),
 ('[(0,(1,.08,0)),(1,(1,.30,.02))]),es=n.f("MULTIPLY",em,1.5)','[(0,(1,.06,0)),(1,(1,.24,.004))]),es=n.f("MULTIPLY",em,1.15)'),
 ('[(.35,(1,.06,.0)),(.65,(1,.50,.12))]),n.f("MULTIPLY",n.prop("ember"),9.)','[(.35,(1,.10,.0)),(.65,(1,.42,.05))]),n.f("MULTIPLY",n.prop("ember"),2.6)'),('.0085,"06_FX_Ext",sub=2)','.0085,"06_FX_Ext",sub=4)'),
 ('tgt=(0,-.7,0)); HRM=','tgt=(0,-.7,0)); HK.data.volume_factor=.25; HRM=')])
a=open("anim.py").read()
def r(x,y,n=1):
    global a
    if x not in a: print("MISSING anim:",x[:100]); return
    a=a.replace(x,y,n)
r('p["bl_g"]=1.5*(1 if u<9 else exp(-(u-9)/6)); p["bl_d"]=1.9','p["bl_g"]=2.4*(1 if u<9 else exp(-(u-9)/6)); p["bl_d"]=1.1')
r('p["bl_g"]=1.5*exp(-max(0,u-3)/2.4); p["bl_d"]=2.6*','p["bl_g"]=2.4*exp(-max(0,u-4)/3.); p["bl_d"]=1.4*'); r('s["blast"]=8+u*2.6 if u<9 else 31.4+(u-9)*4.2','s["blast"]=13+u*2.4 if u<9 else 34.6+(u-9)*4.2')
r('s["HLT"]=.9 if f>146 else 2.','s["HLT"]=.25 if f>146 else 2.')
r('    if 156<f<193: walk(s,f)\n','    bp=beetle(*s["BE"])[0]; kb=ss(f,154,170); s["tgt"]=s["tgt"].lerp(bp.lerp(hp,.30),kb); s["foc"]=s["foc"]+((s["cam"]-bp).length-s["foc"])*kb; s["fst"]=s["fst"]+6*kb\n    if 156<f<193: walk(s,f)\n')
r('p["flap_glow"]=.25*ss(f,556,580)','p["flap_glow"]=.75*ss(f,556,572)'); r('p["flap_glow"]=.25+.75*ss(f,612,640)-.75*','p["flap_glow"]=.75+.25*ss(f,612,640)-.75*')
r('EP=beetle(.135,0)[0]','EP=beetle(.045,0)[0]'); r('(1040,5.),(1060,1.15)','(1040,4.),(1050,2.2),(1060,.8)'); r('M2=CP+V((.68,-.46,.20))','M2=CP+V((.54,-.34,.15))')
r('EYT=C1+V((-1.18,.03,.130))','EYT=C1+V((-1.18,.03,.075))')
open("anim.py","w").write(a); print("patched")
