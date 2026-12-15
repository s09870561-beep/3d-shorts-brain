"""Shots 1-24 as functions of a (fractional) frame. Each sets body, world, camera and the scalar channels in C. f12_bake.py samples them."""
import bpy, math, random, sys, time
from mathutils import Vector, Matrix, Quaternion, Euler, noise
exec(open(r"D:\3d shorts\freefall\scripts\f_lib.py").read()); sys.path.insert(0,r"D:\3d shorts\freefall\scripts"); import fall_model as FM
R=math.radians; V3=Vector
if 'FR' not in globals(): FR=FM.run(22000,lambda t:170 if t<30 else 120)
def clamp(x,a=0.,b=1.): return max(a,min(b,x))
def sm(x): x=clamp(x); return x*x*(3-2*x)
def S(f,a,b): return sm((f-a)/(b-a))
def io(x): x=clamp(x); return x**3*(x*(6*x-15)+10)
def eo(x,k=3): return 1-(1-clamp(x))**k
def ei(x,k=3): return clamp(x)**k
def lerp(a,b,t): return a+(b-a)*t
def ip(x,P):
    if x<=P[0][0]: return P[0][1]
    for (a,va),(b,vb) in zip(P,P[1:]):
        if x<=b: return va+(vb-va)*(x-a)/(b-a)
    return P[-1][1]
def ips(x,P,w=1.6): return sum(ip(x+k*w,P) for k in(-1,-.5,0,.5,1))/5
CK=[(1,80),(240,60),(400,54),(482.99,51),(483,71),(764,10),(917,0)]
def altc(f,_c={}):
    k=round(f*4)/4
    if k not in _c: c=ip(k,CK); t=(80-c) if k<483 else 101-c; _c[k]=max(22.,FM.at(FR,max(t,0))[1]*.3048)
    return _c[k]
def n1(s,t): return noise.noise(V3((s*7.137+.31,t,s*1.731)))*2
BA=dict(Arm=8,ForeArm=11,Hand=13,UpLeg=6,Leg=10,Foot=8,Spine=1.5,Spine1=1.5,Spine2=1.5,Head=3.5,Fingers=12,Neck=2)
ALLB=[b.name for b in r.data.bones]
def flail(P,f,amt=1.,hz=1.7,buf=.16):
    t=f/30; Q={k:list(v) for k,v in P.items()}
    for i,n in enumerate(ALLB):
        a=BA.get(n.split('.')[0],0)*amt
        if a: Q[n]=Q.get(n,[])+[('X',a*(n1(i,t*hz)+buf*n1(i+40,t*9))),('Y',.6*a*(n1(i+80,t*hz)+buf*n1(i+120,t*9)))]
    return Q
def mixp(A,B,t):
    o={}
    for n in set(A)|set(B):
        a={ax:0 for ax in 'XYZ'}; b=dict(a)
        for x,d in A.get(n,[]): a[x]+=d
        for x,d in B.get(n,[]): b[x]+=d
        o[n]=[(ax,lerp(a[ax],b[ax],t)) for ax in 'YXZ']
    return o
F_=lambda c:{'Fingers.L':[('Y',c)],'Fingers.R':[('Y',-c)]}
P_DIVE={'Arm.L':[('Y',-88),('X',14)],'ForeArm.L':[('Y',-26)],'Arm.R':[('Y',78),('X',4)],'ForeArm.R':[('Y',44),('X',-10)],'UpLeg.L':[('Y',-5),('X',-12)],'Leg.L':[('X',24)],'UpLeg.R':[('Y',6),('X',6)],'Leg.R':[('X',16)],'Foot.L':[('X',34)],'Foot.R':[('X',38)],'Spine1':[('X',-4)],'Head':[('X',10)],**F_(14)}
P_TUCK={'Arm.L':[('Y',-20),('X',-42)],'ForeArm.L':[('Y',30),('X',-40)],'Arm.R':[('Y',20),('X',-42)],'ForeArm.R':[('Y',-30),('X',-40)],'UpLeg.L':[('X',-38)],'Leg.L':[('X',62)],'UpLeg.R':[('X',-42)],'Leg.R':[('X',66)],'Spine':[('X',10)],'Spine1':[('X',12)],'Head':[('X',8)],**F_(60)}
P_SPREAD={'Spine':[('X',-5)],'Spine1':[('X',-7)],'Spine2':[('X',-5)],'Neck':[('X',-16)],'Head':[('X',-24),('Z',5)],'Arm.L':[('Y',-47),('X',16)],'ForeArm.L':[('Y',-46),('X',10)],'Arm.R':[('Y',36),('X',20)],'ForeArm.R':[('Y',62),('X',4)],'Hand.L':[('X',16)],'Hand.R':[('X',10)],'UpLeg.L':[('Y',-30),('X',12)],'Leg.L':[('X',46)],'UpLeg.R':[('Y',26),('X',4)],'Leg.R':[('X',32)],'Foot.L':[('X',24)],'Foot.R':[('X',20)],**F_(-6)}
P_LIMP={'Spine':[('X',-8)],'Spine1':[('X',-9),('Z',6)],'Spine2':[('X',-6)],'Neck':[('X',-22)],'Head':[('X',-24),('Y',10)],'Arm.L':[('Y',-34),('X',-62)],'ForeArm.L':[('X',-18)],'Arm.R':[('Y',48),('X',-40)],'ForeArm.R':[('X',-38)],'Hand.L':[('X',-30)],'Hand.R':[('X',-35)],'UpLeg.L':[('X',-48),('Y',-8)],'Leg.L':[('X',30)],'UpLeg.R':[('X',-26),('Y',16)],'Leg.R':[('X',12)],'Foot.L':[('X',26)],'Foot.R':[('X',30)],**F_(26)}
P_PRONE={'Neck':[('X',-4)],'Head':[('Z',62),('X',-6)],'Arm.L':[('Y',-118),('X',4)],'ForeArm.L':[('Y',-22)],'Hand.L':[('X',-4)],'Arm.R':[('Y',28),('X',6)],'ForeArm.R':[('Y',66)],'UpLeg.L':[('Y',-12)],'UpLeg.R':[('Y',22),('X',-4)],'Leg.R':[('X',18)],'Foot.L':[('X',48)],'Foot.R':[('X',46)],**F_(18)}
C={}
def qaim(loc,target,roll=0): return (V3(target)-V3(loc)).normalized().to_track_quat('-Z','Y')@Quaternion((0,0,1),R(roll))
def setcam(loc,q,lens,focus=3.,fstop=16.,shake=0.,f=0):
    if shake: t=f/30; q=q@Euler((R(shake*(n1(201,t*2.1)+.5*n1(202,t*8))),R(shake*(n1(203,t*2.1)+.5*n1(204,t*8))),R(shake*.8*n1(205,t*1.7)))).to_quaternion()
    rig.rotation_mode='QUATERNION'; rig.location=loc
    if q.dot(rig.rotation_quaternion)<0: q=-q
    rig.rotation_quaternion=q; C['lens']=lens; C['focus']=max(.2,focus); C['fstop']=fstop
