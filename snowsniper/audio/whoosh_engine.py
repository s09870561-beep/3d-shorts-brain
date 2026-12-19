# ===== WHOOSH DESIGN (copy of blister/audio/whoosh_engine.py for the snow sniper; exec'd inside mix_ss.py)
# One designed whoosh per camera move, built from the move itself (camera speed per frame from the key tables, cam_keys.py):
#  - AIR core: a real whoosh, re-timed so its swell matches the move's acceleration, peak 1 frame before the fastest frame,
#    then re-shaped by the speed curve (it breathes with the move) and a lowpass that opens with speed (dull when slow, bright when fast).
#  - TOP: a short real swish on fast moves (h>3) for the "cut" of air, panned wider and travelling across.
#  - LOW: a slowed, lowpassed heavy whoosh under big whips (h>4.5) for weight.
#  - Pan travels with the orbit direction; push-ins sit centred. Music opens a small pocket under big whips.
#  - Each move is levelled as ONE group against the rest of the mix, never above the voice.
import json as _j
from scipy.signal import find_peaks as _fp
from scipy.ndimage import maximum_filter1d as _mxf
_cm=_j.load(open('snowsniper/audio/cam_motion.json'));CS=np.array(_cm['speed'])
CS[:3]=0;CS[-3:]=0      # the loop seam f1053 -> f1 is the same camera
CAZ=np.array(_cm['az']);CZM=np.array(_cm['zoom'])   # across the two world dissolves the speed is one swell, not a 1-frame spike
FRS=np.arange(1,NF+1)
def _src(i,a=0.,d=None): x=rd(P(i));return safe(x[int(a*SR):int((a+d)*SR) if d else None].copy())
def _pkn(x): return int(np.argmax(uniform_filter1d(np.square(x).mean(1),960)))
def _onn(x,pk): e=ste(x,960);return int(np.argmax(e[:pk+1]>e[pk]*.12))
def _lpdyn(x,cut):
    fs=np.array([600,1200,2400,4800,9600,19000.]);lf=np.log2(fs);lc=np.log2(np.clip(cut,fs[0],fs[-1]));y=np.zeros_like(x)
    for k,c in enumerate(fs):
        w=np.interp(lc,lf,np.eye(len(fs))[k])
        if w.max()>0: y+=(flt(x,'low',c) if c<19000 else x)*w[:,None]
    return y
def _pan(x,pn): pn=np.clip(pn,-1,1);return np.c_[x[:,0]*np.minimum(1,1-pn),x[:,1]*np.minimum(1,1+pn)]
# real recordings only (AudioSet tagger: all read as whoosh; rejected 349698 snort, 146932 ocean, 80937 vehicle, 389590 chop, 268226 rub)
CORE=dict(heavy=[(877977,0,None),(237980,0,None),(27281,.4,3.2),(730959,12.2,1.9)],
          mid=[(558827,.35,1.6),(449996,0,1.6),(683096,0,None),(877980,.3,1.4),(730959,6.8,1.1),(423799,.3,1.9)],
          soft=[(423799,0,None),(171255,0,None),(27281,.8,2.6),(683096,.2,None)])
GLIDE=[(27281,0,None),(462879,0,None),(423799,0,None)]
TOP=[(60004,0,.38),(332003,.1,.55),(683101,.1,.35),(60013,0,.43),(352719,0,.56)]
LOW=[(877977,0,None),(237980,0,None),(27281,.4,3.2)]
_ctr={k:0 for k in ('heavy','mid','soft','top','low','glide')}
def _take(fam,lst):
    i=lst[_ctr[fam]%len(lst)];_ctr[fam]+=1;return i
