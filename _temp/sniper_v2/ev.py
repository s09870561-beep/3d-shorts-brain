import bpy
for f in (1,129,188,192,197,230,265,266,424,1000,1185): bpy.context.scene.frame_set(f); print("EV",f,round(bpy.data.lights["BOUNCE_S03"].energy,3))
