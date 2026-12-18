"""pose(frame) for every shot. Word frames: beesting_timestamps.json."""
import os
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else r"D:\3d shorts\beesting\scripts","bs_set.py"),encoding="utf8").read(),"bs_set.py","exec"),globals())
# ---------- S01 ----------
tent=curve({1:(0,),3:(-.10,),5:(-.34,),8:(-.06,),13:(.02,),19:(.42,),23:(.30,),29:(.80,),33:(.68,),38:(1.18,),41:(1.34,)})
def skin_up(f): return float(tent(f)) if f<=41 else 1.34*math.exp(-(f-41)/3.2)*math.cos((f-41)*.95)
depth=curve({1:(-.42,),3:(-.10,),5:(.50,),9:(.60,),41:(.52,),76:(.55,),163:(.58,),288:(.62,),329:(.68,),361:(.80,),364:(1.00,),403:(1.06,),1078:(1.06,),1086:(.95,),1100:(-.42,)})
opening=lambda f:ss(284,303,f)*(1-ss(482,492,f))
redf=curve({1:(0.,),5:(0.,),20:(.10,),75:(.30,),288:(.45,),404:(.55,),470:(.9,),980:(.9,),996:(.35,),1047:(.6,),1070:(1.,),1082:(1.,),1099:(0.,),1100:(0.,)})
drain=curve({1:(1.,),77:(1.,),677:(.08,),1100:(.06,)})
def stroke(f): return .5+.5*math.sin((f-322)*2*math.pi/18.) # blades take turns
CAM=curve({1:(-4.6,2.2,20.4,-25,8,35),6:(-3.5,2.1,17.6,-18,8,35),14:(-1.9,2.2,15.0,-5,8,37),22:(-1.1,2.4,14.0,8,8,39),36:(-.35,2.5,13.0,24,9,42),41:(-.2,2.4,12.4,25,9,44),50:(0,1.50,11.3,20,10,53),62:(.05,1.32,11.0,12,11,56),75:(.05,1.30,10.6,7,11,57),112:(.05,1.35,10.2,27,9,59),138:(.05,1.42,9.5,22,9,59),163:(.05,1.5,9.2,2,10,59),190:(.05,2.0,7.9,-34,17,58),208:(-.15,2.0,7.2,-42,11,58),232:(0,2.05,7.2,-22,8,58),261:(-.05,2.30,5.9,-4,8,58),272:(-.05,2.25,5.8,0,8,57),284:(0,1.0,8.0,2,8,48),303:(0,.05,8.6,0,6,46),322:(0,-.36,5.3,-5,5,50),345:(0,-.42,4.6,3,5,50),360:(0,-.46,4.9,5,5,50),372:(0,-.62,5.1,3,5,50),398:(0,-.45,5.2,-2,5,50),414:(0,1.40,3.7,-8,4,50),427:(0,1.28,3.4,-5,4,50),440:(0,.05,3.3,2,4,50),454:(0,-.95,3.4,5,4,50),461:(0,-1.02,3.5,5,4,50),481:(0,-.80,4.9,2,5,48),1100:(0,-.80,4.9,2,5,48)})
HITS=[(5,3,.014),(41,3,.012),(362,2,.009),(458,3,.008)]
DROP=curve({414:(.0,),424:(.06,),436:(.46,),448:(.80,),458:(1.,)})
PUMP=(419,436,448,458,468,478)
def camera(f):
    ax,az_,d,az,el,lens=CAM(f);foc=d-.2;rig(G["cam"],(ax,0,az_),d,az,el,lens,0.,f,HITS,dof=(foc,max(2.0,.42*d)))
