# Meteor reel - classroom furniture: 5 lanes x 4 desks (students face +X, windows on their left),
# linked duplicates of the Poly Haven SchoolDesk_01 / SchoolChair_01, small human jitter.
import bpy, math, random
P = bpy.data.collections['04_Props']
src_d = bpy.data.objects['SchoolDesk_01']; src_c = bpy.data.objects['SchoolChair_01']
for o in list(bpy.data.objects):
    if o.name.startswith(('DESK_', 'CHAIR_')):
        bpy.data.objects.remove(o, do_unlink=True)
for s in (src_d, src_c):
    for c in list(s.users_collection): c.objects.unlink(s)
    P.objects.link(s)
    s.hide_render = True; s.hide_viewport = True; s.location = (0, 0, -50)
random.seed(44)
LANES = [-2.75, -3.75, -4.75, -5.75, -6.75]
COLS = [-2.3, -1.1, 0.1, 1.3]
for li, y in enumerate(LANES):
    for ci, x in enumerate(COLS):
        d = src_d.copy(); d.name = f'DESK_{li}{ci}'; P.objects.link(d)
        d.hide_render = False; d.hide_viewport = False
        d.location = (x + random.uniform(-0.03, 0.03), y + random.uniform(-0.03, 0.03), 0)
        d.rotation_euler = (0, 0, math.radians(90 + random.uniform(-3, 3)))
        c = src_c.copy(); c.name = f'CHAIR_{li}{ci}'; P.objects.link(c)
        c.hide_render = False; c.hide_viewport = False
        c.location = (x - 0.50 + random.uniform(-0.05, 0.03), y + random.uniform(-0.05, 0.05), 0)
        c.rotation_euler = (0, 0, math.radians(90 + random.uniform(-7, 7)))
print('desks', len([o for o in P.objects if o.name.startswith('DESK_')]))