def body(P,loc=(0,0,0),rot=(0,0,0)):
    root.rotation_mode='QUATERNION'; q=Euler([R(a) for a in rot]).to_quaternion()
    if q.dot(root.rotation_quaternion)<0: q=-q
    root.rotation_quaternion=q; root.location=loc
    for n in ALLB: qset(n,P.get(n,[]))
def world(x,y,h,rz=35): W.location=(x,y,-h); W.rotation_euler=(0,0,R(rz))
def X(bone,p):
    """rest-space point carried by a bone -> world"""
    bpy.context.view_layer.update(); pb=r.pose.bones[bone]; return r.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@V3(p)
PUF=[o for o in D.objects if o.name.startswith('PUFF_')]
def puffs(L):
    q=rig.rotation_quaternion
    for i,o in enumerate(PUF):
        if i<len(L): l,s,c,a,ro=L[i]; o.location=l; o.scale=(s,)*3; o.rotation_quaternion=q@Quaternion((0,0,1),ro); o.color=(*c,a)
        else: o.location=(0,0,-9999); o.color=(0,0,0,0)
def rs(*k): return random.Random(str(k))
def SUN(d,rim=None,amb=.42,sky=1.,key=7.5,rime=3.): C.update(sund=V3(d).normalized(),rim=V3(rim or (-d[0],-d[1],d[2])).normalized(),amb=amb,sky=sky,key=key,rime=rime)
IX,IY,IZ=sc['imp']; BOMB=D.objects['B17_Body']; PK,PT,WA,SNW,SDI,SHF=[D.objects[n] for n in('TORN_PACK','PINE_TREE','WATER','SNOW','SUNDISC','SHAFT')]
for o in(PK,BOMB,SDI,SHF): o.rotation_mode='QUATERNION'
SPG=[o for o in D.objects if o.name.startswith('SPRIG_')]; TRB=[o for o in D.objects if o.name.startswith('SPRIGT')]
# ================================================================ S01-S12: you
# hook v2: the picture does what the words say. f1-27 the town hits your boots; f28-72 time rewinds, four miles up; f73-101 the glass roof hits you first; f102-127 frozen on the first crack.
P_BRACE={'ForeArm.L':[('Y',-20)],'ForeArm.R':[('Y',20)]}
def hook_pose(f):
    t=f/30; w=t*2*math.pi*1.05; k=math.sin(w+.4); k2=math.sin(w+3.3)
    return {'UpLeg.L':[('Y',-7),('X',-40+15*k)],'Leg.L':[('X',20-14*k)],'Foot.L':[('X',6+12*k2)],'UpLeg.R':[('Y',9),('X',-36+15*k2)],'Leg.R':[('X',22-14*k2)],'Foot.R':[('X',8-10*k)],'Spine':[('X',-6)],'Spine1':[('X',-4)],'Fingers.L':[('Y',6+20*k)],'Fingers.R':[('Y',-22-16*k2)]}
def s01cam(f):
    t=f/30; return V3((.03+.02*n1(301,t*1.6),.26+.02*n1(302,t*1.6),1.00)),qaim((.03,.26,1.00),(.03+.04*n1(303,t*1.2),.84,-.2),-3+4*math.sin(t*1.5)),20.
def h1(f): return min(6700.,120+1330*math.exp(-.13*(f-1)))
def povbody(f,amt=.8,br=0.):
    """your own arms and legs from inside; br 0..1 = arms thrown up in front of your face"""
    t=f/30; body(flail(hook_pose(f),f,amt),(0,0,0),(2*n1(310,t*1.4),2*n1(311,t*1.4),180+3*n1(312,t)))
    L0=V3((-.27+.09*n1(320,t*2.6),.66+.08*n1(321,t*2.4),.26+.16*n1(322,t*2.6))); R0=V3((.33+.09*n1(323,t*2.5),.58+.08*n1(324,t*2.6),.16+.18*n1(325,t*2.4)))
    reach('Arm.L','ForeArm.L',L0.lerp(V3((-.02,.62,.62)),br),(-1,-.2,.2)); reach('Arm.R','ForeArm.R',R0.lerp(V3((.13,.66,.50)),br),(1,-.3,0)); qset('Hand.L',[('X',-38+16*n1(326,t*3)-20*br),('Y',-10)]); qset('Hand.R',[('X',16+18*n1(327,t*3)-50*br),('Y',14)])
def S01(f):
    SUN((.57,-.48,-.67),(-.4,.75,-.5)); povbody(f,.8,S(f,17,25)); world(*TOWN1,h1(f),35+1.6*f/30)
    l,q,le=s01cam(f); setcam(l,q,le,1.6,5.6,.30+.8*S(f,12,26),f); C.update(glint=0.)