WMOV=[]
def design(fp,h,fa,fb,spd,hdir=0.,tag='cam'):
    """fp peak frame, h peak speed (%/frame), fa..fb move window, spd(frames)->speed, hdir -1..1 horizontal travel"""
    rise=max(.07,(fp-fa)/30);dur=(fb-fa)/30;fam='heavy' if h>5 else 'mid' if (h>1.8 and dur<1.3) else 'soft';lay=[]
    # ---- AIR core
    x=_src(*_take(fam,CORE[fam]));pk=_pkn(x);on=_onn(x,pk);sp=float(np.clip((pk-on)/SR/rise,.62,1.6))
    x=resample_poly(x,200,int(round(200*sp)),axis=0);pk=_pkn(x);n=len(x)
    tf=fp-.5+(np.arange(n)-pk)/SR*30                                        # sample -> picture frame (peak lands half a frame early)
    m=np.clip(spd(tf)/h,0,1.2);m=uniform_filter1d(m,int(.03*SR))
    env=np.clip(.22+.78*m,0,1)**.9;env*=np.where(tf>fb,np.exp(-(tf-fb)/30/.22),1.)   # air dies with the move
    top=min(15000,2500+1100*h) if fam!='soft' else min(4200,2600+600*h)       # slow = dark air, whip = bright
    x=_lpdyn(x*env[:,None],700+(top-700)*np.clip(m,0,1)**1.3)
    q=int(.006*SR);x[:q]*=np.linspace(0,1,q)[:,None];q=int(.05*SR);x[-q:]*=np.linspace(1,0,q)[:,None]
    pn=hdir*.38*np.tanh((tf-fp)/max(3,(fb-fa)/4));x=_pan(flt(x,'high',70),pn)
    lay.append((x/ste(flt(x,"high",140)).max(),0.,int(round((fp-1.5)/30*SR))-pk))
    if dur>.8 and tag=='cam':                                                # ---- GLIDE: long moves keep moving air until the camera settles
        g=_src(*_take('glide',GLIDE));gp=_pkn(g);e=ste(g,960);idx=np.where(e>e[gp]*.25)[0];gd=(idx[-1]-idx[0])/SR
        g=resample_poly(g,200,int(round(200*float(np.clip(gd/dur,.5,1.3)))),axis=0);gp=_pkn(g);tg=fp-.5+(np.arange(len(g))-gp)/SR*30
        mg=np.clip(uniform_filter1d(np.clip(spd(tg)/h,0,1)*np.clip(1-(tg-fb)/10,0,1),int(.04*SR)),0,1);eg=ste(g,int(.12*SR));g=g/np.maximum(eg,eg.max()*.08)[:,None]   # flatten: steady air with the recording's grain
        g=g*(mg**1.1)[:,None]*np.where(tg<fa-3,0,1)[:,None]
        g=_lpdyn(g,600+(min(top,5000)-600)*mg);q=int(.08*SR);g[:q]*=np.linspace(0,1,q)[:,None];g[-q:]*=np.linspace(1,0,q)[:,None]
        g=_pan(flt(g,'high',80),hdir*.3*np.tanh((tg-fp)/12))
        if ste(g).max()>1e-7: lay.append((g/ste(flt(g,'high',140)).max(),-2.,int(round((fp-1.5)/30*SR))-gp))
    if h>3:                                                                  # ---- TOP: the cut of air at the fastest frame
        y=_src(*_take('top',TOP));y=resample_poly(y,200,int(round(200*float(np.clip(.9+.04*h,.9,1.25)))),axis=0);y=flt(y,'high',1500);pk=_pkn(y)
        q=int(.004*SR);y[:q]*=np.linspace(0,1,q)[:,None];q=int(.06*SR);y[-q:]*=np.linspace(1,0,q)[:,None]
        tt=(np.arange(len(y))-pk)/SR*30;y=_pan(y,hdir*.6*np.tanh(tt/3)+(.15 if hdir==0 else 0)*np.sign(np.sin(fp)))
        lay.append((y/ste(y).max(),-5.5+min(2.,(h-3)/3),S(fp)-pk))
    if h>4.5:                                                                # ---- LOW: weight under whips
        z=_src(*_take('low',LOW));z=resample_poly(z,4,3,axis=0);z=flt(z,'low',240);z=np.c_[z.mean(1),z.mean(1)];pk=_pkn(z)
        q=int(.01*SR);z[:q]*=np.linspace(0,1,q)[:,None];q=int(.2*SR);z[-q:]*=np.linspace(1,0,q)[:,None]
        lay.append((z/ste(z).max(),-3.,S(fp)-pk))
    s0=min(o for _,_,o in lay);s1=max(o+len(a) for a,_,o in lay);G_=np.zeros((s1-s0,2))
    for a,g,o in lay: G_[o-s0:o-s0+len(a)]+=a*db(g)
    WMOV.append(dict(f=fp,h=h,s=s0,x=G_*VR,fam=fam,tag=tag))
