d=r'D:\3d shorts\freefall\scripts\\'
def ed(n,*P):
    s=open(d+n,encoding='utf-8').read()
    for a,b in P: assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
    open(d+n,'w',encoding='utf-8').write(s)
ed('f12_shots.py',("'Hand.L':[('X',-8-16*curl)]}); body(P,FLO,(89,0,-6))","""'Hand.L':[('X',HX[0]+HX[1]*curl)],'Hand.R':[('X',HX[2])],'Leg.R':[('X',5)],'Foot.L':[('X',62)],'Foot.R':[('X',62)]}); body(P,FLO,(89,0,-6))
    bpy.context.view_layer.update(); M=r.matrix_world                       # arms really rest on the platform
    for s,z in(('L',FZ[0]),('R',FZ[1])):
        a,b=r.pose.bones['Arm.'+s],r.pose.bones['ForeArm.'+s]; S0,E,T=M@a.head,M@b.head,M@b.tail; m=(S0+T)/2; reach('Arm.'+s,'ForeArm.'+s,(T.x,T.y,z),(E.x-m.x,E.y-m.y,-.10))
HX=(2,-9,0); FZ=(1.055,1.06)
def _fb0(curl): P=dict(P_PRONE"""),
(",.55*math.exp(-k/13),g.uniform(0,6)+k*.03",",.26*math.exp(-k/7),g.uniform(0,6)+k*.03"))
s=open(d+'f12_shots.py',encoding='utf-8').read(); i=s.index("def _fb0(curl): P=dict(P_PRONE"); j=s.index("def floordust"); print(repr(s[i:j])); s=s[:i]+s[j:]; open(d+'f12_shots.py','w',encoding='utf-8').write(s)