TOWN1=(260.,420.)
def S01B(f):
    SUN((.57,-.48,-.67),(-.4,.75,-.5),sky=1.1,amb=.55); u=(f-27.5)/45; t=f/30; e=eo((f-27.5)/13,2.2); h=math.exp(lerp(math.log(165),math.log(6700),e)); k=math.sin(t*5.2)
    P={**P_DIVE,'Neck':[('X',-16)],'Head':[('X',-30),('Z',6*n1(330,t))],'UpLeg.L':[('Y',-9),('X',-34+16*k)],'Leg.L':[('X',42-18*k)],'UpLeg.R':[('Y',10),('X',-12-16*k)],'Leg.R':[('X',30+14*k)]}
    body(flail(P,f,1.3,1.9,.25),(0,0,0),(-6+6*n1(331,t),6*n1(332,t),180+14*u)); world(lerp(TOWN1[0],-600,e),lerp(TOWN1[1],900,e),h,35+6*u)
    o=eo((f-27.5)/14,2.4); dr=S(f,40,64); c=V3((.03,.40,1.15)).lerp(V3((.34,1.35,2.35)),o).lerp(V3((.10,1.75,2.75)),dr); q=qaim(c,(0,.18,.10),lerp(-3,7,S(f,28,60))); z=ei((f-63.5)/9,2.); dn=V3((.95,1.7,-5.5)); c=c.lerp(dn,z); q=q.slerp(qaim(dn,dn+V3((0,-.25,-1)),14),sm(z*1.25)); W.location.z=-lerp(h,2400,z); setcam(c,q,lerp(20,22,dr),(c-V3((0,0,.6))).length,4,.30+.9*math.exp(-((f-29)/4)**2),f); C.update(lg=1.5)
def rfz(x): return IZ+(IX-x)*RSL
RSL=.5
def S01C(f):
    SUN((.57,-.48,-.67),(-.4,.75,-.5)); u=clamp((f-72.5)/29); povbody(f,.9,0); h=IZ+1.15+760*(1-u)**2.5; a=R(-14+12*u); g=V3((IX,IY-.25,0)); g=V3((g.x*math.cos(a)-g.y*math.sin(a),g.x*math.sin(a)+g.y*math.cos(a),0)); fo=V3((0,.05,0)); world(fo.x-g.x,fo.y-g.y,h,-14+12*u); l,q,le=s01cam(f); setcam(l,q,le,lerp(1.6,2.2,u),5.6,.35+.8*S(f,90,101),f); C.update(glint=.7*math.exp(-((f-79)/4)**2))
SPR,WEB=D.objects['ST_Spray'],D.objects['ST_Web']
def S02(f):
    """boots meet the glass, time stops; the crack spreads in three jumps (f103, f111, f119) but never lets go"""
    hit=103.; k=max(0,f-hit); fz=hit+.03*k if k else f; SUN((-.66,.34,-.67),(0.,.9,-.45),sky=1.45,amb=.78,key=9.5,rime=3.); world(0,0,0,0); t=fz/30; J=((103,.42),(111,.30),(119,.42))
    P={'UpLeg.L':[('Y',-2),('X',-34)],'Leg.L':[('X',36)],'Foot.L':[('X',FT)],'UpLeg.R':[('Y',3),('X',-44)],'Leg.R':[('X',50)],'Foot.R':[('X',22)],'Arm.L':[('Y',-70),('X',10)],'Arm.R':[('Y',60),('X',6)],'Spine':[('X',8)],'Head':[('X',24)]}
    Q=flail(P,fz,.25); Q.update({n:P[n] for n in P if n[:2] in('Up','Le','Fo') and n[:4]!='Fore'}); body(Q,(IX-.20,IY,IZ+BZ+1.0*max(0,hit-f)),(6,0,78)); an=R(lerp(-46,24,io((f-101.5)/29))); rr=lerp(1.55,1.10,S(f,102,125)); c=V3((IX+math.cos(an)*rr,IY+math.sin(an)*rr,0)); c.z=rfz(c.x)+lerp(.34,.46,S(f,103,127)); q=sum(math.exp(-(f-h)/1.8)*(f>=h)*w for h,w in J)
    setcam(c,qaim(c,(IX-.06,IY,IZ+lerp(.40,.22,S(f,103,125))),lerp(-7,4,S(f,102,127))),26,rr,3.2,.05+3.6*q,f); w=sum(a*eo((f-h+.6)/3.,2.4) for h,a in J)+.003*k; WEB.scale=(max(.001,w),)*3; SPR.scale=(max(.001,eo(k/3.5,2.2)*(.95+.012*k)),)*3; C.update(T=0.,tt=3.4+fz/30,lg=1.)
FT=26
BZ=.985
def S03(f):
    SUN((-.25,.80,-.52),(.5,-.7,-.4),sky=1.25,amb=.5); u=(f-127.5)/45; t=f/30; body(flail(mixp(P_DIVE,P_LIMP,.35),f,1.3),(0,0,0),(-28+26*u,14*math.sin(t*2),200+50*u)); world(2500,9000,6640)
    c=V3((1.5,-3.0,-1.15)); dist=lerp(27,125,ei(u,1.35)); d=V3((-5.2,11,19)).normalized(); bp=c+d*dist+V3((6*u,0,0)); BOMB.location=bp; BOMB.rotation_quaternion=Euler((R(-7+5*u),R(4),R(28+6*u))).to_quaternion()
    a=V3((-.02,.02,.15)); mid=((a-c).normalized()*1.02+(bp-c).normalized()).normalized(); w=io((f-130)/9); q=qaim(c,c+V3((-.9,2.2,-2.6))).slerp(qaim(c,c+mid,-5),w)@Euler((R(4*math.exp(-((f-141.5)/2.6)**2)-3*math.exp(-((f-129.5)/1.6)**2)),0,0)).to_quaternion(); setcam(c,q,24,3.6,8,.35+.5*math.exp(-((f-139)/4)**2),f)
    M_=BOMB.rotation_quaternion.to_matrix(); L=[]
    for k in range(30): g=rs('sm',k); age=((k/30+u*1.6)%1.); L.append((bp+M_@V3((2.6-age*52,9.0+g.uniform(-.6,.6)*(1+3*age),.6+age*3.4+g.uniform(-1,1)*age*2)),2.8+age*13+g.random()*1.5,(.17,.16,.16),(1-age)**.8*1.0*min(1,age*18),g.uniform(0,6)+age))
    for k in range(8): g=rs('fi',k); a_=((k/8+f*.21)%1.); L.append((bp+M_@V3((2.9-a_*5,9.0+g.uniform(-.3,.3),.55+g.uniform(-.2,.3))),(1.9-a_*.9),(7.,2.1*(1-a_*.5),.32),(1-a_)*.95,g.uniform(0,6)+f))
    puffs(L)
