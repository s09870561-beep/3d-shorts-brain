d=r'D:\3d shorts\freefall\scripts\\'
s=open(d+'f12_shots.py',encoding='utf-8').read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep("min(6700.,70+560*math.exp(-.105*(f-1)))","min(6700.,120+760*math.exp(-.1*(f-1)))")
rep("math.log(95)","math.log(176)"); rep(".lerp(V3((.10,2.05,3.35)),dr)",".lerp(V3((.10,1.75,2.75)),dr)"); rep("lerp(h,4200,z)","lerp(h,2400,z)")
rep("a=R(62+10*u)","a=R(-14+12*u)"); rep("h,62+10*u)","h,-14+12*u)"); rep("glint=1.3*math","glint=.7*math")
a=s.index("SPR=D.objects['ST_Spray']"); b=s.index("BZ=.95")
s=s[:a]+'''SPR,WEB=D.objects['ST_Spray'],D.objects['ST_Web']
def S02(f):
    """boots meet the glass, time stops; the crack spreads in three jumps (f103, f111, f119) but never lets go"""
    hit=103.; k=max(0,f-hit); fz=hit+.03*k if k else f; SUN((.62,.30,-.72),(.2,-.9,-.3),sky=1.1,amb=.62,key=8.5,rime=4.); world(0,0,0,0); t=fz/30; J=((103,.42),(111,.30),(119,.42))
    P={'UpLeg.L':[('Y',-2),('X',-30)],'Leg.L':[('X',30)],'Foot.L':[('X',FT)],'UpLeg.R':[('Y',3),('X',-24)],'Leg.R':[('X',30)],'Foot.R':[('X',FT)],'Arm.L':[('Y',-70),('X',10)],'Arm.R':[('Y',60),('X',6)],'Spine':[('X',8)],'Head':[('X',24)]}
    body(flail(P,fz,.25),(IX-.20,IY,IZ+BZ+1.0*max(0,hit-f)-.004*k),(6,0,78)); an=R(lerp(-46,24,io((f-101.5)/29))); rr=lerp(1.55,1.10,S(f,102,125)); c=V3((IX+math.cos(an)*rr,IY+math.sin(an)*rr,0)); c.z=rfz(c.x)+lerp(.34,.46,S(f,103,127)); q=sum(math.exp(-(f-h)/1.8)*(f>=h)*w for h,w in J)
    setcam(c,qaim(c,(IX-.06,IY,IZ+lerp(.40,.22,S(f,103,125))),lerp(-7,4,S(f,102,127))),26,rr,3.2,.05+3.6*q,f); w=sum(a*eo((f-h+.6)/3.,2.4) for h,a in J)+.003*k; WEB.scale=(max(.001,w),)*3; SPR.scale=(max(.001,eo(k/3.5,2.2)*(.62+.008*k)),)*3; C.update(T=0.,tt=3.4+fz/30,lg=1.)
FT=26
'''+s[b:]
open(d+'f12_shots.py','w',encoding='utf-8').write(s)
b=open(d+'f12_bake.py',encoding='utf-8').read()
b=b.replace("'ST_Spray'","'ST_Spray','ST_Web'"); a="(*A_,'W_Far','W_Near','W_Town','ST_'),('ST_Intact','ST_Teeth','ST_Sheen')"; assert b.count(a)==1; b=b.replace(a,"(*A_,'ST_'),('ST_Shards','ST_Teeth','ST_Sheen','RB_Scarf')")
a="if s==102: vec(SPR,'scale',SPR.scale)"; assert b.count(a)==1; b=b.replace(a,a+"; vec(WEB,'scale',WEB.scale)"); b=b.replace("SHD,SPR,BOMB","SHD,SPR,WEB,BOMB")
open(d+'f12_bake.py','w',encoding='utf-8').write(b)
