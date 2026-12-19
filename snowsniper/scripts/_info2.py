import bpy, sys, math
sys.path.insert(0, r'D:/3d shorts/snowsniper/scripts')
import pose_lib as P, simo_pose, layout
from mathutils import Vector
O=bpy.data.objects
er=O['ENEMY_RIG']
def show(tag):
    bpy.context.view_layer.update()
    e=P.head(er,'eye_r_013'); el=P.head(er,'eye_l_011')
    print(tag,'eye_r',tuple(round(x,3) for x in e),'eye_l',tuple(round(x,3) for x in el),
      'EYEanchor',tuple(round(x,3) for x in O['RIFLE_E_EYE'].matrix_world.translation),
      'eyepiece',tuple(round(x,3) for x in O['RIFLE_E_SCOPE_EYEPIECE'].matrix_world.translation),
      'notch',tuple(round(x,3) for x in O['RIFLE_E_REAR_NOTCH'].matrix_world.translation),
      'cheek',tuple(round(x,3) for x in O['RIFLE_E_CHEEK'].matrix_world.translation))
show('saved')
E=layout.ENEMY.copy(); gz=layout.ground_z(E.x,E.y)
simo_pose.pose(er,O['ENEMY_ROOT'],O['RIFLE_E'],facing=math.pi,base_loc=Vector((E.x,E.y,gz+0.17)),chest_yaw=-4.0)
show('reposed')
# Simo eyes too
sr=O['SIMO_RIG']
print('simo eye_r', tuple(round(x,3) for x in P.head(sr,'eye_r_013')), 'S_EYE', tuple(round(x,3) for x in O['RIFLE_S_EYE'].matrix_world.translation))
for n in ('eyelid_l_017','eyelid_r_019','eye_l_011'):
    pb=sr.pose.bones[n]; M=sr.matrix_world@pb.matrix
    print(n,'head',tuple(round(x,3) for x in M.translation),'X',tuple(round(x,2) for x in M.to_3x3().col[0].normalized()),'Y',tuple(round(x,2) for x in M.to_3x3().col[1].normalized()),'Z',tuple(round(x,2) for x in M.to_3x3().col[2].normalized()), 'par', pb.parent.name)
hd=P.head(sr,'head_07'); print('head', tuple(round(x,3) for x in hd))
