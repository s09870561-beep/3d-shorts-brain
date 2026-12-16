import bpy,sys,os
ns={"__name__":"ing"};exec(compile(open(r"D:\3d shorts\ingrown\scripts\ing_set.py",encoding="utf8").read(),"ing_set.py","exec"),ns)
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
ns["build"]();ns["mx"]["settings"](40,16);O=r"D:\3d shorts\ingrown\stills\sky";os.makedirs(O,exist_ok=True)
for l in("candy",):
    ns["sky"](l)
    for f in(225,459): ns["pose"](f);bpy.context.scene.render.filepath=f"{O}\\{l}_{f}.png";bpy.ops.render.render(write_still=True)
print("LOOKS DONE")
