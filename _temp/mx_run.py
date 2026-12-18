import bpy
def run(out,pct=50,spp=16,loc=(1.05,-8.0,1.9),aim=(.10,0,.85),lens=40):
    ns={"__name__":"macro"};exec(compile(open(r"D:\3d shorts\skintag\scripts\macro_set.py",encoding="utf8").read(),"macro_set.py","exec"),ns)
    bpy.app.driver_namespace["mx"]=ns;i=ns["build"]();ns["world"]();ns["lights"]();ns["cam"](loc,aim,lens);ns["settings"](pct,spp)
    return i,ns["still"](out)
