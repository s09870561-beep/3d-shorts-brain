import bpy
sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for c in list(bpy.data.collections): bpy.data.collections.remove(c)
sc.render.resolution_x,sc.render.resolution_y,sc.render.resolution_percentage=1080,1920,100
sc.render.fps=30; sc.frame_start=1; sc.frame_end=1097; sc.frame_set(1)
try: sc.render.engine='BLENDER_EEVEE'
except TypeError: sc.render.engine='BLENDER_EEVEE_NEXT'
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
sc.render.image_settings.color_management='FOLLOW_SCENE'
for n in ["01_Terrain","02_Cutters","03_Characters","04_Aircraft","05_Station","06_FX","07_Lights_Cam","08_Asset_Anchors"]:
    sc.collection.children.link(bpy.data.collections.new(n))
bpy.ops.wm.save_as_mainfile(filepath=r"D:\3d shorts\freefall\freefall.blend")
