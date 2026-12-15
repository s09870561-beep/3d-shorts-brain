# one-time edits that give the v2 materials the controls the animation needs (safe to run twice)
import os
os.chdir("D:/3d shorts/dragon/scripts/v2")
def ed(p,reps):
    s=open(p).read()
    for a,b in reps:
        if b in s: continue
        assert a in s,(p,a[:80]); s=s.replace(a,b,1)
    open(p,"w").write(s)
ed("inner2.py",[
 ('def liq(name,ca,cb,em):\n    n=NT(name); P_=n.tc("Object"); t=','def liq(name,ca,cb,em,lv):\n    n=NT(name); P0_=n.tc("Object"); P_=n.vf("SUBTRACT",P0_,n.comb(0.,0.,n.prop("flow"))); t='),
 ('return n.fin(n.bsdf(col=c,rough=.06,coat=1.,coatr=.02,ec=c,es=em,nrm=n.bump(t,.25,.06)))\nLQ=','sh=n.bsdf(col=c,rough=.06,coat=1.,coatr=.02,ec=c,es=em,nrm=n.bump(t,.25,.06)); x_,y_,z_=n.sep(P0_)[0:3]; m=n.fin(n.mixs(n.f("LESS_THAN",n.f("ADD",z_,n.f("MULTIPLY",n.f("SINE",n.f("ADD",n.f("MULTIPLY",x_,7.),n.f("MULTIPLY",n.prop("flow"),9.))),.035)),n.prop(lv)),n.transp(),sh)); m.surface_render_method="DITHERED"; return m\nLQ='),
 ('(.80,.79,.75),.30),1:','(.80,.79,.75),.30,"lvl_w"),1:'),('(.02,.52,.66),.85)}','(.02,.52,.66),.85,"lvl_c")}')])
ed("wyvern.py",[
 ("dict(wy_heat=0.,wy_head=0.,wy_open=0.,wy_mouth=0.)","dict(wy_heat=0.,wy_head=0.,wy_open=0.,wy_mouth=0.,soot=0.,headless=0.,eye_lit=1.5)"),
 ("    nm=n.nmap(n.img(tx[\"nor\"],uv,True),1.25);","    if \"head\" in name:   # soot after a misfire\n        so=n.f(\"MULTIPLY\",n.prop(\"soot\"),n.f(\"MULTIPLY\",n.mr(d((0,-1.25,5.35),(1,1,1)),1.15,.55,smooth=True),n.mr(n.noise(P_,5.,4,.6),.22,.50,.45,1.))); c=n.mix(so,c,(.0045,.0042,.0042))\n    nm=n.nmap(n.img(tx[\"nor\"],uv,True),1.25);"),
 ("    b=n.bsdf(col=c,rough=ro,nrm=nrm,spec=.5,**kw)\n    if wing:","    if \"head\" in name: kw[\"es\"]=n.f(\"MULTIPLY\",kw[\"es\"],n.f(\"SUBTRACT\",1.,n.f(\"MULTIPLY\",so,.85))); ro=n.f(\"ADD\",n.f(\"MULTIPLY\",ro,n.f(\"SUBTRACT\",1.,so)),n.f(\"MULTIPLY\",so,.92))\n    b=n.bsdf(col=c,rough=ro,nrm=nrm,spec=.5,**kw)\n    if \"head\" in name:   # the head can be blown away: everything past a ragged line on the neck\n        g_=n.f(\"MULTIPLY\",n.prop(\"headless\"),n.f(\"LESS_THAN\",n.f(\"ADD\",py,n.f(\"MULTIPLY\",n.f(\"SUBTRACT\",n.noise(P_,9.,3),.5),.35)),-.62)); m_=n.fin(n.mixs(g_,b,n.transp())); m_.surface_render_method=\"DITHERED\"; return m_\n    if wing:"),
 ("ec=c,es=EYE_GLOW)","ec=c,es=n.prop(\"eye_lit\"))")])
ed("beetle2.py",[
 ("    return n.fin(n.bsdf(col=c,rough=n.mr(mic,.3,.7,rough*1.35,rough*1.0)","    sh=(n.bsdf(col=c,rough=n.mr(mic,.3,.7,rough*1.35,rough*1.0)"),
 ("nrm=n.bump(h,.40,.010 if ridge else .004)))\nEL2","nrm=n.bump(h,.40,.010 if ridge else .004))); xr=n.prop(\"beetle_xray\"); a_=n.f(\"ADD\",n.f(\"SUBTRACT\",1.,xr),n.f(\"MULTIPLY\",xr,n.f(\"ADD\",.10,n.f(\"MULTIPLY\",n.f(\"POWER\",lw.outputs[\"Facing\"],1.5),.6)))); m=n.fin(n.mixs(a_,n.transp(),sh)); m.surface_render_method=\"DITHERED\"; return m\nEL2"),
 ("n.noise(T,38,3,out=\"Color\")","n.noise(TS,38,3,out=\"Color\")"),
 ("n.vf(\"MULTIPLY\",wv,(230.,230.,26.))","n.vf(\"MULTIPLY\",n.vf(\"SUBTRACT\",wv,n.comb(0.,0.,n.f(\"MULTIPLY\",n.prop(\"jet_t\"),1.4))),(230.,230.,26.))"),
 ("n.mr(zz,1.12,1.0)))","n.f(\"MULTIPLY\",n.mr(zz,1.12,1.0),n.mr(n.f(\"SUBTRACT\",n.prop(\"jet_f\"),zz),0.,.12))))")])
ed("breath.py",[
 ('speed=9.,name="BREATH"):','speed=9.,name="BREATH",calm=False):'),
 ('ragged=n.mr(zp,0.,1.6,.25,1.5);','ragged=n.mr(zp,0.,L*.8,.10,.62) if calm else n.mr(zp,0.,1.6,.25,1.5);'),
 ('    hot=n.f("MINIMUM",n.f("MULTIPLY",tm,n.mr(zp,0.,L,1.0,.66)),1.05)\n','    hot=n.f("MINIMUM",n.f("MULTIPLY",tm,n.mr(zp,0.,L,1.0,.66)),1.05)\n    if calm: dia=n.f("MULTIPLY",n.f("POWER",n.f("ABSOLUTE",n.f("SINE",n.f("MULTIPLY",n.f("POWER",zp,.8),2.6))),6.),n.f("MULTIPLY",n.mr(rr,.75,.0,smooth=True),n.mr(zp,L*.55,.5))); hot=n.f("ADD",n.f("MULTIPLY",hot,.86),n.f("MULTIPLY",dia,.42))   # shock diamonds: a steady supersonic flame\n'),
 ('n.mr(zp,0.,2.5,34.,8.)','n.mr(zp,0.,2.5,34.,10. if calm else 8.)')])
print("patched")
