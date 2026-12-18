"""blender -b --factory-startup --python shoe_probe.py : measures how the foot sits in the shoe at frame 160 (root-local cm)"""
import bpy,sys,os,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
p=r"D:\3d shorts\blister\scripts\bl_foot_anim.py";ns={"__name__":"bl","__file__":p}
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
exec(compile(open(p,encoding="utf8").read(),p,"exec"),ns);ns["build_all"]();G=ns["G"];ns["pose"](160.);bpy.context.view_layer.update()
def wv(o):
    me=o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh();n=len(me.vertices);c=np.empty(n*3,np.float32);me.vertices.foreach_get("co",c);c=c.reshape(-1,3)
    R=np.array(G["root"].matrix_world.inverted()@o.matrix_world);return np.c_[c,np.ones(n)]@R.T,me
F,fm=wv(G["foot"]);F=F[:,:3];S,sm=wv(G["shoe"]);S=S[:,:3]
print("FOOT min",F.min(0).round(1),"max",F.max(0).round(1))
print("SHOE min",S.min(0).round(1),"max",S.max(0).round(1))
for z in (0,2,4,6,8,10,12,14):
    a=F[np.abs(F[:,2]-z)<.6];b=S[np.abs(S[:,2]-z)<.6]
    if len(a) and len(b): print("z",z,"foot y",a[:,1].min().round(1),a[:,1].max().round(1),"x",a[:,0].min().round(1),a[:,0].max().round(1),"| shoe y",b[:,1].min().round(1),b[:,1].max().round(1),"x",b[:,0].min().round(1),b[:,0].max().round(1))
# collar: highest shoe verts per angle around the ankle
top=S[S[:,2]>S[:,2].max()-6];print("shoe top z",S[:,2].max().round(1))
bv=BVHTree.FromPolygons([tuple(v) for v in S],[tuple(p.vertices) for p in sm.polygons])
out=0;dist=[]
for v in F[F[:,2]<12][::3]:
    loc,nrm,i,d=bv.find_nearest(Vector(v))
    if loc is None: continue
    if (Vector(v)-loc).dot(nrm)>0: out+=1;dist.append((v,d))
print("foot verts outside shoe (z<12):",out,"of",len(F[F[:,2]<12][::3]))
if dist:
    D_=np.array([d for v,d in dist]);V_=np.array([v for v,d in dist]);print("outside dist max",D_.max().round(2),"where",V_[D_.argmax()].round(1));print("outside by z",np.histogram(V_[:,2],bins=6))
np.savez(r"D:\3d shorts\_temp\shoe_probe.npz",F=F,S=S,SF=np.array([len(p.vertices) for p in sm.polygons]))
print("PROBE DONE")
