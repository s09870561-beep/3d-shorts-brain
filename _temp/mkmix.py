s=open('sniper/scripts/mix_final.py',encoding='utf-8').read()
h=s[s.index('import numpy'):s.index('# S02  launch')]
h=h[:h.index("# ---------------------------------------------------------------- S01  hook")]
h=h.replace('S=R+"assets/sniper/sfx/"','S=R+"assets/sniper/sfx/"; FF=R+"assets/freefall/sfx/"').replace('O=R+"sniper/audio/"','O=R+"freefall/audio/"').replace('N=1185','N=1097').replace('from scipy.ndimage import maximum_filter1d,uniform_filter1d','from scipy.ndimage import maximum_filter1d,uniform_filter1d')
h=h.replace('("hit","fx","foley","air","mus","amb")','("hit","fx","foley","air","wh","mus","amb")')
tail=s[s.index("# ---------------------------------------------------------------- wrap tails"):]
tail=tail.replace('sniper/sniper_vo_v3_LOCKED.wav','freefall/freefall_vo_LOCKED.wav').replace('air=duck(BUS["air"],3,13)','air=duck(BUS["air"],3,12),wh=duck(BUS["wh"],1,5)').replace('sniper_mix_FINAL.wav','freefall_mix_v1.wav').replace('sniper/sniper_timestamps.json','freefall/freefall_timestamps.json')
a=tail.index('for n,f in (("slam9"'); b=tail.index(': a=at(f); print(',a)
tail=tail[:a]+'for n,f in (("yank",28),("1:20",40),("glass",103),("bomber",150),("pack",216),("200mph",289),("cloth",483),("half",559),("water",665),("branch",721),("snow",742),("1943",802),("SMASH",917),("1:20b",1072))'+tail[b:]
body='''
# ================================================================ FREE FALL cues
ff=lambda i:load(FF+f"fs_{i}.mp3")
def mono(x): x=st(x); c=np.corrcoef(x[:,0],x[:,1])[0,1] if x.std()>0 else 1; return st(x.mean(1) if c>.6 else x[:,0])
def seg(i,a,d,fi=.003,fo=.15): return cut(mono(ff(i)),a,d,fi,fo)
def dec(x,tau): x=st(x); return x*np.exp(-np.arange(len(x))/SR/tau)[:,None]
def wh(i,f,g,k=1.,pan=0.,mx=None): whoosh(i,f,g,k,pan,"wh",mx)
def rise(f0,f1,g,p=2.,src=1714,k=1.6):               # reversed, slowed real whoosh that swells into f1 and stops dead
    x=stretch(mk(src),k)[::-1]; n=at(f1)-at(f0); q=peak(x); x=x[max(0,q-n):q]; x=x*np.linspace(0,1,len(x))[:,None]**p; put("wh",lev(x,g),f1,al=len(x))
# ---- wind: two real skydive recordings, one seamless bed; a = body, b = hiss. Automation is circular (f1097 -> f1)
def bed_loop(x,a,d):
    x=mono(x)[int(a*SR):int((a+d)*SR)]; e=np.sqrt(uniform_filter1d((x**2).mean(1),SR//2)); x=x/(e[:,None]+1e-4); xf=SR//2; r=np.linspace(0,1,xf)[:,None]; y=x
    while len(y)<L+xf: y=np.concatenate([y[:-xf],y[-xf:]*(1-r)**.5+x[:xf]*r**.5,x[xf:]])
    y=y[:L+xf]; y[:xf]=y[:xf]*r**.5+y[L:L+xf]*(1-r)**.5; return y[:L]/np.sqrt((y[:L]**2).mean())
w1=bed_loop(ff(811077),21,30); w2=bed_loop(ff(169913),.2,9.6); sk=np.roll(w2,int(.011*SR),axis=0)
def band(x,lo,hi): y=sosfiltfilt(butter(2,[lo,hi],"band",fs=SR,output="sos"),x,axis=0); return y/np.sqrt((y**2).mean())
lowb=band(w1,70,480); midb=band(w2,350,1700); hib=band(w1,1500,7500); wide=np.stack([midb[:,0],.5*midb[:,0]+.5*band(sk,350,1700)[:,0]],-1)
#      frame: (body, mid, hiss) amplitude
WA={1:(.95,.85,.55),14:(1.2,1.15,.85),26:(1.6,1.6,1.3),27.6:(1.7,1.7,1.4),28.6:(.25,.2,.2),38:(.4,.45,.35),44:(.55,.55,.32),70:(.5,.5,.3),74:(.6,.6,.4),92:(1.2,1.2,1.),99:(1.6,1.6,1.4),101.6:(1.7,1.7,1.5),102.4:(0,0,0),126:(0,0,0),128:(.5,.5,.4),140:(.7,.6,.35),170:(.6,.55,.3),174:(.4,.38,.16),208:(.36,.36,.15),238:(.42,.42,.2),241:(.8,.8,.5),288:(1.,1.,.65),290:(1.1,1.1,.75),334:(1.3,1.3,.9),337:(.7,.3,.08),398:(.62,.27,.07),401:(1.05,1.,.6),430:(.6,.6,.3),434:(.5,.5,.25),455:(.85,.9,.4),478:(.9,.95,.45),482:(1.,1.05,.5),485:(1.3,1.25,.7),500:(.7,.7,.35),534:(.5,.5,.22),538:(.6,.6,.3),582:(.5,.5,.22),586:(.55,.55,.25),617:(.5,.5,.22),620:(.45,.45,.2),645:(.8,.8,.5),662:(1.3,1.3,1.),664.4:(1.3,1.3,1.),665:(0,0,0),690:(.05,.05,.02),696:(.5,.5,.3),735:(.6,.6,.35),741.5:(.7,.7,.4),743:(.06,.06,.03),760:(.1,.1,.05),764:(.3,.1,.015),799:(.28,.1,.015),802:(.5,.5,.22),838:(.5,.5,.22),892:(.75,.75,.4),894:(.1,.05,0),912:(.2,.08,0),913:(0,0,0),950:(0,0,0),962:(.05,.05,.01),1020:(.1,.1,.03),1044:(.22,.22,.09),1066:(.42,.42,.2),1071:(.2,.2,.1),1073:(.4,.4,.2),1083:(.55,.5,.3),1097:(.93,.83,.53),1098:(.95,.85,.55)}
k=sorted(WA); fr=1+np.arange(L)/SR*30
for j,(b,g) in enumerate(((lowb,-21),(wide,-22.5),(hib,-27))): BUS["air"][:L]+=b*np.interp(fr,k,[WA[q][j] for q in k])[:,None]*db(g)
fl1=mono(load(S+"fs_701647.mp3")); flg=mono(ff(154794))
def flap(f0,f1,e,g,t0=1.,hp=350): x=filt(flg,hp,"high")[int(t0*SR):int(t0*SR)+at(f1)-at(f0)]; x=x/np.sqrt((x**2).mean()+1e-12)*auto(e,f0,f1)[:,None]*db(g); put("foley",x,f0)
def tickrun(f0,f1,n,g,p=1.):
    for q in np.linspace(0,1,n)**p*(f1-f0)+f0: tick(q,g)
# ---- S01  the ground (the rush already started at f1072)
put("hit",mixl((drum(-14.5),0),(lev(cut(mk(2498),0,1.2,.002,.6),-19),0)),4); tick(1,-25); tick(14,-23); put("hit",drum(-14),14); put("hit",big(-13),22); rise(6,27.6,-12.5,1.6)
# S01B  yanked back up four miles
x=mk(1686); wh(2607,28,-12.5,1.1,mx=.12); wh(1714,32,-11.5,1.15,mx=.4); rv=dec(mk(1489),1.)[::-1]; tickrun(28.5,40,11,-25,.8); slam(40,-12.5); label(40,-24)
flap(41,72,{41:.6,56:1,72:.8},-33,4); wh(2605,67,-17,1.)
# S01C  dive at the glass
for q in (80,86,90.5,94,96.5,98.5,100): tick(q,-25)
rise(76,101.8,-12,1.5); wh(1471,90,-17,1.1,-.2); tg=cut(filt(mono(ff(475443)),2500,"high"),13.0,.5,.002,.3); put("fx",lev(tg,-31,.04),79,.2)
# S02  boots on the glass: thud, crack, then almost nothing
th=seg(376607,.085,1.1,.002,.5); hg=seg(418194,0,.2,.001,.1); cr=lambda t,d:seg(677718,t,d,.002,d*.6)
put("hit",mixl((lev(th,-10.5,.06),0),(lev(hg,-17,.03),0),(drum(-13),0),(lev(cr(10.3,1.0),-19),int(.03*SR))),103)
put("hit",mixl((lev(cr(5.13,.7),-15,.05),0),(drum(-22,True),0)),111); put("hit",mixl((lev(cr(7.85,.9),-12.5,.05),0),(lev(seg(329744,5.0,.35),-19,.04),int(.05*SR)),(drum(-18),0)),119)
cs=filt(mono(ff(349905))[int(.3*SR):int(2.*SR)],1800,"high"); cs=stretch(cs,1.35); cs=cs[:at(127)-at(104)]; put("fx",lev(cs,-33)*np.linspace(1,.25,len(cs))[:,None],104)
# S03  what you fell from
wh(2607,128.5,-13,1.,0,mx=.15); rise(119.5,128,-17,2); wh(1714,134,-14,.95,mx=.6)
pl=mono(ff(213099)); p0=int(20.3*SR); pl=pl[p0-int(.75*SR):p0+int(3.*SR)]; n=len(pl); pl=sat(filt(pl,90,"high"),1.8); pl=pl*np.interp(np.arange(n)/SR*30+137-9,[128,134,142,157,172,181,n/SR*30+128],[0,.7,1,.85,.5,.06,0])[:,None]; put("foley",lev(pl,-14.5),142,al=int(.75*SR))
en=mono(ff(614743))[int(3.*SR):int(5.*SR)]; en=en*np.interp(np.arange(len(en))/SR*30,[0,5,18,38,56,60],[0,1,.8,.4,.08,0])[:,None]; put("foley",lev(filt(en,200,"high"),-20),134,.15)
fi=mono(ff(196619))[int(15*SR):int(16.6*SR)]; fi=fi*np.interp(np.arange(len(fi))/SR*30,[0,6,20,42,48],[0,1,.8,.2,0])[:,None]; put("foley",lev(filt(fi,300,"high"),-24),136,-.15); put("hit",drum(-15),157)
# S04  alone; the pack goes past
put("hit",drum(-16.5),173); label(173,-23); flap(174,239,{174:.2,210:.25,239:.4},-36,9)
pk=seg(620310,.3,1.2,.004,.5); sn=seg(596522,.43,.22,.002,.12); put("wh",lev(pk,-13.5),216,-.1,al=int(.12*SR)); put("foley",lev(filt(fl1[int(9.5*SR):int(10.6*SR)],250,"high")*np.linspace(1,0,int(10.6*SR)-int(9.5*SR))[:,None],-19),217,.35); put("hit",lev(sn,-18,.03),217)
# S05 S06  speed
slam(240,-14); flap(241,337,{241:.5,288:.9,334:1.2},-30,16); wh(1471,262,-17,1.15,.3); wh(1469,278,-18,1.1,-.3); rise(276,289,-17,1.8)
put("hit",big(-12.5),289); label(289,-22); wh(1468,290,-15); put("hit",drum(-17),294); rise(312,336,-14.5,1.5); wh(2607,335.5,-12,1.,-.3,mx=.3)
# S07  inside the mask
gm=mono(ff(435825)); br=lambda a,d,f,g:put("foley",lev(cut(filt(gm,120,"high"),a,d,.06,d*.5),g),f)
br(1.35,1.1,338,-21); br(2.95,1.5,364,-20.5); br(6.,1.1,384,-25); put("hit",drum(-17,True),362); tone(352,399,{352:196,362:196,368:165,399:165},{352:0,361:.8,366:1,390:.5,399:0},-35)
# S08 S09  slower, thicker
wh(2604,402,-14.5,1.35,mx=.5); put("hit",drum(-17),400); tone(400,431,{400:220,431:110},{400:0,405:1,420:.7,431:0},-33); flap(401,480,{401:1,430:.4,455:.6,478:.9},-33,28)
wh(1474,440,-19,1.2); wh(1489,455,-13.5,1.35); put("hit",drum(-18,True),455)
# S10  arms open
rise(472,482.6,-16,1.6); put("hit",mixl((lev(sn,-11.5,.03),0),(drum(-13),0),(lev(pk[int(.1*SR):],-15),int(.02*SR))),483); label(485,-22); put("foley",lev(filt(fl1[int(4.*SR):int(5.2*SR)],250,"high"),-20),486); flap(484,583,{484:1.3,500:.7,535:.45,583:.4},-31,38); tickrun(484,494,6,-30)
# S11  impact halves
wh(2604,540,-16,1.2,.2,mx=.6); wh(1490,557,-18,1.,0); put("hit",drum(-14.5),559); m=mk(2858); put("fx",lev(m,-22,.05),559,al=onset(m,.5)); label(560,-23)
# S12 S13  not the water
wh(2605,585,-14.5,1.); click(594,-21,2858); wh(1469,611,-19,1.1,-.2)
wh(2607,619,-15,.8,-.2,mx=.15); wh(2607,622,-14,.75,.2,mx=.12); put("hit",drum(-13.5),620); wh(1471,641,-18,1.2)
rise(640,664.4,-13,1.5)
sp=seg(637823,.585,3.2,.001,1.8); s2=seg(434978,.0,2.6,.001,1.6); put("hit",mixl((lev(dec(sp,.9),-10.5,.06),0),(lev(dec(s2,.7),-14,.06),int(.015*SR)),(big(-12),0),(lev(hg,-21,.03),0)),665)
# S14 S15  branches, snow
wh(2604,697,-17,.9,mx=.4)
pk9=mono(ff(369986)); pine=mono(ff(538890)); bc=mono(ff(660471))
def snap(f,g,src,t0,t1,d=.6,dr=None,pan=0.):         # the loudest snap between t0 and t1
    a=np.abs(src[int(t0*SR):int(t1*SR)]).max(1); p=int(t0*SR)+int(a.argmax()); x=src[max(0,p-int(.006*SR)):p+int(d*SR)]; x=x*np.clip(np.linspace(d/.12,0,len(x)),0,1)[:,None]; y=[(lev(x,g,.04),0)]
    if dr: y.append((drum(dr),int(.004*SR)))
    put("hit",mixl(*y),f,pan)
snap(708,-17.5,pk9,0,2,.6,None,.25); snap(721,-11,pine,22.5,24,.8,-14.5); put("foley",lev(cut(bc,2.0,1.1,.01,.6),-21),721.5,-.15); snap(727,-13.5,pine,0,2,.6,-19,-.2); snap(734,-12,bc,2.8,3.5,.7,-17,.2); snap(738,-18,pk9,12.5,13.5,.4)
for q,g in ((709,-19),(722,-17),(728,-18),(735,-17)): wh(1468,q,g,1.1)
sb=mono(ff(675895)); sb=sb[int(16.55*SR):int(17.9*SR)]; sh=seg(167076,0,1.3,.002,.8); put("hit",mixl((lev(sb,-11.5,.08),0),(lev(sh,-16,.05),int(.05*SR)),(drum(-13,True),int(.1*SR))),742,al=int(.12*SR))
wh(2604,756,-20,1.3,mx=.5); put("fx",lev(tg,-30,.04),758,.1)
# S16  ten seconds: heart, breath, clock. No music.
for q,g in ((764.5,-14.5),(781,-16.5),(796,-17.5)): heart(q,g)
br(2.95,1.5,770,-25); br(1.35,1.1,790,-28)
for q in (764,777,792): tick(q,-27)
# S17 S18  1943
wh(1714,800,-17,1.1,mx=.5); put("hit",big(-13.5),802); label(802,-24); flap(803,893,{803:.6,838:.6,893:1.1},-31,44); wh(1471,824,-20,1.3,-.3); put("hit",drum(-15),839); label(839,-24); wh(1469,866,-19,1.2,.3); rise(874,893,-17,1.6)
# S19  under the roof: room, then the shadow
tr_=load(D+"sfx/216605__martian__heavy-metal-trolley-rolling-rumbling.wav"); tr_=filt(filt(mono(tr_)[int(4*SR):int(4.8*SR)],70,"high"),420,"low"); tr_=tr_[:at(913)-at(894)]; put("fx",lev(tr_,-17)*np.linspace(.1,1,len(tr_))[:,None]**1.6,894); rise(896,912.6,-14,1.8); put("hit",drum(-18),894)
# S20  THE ROOF
g1=seg(336425,0,3.6,.0005,1.2); g2=seg(448004,.535,2.4,.0005,1.2); g3=seg(452670,.11,2.2,.0005,1.); me=mono(load(S+"mk_2858.wav"))
put("hit",mixl((lev(g1,-7.5,.06),0),(lev(dec(g2,.8),-11,.06),0),(lev(th,-11,.06),0),(drum(-10.5),0),(big(-11.5),0)),917)
sl=stretch(dec(g2,1.2),1.5); put("fx",lev(filt(sl,600,"high"),-19),919); put("fx",lev(stretch(filt(mono(ff(349905))[int(.1*SR):int(2.6*SR)],900,"high"),1.1),-25),921)
put("hit",mixl((lev(g3,-15,.06),0),(drum(-18),0)),936); put("hit",mixl((lev(cut(mk(2498),0,1.,.002,.5),-17),0),(drum(-18,True),0)),945)
# S21  shards settle, one finger
sd=mono(ff(336425)); ot=mono(ff(475443))
for q,t,g,p in ((951,2.2,-25,.3),(955,2.52,-29,-.3),(964,2.71,-27,.2),(973,3.08,-30,-.2)): put("fx",lev(cut(sd,t,.35,.004,.2),g,.04),q,p)
put("foley",lev(cut(cl,1.95,.5,.04,.25),-24),956); grit(957,-25,.5,11.5); put("foley",lev(cut(cl,1.4,.5,.04,.25),-27),966); heart(957,-19)
# S22 S23  he never saw it
breath(984,-31,2); put("hit",drum(-18.5),990); wh(2604,1022,-19,1.6); put("hit",drum(-18.5),1043); wh(1489,1052,-16.5,1.4); rise(1058,1071.6,-15,1.8)
# S24  you will
slam(1072,-12.5); label(1072,-23); wh(2607,1084,-13,.95,0,mx=.3); wh(1714,1087,-13,1.,mx=.5); tickrun(1080,1093,9,-26,.8); flap(1073,1098,{1073:.5,1098:1},-31,52); put("hit",drum(-15),1078)
for q in list(range(240,337,30))+list(range(436,480,30))+list(range(590,640,15)): tick(q,-33)
# ---------------------------------------------------------------- music: every re-entry is one of the track's own downbeats
m=load(D+"leberch-suspense-mystery-375354.mp3"); lv=np.sqrt(uniform_filter1d((m**2).mean(1),3*SR))[:,None]+1e-4; m=m/lv**.5; m/=np.sqrt((m[SR*20:SR*100]**2).mean()); db_=lambda k:36.49+2.1240*k
E1=db_(-5)
SEG=[(1,28,E1+26/30),(40,102.6,db_(0)),(157,240,db_(2)),(240,400,db_(7)),(400,483,db_(10)),(483,619,db_(15)),(619,665,db_(23)),(695,754,db_(12)),(802,894,db_(2)),(894,913,db_(23)),(980,1072,db_(10)),(1072,1098,E1)]
M={1:.85,24:1.,27.5:1.1,28:0,39.9:0,40:1.25,66:1.,74:.9,94:1.1,97:.25,102:0,156.9:0,157:1.1,172:1.,174:.8,208:.65,236:.6,240:1.15,288:1.,290:1.15,334:1.1,337:.6,358:.6,361.5:.5,362:.05,368:.1,376:.5,398:.6,400:1.1,430:.8,455:1.,480:.6,482.9:.2,483:1.25,535:1.,559:1.1,583:.8,618:.8,619:1.15,650:1.,660:.4,664.9:.05,665:0,694:0,696:.4,720:.9,741:.9,750:.35,754:0,801:0,802:1.,838:.8,840:1.,880:.95,893:1.1,894:.6,911:1.,912.8:.8,913:0,979:0,984:.3,1012:.6,1020:.6,1042:.75,1060:.95,1068:.5,1071.9:.1,1072:1.2,1080:1.,1098:.85}
fm=int(.012*SR)
for a,b,s0 in SEG:
    i,j=at(a),min(at(b),L); kk=int(s0*SR); y=m[kk-fm:kk+j-i].copy(); r=np.linspace(0,1,fm)[:,None]; y[:fm]*=np.sin(r*np.pi/2)
    if b!=1098: y[-fm:]*=np.cos(r*np.pi/2)
    if i==0: y=y[fm:]; BUS["mus"][:len(y)]+=y
    else: BUS["mus"][i-fm:i-fm+len(y)]+=y
BUS["mus"][:L]*=auto(M,1,1098)[:L][:,None]*db(-25+MUSG)
'''
open('freefall/audio/mix_ff.py','w',encoding='utf-8').write('# FINAL sound, free-fall reel. Real recordings only (CC0 Freesound / Mixkit), built on the sniper release template.\n# -> freefall/audio/freefall_mix_v1.wav + stems. The locked voice-over is only added, never processed.\nMUSG=0.\n'+h+body+tail)
