# cuts the right hand + forearm out of the CC0 Blender Studio body scan, finds finger joints, builds a simple rig, saves assets/human_base_meshes/hand_rig.blend
import bpy,heapq,math,json
import numpy as np
from mathutils import Vector as V
p="D:/3d shorts/assets/human_base_meshes/"
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
with bpy.data.libraries.load(p+"human_base_meshes_bundle.blend") as (a,b): b.objects=["GEO-body_male_realistic"]
B=b.objects[0]; bpy.context.scene.collection.objects.link(B); m=B.modifiers[0]; m.levels=m.render_levels=3; B.location=(0,0,0)
dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(B.evaluated_get(dg)); n=len(me.vertices); co=np.empty(n*3); me.vertices.foreach_get("co",co); co=co.reshape(-1,3)
# keep the arm side with +x, below the elbow
tip=co[co[:,0].argmax()]; sel=(np.linalg.norm(co-tip,axis=1)<.30)&(co[:,0]>.24)
ed=np.empty(len(me.edges)*2,int); me.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2); ok=sel[ed].all(1); ed=ed[ok]
adj={}; L=np.linalg.norm(co[ed[:,0]]-co[ed[:,1]],axis=1)
for (i,j),l in zip(ed.tolist(),L.tolist()): adj.setdefault(i,[]).append((j,l)); adj.setdefault(j,[]).append((i,l))
def geo(src,lim=9.):
    d={s:0. for s in src}; h=[(0.,s) for s in src]; heapq.heapify(h)
    while h:
        q,i=heapq.heappop(h)
        if q>d[i] or q>lim: continue
        for j,l in adj[i]:
            if q+l<d.get(j,9e9): d[j]=q+l; heapq.heappush(h,(q+l,j))
    return d
st=min(adj,key=lambda i:np.linalg.norm(co[i]-tip)); comp=geo([st]); far=max(comp,key=comp.get); root=[i for i in comp if comp[far]-comp[i]<.01]; dr=geo(root)
tips=[]; blocked=set()
for k in range(5):
    t=max((i for i in dr if i not in blocked),key=dr.get); tips.append(t); blocked|=set(i for i,q in geo([t],.065).items() if q<.065)
print("tips",[(co[t].round(3).tolist(),round(dr[t],3)) for t in tips],len(comp))
cl={}
for t in tips:
    d=geo([t],.14); ks=np.array(list(d)); dd=np.array([d[i] for i in ks]); P=[]
    for s in np.arange(.008,.10,.004):
        w=ks[abs(dd-s)<.002]; c=co[w]; c=c[np.linalg.norm(c-c.mean(0),axis=1)<.03]; P.append((s,c.mean(0).tolist(),float(np.linalg.norm(c-c.mean(0),axis=1).mean())))
    cl[t]=P
keep=set(comp); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context="VERTS"); bm.to_mesh(me); bm.free()
o=bpy.data.objects.new("HAND",me); sc=bpy.context.scene; sc.collection.objects.link(o); bpy.data.objects.remove(B)
for f in me.polygons: f.use_smooth=True
print("hand verts",len(me.vertices)); json.dump([dict(tip=co[t].tolist(),line=cl[t]) for t in tips],open("D:/3d shorts/_temp/splinter/fingers.json","w"))
bpy.ops.wm.save_as_mainfile(filepath="D:/3d shorts/_temp/splinter/hand_raw.blend")
for t in tips:
    print("----",co[t].round(3)); print([ (round(s,3),[round(x,3) for x in c],round(r,4)) for s,c,r in cl[t]][::3])
