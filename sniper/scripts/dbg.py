import bpy
D=bpy.data
for m in ("1_-_Default","2_-_Default"):
    for n in D.materials[m].node_tree.nodes: print(m,n.type,getattr(getattr(n,"image",None),"name",""),tuple(getattr(getattr(n,"image",None),"size",())))
e=bpy.context.scene.eevee; print({k:getattr(e,k) for k in dir(e) if "volum" in k or "shadow" in k}); print([ (k,getattr(bpy.context.scene.world,k)) for k in dir(bpy.context.scene.world) if "volum" in k or "prob" in k])
