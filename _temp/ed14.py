d=r'D:\3d shorts\freefall\scripts\\'
s=open(d+'f12_shots.py',encoding='utf-8').read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep("(.03+.04*n1(303,t*1.2),.66,-.2)","(.03+.04*n1(303,t*1.2),.84,-.2)")
rep(".lerp(V3((.05,2.5,4.3)),dr)",".lerp(V3((.10,2.05,3.35)),dr)")
a=s.index("z=ei((f-64)/8.5,2.2)"); b=s.index("setcam(c,q,lerp(20,22,dr)")
s=s[:a]+"z=ei((f-63.5)/9,2.); dn=V3((.95,1.7,-5.5)); c=c.lerp(dn,z); q=q.slerp(qaim(dn,dn+V3((0,-.25,-1)),14),sm(z*1.25)); W.location.z=-lerp(h,4200,z); "+s[b:]
a=s.index("def S02(f):"); b=s.index("BZ=.93")
s=s[:a]+'''SPR=D.objects['ST_Spray']
def S02(f):
    hit=103.; k=max(0,f-hit); fz=hit+.03*k if k else f; SUN((.50,.42,-.76),(-.6,.7,-.35),sky=1.1,amb=.6,key=8.,rime=5.); world(0,0,0,0); t=fz/30
    P={'UpLeg.L':[('Y',-3),('X',-30)],'Leg.L':[('X',34)],'Foot.L':[('X',2)],'UpLeg.R':[('Y',2),('X',-4)],'Leg.R':[('X',8)],'Foot.R':[('X',-4)],'Arm.L':[('Y',-70),('X',10)],'Arm.R':[('Y',60),('X',6)],'Spine':[('X',6)],'Head':[('X',22)]}
    body(flail(P,fz,.35),(IX+.10,IY-.02,IZ+BZ+1.0*max(0,hit-f)),(5,0,25)); an=R(lerp(-122,-62,io((f-101.5)/30))); rr=lerp(1.45,1.02,S(f,102,124)); c=V3((IX+math.cos(an)*rr,IY+math.sin(an)*rr,0)); c.z=rfz(c.x)+lerp(.24,.40,S(f,103,127)); setcam(c,qaim(c,(IX,IY,IZ+lerp(.36,.22,S(f,103,125))),lerp(-9,4,S(f,102,127))),24,rr,3.2,.05+2.0*math.exp(-k/2.)*(f>=hit),f)
    g=eo(k/3.5,2.2); SPR.scale=(max(.001,g*(.92+.010*k)),)*3; C.update(T=.0035*eo(k/5,2)+.00012*k,tt=3.4+fz/30,lg=1.)
'''+s[b:]
rep("BZ=.93","BZ=.95")
open(d+'f12_shots.py','w',encoding='utf-8').write(s)
b=open(d+'f12_bake.py',encoding='utf-8').read()
def repb(a,c):
    global b; assert b.count(a)==1,(b.count(a),a); b=b.replace(a,c)
repb("'ST_'),('HELMET','NECK','ST_Shards','ST_Teeth')","'ST_'),('HELMET','NECK','ST_Shards','ST_Teeth','ST_Spray')")
repb("'ST_'),('ST_Intact','ST_Teeth')\n","'ST_'),('ST_Intact','ST_Teeth','ST_Sheen')\n")
repb("('RB_Scarf','ST_Shards','ST_Teeth')","('RB_Scarf','ST_Shards','ST_Teeth','ST_Sheen','ST_Spray')")
repb("'L_StFill'),('RB_Scarf','ST_Intact')","'L_StFill'),('RB_Scarf','ST_Intact','ST_Sheen','ST_Spray')")
repb("'L_StFill'),('ST_Intact',)","'L_StFill'),('ST_Intact','ST_Sheen','ST_Spray')")
repb("('ST_Intact','RB_Hose')","('ST_Intact','RB_Hose','ST_Sheen','ST_Spray')")
repb("    if s==128: vec(BOMB","    if s==102: vec(SPR,'scale',SPR.scale)\n    if s==128: vec(BOMB")
repb("SHD,BOMB,PK","SHD,SPR,BOMB,PK")
open(d+'f12_bake.py','w',encoding='utf-8').write(b)
