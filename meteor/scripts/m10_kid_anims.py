# Meteor reel - import local Mixamo clips and bake them onto KID_SRC_Rig as KID_<clip> actions
# (world-space delta retarget from elevator/scripts/e_retarget.py).
import bpy, os
D = bpy.data
MXC = D.collections.get('_MX') or D.collections.new('_MX')
if MXC.name not in bpy.context.scene.collection.children:
    bpy.context.scene.collection.children.link(MXC)
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name == '_MX': lc.exclude = False
DIR = r"D:\3d shorts\assets\mixamo"
CLIPS = {'idle': 'Breathing Idle.fbx', 'sit': 'Sitting Idle.fbx', 'run': 'Running (1).fbx',
         'crouch': 'Crouching Idle.fbx', 'terrified': 'Terrified.fbx'}
for clip, fn in CLIPS.items():
    if D.objects.get('MX_' + clip): continue
    before = set(D.objects)
    bpy.ops.import_scene.fbx(filepath=os.path.join(DIR, fn), automatic_bone_orientation=False)
    new = [o for o in D.objects if o not in before]
    a = next(o for o in new if o.type == 'ARMATURE')
    for o in new:
        for c in list(o.users_collection): c.objects.unlink(o)
        MXC.objects.link(o)
        o.hide_render = True
    a.name = 'MX_' + clip; a.animation_data.action.name = 'MXA_' + clip
bpy.context.view_layer.update()
TPL_NAME = 'KID_SRC_Rig'; ACT_PREFIX = 'KID_'; DUMMY_NAME = 'KID_RETARGET_DUMMY'
exec(open(r"D:\3d shorts\elevator\scripts\e_retarget.py").read())
out = {}
for clip in CLIPS:
    if D.actions.get('KID_' + clip) and not globals().get('FORCE_REBAKE'):
        continue
    name, n = bake(clip, strip_xy=True, strip_z=False)
    out[clip] = n
print('baked:', out)
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name == '_MX': lc.exclude = True
dm = D.objects.get(DUMMY_NAME)
if dm: dm.hide_viewport = True; dm.hide_render = True
