exec(open("patch_c.py").read().split("sub(\"m_dragon.py\"")[0])
sub("m_fx.py",[
 ('n.ramp(n.mr(fl,.1,1.3),FRAMP)','n.ramp(n.mr(fl,.1,1.3),[(0,(.7,.10,0)),(.3,(1,.20,.003)),(.7,(1,.36,.02)),(1,(1,.60,.10))])'),
 ('[(.35,(1,.10,.0)),(.65,(1,.42,.05))]),n.f("MULTIPLY",n.prop("ember"),2.6)','[(.35,(1,.14,.0)),(.65,(1,.48,.04))]),n.f("MULTIPLY",n.prop("ember"),1.7)'),
 ('[(0,(1,.06,0)),(1,(1,.24,.004))]','[(0,(1,.14,0)),(1,(1,.36,.006))]')])
a=open("anim.py").read()
def r(x,y,n=1):
    global a
    if x not in a: print("MISSING anim:",x[:100]); return
    a=a.replace(x,y,n)
r('s["HT"]+V((.05,-.12,.12))','s["HT"]+V((-.26,-.28,.34))'); r('s["LB"]=1500*exp','s["LB"]=850*exp'); r('EP=beetle(.045,0)[0]','EP=beetle(.026,0)[0]')
r('s["HK"]=230; s["HRM"]=150','s["HK"]=230; s["HRM"]=85'); r('s["HRM"]=150*exp(-u/10)','s["HRM"]=85*exp(-u/10)'); r('s["HK"]=200; s["HRM"]=150','s["HK"]=200; s["HRM"]=70')
r('C1=CP+V((.40,-.02,.004)); EYT=C1+V((-1.18,.03,.075))','C1=CP+V((.40,-.02,-.018)); EYT=CP+V((-.78,.01,.079))')
open("anim.py","w").write(a); print("patched")
