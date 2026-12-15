import bpy
for im in bpy.data.images:
    if "searsia" in im.name or "street_lamp" in im.name: print("IMG", repr(im.name), im.filepath, im.alpha_mode)
for m in bpy.data.materials:
    if "searsia" in m.name or "street_lamp" in m.name:
        b=[n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"]
        print("MAT", m.name, [ (n.type, n.image.name if getattr(n,'image',None) else '') for n in m.node_tree.nodes if n.type=="TEX_IMAGE"], b and b[0].inputs["Alpha"].is_linked)
