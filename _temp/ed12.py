d=r'D:\3d shorts\freefall\scripts\\'
def ed(n,*P):
    s=open(d+n,encoding='utf-8').read()
    for a,b in P: assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
    open(d+n,'w',encoding='utf-8').write(s)
ed('f12_shots.py',("fill=.8); floordust(f,14,.022*(1-S(f,1044,1054)))\ndef S24","fill=.8); sundisc(c,70,26*(1-S(f,1044,1054))+.01); floordust(f,14,.022*(1-S(f,1044,1054)))\ndef S24"))
ed('f12_bake.py',("if s==1043: return (*A_,'ST_','SHAFT'","if s==1043: return (*A_,'ST_','SUNDISC','SHAFT'"),("if s in(894,917,950,980): vec(SDI","if s in(894,917,950,980,1043): vec(SDI"))
