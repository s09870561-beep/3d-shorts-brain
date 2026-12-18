import bpy,sys,os
p=r"D:\3d shorts\beesting\scripts\bs_anim.py";ns={"__name__":"bs","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);ns["build_all"]();G=ns["G"]
out=r"D:\3d shorts\_temp\bs_fix";os.makedirs(out,exist_ok=True)
for f in range(618,634,3):
    ns["pose"](f);bpy.context.view_layer.update();I=G["cam"].matrix_world.inverted()
    print("BEE",f,[[round(v,1) for v in I@b["mesh"].matrix_world.translation] for b in G["bees"]],flush=True)
    for b in G["bees"][:1]: print(type(b),list(b.keys())[:12])
X=ns.get("CX1") or G.get("CX1")
import types
for f in (646,650,652,654,656,658,660,663,666,670,674,678):
    ns["pose"](f);print("CARD",f,[round(v,1) for v in G["card"].matrix_world.translation],flush=True)
ns["mx"]["settings"](20,6)
T=[float(x) for x in sys.argv[sys.argv.index("--")+1].split(",")]
for f in T:
    ns["pose"](f);bpy.context.scene.render.filepath=f"{out}/t{f:08.3f}.png";bpy.ops.render.render(write_still=True)
