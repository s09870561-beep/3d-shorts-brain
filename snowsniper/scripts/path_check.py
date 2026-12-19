"""Camera path lint (CPU only, no rendering): blender -b snowsniper.blend --python path_check.py -- [FRAMES] [OUT.json]
FRAMES like 1-1053 (default) sampled every 0.5 f. For each sample: camera position/forward, turn rate (deg/f, same shot),
pitch, whether the path segment from the previous sample crosses any surface (fly-through), the nearest surface within
0.15 m (clearance) and the height above the snow. Volumes, glint cards and overlays are ignored.
Prints every violation:  THRU (segment crosses a mesh), CLEAR (< 0.15 m to a mesh, outside the whitelisted macro
shots), TURN (> 30 deg/f), PITCH (< -35 deg) and GROUND (< 5 cm above the snow)."""
import bpy, sys, json, math
from mathutils import Vector
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
snow = bpy.app.driver_namespace['snow']
import layout
a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
spec = a[0] if a else '1-1053'
out = a[1] if len(a) > 1 else r'D:/3d shorts/snowsniper/_check/path_check.json'
lo, _, hi = spec.partition('-')
lo, hi = int(lo), int(hi or lo)
sc = bpy.context.scene
cam = bpy.data.objects['CAM']
IGN = ('BREATH', 'PLUME', 'GLINT', 'MUZZLE_FLASH', 'FLASH', 'WATER', 'GHOST', 'ARROW', 'BULLET', 'SNOW_CRUMB', 'SNOW_LUMP',
       'SCOPE_FROST', 'LENS_E', 'SPARK', 'BURST', 'TRAIL', 'SCOPE_BERM', 'CLUMP', 'H_', 'WISP', 'BOKEH', 'REFL')
# macro / POV shots sit close to geometry by design: only fly-throughs count there
DASH = {'s02', 's03', 's05', 's15', 's16', 's19'}   # moves that must keep the horizon (pitch >= -35)
MACRO = {'s05', 's09', 's11', 's13', 's17', 's20', 's16'}
DIRS = [Vector(d).normalized() for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1),
                                          (1, 1, 1), (1, 1, -1), (1, -1, 1), (1, -1, -1), (-1, 1, 1), (-1, 1, -1),
                                          (-1, -1, 1), (-1, -1, -1))]


def ign(ob):
    return ob is not None and (ob.name.startswith(IGN) or ob.type != 'MESH' or ob.hide_render)


def cast(dg, p, d, dist):
    """First real surface along the ray (skips volumes / FX cards)."""
    t = 0.0
    for _ in range(12):
        hit, loc, nor, idx, ob, mat = sc.ray_cast(dg, p + d * t, d, distance=dist - t)
        if not hit:
            return None
        if not ign(ob):
            return ob.name, (loc - p).length
        t = (loc - p).length + 1e-4
        if t >= dist:
            return None
    return None


res = {}
prev = None
bad = []
f = float(lo)
while f <= hi + 1e-6:
    fi = int(math.floor(f))
    sc.frame_set(fi, subframe=f - fi)
    dg = bpy.context.evaluated_depsgraph_get()
    m = cam.matrix_world
    p = m.translation.copy()
    fw = (m.to_3x3() @ Vector((0, 0, -1))).normalized()
    shot = snow.STATE.get('shot')
    r = {'shot': shot, 'p': [round(x, 3) for x in p], 'pitch': round(math.degrees(math.asin(max(-1, min(1, fw.z)))), 1),
         'lens': round(cam.data.lens, 1)}
    if prev and prev[0] == shot:
        dt = f - prev[3]
        r['turn'] = round(math.degrees(fw.angle(prev[2], 0.0)) / dt, 1)
        seg = p - prev[1]
        if seg.length > 1e-5:
            h = cast(dg, prev[1], seg.normalized(), seg.length)
            if h:
                r['thru'] = h[0]
    near = None
    for d in DIRS:
        h = cast(dg, p, d, 0.15)
        if h and (near is None or h[1] < near[1]):
            near = h
    if near:
        r['clear'] = [near[0], round(near[1], 3)]
    if snow.STATE.get('mode') != 'scope' and shot != 's20':
        r['gnd'] = round(p.z - layout.ground_z(p.x, p.y), 3)
    res[round(f, 2)] = r
    tag = []
    if r.get('thru'):
        tag.append('THRU %s' % r['thru'])
    if near and shot not in MACRO and snow.STATE.get('mode') != 'scope':
        tag.append('CLEAR %s %.3f' % tuple(near))
    if r.get('turn', 0) > 30:
        tag.append('TURN %.0f' % r['turn'])
    if r['pitch'] < -35 and shot in DASH:
        tag.append('PITCH %.0f' % r['pitch'])
    if r.get('gnd') is not None and r['gnd'] < 0.05:
        tag.append('GROUND %.3f' % r['gnd'])
    if tag:
        bad.append((f, shot, tag))
        print('BAD %7.1f %s %s' % (f, shot, '; '.join(tag)), flush=True)
    prev = (shot, p, fw, f)
    f += 0.5
json.dump(res, open(out, 'w'))
print('PATHCHECK DONE', len(res), 'samples', len(bad), 'violations', flush=True)
