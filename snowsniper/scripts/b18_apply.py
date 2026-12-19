"""Hide the trees listed by b18_corridor.py (render + viewport, children too)."""
import bpy, json
L = json.load(open(r'D:/3d shorts/snowsniper/_check/corridor.json'))
for n in L:
    o = bpy.data.objects.get(n)
    if o:
        o.hide_render = True
        o.hide_viewport = True
        for ch in o.children_recursive:
            ch.hide_render = True
            ch.hide_viewport = True
print('b18 hid', len(L))