def S04(f):
    SUN((.62,.42,-.62),(-.6,-.5,-.5),sky=1.2); u=(f-172.5)/67; t=f/30; body(flail(mixp(P_DIVE,P_LIMP,.25),f,1.5),(0,0,0),(-18+34*u+6*math.sin(t*1.7),10*math.sin(t*1.3),150+65*u)); world(-2600,15500,lerp(6500,5600,u),35)
    e=io(u/.82); c=V3((lerp(-3.2,1.2,e),lerp(-12.5,-15.0,e),lerp(2.4,1.2,e))); setcam(c,qaim(c,(lerp(-.6,.15,e),0,lerp(-1.6,-.9,e)),lerp(3,-1.5,e)),35,15,16,.14,f)
    k=(f-216)/6.; m=rig.rotation_quaternion.to_matrix(); PK.location=c+m@V3((.10+.10*k,.06+.42*k+.05*k*abs(k),-1.12-.12*abs(k))); PK.rotation_quaternion=(Euler((R(60+38*k),R(25*k),R(200+22*k)))).to_quaternion()
def S05(f):
    SUN((.30,.72,-.62),(-.7,-.1,-.5),sky=1.3); u=(f-239.5)/49; t=f/30; body(flail(P_DIVE,f,.8,2.3,.35),(0,0,0),(4+3*n1(1,t),3*n1(2,t),-12+10*n1(3,t*.5))); world(1500,9500,altc(f)); an=R(lerp(-118,-78,io(u))); rr=lerp(4.1,3.1,ei(u,1.6)); c=V3((math.cos(an)*rr,math.sin(an)*rr,lerp(.9,-.75,io(u)))); setcam(c,qaim(c,(0,0,lerp(.10,.0,u)),lerp(-6,7,u)),35,rr-.2,2.8,lerp(.25,.8,u),f); C['flow']=.22
def S06(f):
    SUN((.45,.55,-.70),(-.5,-.4,-.6),sky=1.35,amb=.85); u=(f-288.5)/48; t=f/30; d=ips(f,[(288,6.5),(299,1.4),(306,.42),(314,.34),(337,.85)],3); k=math.sin(t*5)
    body(flail({**P_DIVE,'UpLeg.L':[('Y',-9),('X',-34+14*k)],'Leg.L':[('X',40-18*k)],'UpLeg.R':[('Y',10),('X',-8-12*k)],'Leg.R':[('X',22+12*k)]},f,.9,2.3,.3),(0,0,0),(7+3*n1(4,t),3*n1(5,t),20+8*u)); world(0,0,altc(f)); c=V3((.28,-.62,-1.02-d)); setcam(c,qaim(c,(.02,-.14,-.50),9-12*u),24,d+.35,2.8,.45+.9*math.exp(-((f-303)/5)**2),f); C['flow']=.16
def S07(f):
    SUN((.62,.62,-.48),(-.7,-.5,-.35),sky=1.2,amb=.5); t=f/30; hit=S(f,361,368)
    P=dict(P_DIVE); P['Head']=[('X',24-10*hit),('Z',lerp(-16,5,sm((f-344)/30)))]; P['Neck']=[('X',8-4*hit)]; body(flail(P,f,.55,1.5,.35),(0,0,0),(5,0,6+4*n1(6,t*.6))); e=io((f-337)/52); hc=X('Head',(0,-.07,1.645)); c=hc+V3((lerp(.40,.10,e),-lerp(1.50,1.02,e),lerp(-.20,-.12,e))); d=(X('Head',(0,-1.07,1.645))-hc).normalized(); v=(hc-c).normalized(); d=(v-2*v.dot(d)*d).normalized(); h=altc(f); k=min(9000,h/max(.05,-d.z)); world(d.x*k+900,d.y*k+700,h); C['lg']=1.7; setcam(c,qaim(c,hc+V3((0,0,lerp(-.050,-.008,e))),lerp(-5,0,e)),65,(hc-c).length,1.8,.16,f)
def S08(f):
    SUN((.60,.50,-.62),(-.6,-.5,-.5),sky=1.25); u=(f-399.5)/33; t=f/30; e=ei(u,1.9); body(flail(mixp(P_DIVE,P_SPREAD,.30*sm(u)),f,.9,2.),(0,0,0),(8+16*sm(u),4*n1(7,t),28)); world(900,10500,altc(f)); c=V3((lerp(-1.4,-.6,u),-4.7,lerp(.5,-2.7,e))); setcam(c,qaim(c,(0,0,lerp(.0,-.75,e)),lerp(4,-2,u)),35,4.8,4,.2,f); C['flow']=.24
def S09(f):
    SUN((.60,.50,-.62),(-.6,-.5,-.5),sky=.75,amb=.45); u=(f-432.5)/46; t=f/30; den=S(f,451,459); body(flail(mixp(P_DIVE,P_SPREAD,.30+.12*den),f,.8+.5*den,2.2,.2+.3*den),(0,0,.12*den),(24+6*den,4*n1(8,t),28-6*u)); world(700,11000,altc(f)); e=io(u); c=V3((lerp(-1.3,1.1,e),-lerp(5.6,4.5,e),lerp(.35,-.15,e))); setcam(c,qaim(c,(0,0,.02+.12*den),lerp(-2,3,e)),28,4.8,5.6,.14+.6*math.exp(-((f-458)/4)**2),f); C['motes']=ips(f,[(432,-3),(451,17.5),(459,25.5),(480,42)],2)
