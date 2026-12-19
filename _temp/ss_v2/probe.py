"""Background probe: blender -b snowsniper.blend --python run_bg.py -- --shots --pre ... ; then this via
blender -b snowsniper.blend --python probe.py -- FRAMES NAMES
Prints camera, named object world positions / visibility, and what the camera ray to each one hits first."""
import bpy, sys
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
a = sys.argv[sys.argv.index('--') + 1:]
F = [int(x) for x in a[0].split(',')]
N = a[1].split(',') if len(a) > 1 else []
sc = bpy.context.scene
for f in F:
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera
    cm = cam.matrix_world
    cp = cm.translation
    fw = (cm.to_3x3() @ __import__('mathutils').Vector((0, 0, -1))).normalized()
    print('F', f, 'cam', tuple(round(v, 3) for v in cp), 'fwd', tuple(round(v, 3) for v in fw),
          'lens', round(cam.data.lens, 1), flush=True)
    hit = sc.ray_cast(dg, cp, fw)
    print('   centre ray ->', hit[4].name if hit[0] else None, round((hit[1] - cp).length, 3) if hit[0] else '', flush=True)
    for n in N:
        ob = bpy.data.objects.get(n)
        if ob is None:
            print('   ', n, 'MISSING'); continue
        e = ob.evaluated_get(dg)
        p = e.matrix_world.translation
        d = p - cp
        h = sc.ray_cast(dg, cp + d.normalized() * 0.01, d.normalized(), distance=d.length)
        print('   ', n, tuple(round(v, 3) for v in p), 'hide_r', ob.hide_render, 'vis', ob.visible_get(),
              'col', tuple(round(v, 3) for v in ob.color), 'dist', round(d.length, 3),
              'blocked_by', h[4].name if h[0] and h[4] != e and h[4].name != n else '-',
              'colls', [c.name for c in ob.users_collection], flush=True)
print('PROBE DONE', flush=True)
