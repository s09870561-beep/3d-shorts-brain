d=r'D:\3d shorts\freefall\scripts\\'
s=open(d+'f12_shots.py',encoding='utf-8').read()
def rep(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
rep("[('Y',3),('X',-28)],'Leg.R':[('X',42)],'Foot.R':[('X',FT)]","[('Y',3),('X',-44)],'Leg.R':[('X',50)],'Foot.R':[('X',22)]")
rep("body(flail(P,fz,.25),(IX-.20,IY,IZ+BZ+1.0*max(0,hit-f)-.004*k)","Q=flail(P,fz,.25); Q.update({n:P[n] for n in P if n[:2] in('Up','Le','Fo') and n[:4]!='Fore'}); body(Q,(IX-.20,IY,IZ+BZ+1.0*max(0,hit-f))")
rep("BZ=.95","BZ=.985")
open(d+'f12_shots.py','w',encoding='utf-8').write(s)
