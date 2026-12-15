import bpy, os
tot = 0; rows = []
for im in bpy.data.images:
    if im.source != "FILE": continue
    p = bpy.path.abspath(im.filepath); sz = os.path.getsize(p) if os.path.exists(p) else 0
    users = [m.name for m in bpy.data.materials if m.node_tree and any(n.type == "TEX_IMAGE" and n.image == im for n in m.node_tree.nodes)]
    rows.append((sz, im.name, im.size[0], os.path.splitext(p)[1], ",".join(users)[:60])); tot += sz
rows.sort(reverse=True)
for r in rows[:40]: print("IMG %7.1f MB %5d %s %s | %s" % (r[0] / 1e6, r[2], r[3], r[1], r[4]))
print("IMGTOT", round(tot / 1e6), "MB", len(rows))