def spread_state(f):
    a=S(f,472,481); b=1-(1-clamp((f-483)/5.))**2.4; o=math.exp(-max(0,f-488)/4.2)*math.sin(max(0,f-488)*.85)*.16; return mixp(mixp(mixp(P_DIVE,P_SPREAD,.42),P_TUCK,a),P_SPREAD,b+o),b,o
def S10(f):
    SUN((-.42,.66,-.62),(.6,-.6,-.35),sky=1.35,amb=.62); t=f/30; P,b,o=spread_state(f); u=(f-478.5)/57; body(flail(P,f,lerp(.6,.9,b),2.2,.4),(0,0,.16*math.exp(-((f-489)/3.)**2)+.04*n1(11,t)),(lerp(34,84,b)-42*o,4*n1(9,t)+lerp(-12,0,b),18+6*u)); world(-6200+500*u,12600,altc(max(f,483)))
    c=V3((lerp(1.10,.45,io(u)),lerp(-2.55,-2.0,io(u)),lerp(-1.15,-1.28,u))); setcam(c,qaim(c,(.02,-.05,-.04),lerp(9,-3,io(u))),24,2.35,2.8,.22+1.5*math.exp(-((f-486.5)/2.6)**2),f); C['flow']=.26*S(f,484,490); C['bow']=.75*S(f,484,488)*(1-.6*S(f,492,520))
def S11(f):
    SUN((-.42,.46,-.74),(.6,-.5,-.5),sky=1.25,amb=.5); u=(f-535.5)/48; e=io(u/.78); t=f/30; body(flail(P_SPREAD,f,.7,1.6,.25),(0,0,.04*n1(12,t)),(84,4*n1(13,t),24)); world(lerp(-1400,-900,u),lerp(2600,2200,u),altc(f)); el=R(lerp(-24,56,e)); az=R(lerp(-72,-128,e)); rr=lerp(3.0,4.6,e); c=V3((math.cos(az)*math.cos(el)*rr,math.sin(az)*math.cos(el)*rr,math.sin(el)*rr)); setcam(c,qaim(c,(0,.0,lerp(-.03,.05,e)),lerp(-3,4,e)),lerp(28,40,e),rr,4,.16,f); C['flow']=.16*(1-e); C['bow']=.28*(1-S(f,540,560))
def S12(f):
    SUN((.55,-.30,-.76),(-.6,.6,-.5)); u=(f-583.5)/35; e=eo((f-584)/28,2.4); t=f/30; P=dict(P_SPREAD); P['Head']=[('X',-10),('Z',-6)]; P['Fingers.R']=[('Y',-4)]; body(flail(P,f,.5,1.6,.3),(0,0,0),(80,0,4)); reach('Arm.R','ForeArm.R',(-.17+.03*n1(14,t*1.5),-1.17,-.20+.03*n1(15,t*1.5)),(-1,.1,-.3)); qset('Hand.R',[('X',-58),('Y',18)])
    world(lerp(1500,-180,e),lerp(-1500,-2350,e),lerp(2750,2500,u),35+lerp(-22,0,e)); c=V3((.05,-.70,.20)); setcam(c,qaim(c,(-.07,-1.30,-.62),lerp(10,-1,e)),24,.62,4.,.25,f); C['draw']=S(f,595,612)
# ================================================================ S13-S16: where to land
P_SLAM={**P_DIVE,'Arm.L':[('Y',-8),('X',-12)],'ForeArm.L':[('X',-18)],'Arm.R':[('Y',6),('X',-16)],'ForeArm.R':[('X',-22)],'UpLeg.L':[('X',-46)],'Leg.L':[('X',84)],'UpLeg.R':[('X',-40)],'Leg.R':[('X',76)],'Spine':[('X',14)],'Spine1':[('X',12)],'Head':[('X',22)]}
def S13(f):
    SUN((.50,.55,-.66),(-.6,-.6,-.4),sky=1.1,amb=.5); k=max(0,f-664.6); hit=k>0; H=ip(f,[(618,88),(664.6,0),(700,0)]); dec=1-math.exp(-k/5.)
    body(flail(mixp(P_DIVE,P_SLAM,dec*.95),f if not hit else 664.6+k*.15,.2 if hit else .9),(0,0,-.30*dec),(4,0,24)); WA.location=(0,0,-1.03-H)
    e=sm((f-619)/46); c=V3((lerp(3.6,2.3,e),lerp(-5.2,-6.6,e),lerp(3.6,.75,e)))+V3((-.25,.5,-.1))*eo(k/26); setcam(c,qaim(c,(0,0,lerp(-2.4,-.30,e)),lerp(6,-1,e)),lerp(40,50,e),6.6,5.6,.2+(2.6*math.exp(-k/4) if hit else 0),f); C.update(rad=(.4+9.5*eo(k/22,2.2)) if hit else 0.,glow=(.95*math.exp(-k/12)+.10) if hit else 0.); L=[]
    if hit:
        for i in range(20): g=rs('sp',i); a=i/20*6.283+g.random()*.3; v=g.uniform(.5,1.3); q=eo(k/24,2); L.append((V3((math.cos(a)*(.5+2.1*q*v),math.sin(a)*(.5+2.1*q*v),-1.0+.9*v*q-.9*q*q*.55)),.5+1.5*q,(.80,.92,1.),.26*math.exp(-k/7),g.uniform(0,6)+k*.03))
    puffs(L)
