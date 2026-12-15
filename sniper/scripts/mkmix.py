s=open("mix_v2.py",encoding="utf8").read()
def R(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:70]); s=s.replace(a,b)
R("# v2 sound for the hook (1-129) and the miss (987-1122); reuses the synth voices of mix.py -> previews/v2_preview_mix.wav (full timeline length)","# v2 sound for the whole reel; reuses the synth voices of mix.py -> previews/v2_full.wav")
R("RG=[(1,129),(987,1122)]","RG=[(1,1185)]")
R("129:.75,130:.9,984:.9,988:.07","129:.75,140:.95,172:.95,180:.10,189:.10,194:.55,222:.45,232:0,266:0,290:.14,326:.30,366:.22,375:.10,378:1.15,420:.95,430:.85,526:.95,572:.8,635:1.0,652:.9,660:.42,688:.50,740:.65,746:.40,800:.60,843:.95,866:.80,868:.95,940:1.15,965:1.2,978:.9,984:.5,988:.07")
R("1112:.40,1122:.75}","1112:.40,1122:.75,1144:.70,1150:.04,1157:.04,1161:.55,1185:.75}")
R("129:1.4,987:1.1","129:1.4,134:1.0,174:.8,180:1.5,187:1.5,190:.7,230:1.0,240:1.5,265:1.5,266:.9,326:1.0,366:1.6,376:1.6,380:.8,424:.9,526:1.1,556:1.6,574:2.4,600:2.0,634:1.2,645:1.4,657:.12,744:.10,746:1.4,867:1.1,868:.8,986:.8,987:1.1")
R("1122:1.4}; k=sorted(A)","1122:1.4,1150:1.6,1157:1.4,1162:.6,1185:.5}; k=sorted(A)")
new=r'''# ==== S02-S09 and S14
def slamfx(f):
    put(fx,boom(),f,-9.5); t=T(.35); put(fx,norm(filt(rng.standard_normal(len(t)),[180,2400],"band")*np.exp(-t/.028)),f,-14)
def breath(dur,g0,f,seed):
    n=int(dur*SR); u=np.arange(n)/n; x=filt(np.random.default_rng(seed).standard_normal(n),[380,2600],"band")*np.sin(np.pi*u)**1.6; put(fx,norm(x),f,g0)
def snd(x): return x*np.clip(np.arange(len(x))/96,0,1)
def click(g,f,hz=2600):
    t=T(.09); put(fx,norm(sum(np.sin(2*np.pi*hz*k*t)*np.exp(-t/(.012/k)) for k in (1,1.47,2.31))+.5*filt(rng.standard_normal(len(t)),[2000,9000],"band")*np.exp(-t/.004)),f,g)
pp=norm(load(R+r"\assets\derinkuyu\audio\sfx\mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"))
# S02: launch, the bullet rips past on the left, brakes at the sniper
x,f=air(130,186,160,2600,{130:.15,134:.45,145:.9,155:1,166:.7,174:.16,182:0,186:0},21); layer(fx,x,130,-9)
w=whizz(); w=w[int(.36*SR):]; put(fx,snd(w),149.5,-7,-.55); x,f=air(142,158,700,6500,{142:.05,148:.35,150.6:1,153:.4,158:0},22); layer(fx,x,142,-9,np.interp(f,[148,152],[0,-.7]))
put(fx,boom(),130,-15); put(fx,whoosh(.55,.6,150,1200),164,-17); breath(.5,-27,179,23)
# S03: the shot, the glide, then nothing
put(fx,gun(),189,-3.5); put(fx,boom(),189,-8); put(fx,trickle(.6,260,24,2),190,-22); x,f=air(191,265,800,5200,{191:.3,197:1,204:.7,226:.35,236:.10,265:.05},25); layer(fx,x,191,-16)
for q in (197,205,213,221): t=T(.5); put(fx,norm(np.sin(2*np.pi*(180*t-70*t*t))*np.sin(np.pi*t/.5)**2*np.exp(-t/.2)),q,-24,-.3)
# S04: breath and heart in the scope, the tilt, stone
for q,g in ((268,-11),(298,-12),(328,-13)): put(fx,heart(),q,g)
breath(1.2,-25,276,26); breath(.9,-27,312,27); put(fx,whoosh(1.3,.5,180,1700),327,-17)
stn=norm(load(R+r"\dam\audio\sfx_real\sfx_stone_slide.wav")); put(fx,stn[:int(1.1*SR)]*np.clip(np.linspace(1.1,0,int(1.1*SR))*3,0,1)[:len(stn),None],377,-12); put(fx,boom(),378,-8); put(fx,boom(),403,-10); put(fx,trickle(1.1,300,28,1.8),392,-21); put(fx,pp,403,-19)
# S05: side by side, then the fall
slamfx(424); x,f=air(424,526,700,3800,{424:.7,450:.8,470:.5,500:.18,525:.1},29); layer(fx,x,424,-25); put(fx,ring(.8,1750),434,-31); put(fx,whoosh(1.5,.62,140,1800),453,-13)
i,j,e,f=curve({468:0,478:.6,500:1,512:.4,518:0},468,518); fr_=np.interp(f,[468,512],[210,48]); layer(fx,np.sin(2*np.pi*np.cumsum(fr_)/SR)*e,468,-18); put(fx,pp,500,-18); put(fx,boom(),507,-15)
# S06: breeze, then the gust from the right
slamfx(526); x,f=air(526,582,800,4200,{526:.8,577:1,581:0,582:0},30); layer(fx,x,526,-24)
x,f=air(556,634,220,1500,{556:0,564:.25,572:.40,579:1,590:.8,606:.35,634:.12},31); layer(fx,x,556,-9,np.interp(f,[560,576,592],[.6,.35,-.45])); x,f=air(574,620,2200,8000,{574:.1,580:1,592:.6,620:0},32); layer(fx,x,574,-18,np.interp(f,[574,596],[.5,-.5]))
put(fx,boom(),578,-15); put(fx,trickle(1.0,700,33,1.4),579,-19,-.15); put(fx,pp,604,-18)
# S07: up through the cloud; space is quiet
slamfx(635); x,f=air(635,664,180,3200,{635:.2,645:.6,653:1,657:.75,664:0},34); layer(fx,x,635,-7); i,j,e,f=curve({654:0,668:.8,700:1,735:.9,746:0},654,746); t=np.arange(j-i)/SR; layer(fx,(np.sin(2*np.pi*55*t)+.6*np.sin(2*np.pi*82.6*t+1)+.35*np.sin(2*np.pi*110.4*t))*e/1.9,654,-21)
put(fx,ring(.7,1450),667,-29); i,j,e,f=curve({684:0,692:.7,704:1,722:.6,732:0},684,732); layer(fx,np.sin(2*np.pi*np.cumsum(np.interp(f,[684,728],[330,196]))/SR)*e,684,-27,np.interp(f,[684,728],[0,.4])); put(fx,boom(),728,-14)
# S08: wind, cloth, breath
put(fx,whoosh(.6,.3,200,1500),745.6,-20); breath(1.3,-27,756,35); breath(1.2,-28,800,36); put(fx,pp,783,-21); put(fx,boom(),783,-17); put(fx,boom(),843,-13); put(fx,pp,843,-18); click(-30,848)
# S09: every gate straightens the path, the last one locks
slamfx(868); x,f=air(868,986,900,4200,{868:.8,986:1},37); layer(fx,x,868,-25)
for q,h in ((895,196),(913,233),(940,294)):
    put(fx,whoosh(.42,.62,300,3800),q-5,-14); t=T(.9); put(fx,norm(sum(np.sin(2*np.pi*h*k*t)*np.exp(-t/(.28/k))/k for k in (1,2,3.01))),q+3,-19); put(fx,boom(),q+3,-15); click(-21,q+3)
put(fx,boom(),964,-10); click(-15,964,1900); click(-20,967,1500)
for q in list(range(439,526,15))+list(range(541,635,15))+list(range(650,745,15))+list(range(883,986,10)): put(fx,tick(),q,-25,.1)
# S14: breath held, the trigger, the second shot, and the new bullet is frame 1
put(fx,heart(),1126,-12); put(fx,heart(),1143,-9); breath(.7,-26,1131,38); click(-25,1153); put(fx,gun(),1157,-3.5); put(fx,boom(),1157,-8); x,f=air(1158,1186,700,6500,{1158:.45,1164:.28,1186:.10},39); layer(fx,x,1158,-7)
fxd='''
assert s.count("\nfxd=")==1; s=s.replace("\nfxd=","\n"+new); s=s.replace('"v2_both.wav"','"v2_full.wav"')
i=s.index("save(seg[0]"); j=s.index("def lv(b"); s=s[:i]+s[j:]; R("for a,b in ((1,24),(24,34),(34,64),(65,95),(96,129),","for a,b in ((1,24),(24,34),(34,64),(65,95),(96,129),(130,160),(161,188),(189,200),(205,235),(240,265),(266,325),(326,376),(377,423),(424,467),(468,525),(526,577),(578,634),(635,656),(657,745),(746,867),(868,894),(895,986),"); R("(1105,1122))","(1105,1122),(1123,1156),(1157,1185))")
open("mix_v2_full.py","w",encoding="utf8").write(s)
