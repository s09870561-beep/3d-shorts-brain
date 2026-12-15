import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector
sc = bpy.context.scene; cam = sc.camera
pts = {"(-6,8)": (-6, 8, 0.5), "(-4.5,8)": (-4.5, 8, 0.5), "(-3,8)": (-3, 8, 0.5), "(-1.5,8)": (-1.5, 8, 0.5), "(-4.5,6.7)": (-4.5, 6.7, 0.5), "(-4.5,9.6)": (-4.5, 9.6, 0.5), "(-5.2,4)": (-5.2, 4.0, 0.5)}
for f in (12, 24, 36, 48, 60, 108, 161, 206):
    sc.frame_set(f); print("D2|", f, " ".join(f"{n}:({w2c(sc,cam,Vector(p)).x:.2f},{1-w2c(sc,cam,Vector(p)).y:.2f})" for n, p in pts.items()))