HITS=((708,.35),(721,1.),(727.5,.8),(734,1.)); TZ=[(694,-21.5),(708,-13.2),(721,-8.1),(727.5,-6.0),(734,-4.0),(742,-1.35)]
def S14(f):
    SUN((.50,.50,-.70),(-.6,-.6,-.3),sky=.95,amb=.40,key=5.); z=ips(f,TZ); j=sum(a*math.exp(-max(0,f-h)/3.2)*(f>=h) for h,a in HITS); sw=sum(a*math.exp(-max(0,f-h)/6)*math.sin((f-h)*.9)*(f>=h) for h,a in HITS); body(flail(mixp(P_DIVE,P_TUCK,.45*clamp(j)),f,1.2,2.4),(.05*sw,0,.10*j),(10+16*sw,8*sw,24+(f-695)*.6)); PT.location=(-.95,.95,z); PT.rotation_euler=(R(1.6*sw),R(1.2*sw),.6); SNW.location=(0,0,z)
    for o in TRB: o.location.z=z-.6
    e=io((f-695)/46); c=V3((lerp(2.0,2.8,e),-lerp(6.0,5.0,e),lerp(1.5,.55,e))); setcam(c,qaim(c,(-.15,0,lerp(-.5,-.02,e)),lerp(-5,3,e)),35,5.4,4,.22+1.3*j,f)
    for i,o in enumerate(SPG):
        g=rs('sg',i); h,_=HITS[1+i%3]; k=(f-h)/30
        if k<0: o.location=(0,0,-999); continue
        v=V3((g.uniform(-2.6,2.8),g.uniform(-3.4,.8),g.uniform(2.5,7))); o.location=V3((g.uniform(-.5,.4),g.uniform(-.2,.5),g.uniform(-.9,-.2)))+v*k/(1+1.6*k)+V3((0,0,.8*k)); s=o['s']; o.scale=(s,s,s); w=g.uniform(4,11); o.rotation_euler=(g.uniform(0,6)+w*k,g.uniform(0,6)+w*.7*k,g.uniform(0,6))
    L=[]
    for i in range(30):
        g=rs('sd',i); h,a=HITS[i%4]; k=(f-h)/30
        if k>=0: L.append((V3((g.uniform(-1.1,.9),g.uniform(-.7,.9),g.uniform(-.9,.4)))+V3((g.uniform(-1,1),g.uniform(-1,.6),2.2))*k,.5+2.0*k+g.random()*.5,(.93,.96,1.),.75*a*math.exp(-k/.35),g.uniform(0,6)+k))
    puffs(L)
def S15(f):
    if f<749.6:
        S14(min(f,742)); k=f-742; body(flail(P_TUCK,f,.3),(0,0,-.75*eo(k/7,2)),(24,0,40)); L=[]; c=V3(rig.location); setcam(c,rig.rotation_quaternion.copy(),35,5,5.6,2.2*math.exp(-max(0,k)/3),f); m=rig.rotation_quaternion.to_matrix()
        for i in range(44):
            g=rs('wb',i); a=i*2.4; q=eo(k/7.5,2.); v=g.uniform(.5,1.2)
            if i<34: L.append((V3((math.cos(a)*2.6*v*q,-abs(math.sin(a))*4.2*v*q,-1.1+2.6*g.random()*q)),.7+4.2*q*g.uniform(.7,1.2),(1.02,1.04,1.08),min(1,.95*S(k,0.,1.5)),g.uniform(0,6)))
            else: L.append((c+m@V3((g.uniform(-.5,.5),g.uniform(-.8,.8),-1.4)),2.6,(1.02,1.04,1.08),S(k,2.5,6.5),g.uniform(0,6)))
        puffs(L); return
    SUN((.57,-.48,-.67)); u=(f-749.5)/14; e=eo(u,2.6); world(0,640,760,35); tg=V3(W.location)+V3((0,0,10)); c=tg*(.30*e); body({},(0,40,900)); setcam(c,qaim(c,tg,lerp(7,0,e)),lerp(35,60,e),900,16,.12,f); C['glint']=.08+.55*math.exp(-((f-758.5)/2.4)**2)+.14*S(f,757,760); m=rig.rotation_quaternion.to_matrix(); L=[]
    for i in range(30): g=rs('wc',i); q=eo((f-749)/9,2); L.append((c+m@V3((g.uniform(-.55,.55)*(1+3.2*q),g.uniform(-1,1)*(1+3.2*q),-1.6-.6*g.random())),2.4+1.6*q,(1.02,1.04,1.08),1-S(f,749.5,757),g.uniform(0,6)+.02*f))
    puffs(L)
def S16(f):
    SUN((.50,.62,-.60),(-.7,-.6,-.3),sky=1.05,amb=.5); u=(f-763.5)/36; P=dict(P_SPREAD); P['Head']=[('X',-6),('Z',3)]; P['Neck']=[('X',-6)]; body(flail(P,f,.22,1.1,.3),(0,0,0),(84,0,8)); a=X('Head',(.004,-.07,1.650)); c=X('Head',(.10,-1.20+.05*u,1.50)); d=(c-a).normalized(); h=570-20*u; world(a.x+d.x/-d.z*h+30,a.y+d.y/-d.z*h+60,h,35+3*u); C['lg']=2.0; setcam(c,qaim(c,a+V3((0,0,0))+(X('Head',(.0,-.07,1.55))-a)*.08,-4+2*u),85,(a-c).length,1.8,.05,f)
# ================================================================ S17-S22: Alan Magee, 1943
def S17(f):
    SUN((.66,.36,-.66),(-.7,-.4,-.5)); t=f/30; u=(f-799.5)/39; body(flail(P_LIMP,f,.75,.9,.2),(0,0,0),(-78+6*n1(21,t),7*n1(22,t),30+26*u)); world(-230,1640,lerp(2300,2150,u),35); c=V3((.15,-.72,5.5-.7*sm(u))); setcam(c,Quaternion((0,0,1),R(lerp(-14,16,io(u))))@qaim(c,(0,-.35,0)),28,c.z,.8,.14,f); C.update(sat=.60,glint=.15)
