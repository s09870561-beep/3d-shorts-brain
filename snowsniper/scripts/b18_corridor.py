"""b18: clear a tree corridor around the S18 / S21 / S22 camera paths (the crane flew through spruce crowns at
f735-742 and f929-936). Runs the real shot code (go) every half frame, and hides (render + viewport) every TREE_*
object whose crown comes within CLEAR m (horizontal) of a camera position that is below its top + 1 m.
Two steps (the shot code must not be saved into the file):
  blender -b snowsniper.blend --python b18_corridor.py            -> _check/corridor.json (the list)
  blender -b snowsniper.blend --python run_bg.py -- --pre b18_apply.py --save   (hides them; reversible)"""
import bpy, math, json
from mathutils import Vector
S = r'D:/3d shorts/snowsniper/scripts/'
exec(compile(open(S + 's_load.py', encoding='utf-8').read(), S + 's_load.py', 'exec'), {'__name__': '__main__'})

O = bpy.data.objects
sc = bpy.context.scene
cam = O['CAM']
CLEAR = 6.0
RANGES = [(691, 792), (928, 1000)]

trees = []
for o in O:
    if o.name.startswith('TREE_') and o.type in ('MESH', 'EMPTY') and not o.hide_render:
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box] if o.type == 'MESH' else [o.matrix_world.translation]
        top = max(p.z for p in bb)
        cx = sum(p.x for p in bb) / len(bb)
        cy = sum(p.y for p in bb) / len(bb)
        rad = max(math.hypot(p.x - cx, p.y - cy) for p in bb) if len(bb) > 1 else 1.0
        trees.append((o, Vector((cx, cy)), top, rad))
print('b18 trees', len(trees))

cams = []
for a, b in RANGES:
    t = float(a)
    while t <= b:
        fi = int(math.floor(t))
        sc.frame_set(fi, subframe=t - fi)
        cams.append((t, cam.matrix_world.translation.copy()))
        t += 0.5

hidden = []
for o, c, top, rad in trees:
    for t, p in cams:
        if p.z < top + 1.0 and (Vector((p.x, p.y)) - c).length < CLEAR + rad * 0.5:
            hidden.append((o.name, t, round((Vector((p.x, p.y)) - c).length, 1)))
            break
print('b18 to hide', len(hidden), hidden)
json.dump([h[0] for h in hidden], open(r'D:/3d shorts/snowsniper/_check/corridor.json', 'w'))
