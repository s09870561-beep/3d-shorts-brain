import bpy
e = bpy.context.scene.eevee
for k in dir(e):
    if k.startswith(('shadow', 'volumetric', 'use_', 'fast', 'ray', 'gi_', 'clamp', 'horizon', 'motion', 'taa')):
        try: print('EV', k, getattr(e, k))
        except Exception: pass
r = bpy.context.scene.render
print('EV simplify', r.use_simplify, r.simplify_subdivision_render, 'mb', r.use_motion_blur, r.motion_blur_shutter, e.motion_blur_steps if hasattr(e,'motion_blur_steps') else '')
import collections
c = collections.Counter()
for o in bpy.data.objects:
    if o.name.startswith('TREE_'):
        c[(o.type, o.instance_type, o.data.name if o.data else (o.instance_collection.name if o.instance_collection else None))] += 1
print('EV trees', c.most_common(8))
