d=r'D:\3d shorts\freefall\scripts\\'
s=open(d+'f12_shots.py',encoding='utf-8').read()
for a,b in(("120+760*math.exp(-.1*(f-1))","120+1330*math.exp(-.13*(f-1))"),("math.log(176)","math.log(165)"),("TOWN1=(330.,-120.)","TOWN1=(260.,420.)"),("sky=1.3,amb=.62,key=7.5,rime=3.)","sky=1.45,amb=.78,key=9.5,rime=3.)")):
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
open(d+'f12_shots.py','w',encoding='utf-8').write(s)
