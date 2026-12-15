d=r'D:\3d shorts\freefall\scripts\\'
s=open(d+'f12_shots.py',encoding='utf-8').read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep("SUN((.62,.30,-.72),(.2,-.9,-.3),sky=1.1,amb=.62,key=8.5,rime=4.)","SUN((-.66,.34,-.67),(.75,-.45,-.45),sky=1.3,amb=.60,key=7.5,rime=4.)")
rep("'UpLeg.L':[('Y',-2),('X',-30)],'Leg.L':[('X',30)],'Foot.L':[('X',FT)],'UpLeg.R':[('Y',3),('X',-24)],'Leg.R':[('X',30)]","'UpLeg.L':[('Y',-2),('X',-34)],'Leg.L':[('X',36)],'Foot.L':[('X',FT)],'UpLeg.R':[('Y',3),('X',-28)],'Leg.R':[('X',42)]")
rep("body(flail(P,fz,.25),(IX-.20,IY,IZ+BZ","body(flail(P,fz,.25),(IX-.20,IY,IZ+BZ")
open(d+'f12_shots.py','w',encoding='utf-8').write(s)
b=open(d+'f12_bake.py',encoding='utf-8').read()
a="('HELMET','NECK','ST_Shards','ST_Teeth','ST_Spray','ST_Web')"; assert b.count(a)==1; b=b.replace(a,"('HELMET','NECK','ST_Shards','ST_Teeth','ST_Spray','ST_Web','ST_Bed','ST_Rails','ST_Sleepers')")
open(d+'f12_bake.py','w',encoding='utf-8').write(b)