def S18(f):
    SUN((.62,.22,-.75),(-.6,-.6,-.4),amb=.5); t=f/30; u=(f-838.5)/55; body(flail(P_LIMP,f,.9,1.0,.3),(0,0,0),(-84+9*math.sin(t*1.4),8*math.sin(t*1.1+1),62+16*u)); c=V3((lerp(-4.3,-3.2,io(u)),lerp(-4.2,-5.0,io(u)),lerp(3.0,2.7,u))); world(520,640,lerp(880,300,u**1.15),35+6*u); setcam(c,qaim(c,(0,.0,-.42),lerp(4,-5,u)),50,c.length,2.8,.22+.3*u,f); C.update(sat=.60,glint=.2)
SD=(.13,-.085,-.985); SHF.rotation_quaternion=V3(SD).normalized().to_track_quat('-Z','Y')
def T_(f): return ip(f,[(916,0.),(935,.16),(949,.60),(979.45,1.5),(979.55,9.),(1100,12)])
def bodyz(f): return IZ+.35+1.8*(917-f) if f<917 else IZ+.35-ip(f,[(917,0),(918.5,.75),(935,6.6),(938,9.4),(960,40)])
def stcam(f):
    d=S(f,918,936); c=V3((IX-.78,IY-1.62,IZ-5.85)); tg=V3((IX-.16,IY-.42,IZ)).lerp(V3((IX+.02,IY+.14,IZ-2.6)),.80*d); return c,qaim(c,tg,lerp(-4,-9,d))
def sundisc(c,dist=70,size=30): SDI.location=V3(c)-V3(SD).normalized()*dist; SDI.scale=(size,)*3; SDI.rotation_quaternion=rig.rotation_quaternion
def S19(f):
    SUN(SD,(-.2,.9,-.3),amb=.65,sky=1.7,key=9); world(0,0,0,0); body(flail(P_LIMP,f,.6,1.,.2),(IX-.05,IY-.1,bodyz(f)),(-70,14,140)); c,q=stcam(f); setcam(c,q,26,12,5.6,.06+.5*S(f,905,913),f); sundisc(c); C.update(sat=.72,fill=1.); puffs([])
P_HIT={**P_LIMP,'Spine1':[('X',14)],'UpLeg.L':[('X',-70)],'UpLeg.R':[('X',-52)],'Arm.L':[('Y',-60),('X',-86)],'Arm.R':[('Y',70),('X',-72)]}
def S20(f):
    SUN(SD,(-.2,.9,-.3),amb=.65,sky=2.0,key=10,rime=4.); world(0,0,0,0); T=T_(f); k=max(0,f-917); ky=clamp(k/18); body(flail(mixp(P_LIMP,P_HIT,S(f,917,922)),917+T*30,.6,1.,.2),(IX-.05+.1*ky,IY-.1+.12*ky,bodyz(f)),(-70-22*ky,14-10*ky,140+20*ky)); c,q=stcam(f); setcam(c,q,28,ip(f,[(917,5.6),(927,3.4),(935,2.1),(942,5.)]),2.8,.1+1.5*math.exp(-k/5)+1.3*math.exp(-((f-937.5)/2.6)**2),f); sundisc(c); L=[]
    for i in range(40):
        g=rs('du',i); a=i*2.4; v=g.uniform(.3,1.5); tt=T/(1+2.2*T); dn=g.uniform(1.,15.); L.append((V3((IX,IY,IZ))+V3((math.cos(a)*v*(.35+3.2*tt),math.sin(a)*v*(.35+3.2*tt),-dn*tt+.1)),.35+(2.2+2.*g.random())*eo(T/.30,1.6),(1.05,1.0,.90) if i%3 else (.62,.62,.62),min(.28,T*20)*(1-.93*S(T,.10,.42)),g.uniform(0,6)+T*1.4))
    puffs(L); C.update(sat=.74,shaft=.11*S(f,918,930),fill=1.)
FLO=(4.75,1.35,1.145)
def sethand(s,pitch,yaw=0.,roll=0.):
    """hand along the forearm's floor direction, palm down; pitch>0 lifts the knuckles"""
    bpy.context.view_layer.update(); M=r.matrix_world; b=r.pose.bones['ForeArm.'+s]; h=r.pose.bones['Hand.'+s]; d=(M@b.tail-M@b.head); d.z=0; d.normalize(); sd=V3((0,0,1)).cross(d)
    d0=h.bone.matrix_local.to_3x3()@V3((0,1,0)); d0.z=0; d0.normalize(); F=lambda a,n:Matrix((a,n.cross(a),n)).transposed()
    Rw=Matrix.Rotation(R(yaw),3,'Z')@Matrix.Rotation(R(roll),3,d)@Matrix.Rotation(R(pitch),3,sd)@F(d,V3((0,0,1)))@F(d0,V3((0,0,1))).transposed(); m=(M.to_3x3().inverted()@Rw@h.bone.matrix_local.to_3x3()).normalized().to_4x4(); m.translation=h.head; h.matrix=m; bpy.context.view_layer.update()
def floorbody(curl):
    P=dict(P_PRONE); P.update({'Fingers.L':[('Y',6+23*curl)],'Fingers.R':[('Y',-16)],'Leg.R':[('X',5)],'Foot.L':[('X',62)],'Foot.R':[('X',62)]}); body(P,FLO,(89,0,-6))
    bpy.context.view_layer.update(); M=r.matrix_world                       # arms really rest on the platform
    for s,z in(('L',1.055+.040*curl),('R',1.066)):
        a,b=r.pose.bones['Arm.'+s],r.pose.bones['ForeArm.'+s]; S0,E,T=M@a.head,M@b.head,M@b.tail; m=(S0+T)/2; reach('Arm.'+s,'ForeArm.'+s,(T.x,T.y,z),(E.x-m.x,E.y-m.y,-.10))
    sethand('L',PL[0]+PL[1]*curl,YL); sethand('R',PL[0]+3,0)
PL=(-35,5); YL=0
def floordust(f,n=26,a=.06):
    L=[]
    for i in range(n): g=rs('fd',i); t=f/30; L.append((V3((g.uniform(2.6,6.6),g.uniform(-.4,4.2),1.2+(g.random()*7+.12*t)%7)),g.uniform(1.4,3.4),(.78,.84,.92),a*g.uniform(.3,1),g.uniform(0,6)+.05*t))
    puffs(L)
