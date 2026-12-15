import shutil
d=r'D:\3d shorts\freefall\scripts\\'
p=d+'f12_shots.py'; s=open(p,encoding='utf-8').read(); shutil.copy(p,r'D:\3d shorts\_temp\f12_shots_before_ed10.py')
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:60]); return s.replace(a,b)
s=rep(s,"min(1,.95*S(k,-.5,1.2))","min(1,.95*S(k,0.,1.5))")
s=rep(s,"world(-160,220,lerp(2300,2150,u),35)","world(-160,1120,lerp(2300,2150,u),35)")
i=s.index("def S23(f):"); j=s.index("SH=[(1,101,S01)")
s=s[:i]+'''# no pole flip: S23 turns its S22 view by the shortest way, S24 adds the roll that is left (ROLL) while only sky is in frame; same body, light and distance on both sides of the cut
def up23(f):
    u=clamp((f-1042)/30); y=V3((IX+.3,IY-.4,80-8*u)); hole=V3((IX+.05,IY-.05,IZ+1)); g=ei(u,2.3)*52; return u,y,CE.lerp(hole,sm(g/10.8) if g<10.8 else 1)+V3((0,0,max(0,g-10.8)))
Q22=qaim(CE,(IX+.25,IY-.15,IZ),0); OFF=Euler((R(-7.5),0,0)).to_quaternion()
def roll(f): return S(f,1054,1084)
def free23(f): u,y,c=up23(f); d=(y-c).normalized(); return (Q22@V3((0,0,-1))).rotation_difference(d)@Q22
def p24(f): u=clamp((f-1071.5)/23.5); return V3((.45,2.2,lerp(Z24,-1.6,eo(u*1.9,2.4))))
_u,_y,_c=up23(1071.5); Z24=-((_y-_c).length-.2)
_d=free23(1071.5).inverted()@qaim(p24(1071.5),(0,.1,.15),0); ROLL=2*math.atan2(_d.z,_d.w); ROLL=(ROLL+math.pi)%(2*math.pi)-math.pi
def RZ(a): return Quaternion((0,0,1),a)
Q23E=free23(1071.5)@RZ(ROLL*roll(1071.5))@OFF; Q24S=qaim(p24(1071.5),(0,.1,.15),0)@RZ(-ROLL*(1-roll(1071.5)))@OFF
def S23(f):
    q0=rig.rotation_quaternion.copy(); S01(f-1096); C['glint']=0.; u,y,c=up23(f); root.rotation_quaternion=(Q23E@Q24S.inverted())@root.rotation_quaternion; root.location=y; world(0,0,0,0); rig.rotation_quaternion=q0
    k=S(f,1055,1070); SUN(V3(SD).lerp(V3((.57,-.48,-.67)),k),V3((.1,.9,-.35)).lerp(V3((-.4,.75,-.5)),k),amb=lerp(.6,.42,k),sky=lerp(1.9,1.1,S(f,1050,1066)),key=lerp(8,7.5,k))
    q=free23(f)@RZ(ROLL*roll(f))@Quaternion().slerp(OFF,S(f,1044,1058)); setcam(c,q,lerp(30,50,io(u)),lerp(60,22,k),lerp(16,5.6,k),.15,f); C.update(sat=lerp(.74,1.,S(f,1052,1068)),shaft=.13*(1-S(f,1046,1056)),fill=.8); floordust(f,14,.022*(1-S(f,1044,1054)))
def S24(f):
    g=f-1096; q0=rig.rotation_quaternion.copy(); S01(g); rig.rotation_quaternion=q0; gl=C['glint']; l,qe,le=s01cam(g); a=S(f,1079,1093); P0,P1=p24(f),V3((1.35,1.25,1.2)); e=io(a); c=P0*(1-e)**2+P1*2*e*(1-e)+l*e*e
    q=(qaim(c,(0,.1,.15),lerp(0,-14,a))@RZ(-ROLL*(1-roll(f)))@Quaternion().slerp(OFF,1-S(f,1076,1084))).slerp(qe,S(f,1083,1095)); setcam(c,q,lerp(50,20,io((f-1073)/15)),lerp(22,1.6,S(f,1073,1086)),5.6,.22,g); SUN((.57,-.48,-.67),(-.4,.75,-.5),sky=1.1-.1*S(f,1074,1090)); C['glint']=gl
'''+s[j:]
open(p,'w',encoding='utf-8').write(s)
p=d+'f12_bake.py'; s=open(p,encoding='utf-8').read()
s=rep(s,"(f-1096 if f>1071.5 else f)/30","(f-1096 if f>1042.5 else f)/30")
s=rep(s,"if s==1043: return (*A_,'ST_','SHAFT','PUFF_','L_StFill'),('ST_Intact',)","if s==1043: return (*A_,'ST_','SHAFT','PUFF_','L_StFill'),('ST_Intact','RB_Hose')")
open(p,'w',encoding='utf-8').write(s)
