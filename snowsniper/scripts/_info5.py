import bpy
from mathutils import Vector
O=bpy.data.objects
import sys; sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import pose_lib as P
for rn in ('ENEMY_RIG','SIMO_RIG'):
    a=O[rn]
    M=(a.matrix_world@a.pose.bones['head_07'].matrix)
    R=M.to_3x3()
    f=lambda v: tuple(round(x,3) for x in v)
    print('AX',rn,'head',f(M.translation),'X',f(R.col[0].normalized()),'Y',f(R.col[1].normalized()),'Z',f(R.col[2].normalized()))
    for b in ('eye_l_011','eye_r_013','jaw_09','neck_06','eyebrow_l_021' if 'eyebrow_l_021' in a.pose.bones else 'head_07'):
        print('  ',b,f(P.head(a,b)))
dg=bpy.context.evaluated_depsgraph_get()
for n in ('ENEMY_HAT','SIMO_HOOD'):
    o=O[n].evaluated_get(dg); me=o.to_mesh(); M=o.matrix_world
    vs=[M@v.co for v in me.vertices]
    c=sum(vs,Vector())/len(vs)
    lo=Vector((min(v.x for v in vs),min(v.y for v in vs),min(v.z for v in vs))); hi=Vector((max(v.x for v in vs),max(v.y for v in vs),max(v.z for v in vs)))
    print('HAT',n,'c',tuple(round(x,3) for x in c),'lo',tuple(round(x,3) for x in lo),'hi',tuple(round(x,3) for x in hi))
    o.to_mesh_clear()
