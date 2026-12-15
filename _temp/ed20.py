d=r'D:\3d shorts\freefall\scripts\\'
def ed(n,*P):
    s=open(d+n,encoding='utf-8').read()
    for a,b in P: assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
    open(d+n,'w',encoding='utf-8').write(s)
ed('f12_shots.py',("lerp(-.12,-.055,e)","lerp(-.050,-.008,e)"),("X('Head',(.0,-.07,1.55))-a)*.50","X('Head',(.0,-.07,1.55))-a)*.08"))
ed('f12_bake.py',("('M_AirFlow','STRENGTH',C['flow'])","('M_AirFlow','STRENGTH',C['flow']*.62)"),
("'ST_Bed','ST_Rails','ST_Sleepers')","'ST_Bed','ST_Rails','ST_Sleepers','ST_CutIron')"),
("('ST_Shards','ST_Teeth','ST_Sheen','RB_Scarf')","('ST_Shards','ST_Teeth','ST_Sheen','RB_Scarf','ST_CutIron')"),
("('RB_Scarf','ST_Shards','ST_Teeth','ST_Sheen'","('RB_Scarf','ST_CutIron','ST_Shards','ST_Teeth','ST_Sheen'"),
("('RB_Scarf','ST_Intact'","('RB_Scarf','ST_Iron','ST_Intact'"),("'L_StFill'),('ST_Intact','ST_Sheen'","'L_StFill'),('ST_Iron','ST_Intact','ST_Sheen'"),("('ST_Intact','RB_Hose'","('ST_Iron','ST_Intact','RB_Hose'"))
