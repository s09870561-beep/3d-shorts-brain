"""Snow sniper: scene settings, collections, camera rig, asset sources.
Run inside Blender (GUI via MCP): exec(open(r'D:/3d shorts/snowsniper/scripts/b0_base.py').read())
Idempotent: safe to run again.
"""
import bpy, math

sc = bpy.context.scene
N = 1053
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = 30
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920
sc.render.resolution_percentage = 100
for eng in ('BLENDER_EEVEE_NEXT', 'BLENDER_EEVEE'):
    try:
        sc.render.engine = eng
        break
    except TypeError:
        pass
vs = sc.view_settings
sc.display_settings.display_device = 'sRGB'
vs.view_transform = 'AgX'
try:
    vs.look = 'AgX - Medium High Contrast'
except TypeError:
    vs.look = 'Medium High Contrast'
vs.exposure = 0.0
vs.gamma = 1.0
sc.render.use_motion_blur = True
sc.render.motion_blur_shutter = 0.5
ee = sc.eevee
for k, v in (('taa_render_samples', 48), ('use_shadows', True), ('use_raytracing', True),
             ('shadow_ray_count', 1), ('shadow_step_count', 6), ('use_volumetric_shadows', True),
             ('volumetric_tile_size', '4'), ('volumetric_end', 400.0), ('shadow_pool_size', '1024')):
    try:
        setattr(ee, k, v)
    except Exception as e:
        print('eevee skip', k, e)
sc.unit_settings.system = 'METRIC'

# collections
NAMES = ['01_Terrain', '02_Cutters', '03_Characters', '04_Props', '05_FX', '06_Lights',
         '07_Camera', '08_Asset_Anchors', '09_SRC']
root = sc.collection
cols = {}
for n in NAMES:
    c = bpy.data.collections.get(n) or bpy.data.collections.new(n)
    if c.name not in root.children:
        root.children.link(c)
    cols[n] = c


def move_tree(obj, col):
    """Move obj and all descendants into col only."""
    stack = [obj]
    while stack:
        o = stack.pop()
        for c in list(o.users_collection):
            c.objects.unlink(o)
        col.objects.link(o)
        stack.extend(o.children)


# imported asset roots -> 09_SRC (hidden sources; scene copies are made by builders)
for n in ('Sketchfab_model', 'Sketchfab_model.001', 'Sketchfab_model.002'):
    o = bpy.data.objects.get(n)
    if o and o.users_collection and o.users_collection[0].name == 'Scene Collection':
        move_tree(o, cols['09_SRC'])
for n in ('fir_tree_01_a_LOD0', 'fir_tree_01_b_LOD0', 'fir_tree_01_c_LOD0'):
    o = bpy.data.objects.get(n)
    if o and cols['09_SRC'] not in o.users_collection:
        move_tree(o, cols['09_SRC'])
# readable names for the asset roots
ren = {'Sketchfab_model': 'SRC_ERIC', 'Sketchfab_model.001': 'SRC_MOSIN4', 'Sketchfab_model.002': 'SRC_RUSSOLDIER'}
for a, b in ren.items():
    o = bpy.data.objects.get(a)
    if o:
        o.name = b
cols['09_SRC'].hide_render = True
lc = bpy.context.view_layer.layer_collection.children.get('09_SRC')
if lc:
    lc.exclude = False
    lc.hide_viewport = True

# camera rig
rig = bpy.data.objects.get('CAM_RIG_MASTER')
if rig is None:
    rig = bpy.data.objects.new('CAM_RIG_MASTER', None)
    cols['07_Camera'].objects.link(rig)
    rig.empty_display_type = 'ARROWS'
cam = bpy.data.objects.get('CAM')
if cam is None:
    old = bpy.data.objects.get('Camera')
    if old:
        bpy.data.objects.remove(old)
    cd = bpy.data.cameras.new('CAM')
    cam = bpy.data.objects.new('CAM', cd)
    cols['07_Camera'].objects.link(cam)
cam.parent = rig
cam.location = (0, 0, 0)
cam.rotation_euler = (0, 0, 0)
cam.data.sensor_fit = 'VERTICAL'
cam.data.sensor_height = 36.0
cam.data.sensor_width = 36.0
cam.data.lens = 85
cam.data.clip_start = 0.01
cam.data.clip_end = 3000
sc.camera = cam
rig.rotation_mode = 'QUATERNION'
print('b0 ok', sc.render.engine, vs.view_transform, vs.look)
