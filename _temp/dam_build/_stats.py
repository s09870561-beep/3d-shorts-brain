import bpy
from collections import Counter
D = bpy.data
tot = 0; rows = []
for m in D.meshes:
    f = len(m.polygons); tot += f
    rows.append((f, m.name, m.users))
rows.sort(reverse=True)
print("MESHES", len(D.meshes), "total faces", tot)
for f, n, u in rows[:40]:
    print(f"  {f:>9} u{u:<3} {n}")
imgs = sorted(((i.size[0] * i.size[1], i.name, i.packed_file is not None, i.filepath) for i in D.images), reverse=True)
print("IMAGES", len(imgs), "packed", sum(1 for x in imgs if x[2]))
px = sum(x[0] for x in imgs); print("  total Mpx", px / 1e6)
for s, n, p, fp in imgs[:12]:
    print(f"  {s/1e6:6.1f}Mpx packed={p} {n} {fp}")
print("OBJECTS", len(D.objects), Counter(o.type for o in D.objects))
vis = [o for o in D.objects if not o.hide_render and o.type == 'MESH']
print("render-visible mesh objs", len(vis), "faces", sum(len(o.data.polygons) for o in vis))
for o in D.objects:
    for md in o.modifiers:
        if md.type == 'NODES':
            print("  GN", o.name, "hide_render", o.hide_render)
print("MATERIALS", len(D.materials))
