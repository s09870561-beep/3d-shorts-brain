p=r'D:\3d shorts\freefall\scripts\f12_shots.py'; s=open(p,encoding='utf-8').read()
i=s.index("def floorbody(curl):"); j=s.index("def floordust")
s=s[:i]+'''def sethand(s,pitch,yaw=0.,roll=0.):
    """hand along the forearm's floor direction, palm down; pitch>0 lifts the knuckles"""
    bpy.context.view_layer.update(); M=r.matrix_world; b=r.pose.bones['ForeArm.'+s]; h=r.pose.bones['Hand.'+s]; d=(M@b.tail-M@b.head); d.z=0; d.normalize(); sd=V3((0,0,1)).cross(d)
    d0=h.bone.matrix_local.to_3x3()@V3((0,1,0)); d0.z=0; d0.normalize(); F=lambda a,n:Matrix((a,n.cross(a),n)).transposed()
    Rw=Matrix.Rotation(R(yaw),3,'Z')@Matrix.Rotation(R(roll),3,d)@Matrix.Rotation(R(pitch),3,sd)@F(d,V3((0,0,1)))@F(d0,V3((0,0,1))).transposed(); m=(M.to_3x3().inverted()@Rw@h.bone.matrix_local.to_3x3()).normalized().to_4x4(); m.translation=h.head; h.matrix=m; bpy.context.view_layer.update()
def floorbody(curl):
    P=dict(P_PRONE); P.update({'Fingers.L':[('Y',6+30*curl)],'Fingers.R':[('Y',-16)],'Leg.R':[('X',5)],'Foot.L':[('X',62)],'Foot.R':[('X',62)]}); body(P,FLO,(89,0,-6))
    bpy.context.view_layer.update(); M=r.matrix_world                       # arms really rest on the platform
    for s,z in(('L',1.055+.022*curl),('R',1.058)):
        a,b=r.pose.bones['Arm.'+s],r.pose.bones['ForeArm.'+s]; S0,E,T=M@a.head,M@b.head,M@b.tail; m=(S0+T)/2; reach('Arm.'+s,'ForeArm.'+s,(T.x,T.y,z),(E.x-m.x,E.y-m.y,-.10))
    sethand('L',PL[0]+PL[1]*curl,YL); sethand('R',PL[0]+3,0)
PL=(4,5); YL=0
'''+s[j:]
open(p,'w',encoding='utf-8').write(s)
