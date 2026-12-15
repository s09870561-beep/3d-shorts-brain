exec(open('D:/3d shorts/_temp/ed.py').read().split("ed('f1d_color.py'")[0])
import os; os.chdir(r'D:\3d shorts\freefall\scripts')
ed('f12_shots.py',
 # S07: camera a little lower, so the glass shows coast instead of blank sky; face sits above the caption line
 ("world(-400,2600,altc(f)); e=io((f-337)/52); hc=X('Head',(0,-.07,1.645)); c=hc+V3((lerp(.40,.12,e),-lerp(1.55,1.02,e),lerp(-.16,-.05,e))); setcam(c,qaim(c,hc+V3((0,0,-.012)),lerp(-5,0,e))","e=io((f-337)/52); hc=X('Head',(0,-.07,1.645)); c=hc+V3((lerp(.40,.10,e),-lerp(1.50,1.02,e),lerp(-.62,-.46,e))); d=(X('Head',(0,-1.07,1.645))-hc).normalized(); v=(hc-c).normalized(); d=(v-2*v.dot(d)*d).normalized(); h=altc(f); k=min(9000,h/max(.05,-d.z)); world(d.x*k+900,d.y*k+700,h); C['lg']=1.7; setcam(c,qaim(c,hc+V3((0,0,lerp(-.17,-.095,e))),lerp(-5,0,e))"),
 ("P['Head']=[('X',11-14*hit)","P['Head']=[('X',14-12*hit)"),
 ("lerp(.5,-3.3,e))); setcam(c,qaim(c,(0,0,lerp(.0,-1.15,e))","lerp(.5,-2.7,e))); setcam(c,qaim(c,(0,0,lerp(.0,-.75,e))"),
 ("setcam(c,qaim(c,a,-4+2*u),85","C['lg']=2.0; setcam(c,qaim(c,a+V3((0,0,0))+(X('Head',(.0,-.07,1.55))-a)*.85,-4+2*u),85"),
 ("qaim(c,(0,.12,0)),28,c.z","qaim(c,(.10,-.42,0)),28,c.z"),
 ("setcam(c,qaim(c,(0,.0,.12),lerp(4,-5,u)),50","setcam(c,qaim(c,(0,.0,-.42),lerp(4,-5,u)),50"),
 ("min(.36,T*22)","min(.28,T*20)"),
 ("sky=lerp(.75,1.9,S(f,992,1026))","sky=lerp(.75,1.9,S(f,1010,1034))"),("shaft=.30,fill=.45); floordust(f,26,.06)","shaft=.13,fill=.45); floordust(f,14,.022)"),
 ("body(flail(P_DIVE,f,1.6,2.),y,(20,10,60+20*u))","body(flail(mixp(P_DIVE,P_SPREAD,.5),f,1.8,2.),y,(62+14*u,16*math.sin(f*.11),60+40*u))"),("118-14*u","80-8*u"),("84-12*u","80-8*u"),
 ("slerp(qaim(c,y+V3((0,.6,0)),0),S(f,1044,1060))","slerp(qaim(c,y,0)@Euler((R(-7.5),0,0)).to_quaternion(),S(f,1044,1058))"),("shaft=.34*(1-S(f,1046,1056))","shaft=.13*(1-S(f,1046,1056))"),("floordust(f,26,.06*(1-S(f,1044,1054)))","floordust(f,14,.022*(1-S(f,1044,1054)))"),
 ("z=lerp(-62,-1.6,eo(u*1.9,2.4))","z=lerp(-30,-1.6,eo(u*1.9,2.4))"),("q=qaim(c,(0,.1,.15),lerp(0,-14,a)).slerp","q=(qaim(c,(0,.1,.15),lerp(0,-14,a))@Euler((R(-7.5*(1-S(f,1076,1084))),0,0)).to_quaternion()).slerp"),("lerp(60,1.6,S(f,1073,1086))","lerp(30,1.6,S(f,1073,1086))"))
ed('f12_bake.py',("wind=1.)","wind=1.,lg=1.05)"),("('SZ',-C['sund'].z)","('SZ',-C['sund'].z),('LENSGAIN',C['lg'])"),("'L_StFill'),('RB_Scarf','ST_Shards')","'L_StFill'),('RB_Scarf','ST_Shards','ST_Teeth')"))
ed('mux_preview.py',("'22,000 FT',70,.30","'22,000 FT',64,.262"),("'1943',104,.285","'1943',104,.295"),("'ALAN MAGEE',58,.285","'ALAN MAGEE',58,.278"))
