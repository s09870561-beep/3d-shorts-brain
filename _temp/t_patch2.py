import bpy
sc = bpy.context.scene
O = bpy.data.objects
exec(open('D:/3d shorts/_temp/t_red.py').read())
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
sc.render.resolution_percentage = 25
sc.render.use_motion_blur = False
sc.eevee.taa_render_samples = 8
sc.frame_set(352)
p = O['ICE_PATCH']
print('col after frame_set', tuple(p.color))
sc.render.filepath = 'D:/3d shorts/snowsniper/_check/t2_handler.png'
bpy.ops.render.render(write_still=True)
print('col after render', tuple(p.color))
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_post.clear()
p.color = (0.48, 0, 0, 1)
sc.render.filepath = 'D:/3d shorts/snowsniper/_check/t2_direct.png'
bpy.ops.render.render(write_still=True)
p.color = (1, 1, 1, 1)
sc.render.filepath = 'D:/3d shorts/snowsniper/_check/t2_full.png'
bpy.ops.render.render(write_still=True)
print('T2 DONE')
