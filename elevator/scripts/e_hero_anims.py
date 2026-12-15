"""Import Mixamo clips (MX_<clip>) and bake them onto HeroArm as HERO_<clip> actions."""
import bpy, os
D = bpy.data
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
MXC = coll("_MX")
DIR = r"D:\3d shorts\assets\mixamo\elevator"
clips = [f[5:-4] for f in sorted(os.listdir(DIR)) if f.startswith("elev_") and f.endswith(".fbx")]
for clip in clips:
    if D.objects.get("MX_" + clip): continue
    before = set(D.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(DIR, f"elev_{clip}.fbx"), automatic_bone_orientation=False)
    new = [o for o in D.objects if o not in before]
    a = next(o for o in new if o.type == 'ARMATURE')
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        MXC.objects.link(o)
    a.name = "MX_" + clip; a.animation_data.action.name = "MXA_" + clip
    a.hide_render = True
MXC.hide_render = True   # some clips were downloaded with skin: their meshes must never render
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name == "_MX": lc.hide_viewport = True
bpy.context.view_layer.update()
exec(open(r"D:\3d shorts\elevator\scripts\e_retarget.py").read())
out = {}
for clip in clips:
    if D.actions.get("HERO_" + clip) and not globals().get("FORCE_REBAKE"):
        continue
    name, n = bake(clip, strip_xy=True, strip_z=False)
    out[clip] = n
print("baked:", out)
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name == "_MX": lc.exclude = True
