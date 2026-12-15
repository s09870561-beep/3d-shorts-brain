d=r'D:\3d shorts\freefall\scripts\\'
s=open(d+'f12_shots.py',encoding='utf-8').read()
i=s.index("def hook_pose(f):"); j=s.index("def S03(f):")
new='''# hook v2: the picture does what the words say. f1-27 the town hits your boots; f28-72 time rewinds, four miles up; f73-101 the glass roof hits you first; f102-127 frozen on the first crack.
P_BRACE={'ForeArm.L':[('Y',-20)],'ForeArm.R':[('Y',20)]}
def hook_pose(f):
    t=f/30; w=t*2*math.pi*1.05; k=math.sin(w+.4); k2=math.sin(w+3.3)
    return {'UpLeg.L':[('Y',-7),('X',-40+15*k)],'Leg.L':[('X',20-14*k)],'Foot.L':[('X',6+12*k2)],'UpLeg.R':[('Y',9),('X',-36+15*k2)],'Leg.R':[('X',22-14*k2)],'Foot.R':[('X',8-10*k)],'Spine':[('X',-6)],'Spine1':[('X',-4)],'Fingers.L':[('Y',6+20*k)],'Fingers.R':[('Y',-22-16*k2)]}
def s01cam(f):
    t=f/30; return V3((.03+.02*n1(301,t*1.6),.26+.02*n1(302,t*1.6),1.00)),qaim((.03,.26,1.00),(.03+.04*n1(303,t*1.2),.66,-.2),-3+4*math.sin(t*1.5)),20.
def h1(f): return min(6700.,70+560*math.exp(-.105*(f-1)))
def povbody(f,amt=.8,br=0.):
    """your own arms and legs from inside; br 0..1 = arms thrown up in front of your face"""
    t=f/30; body(flail(hook_pose(f),f,amt),(0,0,0),(2*n1(310,t*1.4),2*n1(311,t*1.4),180+3*n1(312,t)))
    L0=V3((-.27+.09*n1(320,t*2.6),.66+.08*n1(321,t*2.4),.26+.16*n1(322,t*2.6))); R0=V3((.33+.09*n1(323,t*2.5),.58+.08*n1(324,t*2.6),.16+.18*n1(325,t*2.4)))
    reach('Arm.L','ForeArm.L',L0.lerp(V3((-.02,.62,.62)),br),(-1,-.2,.2)); reach('Arm.R','ForeArm.R',R0.lerp(V3((.13,.66,.50)),br),(1,-.3,0)); qset('Hand.L',[('X',-38+16*n1(326,t*3)-20*br),('Y',-10)]); qset('Hand.R',[('X',16+18*n1(327,t*3)-50*br),('Y',14)])
def S01(f):
    SUN((.57,-.48,-.67),(-.4,.75,-.5)); povbody(f,.8,S(f,17,25)); world(*TOWN1,h1(f),35+1.6*f/30)
    l,q,le=s01cam(f); setcam(l,q,le,1.6,5.6,.30+.8*S(f,12,26),f); C.update(glint=0.)
TOWN1=(330.,-120.)
def S01B(f):
    SUN((.57,-.48,-.67),(-.4,.75,-.5),sky=1.1,amb=.55); u=(f-27.5)/45; t=f/30; e=eo((f-27.5)/13,2.2); h=math.exp(lerp(math.log(95),math.log(6700),e)); k=math.sin(t*5.2)
    P={**P_DIVE,'Neck':[('X',-16)],'Head':[('X',-30),('Z',6*n1(330,t))],'UpLeg.L':[('Y',-9),('X',-34+16*k)],'Leg.L':[('X',42-18*k)],'UpLeg.R':[('Y',10),('X',-12-16*k)],'Leg.R':[('X',30+14*k)]}
    body(flail(P,f,1.3,1.9,.25),(0,0,0),(-6+6*n1(331,t),6*n1(332,t),180+14*u)); world(lerp(TOWN1[0],-600,e),lerp(TOWN1[1],900,e),h,35+6*u)
    o=eo((f-27.5)/14,2.4); dr=S(f,40,64); c=V3((.03,.40,1.15)).lerp(V3((.34,1.35,2.35)),o).lerp(V3((.05,2.5,4.3)),dr); q=qaim(c,(0,.18,.10),lerp(-3,7,S(f,28,60))); z=ei((f-64)/8.5,2.2); l,qe,le=s01cam(f); c=c.lerp(l+V3((0,.12,.25)),z); q=q.slerp(qe,z); setcam(c,q,lerp(20,22,dr),(c-V3((0,0,.6))).length,4,.30+.9*math.exp(-((f-29)/4)**2),f); C.update(lg=1.5)
def rfz(x): return IZ+(IX-x)*RSL
RSL=.5
def S01C(f):
    SUN((.57,-.48,-.67),(-.4,.75,-.5)); u=clamp((f-72.5)/29); povbody(f,.9,0); h=IZ+1.15+760*(1-u)**2.5; a=R(62+10*u); g=V3((IX,IY-.25,0)); g=V3((g.x*math.cos(a)-g.y*math.sin(a),g.x*math.sin(a)+g.y*math.cos(a),0)); fo=V3((0,.05,0)); world(fo.x-g.x,fo.y-g.y,h,62+10*u); l,q,le=s01cam(f); setcam(l,q,le,lerp(1.6,2.2,u),5.6,.35+.8*S(f,90,101),f); C.update(glint=1.3*math.exp(-((f-79)/4)**2))
def S02(f):
    fz=103.2+.035*max(0,f-103.2) if f>103.2 else f; k=max(0,f-103.2); SUN((.50,.42,-.76),(-.6,.7,-.35),sky=1.1,amb=.6,key=8.,rime=5.); world(0,0,0,0); t=fz/30
    P={'UpLeg.L':[('Y',-5),('X',-22)],'Leg.L':[('X',26)],'Foot.L':[('X',6)],'UpLeg.R':[('Y',7),('X',-8)],'Leg.R':[('X',14)],'Foot.R':[('X',2)],'Arm.L':[('Y',-60),('X',10)],'Arm.R':[('Y',50),('X',6)],'Spine':[('X',6)],'Head':[('X',22)]}
    body(flail(P,fz,.5),(IX,IY,IZ+BZ+1.9*max(0,103.2-f)),(6,0,25)); an=R(lerp(-112,-64,io((f-101.5)/34))); rr=lerp(1.75,1.35,S(f,103,127)); c=V3((IX+math.cos(an)*rr,IY+math.sin(an)*rr,0)); c.z=rfz(c.x)+.30; setcam(c,qaim(c,(IX,IY,IZ+.42),lerp(-7,3,S(f,102,127))),24,rr,3.2,.05+1.6*math.exp(-k/2.2),f); C.update(T=.0002*S(f,102.6,103.4)+.0052*eo(k/24,2),tt=3.4+fz/30,lg=1.)
BZ=.93
'''
s=s[:i]+new+s[j:]
a="SH=[(1,101,S01),(102,127,S02),"; assert s.count(a)==1
s=s.replace(a,"SH=[(1,27,S01),(28,72,S01B),(73,101,S01C),(102,127,S02),")
open(d+'f12_shots.py','w',encoding='utf-8').write(s)
b=open(d+'f12_bake.py',encoding='utf-8').read()
def rep(a,c):
    global b; assert b.count(a)==1,(b.count(a),a); b=b.replace(a,c)
rep("    if s in(1,102,1091): return","    if s==28: return (*A_,*GND),('RB_Hose',)\n    if s==73: return ('AIRMAN',*ONE,*GND,'W_Glint','ST_'),('HELMET','NECK','ST_Shards','ST_Teeth')\n    if s==102: return (*A_,'W_Far','W_Near','W_Town','ST_'),('ST_Intact','ST_Teeth')\n    if s in(1,1091): return")
rep("C['tt']=917/30+T_(f) if","C['tt']=C['tt'] if 'tt' in C else 917/30+T_(f) if")
rep("a((SHD,MP_['T'],0,T_(f)))","a((SHD,MP_['T'],0,C.get('T',T_(f))))")
open(d+'f12_bake.py','w',encoding='utf-8').write(b)
