"""Screen positions of the story points (CPU, no render):
blender -b snowsniper.blend --python scrpos.py -- FRAMES [--pre X.py]
FRAMES like 1,16,70-80:2 (floats allowed: 76.5). Prints per frame: shot, lens, pitch, and for each point
x% y% (of 1080x1920), depth (m) and what lies behind it ('bg' = first surface hit past the point, distance)."""
import bpy, sys, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
S = r'D:/3d shorts/snowsniper/scripts/'
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
pre = a[a.index('--pre') + 1] if '--pre' in a else ''
for p in pre.split(','):
    if p:
        exec(compile(open(S + p, encoding='utf-8').read(), S + p, 'exec'), {'__name__': '__main__'})
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
sn = bpy.app.driver_namespace['snow']
import pose_lib as P
F = []
for part in a[0].split(','):
    rng, _, st = part.partition(':')
    lo, _, hi = rng.partition('-')
    x = float(lo)
    while x <= float(hi or lo) + 1e-6:
        F.append(x)
        x += float(st or 1)
sc = bpy.context.scene
cam = bpy.data.objects['CAM']
O = bpy.data.objects


def pts():
    d = {}
    d['s_head'] = P.head(O['SIMO_RIG'], 'head_07') + Vector((0, 0, 0.06))
    d['s_eye'] = P.head(O['SIMO_RIG'], 'eye_r_013')
    d['e_head'] = P.head(O['ENEMY_RIG'], 'head_07')
    d['e_scope'] = sn.enemy_scope_pos()
    d['muzzle'] = sn.muzzle()[0]
    for n in ('GLINT_E', 'GLINT_S', 'BOKEH_GLINT', 'BREATH_2', 'BREATH_0', 'PLUME_0', 'BURST_0', 'BULLET', 'SNOW_CLUMP_0'):
        ob = O.get(n)
        if ob is not None and not ob.hide_render:
            d[n] = ob.matrix_world.translation.copy()
    st = sn.STATE
    for k in ('post', 'notch'):
        if k in st:
            d[k] = st[k]
    try:
        d['impact'] = sn.impact_point()
    except Exception:
        pass
    return d


for f in F:
    fi = int(math.floor(f))
    sc.frame_set(fi, subframe=f - fi)
    dg = bpy.context.evaluated_depsgraph_get()
    m = cam.matrix_world
    cp = m.translation
    fw = (m.to_3x3() @ Vector((0, 0, -1))).normalized()
    print('F %.1f %s lens %.0f pitch %.0f cam %s' % (f, sn.STATE.get('shot'), cam.data.lens,
          math.degrees(math.asin(max(-1, min(1, fw.z)))), tuple(round(v, 2) for v in cp)), flush=True)
    for k, p in pts().items():
        v = world_to_camera_view(sc, cam, Vector(p))
        dv = (Vector(p) - cp)
        h = sc.ray_cast(dg, Vector(p) + dv.normalized() * 0.05, dv.normalized(), distance=2000.0)
        bg = ('%s %.0fm' % (h[4].name[:18], (h[1] - cp).length)) if h[0] else 'sky'
        print('   %-12s x %5.1f%% y %5.1f%%  z %7.2f  bg %s' % (k, v.x * 100, (1 - v.y) * 100, v.z, bg), flush=True)
print('SCRPOS DONE', flush=True)
