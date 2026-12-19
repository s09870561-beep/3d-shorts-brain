import bpy
from mathutils import Vector
sc = bpy.context.scene
O = bpy.data.objects
p = O['ICE_PATCH']
print('patch', p.location, p.data.materials[:], len(p.data.vertices), 'colls', [c.name for c in p.users_collection])
for vl in sc.view_layers:
    def walk(lc, d=0):
        print('  ' * d, lc.name, 'excl', lc.exclude, 'hid', lc.hide_viewport, 'holdout', lc.holdout, 'indirect', lc.indirect_only)
        for c in lc.children: walk(c, d + 1)
    walk(vl.layer_collection)
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
sc.frame_set(350)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_post.clear()
try:
    bpy.app.handlers.render_pre.clear()
except Exception: pass
print('col', tuple(p.color))
p.color = (1.0, 1.0, 1.0, 1)
rig = O['CAM_RIG_MASTER']; cam = O['CAM']
rig.location = p.location + Vector((0.3, -0.3, 0.9))
rig.rotation_mode = 'QUATERNION'
rig.rotation_quaternion = (p.location - rig.location).to_track_quat('-Z', 'Y')
cam.location = (0, 0, 0); cam.rotation_euler = (0, 0, 0)
cam.data.lens = 24; cam.data.dof.use_dof = False
sc.render.resolution_percentage = 25
sc.render.use_motion_blur = False
sc.eevee.taa_render_samples = 8
sc.render.filepath = 'D:/3d shorts/snowsniper/_check/t_patch.png'
bpy.ops.render.render(write_still=True)
print('T DONE', cam.matrix_world.translation)
