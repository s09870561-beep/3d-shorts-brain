import bpy
p=r"D:\3d shorts\beesting\scripts\bs_anim.py"
for q,nm in((p,"new"),):
    ns={"__name__":"bs","__file__":q}
    for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
    exec(compile(open(q,encoding="utf8").read(),q,"exec"),ns)
    g=ns
    c=ns["al"]["curve"] if "curve" in ns.get("al",{}) else ns.get("curve")
    ex=ns.get("ex")
    print("KEYS",[k for k in ns if k in("CX1","curve","al","ex","bx")])
    import types
    fn=c or ns["cam2"].__globals__["curve"]
    old=fn({646:(30.,),655:(24.,),666:(8.,),674:(1.9,),678:(1.5,),684:(4.6,),691:(2.6,),700:(-8.,),712:(-40.,)});new=fn({646:(75.,),652:(44.,),657:(24.,),666:(8.,),674:(1.9,),678:(1.5,),684:(4.6,),691:(2.6,),700:(-8.,),712:(-40.,)})
    print("DIFF",[(f,round(float(new(f)[0] if hasattr(new(f),'__len__') else new(f))-float(old(f)[0] if hasattr(old(f),'__len__') else old(f)),3)) for f in range(660,712,2)])
