p=r'D:\3d shorts\freefall\scripts\f12_shots.py'; s=open(p,encoding='utf-8').read()
def rep(s,a,b):
    assert s.count(a)==1,(s.count(a),a[:60]); return s.replace(a,b)
s=rep(s,"d=(y-c).normalized(); return (Q22@V3((0,0,-1))).rotation_difference(d)@Q22","z=Q22@V3((0,0,-1)); d=z.lerp((y-c).normalized(),S(f,1043,1057)).normalized(); return z.rotation_difference(d)@Q22")
s=rep(s,"world(-160,1120,","world(-230,1640,")
open(p,'w',encoding='utf-8').write(s)
