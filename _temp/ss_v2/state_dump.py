"""blender -b snowsniper.blend --python state_dump.py -- [OUT.json]
Runs s_shots.go(f) for every frame (no rendering) and writes the overlay state per frame: shot, mode, flags and the
screen positions (1080x1920 px) of everything the 2D overlays point at. Also the camera path for the whoosh engine."""
import bpy, sys, json, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
snow = bpy.app.driver_namespace['snow']
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
out = a[0] if a else r'D:/3d shorts/snowsniper/overlay_state.json'
sc = bpy.context.scene
cam = bpy.data.objects['CAM']
O = bpy.data.objects
W, H = 1080, 1920


def px(p):
    v = world_to_camera_view(sc, cam, Vector(p))
    return [round(v.x * W, 1), round((1 - v.y) * H, 1), round(v.z, 3)]


def ser(x):
    if isinstance(x, Vector):
        return px(x)
    if isinstance(x, (list, tuple)):
        return [ser(y) for y in x]
    if isinstance(x, float):
        return round(x, 4)
    return x


res = {}
for f in range(1, 1054):
    sc.frame_set(f)
    st = dict(snow.STATE)
    camst = st.pop('cam', None)
    d = {k: ser(v) for k, v in st.items()}
    m = cam.matrix_world
    d['cam_loc'] = [round(x, 4) for x in m.translation]
    d['cam_fwd'] = [round(x, 5) for x in (m.to_3x3() @ Vector((0, 0, -1)))]
    d['cam_up'] = [round(x, 5) for x in (m.to_3x3() @ Vector((0, 1, 0)))]
    d['lens'] = round(cam.data.lens, 3)
    d['cam_m'] = [[round(x, 5) for x in row] for row in m]
    d['sensor'] = [cam.data.sensor_width, cam.data.sensor_fit]
    # scene points under a 3 x 5 screen grid (ray hits, else 300 m): the render script measures screen motion from them
    dg = bpy.context.evaluated_depsgraph_get()
    R3 = m.to_3x3()
    k = cam.data.lens / cam.data.sensor_width * H
    pts = []
    for gy in (0.2, 0.35, 0.5, 0.65, 0.8):
        for gx in (0.2, 0.5, 0.8):
            dv = (R3 @ Vector(((gx - 0.5) * W / k, (0.5 - gy) * H / k, -1.0))).normalized()
            hit = sc.ray_cast(dg, m.translation + dv * 0.02, dv, distance=300.0)
            q = hit[1] if hit[0] else m.translation + dv * 300.0
            pts.append([round(x, 4) for x in q])
    d['pts'] = pts
    d['focus'] = round(cam.data.dof.focus_distance, 3) if cam.data.dof.use_dof else None
    # handy screen points
    d['glint_e'] = px(O['GLINT_E'].location) if not O['GLINT_E'].hide_render else None
    d['glint_s'] = px(O['GLINT_S'].location) if not O['GLINT_S'].hide_render else None
    if st.get('shot') in ('s10',):
        base = O['ICE_PATCH'].location
        d['plume_base'] = px(base)
        d['plume_top'] = px(base + Vector((0.3, 0.15, 2.4)))
    # notch / post come from eye_view() in STATE (measured sight geometry)
    res[f] = d
    if f % 100 == 0:
        print('state', f, flush=True)
json.dump(res, open(out, 'w'), indent=0)
print('STATE DONE', out)
