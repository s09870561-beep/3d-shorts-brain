import bpy, time, sys
sc = bpy.context.scene; r = sc.render
r.resolution_percentage = 50; r.use_overwrite = True
r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_management = "FOLLOW_SCENE"
bg = sc.world.node_tree.nodes["Background"]; sun = bpy.data.objects["LGT_Sun_Overcast"].data
w_ad = sc.world.node_tree.animation_data; s_ad = sun.animation_data
wa, sa = w_ad.action, s_ad.action
w_ad.action = None; s_ad.action = None
out = "D:/3d shorts/_temp/p5/"
for tag, ws, ss in (("cur",0.198,0.887),("A",0.30,1.20),("B",0.42,1.20),("C",0.70,1.20)):
    bg.inputs[1].default_value = ws; sun.energy = ss
    sc.frame_set(45); r.filepath = out + "f45_" + tag + ".png"; t=time.time()
    bpy.ops.render.render(write_still=True); print("VAR|", tag, round(time.time()-t,1))
w_ad.action = wa; s_ad.action = sa
rim = bpy.data.objects["LGT_Rim_Cool"].data
for tag, e in (("rimon", rim.energy), ("rimoff", 0.0)):
    rim.energy = e; sc.frame_set(1800); r.filepath = out + "f1800_" + tag + ".png"
    bpy.ops.render.render(write_still=True); print("VAR|", tag)
