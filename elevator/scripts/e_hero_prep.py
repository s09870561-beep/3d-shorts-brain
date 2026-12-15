"""Hero: move into 'Hero' collection, flatten glTF hierarchy, apply transforms (feet at 0, metres), parent to HeroRig."""
import bpy
from mathutils import Matrix
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
D = bpy.data
vl = bpy.context.view_layer
for lc in vl.layer_collection.children['_ASSETS'].children:
    if lc.name == 'ASSET_Hero_Hoodie': lc.exclude = False
vl.update()
HERO = coll("Hero")
src = D.collections['ASSET_Hero_Hoodie']
arm = D.objects['GLTF_created_0']
meshes = [o for o in arm.children if o.type == 'MESH']
for o in [arm] + meshes:
    mw = o.matrix_world.copy()
    o.parent = None; o.matrix_world = mw
    for c in list(o.users_collection): c.objects.unlink(o)
    HERO.objects.link(o)
# delete the leftover glTF empties
for o in list(src.all_objects):
    if o.type == 'EMPTY': D.objects.remove(o, do_unlink=True)
vl.update()
bpy.ops.object.select_all(action='DESELECT')
for o in [arm] + meshes:
    o.select_set(True)
vl.objects.active = arm
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
for m in meshes:
    m.parent = arm; m.matrix_parent_inverse = arm.matrix_world.inverted()
    for md in m.modifiers:
        if md.type == 'ARMATURE': md.object = arm
arm.name = "HeroArm"; arm.data.name = "HeroArm"
for i, m in enumerate(meshes): m.name = f"HeroMesh_{i}"
rig = D.objects.get("HeroRig") or D.objects.new("HeroRig", None)
if rig.name not in HERO.objects: HERO.objects.link(rig)
rig.empty_display_type = 'PLAIN_AXES'
arm.parent = rig
for lc in vl.layer_collection.children['_ASSETS'].children:
    lc.exclude = True
import mathutils
pts = [m.matrix_world @ mathutils.Vector(v) for m in meshes for v in m.bound_box]
print("hero z range", round(min(p.z for p in pts), 3), round(max(p.z for p in pts), 3),
      "| hips z", round(arm.data.bones["mixamorig:Hips_21"].head_local.z, 3))