exec(compile(open(r"D:\3d shorts\beesting\scripts\bs_extra.py",encoding="utf8").read(),"bs_extra.py","exec"),globals())
def build_all(n=3): build(n);pose0(60);build_extra();return len(D.objects)
def pose0(f):
    ex="card" in G;main=not 739<=f<908.5;att=f<42 or f>=1087;t11=tmap(f) if f>=926 else 0;lf=float(LIFT(t11)) if t11 else 0.;h=skin_up(f) if f<200 else (min(lf,1.1) if t11<962 else 1.1*math.exp(-(t11-962)/3.)*math.cos((t11-962)*.95)) if t11 else 0.;W=weals(f);op=opening(f);SC["ing_red"]=float(redf(f));SC["ing_sun"]=0.
    SC["bs_muscle"]=float(ss(204,210,f)*(1-ss(236,250,f))*(.6+.4*math.sin(f*.9)));SC["bs_nerve"]=float(ss(256,262,f)*(1-ss(290,310,f)));SC["bs_spark"]=f*.045;SC.update_tag()
    for k in("back","front","epi","derm"):
        V=G["V_"+k].copy();cut=k in("epi","derm");r=np.hypot(V[:,0],0 if cut else V[:,1]);w=ig["depthw"](V[:,2]) if cut else 1.
        up=h*(.55*np.exp(-np.maximum(r-.10,0)/.55)+.45*np.exp(-(r/1.9)**2)) if h>0 else h*(.65*np.exp(-(r/.30)**2)+.35*np.exp(-(r/.95)**2));V[:,2]+=(up-.05*np.exp(-(r/.13)**2))*w
        if k=="front": V[:,1]-=2.2*op;V[:,2]-=11*op**1.6
        if cut and f>284:    # barbs drag the fibres next to them
            s_=stroke(f)-.5;e=np.exp(-np.maximum(np.abs(V[:,0])-.10,0)/.16)*np.exp(-(np.maximum(0,-V[:,2]-float(depth(f)))/.15)**2)*np.clip(-V[:,2]/.2,0,1);V[:,2]+=-.11*s_*np.sign(V[:,0])*e;V[:,0]+=np.sign(V[:,0])*.05*e
        if not cut:
            for x,y,R,a,q in W: i,d_=near(k,x,y,R);V[i,2]+=a*wealshape(d_/R)
        setco(G[k].data,V)
        if ex and not cut and (f>=736 or G["wset"]):
            I=G["inf0"][k]*(1. if main else 0.);P_=0*I
            for x,y,R,a,q in W:
                i,d_=near(k,x,y,2.6*R);I[i]=np.maximum(I[i],.85*q*np.exp(-(d_/(1.25*R))**2));P_[i]=np.maximum(P_[i],min(1,a/(.3 if f<1000 else .7))*np.exp(-(d_/(.62*R))**4)*.75)
            setattr_f(G[k].data,"inf",I);setattr_f(G[k].data,"pale",P_)
    G["wset"]=f>=736
    if not main: SC["ing_red"]=1.
    vis(G["front"],op<.999);vis(G["hairs_front"],op<.02 and not 545<f<640)
    # stinger: the hole rises with the skin
    wob=(math.exp(-(f-41)/7.)*math.sin((f-41)*1.1)*.20+(.05*math.sin(t11*1.3)*ss(946,950,t11) if t11 else 0.)) if f>41 else .06*math.sin(f*.9)*ss(13,20,f)*(1-ss(38,41,f));R_=G["root"];zr=(lf if t11>=962 else h)-float(depth(f))-.05*ss(120,130,f)*(1-ss(190,200,f))*math.sin(f*2*math.pi/18);R_.matrix_world=Matrix.Translation((0,-.10,zr))@Matrix.Rotation(.05+wob,4,"Y")
    [vis(o,main) for o in(G["stylet"],G["bulb"],G["blL"],G["blR"])];[vis(o,not att and main) for o in [G["sac"],G["venom"],G["torn"],G["threads"],*G["gang"]]+[G[f"mu{s:+d}{k}"] for s in(-1,1) for k in range(3)]+[G["arm-1"],G["arm+1"]]]
    k_=.35+.65*ease_out(41,47,f,2.2);T_=G["tissue"];T_.scale=(k_,)*3;T_.location=(0,0,(1-k_)*(BZ+.75));[vis(G[n],f>=43 and not att and main) for n in("arm-1","arm+1")]      # squeezed inside the bee, springs open when it is pulled out
    s=stroke(f);a=.16 if 288<=f<1087 else .05;G["blL"].location.z=a*(s-.5);G["blR"].location.z=-a*(s-.5)
    beat=sum(math.exp(-((f-b)/2.2)**2) for b in(132,142,152,162)) if f<170 else .5+.5*math.sin(f*.7);lvl=drain_(f);wk=ss(100,128,f)*(1-ss(196,206,f));wk=max(wk,ss(1000,1015,f)*(1-ss(1062,1076,f)));th=1+(.05+.05*wk)*beat
    for o,V0,k in((G["sac"],"V_sac",1.),(G["venom"],"V_ven",1.)):
        V=G[V0].copy();c=.30+.70*lvl**.5;V[:,0]*=c*th;V[:,1]*=c*th
        if o is G["venom"]: V[:,2]*=.25+.75*lvl
        setco(o.data,V)
    vis(G["groove"],f>=404 and main and not att);vis(G["pool"],f>=41 and main and not att);[vis(G["val%+d"%sd],f>=41 and main and not att) for sd in(-1,1)]
    for sd in(-1,1): u=s if sd<0 else 1-s;v=G["val%+d"%sd];v.location.z=BZ+.10+.34*u;dn=.5+.5*math.cos((f-322)*2*math.pi/18)*(1 if sd<0 else -1);v.scale=(.75+.35*(1-dn),)*2+(1.,)      # cups open on the way down
    for k,d_ in enumerate(G["drops"]):
        t0=(414,427,438,449)[k];u=(f-t0)/(16. if k else 40.);on=0<u<1 or (k==0 and 414<f<458);vis(d_,on)
        if on:
            if k==0: u=float(DROP(f))
            rr=(.085 if k==0 else .055)*min(1,u*8+.2);d_.location=(0,-.095,(BZ+.10)*(1-u)+.02);d_.scale=(rr*.62,rr*.62,rr*1.25)
    for c in G["cloud"]:
        t0=458+c["p"]*10;u=1-math.exp(-max(0,f-t0)/9.);on=f>t0 and f<500;vis(c["o"],on)
        if on: R=(.06+.98*c["q"])*u;rr=c["r"]*(.35+.65*u);c["o"].location=(R*math.cos(c["a"])*1.05,c["y"]-.05,-float(depth(f))+h+.02+R*math.sin(c["a"])*.62);c["o"].scale=(rr*1.2,rr*.6,rr)
    for sd in(-1,1):
        for k in range(3): q=1+(.10+.11*wk)*math.sin(f*2*math.pi/18+(0 if sd>0 else math.pi));G[f"mu{sd:+d}{k}"].scale=(q,q,1/q)
    # bee 1
    b=G["bees"][0];on=f<66
    if on:
        fl=None if f<9 else math.sin(2*math.pi*3.37*f);base=h-float(depth(f))+BZ;pull=ss(13,40,f)
        if f<=41: set_bee(b,(0,-.04,base+.10+.42*pull),163,curl=58-16*pull,pitch=-6+20*pull,roll=3*math.sin(f*.8)*pull,flap=fl,legs=pull,f=f,gape=14+12*pull)
        else:
            t=f-41;set_bee(b,(-.13*t-.006*t*t,.13*t+.018*t*t,base+.5+.30*t+.006*t*t),163-1.2*t,curl=42-.6*t if t<40 else 18,pitch=14-.3*t,roll=8*math.sin(t*.21),flap=fl,legs=1.,f=f,gape=26)
    if not ex: camera(f);return
    if not on: set_bees(f)
    else: [vis(q["mesh"],q is b) for q in G["bees"]]
    if f<481: camera(f)
    else: cam2(f)
    set_cardpose(f);set_hand(*handpose(f));set_mini(f);set_scent(f);vis(G["pen"],739<=f<908.5);vis(G["skirt"],545<f<640);G["sun3"].data.energy=5.*ss(548,557,f)*(1-ss(571,584,f));G["sun2"].data.energy=E2*ss(566,586,f)*(1-ss(616,640,f))
    for k,o in enumerate(G["tgt"]):
        on=594<f<634;vis(o,on)
        if on: q_=max(.001,pop(f,595+3*k,8)*(1+.10*math.sin(f*.55-k*1.2))*(1-ss(623+2*k,631+k,f)));o.matrix_world=Matrix.Translation((0,0,.25))@Matrix.Diagonal((q_,q_,1,1))
E2=90000.
def pose(f): pose0(f)
