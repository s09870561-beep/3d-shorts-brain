"""Pose engine. A pose = {bone: 3x3 rotation about the REST axes of the body (x = its left, -y = its front, z = up), relative to its parent}.
R(("x",deg),...) builds one; blend(A,B,k); Person.set(pose,loc,heading,tilt) writes it. joints() gives world positions without a depsgraph update."""
import bpy,math,numpy as np
from mathutils import Matrix,Vector,Quaternion
D=bpy.data;I3=Matrix.Identity(3)
def R(*rs):
    M=Matrix.Identity(3)
    for a,d in rs:M=Matrix.Rotation(math.radians(d),3,a.upper())@M
    return M
def blend(A,B,k):
    if k<=0:return A
    if k>=1:return B
    return {b:A.get(b,I3).to_quaternion().slerp(B.get(b,I3).to_quaternion(),k).to_matrix() for b in{*A,*B}}
def over(A,B):return {**A,**B}
def mirror(P):
    "swap left and right"
    F=Matrix.Diagonal((-1,1,1));sw=lambda n:n[:-1]+("R" if n[-1]=="L" else "L") if n[-2:] in(".L",".R") else n
    return {sw(b):F@m@F for b,m in P.items()}
class Person:
    def __init__(s,name):
        s.name=name;s.o=D.objects[name+"_rig"];s.o.rotation_mode="QUATERNION";s.mesh=D.objects[name];s.pb=s.o.pose.bones;s.M={};s.h={};s.t={};s.par={};s.order=[]
        for b in s.o.data.bones:
            s.M[b.name]=b.matrix_local.to_3x3();s.h[b.name]=b.head_local.copy();s.t[b.name]=b.tail_local.copy();s.par[b.name]=b.parent.name if b.parent else None
        todo=[b.name for b in s.o.data.bones]
        while todo:
            for n in list(todo):
                if s.par[n] is None or s.par[n] in s.order:s.order.append(n);todo.remove(n)
        for b in s.pb:
            b.rotation_mode="QUATERNION"
            for c in list(b.constraints):b.constraints.remove(c)
        s.sc=s.o.scale[0]
    def fk(s,P,root=I3):
        "armature-space rotations and joint heads/tails; root turns the whole body about the hips"
        G={};H={};T={}
        for n in s.order:
            p=s.par[n];L=P.get(n,I3)
            if p is None:G[n]=root@L;H[n]=s.h[n].copy()
            else:G[n]=G[p]@L;H[n]=H[p]+G[p]@(s.h[n]-s.h[p])
            T[n]=H[n]+G[n]@(s.t[n]-s.h[n])
        return G,H,T
    def set(s,P,loc=(0,0,0),q=None,heading=0.,feet=False):
        """loc = world position of the hips (or of the ground under the person when feet=True); q = extra world rotation of the body about the hips; heading: degrees, 0 = faces -y, 180 = faces the sea"""
        Q=(q or Quaternion())@Quaternion((0,0,1),math.radians(heading));G,H,T=s.fk(P);Qm=Q.to_matrix();hip=s.h["spine"]
        if feet:
            z=min((Qm@((x-hip)*s.sc)).z for x in(T["toe.L"],T["toe.R"],H["toe.L"],H["toe.R"],H["foot.L"]-Vector((0,0,.07)),H["foot.R"]-Vector((0,0,.07))));loc=Vector(loc)-Vector((0,0,z))
        loc=Vector(loc);s.o.rotation_quaternion=Q;s.o.location=loc-Qm@(hip*s.sc);s.Q=Qm;s.L=s.o.location.copy();s.H={k:s.L+Qm@(v*s.sc) for k,v in H.items()};s.T={k:s.L+Qm@(v*s.sc) for k,v in T.items()}
        for n in s.order:
            M=s.M[n];L=P.get(n);s.pb[n].rotation_quaternion=(M.transposed()@L@M).to_quaternion() if L is not None else (1,0,0,0)
    def hide(s,v=True):
        s.o.hide_render=s.mesh.hide_render=v;s.o.hide_viewport=s.mesh.hide_viewport=v
    def reach(s,P,side,target,pole,loc,q=None,heading=0.):
        "returns P with the arm on this side placed so the wrist is at the world point target; pole = world direction the elbow points to"
        Q=((q or Quaternion())@Quaternion((0,0,1),math.radians(heading))).to_matrix();hip=s.h["spine"];u,f="upper_arm."+side,"forearm."+side;G,H,T=s.fk(P)
        t=hip+Q.transposed()@(Vector(target)-Vector(loc))/s.sc;pole=(Q.transposed()@Vector(pole)).normalized();A=H[u];l1=(s.t[u]-s.h[u]).length;l2=(s.t[f]-s.h[f]).length;d=t-A;L=min(max(d.length,abs(l1-l2)+.01),(l1+l2)*.998);d.normalize()
        ca=(l1*l1+L*L-l2*l2)/(2*l1*L);p=(pole-d*pole.dot(d)).normalized();E=A+d*(l1*ca)+p*(l1*math.sqrt(max(0,1-ca*ca)));W=A+d*L;P=dict(P);gp=G[s.par[u]]
        for n,a,b in((u,A,E),(f,E,W)):
            cur=gp@P.get(n,I3)@(s.t[n]-s.h[n]).normalized();g=cur.rotation_difference((b-a).normalized()).to_matrix()@gp@P.get(n,I3);P[n]=gp.transposed()@g;gp=g
        return P