# ---- every camera move
_pk,_pr=_fp(CS,height=.75,prominence=.35,distance=8)
spdC=lambda tf:np.interp(tf,FRS,CS,left=0.,right=0.)
for _p,_h,_lb,_rb in zip(_pk,_pr['peak_heights'],_pr['left_bases'],_pr['right_bases']):
    a=_p
    while a>max(_lb,_p-45) and CS[a-1]>.3*_h: a-=1
    b=_p
    while b<min(_rb,_p+60,NF-2) and CS[b+1]>.3*_h: b+=1
    _az=CAZ[a:b+1].sum();_zm=CZM[a:b+1].sum();hd=float(np.clip(-_az/25.,-1,1))   # orbit right -> world slides left
    design(_p+1,float(_h),a+1,b+1,spdC,hd,'cam')
# ---- object moves the camera doesn't make: shouldering (484), the calendar pages flying off (893-909)
for fp,h,w,hd in ((484,2.2,5,.2),(894,2.6,3,.4),(898,2.4,3,-.4),(902,2.6,3,.4),(906,2.4,3,-.4),(910,2.8,3,.5)):
    design(fp,h,fp-2*w,fp+2*w,lambda tf,fp=fp,h=h,w=w:h*np.exp(-((tf-fp)/w)**2),hd,'obj')
def WH_FINISH():
    """level each move against the finished rest of the mix, then build the whoosh stem; music opens a pocket under whips"""
    global st
    rest=sum(v for k_,v in st.items() if k_!='whoosh')+vo;W=np.zeros((NS,2));log=[]
    for w in WMOV:
        x=w['x'];s0=w['s'];a,b=max(0,s0),min(NS,s0+len(x));x=x[a-s0:b-s0]
        x=carve(np.pad(x,((a,NS-b),(0,0))),4)[a:b]*db(K['wh'])
        c=S(w['f']);wa,wb=max(0,c-int(.3*SR)),c+int(.2*SR);ra=np.sqrt(np.mean(rest[wa:wb]**2))+1e-9
        xm=np.zeros((NS,2));xm[a:b]=x;rw=np.sqrt(np.mean(xm[wa:wb]**2))+1e-9
        t=-8.5+6.*float(np.clip((w['h']-.8)/8.,0,1));g=t-20*np.log10(rw/ra)
        c0,c1=max(0,c-int(.6*SR)),min(NS,c+int(.6*SR));ph_=flt(xm[c0:c1].mean(1),'band',[300,7000]);pk_=20*np.log10(ste(ph_,2400).max()/VR)
        g=min(g,(-2.5 if act[c0:c1].max()>.5 else 1.5)-pk_)+sum(v for k_,v in globals().get('WTRIM',{}).items() if abs(k_-w['f'])<=4);W[a:b]+=x*db(g);log.append(f"f{w['f']}{'o' if w['tag']=='obj' else ''}:{w['fam'][0]}{g:+.0f}")
    W=carve(W,3,900,4500)
    if 'WH_POST' in globals(): W=WH_POST(W)                                    # reel-specific bus treatment (HP, voice carve)
    st['whoosh']=W+st['whoosh']                                                # + any riser cues still on the wh bus
    pocket=np.ones(NS)
    for w in WMOV:
        if w['h']>4: pocket-= .25*np.exp(-((FR-w['f']+1)/6.)**2)               # -2.5 dB dip, 0.2 s wide
    st['music']=st['music']*np.clip(pocket,.6,1)[:,None]
    print('WHOOSH',len(WMOV),'moves |',' '.join(log))
