# INSIDE lighting + the WITNESS camera (85 mm, fixed framing on the back hole; reused in S03-S06, S08, S09)
exec(open("D:/3d shorts/veins/scripts/common.py").read())
# oblique witness: 24 deg round to the right of the cut and a touch above, so the face recedes and the tip points at us
W_TGT=V((4.35,-.15,-2.55)); _d=V((math.sin(R(24)),-math.cos(R(24)),.09)).normalized(); W_POS=W_TGT+_d*19.; W_LENS=85.; W_FST=.05
def witness(): cam(W_POS,W_TGT,W_LENS,foc=(W_TGT-W_POS).length,fst=W_FST)
# world: the camera sees near-black; reflections see a soft studio (top softbox + warm side) so the steel reads as steel
old=D.worlds.get("InsideWorld")
if old: D.worlds.remove(old)
w=NT("InsideWorld","W"); lp=w.n("ShaderNodeLightPath").outputs[0]; dr=w.tc("Generated"); s_=w.sep(dr)
top=w.mr(s_[2],.55,.95,0.,1.,smooth=True); side=w.mr(w.vf("DOT_PRODUCT",dr,(-.6,-.5,.62)),.80,.93,0.,1.,smooth=True)
st=w.vf("ADD",w.vf("SCALE",(.85,.9,1.),sc=w.f("MULTIPLY",top,2.2)),w.vf("ADD",w.vf("SCALE",(1.,.75,.55),sc=w.f("MULTIPLY",side,3.)),(.035,.03,.032)))
b1=w.n("ShaderNodeBackground"); w.put(b1.inputs[0],st); b2=w.n("ShaderNodeBackground"); w.put(b2.inputs[0],(.03,.018,.02))
w.t.links.new(w.mixs(lp,b1.outputs[0],b2.outputs[0]),w.out.inputs[0]); sc.world=w.m
o_=D.objects.get("KEY_warm")
if o_ and o_.data.type!="SPOT": D.objects.remove(o_)
light("KEY_warm","SPOT",(-5.,-15.,8.),9000.,kelvin(3300),rad=2.5,aim_at=(4.6,0,-2.6),spot=19)
light("FILL_cool","AREA",(14.,-13.,-7.),420.,kelvin(7800),rad=9.,aim_at=(4.5,0,-2.9))
light("RIM_lumen","POINT",(4.5,1.15,.3),14.,kelvin(8500),rad=.25,shadow=True)
light("RIM_top","AREA",(5.,4.,12.),700.,kelvin(8000),rad=5.,aim_at=(4.5,0,-2.9))
witness()
compositor()