def S21(f):
    SUN(SD,(.1,.9,-.35),amb=.30,sky=.75,key=6.,rime=1.4); world(0,0,0,0); floorbody(S(f,955,961)*(1-.75*S(f,963,969))+.8*S(f,970,976)); h=X('Fingers.L',(.66,.11,.955)); u=(f-949.5)/30; c=h+V3((lerp(-.40,-.28,u),lerp(-1.10,-.92,u),lerp(.16,.13,u))); setcam(c,qaim(c,h+V3((.01,.06,.035)),lerp(-2,0,u)),65,(h-c).length,2.0,.05+.5*math.exp(-max(0,f-950)/3),f); C.update(sat=.74,shaft=.25,fill=.35); floordust(f,20,.05)
CE=V3((5.55,.55,1.72))
def S22(f):
    SUN(SD,(.1,.9,-.35),amb=.30,sky=lerp(.75,1.9,S(f,1010,1034)),key=6.,rime=1.4); world(0,0,0,0); floorbody(0); e=io((f-992)/38); c=V3((5.75,-.35,1.95)).lerp(CE,e); q=qaim(c,X('Spine2',(0,.1,1.45)),0).slerp(qaim(c,(IX+.25,IY-.15,IZ),0),e); setcam(c,q,lerp(35,30,e),lerp(1.7,9.5,S(f,998,1018)),2.8,.08,f); sundisc(c,70,26); C.update(sat=.74,shaft=.13,fill=.45); floordust(f,14,.022)
# ================================================================ S23-S24: your turn again, into frame 1
# no pole flip: S23 turns its S22 view by the shortest way, S24 adds the roll that is left (ROLL) while only sky is in frame; same body, light and distance on both sides of the cut
def up23(f):
    u=clamp((f-1042)/30); y=V3((IX+.3,IY-.4,80-8*u)); hole=V3((IX+.05,IY-.05,IZ+1)); g=ei(u,2.3)*52; return u,y,CE.lerp(hole,sm(g/10.8) if g<10.8 else 1)+V3((0,0,max(0,g-10.8)))
Q22=qaim(CE,(IX+.25,IY-.15,IZ),0); OFF=Euler((R(-7.5),0,0)).to_quaternion()
def roll(f): return S(f,1054,1084)
def free23(f): u,y,c=up23(f); z=Q22@V3((0,0,-1)); d=z.lerp((y-c).normalized(),S(f,1043,1057)).normalized(); return z.rotation_difference(d)@Q22
def p24(f): u=clamp((f-1071.5)/23.5); return V3((.45,2.2,lerp(Z24,-1.6,eo(u*1.9,2.4))))
_u,_y,_c=up23(1071.5); Z24=-((_y-_c).length-.2)
_d=free23(1071.5).inverted()@qaim(p24(1071.5),(0,.1,.15),0); ROLL=2*math.atan2(_d.z,_d.w); ROLL=(ROLL+math.pi)%(2*math.pi)-math.pi
def RZ(a): return Quaternion((0,0,1),a)
Q23E=free23(1071.5)@RZ(ROLL*roll(1071.5))@OFF; Q24S=qaim(p24(1071.5),(0,.1,.15),0)@RZ(-ROLL*(1-roll(1071.5)))@OFF
def S23(f):
    q0=rig.rotation_quaternion.copy(); S01(f-1096); C['glint']=0.; u,y,c=up23(f); root.rotation_quaternion=(Q23E@Q24S.inverted())@root.rotation_quaternion; root.location=y; world(0,0,0,0); rig.rotation_quaternion=q0
    k=S(f,1055,1070); SUN(V3(SD).lerp(V3((.57,-.48,-.67)),k),V3((.1,.9,-.35)).lerp(V3((-.4,.75,-.5)),k),amb=lerp(.6,.42,k),sky=lerp(1.9,1.1,S(f,1050,1066)),key=lerp(8,7.5,k))
    q=free23(f)@RZ(ROLL*roll(f))@Quaternion().slerp(OFF,S(f,1044,1058)); setcam(c,q,lerp(30,50,io(u)),lerp(60,22,k),lerp(16,5.6,k),.15,f); C.update(sat=lerp(.74,1.,S(f,1052,1068)),shaft=.13*(1-S(f,1046,1056)),fill=.8); sundisc(c,70,26*(1-S(f,1044,1054))+.01); floordust(f,14,.022*(1-S(f,1044,1054)))
def S24(f):
    g=f-1096; q0=rig.rotation_quaternion.copy(); S01(g); rig.rotation_quaternion=q0; gl=C['glint']; l,qe,le=s01cam(g); a=S(f,1079,1093); P0,P1=p24(f),V3((1.35,1.25,1.2)); e=io(a); c=P0*(1-e)**2+P1*2*e*(1-e)+l*e*e
    q=(qaim(c,(0,.1,.15),lerp(0,-14,a))@RZ(-ROLL*(1-roll(f)))@Quaternion().slerp(OFF,1-S(f,1076,1084))).slerp(qe,S(f,1083,1095)); setcam(c,q,lerp(50,20,io((f-1073)/15)),lerp(22,1.6,S(f,1073,1086)),5.6,.22,g); SUN((.57,-.48,-.67),(-.4,.75,-.5),sky=1.1-.1*S(f,1074,1090)); C['glint']=gl
SH=[(1,27,S01),(28,72,S01B),(73,101,S01C),(102,127,S02),(128,172,S03),(173,239,S04),(240,288,S05),(289,336,S06),(337,399,S07),(400,432,S08),(433,478,S09),(479,535,S10),(536,583,S11),(584,618,S12),(619,694,S13),(695,741,S14),(742,749,S15),(750,763,S15),(764,799,S16),(800,838,S17),(839,893,S18),(894,916,S19),(917,949,S20),(950,979,S21),(980,1042,S22),(1043,1071,S23),(1072,1090,S24),(1091,1097,S24)]
print('shots ok')
