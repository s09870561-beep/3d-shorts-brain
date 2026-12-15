"""Final-pass geometry: ST_CutIron (roof iron with the purlin snapped where he fell through) and thinner AIR_Flow. Run once; safe to rerun."""
import bpy, bmesh, random
from mathutils import Vector
D=bpy.data; IMP=Vector(bpy.context.scene['imp']); random.seed(5)
def islands(bm):
    seen=set()
    for v in list(bm.verts):
        if v in seen: continue
        st=[v]; out=[]; seen.add(v)
        while st:
            x=st.pop(); out.append(x)
            for e in x.link_edges:
                y=e.other_vert(x)
                if y not in seen: seen.add(y); st.append(y)
        yield out
if 'ST_CutIron' in D.objects: o=D.objects['ST_CutIron']; m=o.data; D.objects.remove(o); D.meshes.remove(m)
src=D.objects['ST_Iron']; me=src.data.copy(); me.name='ST_CutIron'; bm=bmesh.new(); bm.from_mesh(me)
isl=next(i for i in islands(bm) if abs(min(v.co.x for v in i)-2.13)<.03 and min(v.co.y for v in i)<-29); Y0,Y1=.62,3.02
for y in(-.15,.25,Y0,Y1,3.4,3.85):
    fs={f for v in isl for f in v.link_faces}; g=list({v for f in fs for v in f.verts}|{e for f in fs for e in f.edges}|fs); bmesh.ops.bisect_plane(bm,geom=g,plane_co=(0,y+.0,0),plane_no=(0.15 if y in(Y0,Y1) else 0,1,0)); isl=[v for f in fs if f.is_valid for v in f.verts]; isl=[]
    for i in islands(bm):
        if min(v.co.y for v in i)<-29 and abs(min(v.co.x for v in i)-2.13)<.03: isl=i; break
kill=[f for f in {f for v in isl for f in v.link_faces} if Y0+.05<f.calc_center_median().y<Y1-.05]; bmesh.ops.delete(bm,geom=kill,context='FACES')
for v in [v for i in islands(bm) for v in i if abs(v.co.x-2.17)<.09 and abs(v.co.z-11.85)<.2 and -.2<v.co.y<3.9]:
    d=max(0,v.co.y+.15) if v.co.y<1.8 else max(0,3.85-v.co.y); v.co.z-=.42*d**1.7; v.co.x+=.10*d
bm.to_mesh(me); bm.free(); o=D.objects.new('ST_CutIron',me); src.users_collection[0].objects.link(o); o.parent=src.parent; o.matrix_parent_inverse=src.matrix_parent_inverse.copy(); o.visible_shadow=src.visible_shadow
f=D.objects['AIR_Flow']
if not f.get('thin'):
    bm=bmesh.new(); bm.from_mesh(f.data); I=list(islands(bm)); k=[v for i in I if random.random()<.45 for v in i]; bmesh.ops.delete(bm,geom=k,context='VERTS'); bm.to_mesh(f.data); bm.free(); f['thin']=1; print('flow lines',len(I))
print('final geo ok',len(kill))
