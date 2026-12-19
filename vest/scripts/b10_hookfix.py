"""v2 hook fixes (2026-12-18), static scene changes. Idempotent.
blender -b vest.blend -P scripts/b10_hookfix.py   (saves vest.blend)
1. Pouch zip_bag_small013 slid +5 cm in X: it sat 3.5 cm in front of the impact point and hid the hit from the new
   side-on S01 camera (local x 0 -> 0.05; the parent empty is unrotated at unit scale).
2. Bullet base M_LeadBase: metallic .7 -> .12, specular .5 -> .12: from behind it mirrored the sky + KEY_CARD and read
   as a white pill/cork instead of a lead base.
3. Officer glasses: the import wired the ROUGHNESS jpg into the Normal Map -> lenses rendered as white sparkle noise
   (S11 'white eyes'). Normal link removed."""
import bpy
D = bpy.data
o = D.objects["zip_bag_small013"]; o.location.x = 0.05
m = D.materials["M_LeadBase"]; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
b.inputs["Metallic"].default_value = 0.12; b.inputs["Specular IOR Level"].default_value = 0.12
g = D.materials["Glasses"]; nt = g.node_tree; gb = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
for l in list(nt.links):
    if l.to_node == gb and l.to_socket.name == "Normal": nt.links.remove(l)
bpy.ops.wm.save_mainfile()
print("B10 OK", tuple(o.location))