# ------------------------------------------------ clips taken from the Mixamo files on disk
MAP={"spine":"Hips","spine.001":"Spine","spine.002":"Spine1","spine.003":"Spine2","neck":"Neck","head":"Head"}
for s_,l_ in(("L","Left"),("R","Right")):MAP.update({"shoulder."+s_:l_+"Shoulder","upper_arm."+s_:l_+"Arm","forearm."+s_:l_+"ForeArm","hand."+s_:l_+"Hand","thigh."+s_:l_+"UpLeg","shin."+s_:l_+"Leg","foot."+s_:l_+"Foot","toe."+s_:l_+"ToeBase"})
def grab(fbx,out,step=1):
    "armature-space rotations R = pose * rest^-1 in y-forward axes turned to ours, and hip height/shift in leg lengths"
    S=bpy.context.scene;old={*D.objects};bpy.ops.import_scene.fbx(filepath=fbx,use_anim=True);new=[o for o in D.objects if o not in old];a=next(o for o in new if o.type=="ARMATURE");act=a.animation_data.action;f0,f1=[int(v) for v in act.frame_range]
    pre=a.data.bones[0].name.split(":")[0]+":" if ":" in a.data.bones[0].name else "";W=a.matrix_world.to_3x3().normalized();names=[b for b in MAP if pre+MAP[b] in a.data.bones];rest={b:(W@a.data.bones[pre+MAP[b]].matrix_local.to_3x3()).normalized() for b in names};dirs={b:(W@(a.data.bones[pre+MAP[b]].tail_local-a.data.bones[pre+MAP[b]].head_local)).normalized() for b in names}
    hh=(a.matrix_world@a.data.bones[pre+"Hips"].head_local).z;rot=[];hip=[];keep=S.frame_current
    for f in range(f0,f1+1,step):
        S.frame_set(f);rot.append([[list(r) for r in ((W@a.pose.bones[pre+MAP[b]].matrix.to_3x3()).normalized()@rest[b].transposed())] for b in names]);hip.append(list((a.matrix_world@a.pose.bones[pre+"Hips"].head)/hh))
    acts=[act];np.savez(out,names=names,rot=np.array(rot,np.float32),hip=np.array(hip,np.float32),dirs=np.array([list(dirs[b]) for b in names]),fps=S.render.fps)
    for o in new:D.objects.remove(o)
    for x in acts:D.actions.remove(x)
    S.frame_set(keep);return out,f1-f0+1,hh
class Clip:
    def __init__(s,path,person):
        z=np.load(path);s.names=list(z["names"]);s.rot=z["rot"];s.hip=z["hip"];s.n=len(s.rot);p=person;s.leg=p.h["spine"].z
        s.Q0={b:(p.t[b]-p.h[b]).normalized().rotation_difference(Vector(d)).to_matrix() for b,d in zip(s.names,z["dirs"])};s.p=p
        for b in("spine","spine.001","spine.002","spine.003","neck","head","shoulder.L","shoulder.R","foot.L","foot.R","toe.L","toe.R"):s.Q0[b]=Matrix.Identity(3)
    def at(s,f,loop=True):
        "pose at (fractional) frame, and the hip offset in metres"
        i=int(math.floor(f));k=f-i;j=i+1
        if loop:i%=s.n-1;j%=s.n-1
        else:i=min(max(i,0),s.n-1);j=min(max(j,0),s.n-1)
        G={b:(Matrix(s.rot[i][n].tolist()).to_quaternion().slerp(Matrix(s.rot[j][n].tolist()).to_quaternion(),k)).to_matrix()@s.Q0[b] for n,b in enumerate(s.names)};P={}
        for b in s.names:
            q=s.p.par[b]
            while q and q not in G:q=s.p.par[q]
            P[b]=(G[q].transposed() if q else I3)@G[b]
        return P,Vector(((s.hip[i]*(1-k)+s.hip[j]*k)*s.leg).tolist())
