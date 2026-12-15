"""Snapshot the evaluated camera channels of the CURRENT cave.blend for every frame (locked-range source). Never saves."""
import bpy, json
sc = bpy.context.scene; rig = bpy.data.objects["CAM_RIG_MASTER"]; cam = bpy.data.objects["CAM_Main"]
out = {}
for f in range(1, sc.frame_end + 1):
    sc.frame_set(f)
    out[f] = list(rig.location) + list(rig.rotation_euler) + list(cam.location) + list(cam.rotation_euler) + [cam.data.lens]
json.dump(out, open("D:/3d shorts/_temp/cave_build/cam_locked.json", "w"))
print("SNAP", len(out))
