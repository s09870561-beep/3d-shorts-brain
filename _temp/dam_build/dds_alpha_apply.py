"""blender -b dam_assets.blend --python dds_alpha_apply.py : reload BC3 foliage DDS, wire image Alpha -> BSDF Alpha."""
import bpy, json
M = json.load(open("D:/3d shorts/assets/polyhaven/dam/model_tex/alpha_manifest.json", encoding="utf-8"))
imgs = {e["name"]: e for e in M}
mats = {e["material"] for e in M}
fixed = []
for e in M:
    im = bpy.data.images.get(e["name"])
    if im is None: print("NOIMG", e["name"]); continue
    im.reload(); im.alpha_mode = "STRAIGHT"
for mat in bpy.data.materials:
    if not mat.node_tree: continue
    base = mat.name.split(".")[0]
    if base not in mats: continue
    nt = mat.node_tree
    for b in [n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"]:
        tex = None
        # walk back from Base Color to the image node
        stack = [b.inputs["Base Color"]]
        while stack and tex is None:
            s = stack.pop()
            for l in s.links:
                n = l.from_node
                if n.type == "TEX_IMAGE" and n.image and n.image.name in imgs: tex = n; break
                stack += [i for i in n.inputs if i.is_linked]
        if tex is None: print("NOTEX", mat.name); continue
        a = b.inputs["Alpha"]
        if not (a.is_linked and a.links[0].from_node == tex):
            for l in list(a.links): nt.links.remove(l)
            nt.links.new(tex.outputs["Alpha"], a)
        for k, v in (("surface_render_method", "DITHERED"), ("use_transparent_shadow", True)):
            try: setattr(mat, k, v)
            except (AttributeError, TypeError): pass
        mat.use_backface_culling = False
        fixed.append(mat.name)
print("ALPHA WIRED", len(fixed), sorted(fixed))
bpy.ops.wm.save_mainfile(compress=True); print("SAVED")
