# preview sound for the dragon reel: recordings + score, ducked under the locked voice. -> dragon/audio/dragon_mix_v3.wav
import numpy as np
src=open("D:/3d shorts/sniper/scripts/mix_final.py",encoding="utf8").read()
head=src.split("# ---------------------------------------------------------------- instruments")[0].replace("N=1185","N=1191").replace('O=R+"sniper/audio/"','O=R+"dragon/audio/"'); exec(head)
Z=D+"sfx/"; DM=R+"dam/audio/sfx_real/sfx_"; BK=R+"assets/bunker/audio/sfx/"
S_=lambda n:load(Z+n); W_=lambda n:load(DM+n+".wav")
expl=S_("132929__deleted_user_1887925__explosion-and-rubbledebris.ogg"); fire=S_("363093__thewoodlandnomad__fire-crackle-and-flames-001.wav"); pour=S_("421184__inspectorj__water-pouring-a.wav"); boil=S_("740116__fossarts__pouring-boiling-water-into-large-cup-1.wav"); cup=S_("231751__k06a__stone_and_cup_hit.aiff"); rub=S_("567249__iwanplays__bricksstonesrocksgravel-falling.wav"); pop=S_("mixkit-explainer-video-pops-whoosh-light-pop-3005.wav"); candle=S_("242867__reitanna__blowing-out-candle.wav"); imp=S_("mixkit-big-cinematic-impact-788.mp3"); thud=S_("122590__zimbot__thud_4_highshortreverb.wav")
boom,crack,lock,clay,jet,roar,lights,turb,slide,ptick=[W_(n) for n in("boom_hit","concrete_crack","concrete_lock","clay_pack","jet_rush","roaring_jet","lights_up","turbine_power","stone_slide","pressure_tick")]
dr=mk(563); dr=dr[max(0,onset(dr,.4)-48):int(2.4*SR)]
def drum(g,low=False): x=filt(dr,180,"low") if low else dr; return lev(x*np.clip(np.linspace(6,0,len(x)),0,1)[:,None],g)
def hit(x,f,g,pan=0.,b="hit",d=None,w=.05): o=max(0,onset(x,.3)-60); x=st(x)[o:]; x=cut(x,0,min(len(x)/SR,d or 9),.001,min(.6,(d or 2)*.5)); put(b,lev(x,g,w),f,pan)
def whoosh(i,f,g,k=1.,pan=0.,mx=None):
    x=stretch(mk(i),k) if k!=1 else mk(i); p=peak(x)
    if mx: a=max(0,p-int(mx*SR)); x=x[a:]; p-=a
    put("fx",lev(x,g),f,pan,p)
def tone(f0,f1,hz,e,g,b="fx",harm=(1,.35,.12)):
    h=auto(hz,f0,f1); t=np.cumsum(h)/SR; put(b,sum(a*np.sin(2*np.pi*t*(k+1)*(1+.002*k)) for k,a in enumerate(harm))*auto(e,f0,f1)*db(g),f0)
