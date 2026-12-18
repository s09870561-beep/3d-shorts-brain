import bpy
def run(out,pct=50,spp=16,tent=.008,grip=1.,dof=(.183,6.),**c):
    ar={"__name__":"arm"};exec(compile(open(r"D:\3d shorts\skintag\scripts\arm_set.py",encoding="utf8").read(),"arm_set.py","exec"),ar)
    bpy.app.driver_namespace["ar"]=ar;i=ar["build"](tent=tent,grip=grip);ar["mx"]["world"]();ar["lights"](i["anchor"]);ar["cam"](i["anchor"],dof=dof,**c);ar["mx"]["settings"](pct,spp)
    return i,ar["mx"]["still"](out)
