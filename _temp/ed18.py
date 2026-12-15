d=r'D:\3d shorts\freefall\scripts\\'
def ed(n,*P):
    s=open(d+n,encoding='utf-8').read()
    for a,b in P: assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
    open(d+n,'w',encoding='utf-8').write(s)
ed('f12_shots.py',("(.75,-.45,-.45),sky=1.3,amb=.60,key=7.5,rime=4.)","(0.,.9,-.45),sky=1.3,amb=.62,key=7.5,rime=3.)"))
ed('f18_hookfx.py',("19,1.0,7,.0062","19,1.0,7,.0046"),("15,.75,6,.0055","15,.75,6,.0042"),("Emission Strength'].default_value=.22","Emission Strength'].default_value=.10"),("(.74,.80,.80,1)","(.62,.72,.74,1)"),("up=nrm*.030","up=nrm*.034"))
ed('mux_preview.py',("def ck(f):\n","""def hookclock(f):
    \"\"\"clock of the new hook: 0:02 as the ground comes, spins back up, dives to 0:01 on the glass, spins up again; the end dives into frame 1\"\"\"
    e=lambda x,k:1-(1-max(0,min(1,x)))**k
    if f<=27: return 2 if f<14 else 1
    if f<40: return 1+79*e((f-27)/12,1.6)
    if f<80: return 80-(f-40)*.1
    if f<=101: return 76-75*((f-79)/22)**1.5
    if f<=127: return 1
    if f<=137: return 1+69.4*e((f-127)/9,1.8)
    if 1072<=f: return 80 if f<1080 else max(2,80-78*((f-1079)/14)**1.3)
    return None
def ck(f):
"""),
("    if f<950: v=ck(f);","    if f<=137: c=(max(1,int(math.ceil(hookclock(f)-1e-6))),)\n    elif f<950: v=ck(f);"),
("    elif f>=1072: c=(80,)","    elif f>=1072: c=(int(math.ceil(hookclock(f)-1e-6)),)"),
("col=RED if 764<=f<950 else","col=RED if 764<=f<950 or ((f<=137 or f>=1072) and v<=10) else"),
("for a in(38,240,483,764,917,1072)","for a in(14,40,102,240,483,764,917,1072)"))
