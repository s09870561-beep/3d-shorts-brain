import bpy,time
p=r"D:\3d shorts\blister\scripts\bl_foot.py";ns={"__name__":"bl","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);t=time.time();print("BUILT",ns["build"](),round(time.time()-t,1));G=ns["G"];V=ns["Vector"]
print("C",G["C"],G["Nn"],"skfit",G["skfit"]);print("SHOE",G["shoeparts"]);P=G["Pfoot"];print("FOOTB",P.min(0),P.max(0),len(P))
ns["mx"]["settings"](50,12);ns["vis"](G["shoe"],False)
def r(n): 
    t=time.time();bpy.context.view_layer.update();bpy.context.scene.render.filepath=rf"D:\3d shorts\blister\stills\{n}.png";bpy.ops.render.render(write_still=True);print("R",n,round(time.time()-t,1))
C=G["C"];Nn=G["Nn"];
def cam(d,az,el,lens,up=0): ns["rig"](G["cam"],C+V((0,0,up)),d,az,el,lens,jit=0)
ns["set_raw"](0);ns["set_roof"](1.,dent=.14,dpos=(.35,.1));ns["set_tweezers"]((0,0,0),(0,1,0),(1,0,0),.1,False)
ns["needle_at"](ns["loc"](.35,.1,.62),Nn+G["U"]*.9+V((0,0,.55)));ns["set_run"](0);cam(17,150,10,50,1.2);r("a1")
ns["set_raw"](1.);Q=ns["set_roof"](.15,rip=.62);e=ns["roof_edge"](Q);ns["set_tweezers"](e,Nn*.9+V((0,0,.8))+G["U"]*.5,G["U"],.03);ns["needle_at"]((0,0,0),(0,0,1),False);ns["set_run"](.8);cam(14,150,12,60,.6);r("a2")
ns["set_roof"](1.);ns["set_raw"](0);ns["set_tweezers"]((0,0,0),(0,1,0),(1,0,0),.1,False);ns["set_run"](0);ns["set_strips"](1.);cam(24,150,10,50,2.);r("a3")
ns["set_strips"](0);ns["set_xray"](1.,0.,1.);cam(42,100,8,45,3);r("a4")
