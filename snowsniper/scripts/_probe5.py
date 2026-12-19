import bpy, math
from mathutils import Vector
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})
sc = bpy.context.scene; cam = bpy.data.objects['CAM']
for t in [141, 142, 142.5, 143, 143.25, 143.5, 143.75, 144, 144.5, 145]:
    fi = int(math.floor(t)); sc.frame_set(fi, subframe=t - fi)
    m = cam.matrix_world; d = m.to_3x3() @ Vector((0, 0, -1)); u = m.to_3x3() @ Vector((0, 1, 0))
    print('T %.2f pos %s fwd %s up %s lens %.0f' % (t, tuple(round(x, 2) for x in m.translation), tuple(round(x, 2) for x in d), tuple(round(x, 2) for x in u), cam.data.lens))