def bed(x,f0,f1,e,g,b="fx",lo=None,hi=None,a0=0.):      # loop a recording under an envelope
    n=at(f1)-at(f0); y=st(x)[int(min(a0,len(x)/SR*.4)*SR):]
    if lo: y=filt(y,lo,"high")
    if hi: y=filt(y,hi,"low")
    y=np.concatenate([y,y[::-1]]); y=np.tile(y,(n//len(y)+1,1))[:n]; y=y/(np.sqrt(uniform_filter1d((y**2).mean(1),int(.25*SR)))[:,None]+1e-3*np.abs(y).max()+1e-9); put(b,y*auto(e,f0,f1)[:,None]*db(g),f0)
# steam and spray: layers of cleared real recordings
def frm(x,lo,d,fo): x=st(filt(x,lo,"high")); o=max(0,onset(x,.3)-60); return cut(x[o:],0,min(d,(len(x)-o)/SR),.002,fo)
def lay(*L): n_=max(len(x) for x,_ in L); z=np.zeros((n_,2)); [z.__setitem__(slice(0,len(x)),z[:len(x)]+x/np.sqrt((x[:int(.25*SR)]**2).mean()+1e-12)*g) for x,g in L]; return z*.05
ext=lay((frm(boil,1400,2.2,1.4),1.),(frm(jet,2200,1.6,1.3),.8),(frm(fire,2500,1.8,1.2),.35))      # hot metal into water
co2=lay((frm(jet,1300,1.3,.6),1.),(frm(candle,700,.6,.3),.9),(frm(boil,2500,1.3,.6),.35))      # a short hard spray
def blast(f,g,d=3.2,sub=True):
    x=sat_(cut(expl[max(0,onset(expl,.3)-60):],0,d,.001,d*.6),2.2); put("hit",lev(x,g),f); put("hit",lev(cut(boom,0,1.4,.001,.7),g-2),f); put("hit",drum(g-1),f)
    if sub: t=T(1.1); put("hit",np.sin(2*np.pi*(58*t-14*t*t))*np.exp(-t*3.5)*db(g+2),f)
def sat_(x,g): return np.tanh(x/np.abs(x).max()*g)/np.tanh(g)
slp=filt(mk(2236),60,"high")
def big_breath(f,g,d,k=2.3,rev=False,which=.12):         # a person's breath played at less than half speed = a very large animal
    x=cut(stretch(slp[int(which*SR):int((which+d/k)*SR)],k),0,d*.98,.25*d,.3*d); x=x[::-1] if rev else x; x=mixl((x,0),(filt(x,420,"low")*1.8,int(.02*SR))); put("foley",lev(x,g),f)
def step(f,g=-36,pan=0.): x=filt(cut(ptick,max(0,onset(ptick,.3)/SR-.002),.045,.001,.03),2200,"high"); put("foley",lev(x,g,.02),f,pan)
hb=mk(490)
def heart(f,g): h=cut(hb,0,.75,.001,.2); s=filt(sat_(filt(h,200,"low"),5),[90,420],"band"); put("hit",mixl((lev(h,g),0),(lev(s,g-3),0)),f)
# S01 ---- inhale, one breath of fire, then pressure with nowhere to go
big_breath(1,-19,1.45); bed(fire,38,103,{38:0,50:.6,58:1,76:1,84:.5,99:.9,102:.9,102.9:0,103:0},-27,lo=150); hit(mk(1714),54,-21,d=1.0)
bed(roar,54,82,{54:0,58:1,74:1,81:0,82:0},-19,hi=3800); tone(78,103,{78:38,102:104},{78:0,90:.5,99:1,102.6:1,103:0},-20); bed(turb,80,103,{80:0,99:1,102.8:1,103:0},-25); hit(crack,88,-25,d=.6,b="fx"); hit(crack,95,-23,d=.4,b="fx")
blast(103,-9.5); hit(rub,109,-27,d=1.6,b="foley")
# S02 ---- we fall with one ember, it lands on the claw, something tiny walks in
whoosh(1468,140,-21,1.3); whoosh(2604,146,-23,1.2); bed(jet,133,163,{133:0,144:1,158:.5,163:0},-27,hi=1600); hit(cup,160,-23,d=.4); hit(cup,167,-30,d=.3); bed(fire,146,203,{146:0,158:.7,166:1,193:.7,203:0},-33,lo=1500); bed(ext,160,185,{160:0,162:1,172:.3,185:0},-38,lo=1500)
for q in range(163,186,3): step(q,-34+(q%2),-.4+.5*(q-163)/23)
whoosh(1489,202,-20,.8)
# S03 ---- rewind, fire out, two liquids
rv=cut(expl[onset(expl,.3):],0,.62,.001,.4)[::-1]; put("fx",lev(rv,-18)*np.linspace(.1,1,len(rv))[:,None]**1.5,210,al=len(rv)); hit(ext,215,-21,d=1.1,b="fx"); hit(rub,217,-26,d=.9,b="foley"); hit(clay,222,-25,b="foley"); hit(clay,234,-27,b="foley"); whoosh(2604,238,-19,1.1)
bed(pour,245,268,{245:0,247:1,256:.8,268:0},-25,a0=1.); bed(pour,251,290,{251:0,253:1,262:.9,280:.5,290:0},-25,a0=3.); tone(281,293,{281:420,292.5:640},{281:0,290:1,292.6:.8,293:0},-36)
hit(mk(1686),293,-13,d=1.3); put("hit",drum(-14),293); bed(fire,293,312,{293:1,300:.7,312:0},-22,lo=200)
# S04 ---- up the throat, jaw shut, hold it... pop
bed(jet,309,340,{309:.1,325:.8,333:1,339:0,340:0},-21); whoosh(1489,334,-17,.9); hit(cup,342,-18,d=.25); put("hit",drum(-18,True),342)
bed(boil,343,365,{343:.1,355:.8,364:1,365:0},-25,hi=1600); tone(344,365,{344:62,364:190},{344:0,352:.6,363:1,364.6:1,365:0},-24); bed(co2,350,365,{350:0,352:.6,364:1,365:0},-33,lo=2500)
blast(365,-12.5,1.5,False); hit(pop,365,-18); hit(candle,372,-24,d=.7,b="foley"); step(380,-27); step(382,-31)
# S05 ---- bone grows in three pushes and locks
for q,g in((402,-23),(418,-21.5),(433,-20)): hit(crack,q,g,d=.75,b="fx")
bed(slide,402,443,{402:0,412:.8,416:.3,427:.9,431:.3,441:1,443:0},-25); hit(lock,443,-14,d=1.2); hit(thud,443,-16); put("hit",drum(-15),443); hit(rub,446,-30,d=.8,b="foley")
# S06 ---- blast goes up, turns, comes down, stops dead
blast(466,-12.5,1.6); bed(roar,466,521,{466:.6,474:1,486:.8,490:.6,505:1,520.5:1.35,521:0},-19,hi=5000); whoosh(2605,490,-17,1.); tone(488,521,{488:240,520:70},{488:0,495:.6,519:1,520.7:1,521:0},-27); tone(521,597,{521:1150,597:1150},{521:0,525:1,560:.5,597:.25},-45)
# S07 ---- soft flap, then the slam
hit(clay,555,-24,b="foley"); hit(clay,566,-25,b="foley"); tone(576,594,{576:96,594:88},{576:0,577:1,594:0},-29)
bed(roar,597,656,{597:.1,614:.7,622:1,640:.9,655.6:1.2,656:0},-21,hi=2600); hit(mk(1686),614,-17,d=1.); hit(slide,630,-25,d=.8,b="fx"); hit(lock,656,-14,d=.7); hit(imp,656,-13,d=1.8); put("hit",drum(-12.5),656)
# S08 ---- calm, then the heat
big_breath(673,-28,1.1,2.1,which=2.5); heart(688,-23); heart(705,-22); heart(718,-19); heart(728,-17); tone(708,736,{708:110,735:175},{708:0,730:1,735.6:1,736:0},-28); whoosh(2604,690,-22,1.3)
bed(fire,736,806,{736:.4,757:.8,790:1.2,800:.5,806:.1},-24,lo=90); bed(boil,745,800,{745:0,765:.6,790:1,800:0},-28); tone(745,800,{745:48,795:66},{745:0,770:.7,792:1,800:0},-23)
for q,g in((769,-21),(777,-24),(786,-20)): hit(crack,q,g,d=.7,b="fx")
# S09 ---- one slow cycle, faster, faster, until it is a note
import math
ssf=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); PH=0.; kp=-1; x1=cut(boom,0,.5,.001,.3); fq=[];fr=[]
for q4 in range(806*4,944*4):
    q=q4/4; r=1/20 if q<826 else 1/(15-12.2*ssf(q,826,868)); 
    if int(PH+1e-6)>kp:
        kp=int(PH+1e-6); per=1/r; hum=ssf(q,852,880); g=-13.5-3.5*ssf(q,806,868)
        if hum<.98: put("hit",mixl((lev(cut(boom,0,min(.5,per/30*1.3),.001,.1),g),0),(lev(dr[:int(.5*SR)]*np.linspace(1,0,int(.5*SR))[:,None],g),0))*(1-hum),q)
        if per>7: step(q+per*.5,-25); hit(pour,q+per*.6,-29,d=per/30*.4,b="foley")
    PH+=r/4
tone(848,944,{848:58,866:92,885:118,944:118},{848:0,868:.8,885:1,940:1,943.8:1,944:0},-21,harm=(1,.55,.35,.2,.12)); bed(roar,852,944,{852:0,876:.8,943.8:1,944:0},-24,hi=4200)
bed(pour,880,944,{880:0,888:1,925:.9,943:.8,944:0},-25,a0=2.); hit(ext,886,-20,d=1.6,b="fx"); tone(884,930,{884:660,905:880,930:880},{884:0,892:.8,930:0},-41)
# S10 ---- wind, one huge breath, nothing at all, the flame
big_breath(945,-21,.78,2.0); bed(jet,946,967,{946:0,960:.8,966.6:1,967:0},-27,hi=1800)
put("hit",drum(-11.5),977); hit(imp,977,-12,d=2.2); hit(mk(1714),978,-17,d=.8); bed(roar,977,1034,{977:1.2,984:.85,1008:.8,1026:.8,1033:0,1034:0},-17.8); bed(fire,977,1036,{977:1,1026:.8,1036:0},-25,lo=400); tone(977,1034,{977:61,1034:61},{977:0,979:1,1024:.8,1034:0},-21)
hit(imp,1009,-13,d=2.4); whoosh(1489,1010,-18,1.3); put("hit",drum(-14,True),1009)
# S11 ---- an ember falls the height of the world
whoosh(2604,1048,-24,1.5); bed(fire,1034,1119,{1034:0,1042:.5,1058:.9,1066:.8,1100:.4,1119:0},-35,lo=1500); hit(cup,1062,-25,d=.3); step(1068,-29); hit(lights,1092,-25,d=1.2,b="fx")
for q in(1074,1077,1082): step(q,-34,-.1)
# S12 ---- the dragon leans in; the beetle turns round
big_breath(1126,-25,1.3,2.5,which=2.5); bed(jet,1122,1150,{1122:0,1136:.8,1150:0},-35,hi=700)
for q in range(1135,1152,3): step(q,-31+(q%2),.1)
hit(pop,1171,-17); hit(co2,1171,-14.5,d=.75,b="hit"); bed(boil,1171,1192,{1171:1,1184:.6,1191:.2,1192:.2},-27,lo=1200); big_breath(1176,-16,.55,1.6)
# wings: one slow, heavy beat per wing cycle whenever we are outside
wb=filt(stretch(mk(1468),1.9),520,"low"); wp=peak(wb)
for q,g in [(20,-21),(60,-23),(119,-25),(675,-25),(695,-23),(734,-24),(774,-25),(992,-24),(1012,-25),(1032,-24)]: put("fx",lev(wb,g),q,0.,wp)
# ---------------------------------------------------------------- air
w0=S_("402710__kasdonatov__desert-wind-stereo.mp3"); n=L+SR; w=w0[8*SR:8*SR+n]; w=np.tile(w,(n//len(w)+1,1))[:n]; r=np.linspace(0,1,SR)[:,None]; w[:SR]=w[:SR]*r**.5+w[L:L+SR]*(1-r)**.5; w=w[:L]/np.sqrt((w[:L]**2).mean())
BUS["amb"][:L]=w*db(-36)*auto({1:1.4,102:1.2,103:.5,130:1.6,193:1.6,240:.9,242:.25,333:.25,336:1.4,385:1,390:.25,671:.2,672:.5,735:.3,943.9:.25,944:2.4,966:2.4,967:.5,976:.5,977:1.,1034:1.7,1058:1.2,1191:1.4,1192:1.4},1,1192)[:,None]
# ---------------------------------------------------------------- score: cut on the track's own hits
m=load(D+"paulyudin-discovery-epic-162477.mp3"); lv=np.sqrt(uniform_filter1d((m**2).mean(1),3*SR))[:,None]+1e-4; m=m/lv**.5; m/=np.sqrt((m[SR*20:SR*90]**2).mean())
SEG=[(1,103,.85),(129,293,10.8),(293,386,17.4),(386,466,25.7),(466,521,33.95),(597,656,43.9),(672,736,2.5),(736,806,47.2),(806,967,60.45),(977,1058,73.7),(1058,1192,102.25)]
MA={1:.45,40:.55,80:.8,98:.9,102.9:.0,103:0,129:0,134:.45,193:.45,200:.7,290:.8,293:.9,309:.8,340:.8,342:.15,364:.1,365:0,385:0,386:.75,443:1,466:1,520.9:1.2,521:0,597:.4,656:1.1,657:0,672:0,680:.35,720:.25,736:.6,790:.9,806:.8,870:1.1,940:1.25,966.5:1.3,967:0,976.9:0,977:1.6,1020:1.55,1032:.9,1050:.35,1064:.5,1119:.5,1150:.3,1165:.25,1172:0,1192:0}
fm=int(.012*SR)
for a,b,s in SEG:
    i,j=at(a),at(b); k=int(s*SR); y=m[k:k+j-i].copy(); r=np.linspace(0,1,fm)[:,None]; y[:fm]*=r; y[-fm:]*=r[::-1]; BUS["mus"][i:i+len(y)]+=y[:X-i]
BUS["mus"][:L]*=auto(MA,1,1192)[:,None]*db(-24.5)
# ---------------------------------------------------------------- hard silence before the flame
tail=src.split("# ---------------------------------------------------------------- wrap tails, duck, sum")[1].split("# ---------------------------------------------------------------- report")[0]
tail=tail.replace("sniper/sniper_vo_v3_LOCKED.wav","dragon/dragon_vo_v2_LOCKED.wav").replace("sniper_mix_FINAL.wav","dragon_mix_v3.wav").replace('duck(BUS["hit"],1.5,11,acth)','duck(BUS["hit"],2,14,acth)').replace('duck(BUS["fx"],2,10)','duck(BUS["fx"],3.5,16)').replace('duck(BUS["foley"],1.5,9)','duck(BUS["foley"],3,15)').replace('bed=sum(B.values())','sil=auto({1:1,966.5:1,967.5:.03,976.4:.03,976.9:1,1192:1},1,1192)[:,None]; B={k:b*sil for k,b in B.items()}; bed=sum(B.values())')
bedfn=bed; exec(tail)
ws=json.load(open(R+"dragon/dragon_timestamps.json"))["words"]; bp=lambda x:sosfilt(butter(2,[600,5000],"band",fs=SR,output="sos"),x,axis=0); rms=lambda z:20*np.log10(np.sqrt((z**2).mean())+1e-9); V,Bd=bp(vo),bp(bed)
mg=[(round(rms(V[int(w["start"]*SR):int(w["end"]*SR)])-rms(Bd[int(w["start"]*SR):int(w["end"]*SR)]),1),w["word"],w["frame_start"]) for w in ws]; print("voice above bed (600-5k): median",np.median([x[0] for x in mg]),"| worst",sorted(mg)[:14])
for k,b in B.items(): print(k,round(rms(b),1),end="  ")
for n_,f in(("blast",103),("ember",160),("touch",293),("pop",365),("lock",443),("blast2",466),("shut",656),("pulse",806),("silence",968),("flame",977),("sky",1009),("spray",1171)): a=at(f); print(f"\n{n_:8s} {f} {rms(y[a:a+9600]):6.1f} before {rms(y[a-7200:a]):6.1f}",end="")
