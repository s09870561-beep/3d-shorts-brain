# pose helpers: rotations are given about the REST axes (x=his left, -y=front, z=up), so poses read naturally.
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion, noise
D=bpy.data; sc=bpy.context.scene; r=D.objects['AIRMAN_rig']; root=D.objects['AIRMAN_ROOT']; cam=D.objects['CAM_Main']; rig=D.objects['CAM_RIG_MASTER']; W=D.objects['W_ROOT']
SIDE=(('L',1),('R',-1))
def qset(n,rots):
    """rots: [(axis,deg),...] applied in order about rest axes"""
    pb=r.pose.bones[n]; pb.rotation_mode='QUATERNION'; R=Matrix.Identity(3)
    for ax,d in rots: R=Matrix.Rotation(math.radians(d),3,ax)@R
    M=pb.bone.matrix_local.to_3x3(); q=(M.inverted()@R@M).to_quaternion(); 
    if q.dot(pb.rotation_quaternion)<0: q.negate()
    pb.rotation_quaternion=q; return pb
ALL=[b.name for b in r.data.bones]
def pose(P,key=None):
    for n in ALL:
        pb=qset(n,P.get(n,[]))
        if key is not None: pb.keyframe_insert('rotation_quaternion',frame=key)
def aim(loc,target,roll=0,lens=None):
    """camera world matrix: look from loc to target; roll in degrees (clockwise world)"""
    d=(Vector(target)-Vector(loc)).normalized(); up=Vector((0,0,1)) if abs(d.z)<.999 else Vector((0,1,0)); q=d.to_track_quat('-Z','Y'); 
    rig.rotation_mode='QUATERNION'; q=q@Quaternion((0,0,1),math.radians(roll)); rig.location=loc; rig.rotation_quaternion=q; cam.location=(0,0,0); cam.rotation_euler=(0,0,0)
    if lens: cam.data.lens=lens
def reach(up,lo,T,pole,world=True):
    """2-bone IK by hand: bones up->lo, tip of lo goes to T; pole = direction the middle joint bends towards (world)"""
    bpy.context.view_layer.update(); Mi=r.matrix_world.inverted(); T=Mi@Vector(T) if world else Vector(T); pole=(Mi.to_3x3()@Vector(pole)).normalized() if world else Vector(pole)
    a,b=r.pose.bones[up],r.pose.bones[lo]; S=a.head.copy(); l1,l2=a.bone.length,b.bone.length; d=T-S; L=min(max(d.length,abs(l1-l2)+.01),(l1+l2)*.998); d.normalize()
    ca=(l1*l1+L*L-l2*l2)/(2*l1*L); p=(pole-d*pole.dot(d)).normalized(); E=S+d*(l1*ca)+p*(l1*math.sqrt(max(0,1-ca*ca))); T2=S+d*L
    for pb,h,t in ((a,S,E),(b,E,T2)):
        cur=(pb.matrix.to_3x3()@Vector((0,1,0))).normalized(); q=cur.rotation_difference((t-h).normalized()); M=(q.to_matrix()@pb.matrix.to_3x3()).to_4x4(); M.translation=h; pb.rotation_mode='QUATERNION'; pb.matrix=M; bpy.context.view_layer.update()
