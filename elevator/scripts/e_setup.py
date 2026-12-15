"""Fresh project file: render settings + append asset library collections."""
import bpy, os
bpy.ops.wm.read_homefile(use_empty=True)
exec(open(r"D:\3d shorts\elevator\scripts\e_common.py").read())
sc = bpy.context.scene
sc.name = "Elevator"
sc.render.fps = FPS
sc.frame_start, sc.frame_end = 1, F(CUE["end"])
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
try:
    sc.render.engine = 'BLENDER_EEVEE'
except TypeError as e:
    print("engine:", e)
e = sc.eevee
e.taa_render_samples = 16
e.taa_samples = 8
sc.render.use_motion_blur = True
try:
    sc.render.motion_blur_shutter = 0.35
except Exception:
    pass
vs = sc.view_settings
try:
    vs.view_transform = 'AgX'
    vs.look = 'AgX - Punchy'
except TypeError:
    looks = [i.identifier for i in bpy.types.ColorManagedViewSettings.bl_rna.properties['look'].enum_items]
    print("looks:", looks)
sc.unit_settings.system = 'METRIC'

# append asset collections (kept excluded from view layer until placed)
LIB = r"D:\3d shorts\assets\elevator\elevator_asset_library.blend"
with bpy.data.libraries.load(LIB, link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c.startswith("ASSET_")]
lib_root = coll("_ASSETS")
for c in dst.collections:
    lib_root.children.link(c)
for lc in bpy.context.view_layer.layer_collection.children:
    if lc.name == "_ASSETS":
        for sub in lc.children:
            sub.exclude = True
print("assets:", [c.name for c in dst.collections])
bpy.ops.wm.save_as_mainfile(filepath=r"D:\3d shorts\elevator\elevator.blend", compress=True)
print("saved", bpy.data.filepath, "frames", sc.frame_start, sc.frame_end)
