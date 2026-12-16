"""All 13 shots of the ingrown hair reel as pose(frame), f1-925. Builds on ing_set.py. A loop: f925 = f1. Razor: assets/ingrown/*.glb if present, else a built safety razor of the same type."""
import glob,os
exec(compile(open(r"D:\3d shorts\ingrown\scripts\ing_set.py",encoding="utf8").read(),"ing_set.py","exec"),globals())
from mathutils import Matrix
import sys as _s
P3=r"D:\3d shorts"
# ---------- straightened versions of the hero path: sg=0 curly, sg=1 straight ----------
_d=np.gradient(PATH,axis=0);TH=np.unwrap(np.arctan2(_d[:,1],_d[:,0]));I0=int(np.searchsorted(ARC,S_OUT));DS=np.gradient(ARC)
def path_s(sg):
    if sg<1e-4: return PATH
    th=TH.copy();th[I0:]=TH[I0]+(1-sg)*(TH[I0:]-TH[I0]);P=PATH.copy();P[I0:]=PATH[I0]+np.cumsum(np.stack([np.cos(th[I0:]),np.sin(th[I0:])],-1)*DS[I0:,None],0);return P
def hg(PA,L,sq=1.,smin=0.,r=HR,bevel=.72,n=230,nr=NR,jag_end=False,jag_start=False,flat=1.,dy=0.):
    S=np.linspace(0,1,n)**.93;a=np.linspace(0,2*math.pi,nr,endpoint=False);J=.085*np.sin(a*3+1)+.06*np.sin(a*5+2)+.05*np.sin(a*8)
    bv=min(bevel,max(.02,.84*(L-S_OUT))) if L>S_OUT else .02;La=L+J if jag_end else L-bv*((1-np.cos(a-1.05))/2)**.62;Sa=smin+J if jag_start else smin+0*a
    s=Sa[None,:]+S[:,None]*(La-Sa)[None,:];P=np.stack([np.interp(s,ARC,PA[:,0]),np.interp(s,ARC,PA[:,1])],-1);P[...,1]=np.where(P[...,1]>0,P[...,1]*sq,P[...,1])
    q=.02;T=np.stack([np.interp(s+q,ARC,PA[:,0])-np.interp(s-q,ARC,PA[:,0]),np.interp(s+q,ARC,PA[:,1])-np.interp(s-q,ARC,PA[:,1])],-1);T/=np.linalg.norm(T,axis=-1,keepdims=True)+1e-9
    root=np.exp(-((s-.10)/.13)**2);rr=r*(1+1.15*root)*np.clip(s/.07+.35,0,1)*(1+.035*np.sin(s*31+a)+.03*np.sin(s*13+2*a));c,si=np.cos(a),np.sin(a)
    V=np.stack([P[...,0]-T[...,1]*c*rr,YH+dy+si*rr*flat-.02*root,P[...,1]+T[...,0]*c*rr],-1);return V,s
CF=[(j,(j+1)%NR,NR) for j in range(NR)]
def sethair(o,cap,V,s,both=False,rough=False):
    put(o,V.reshape(-1,3),TF,s=s.ravel());C=V[-1];c=C.mean(0);W=np.vstack([C,c]);F=CF
    if both: C0=V[0];W=np.vstack([W,C0,C0.mean(0)]);F=CF+[(b+NR+1,a+NR+1,c_+NR+1) for a,b,c_ in CF]
    # rings between rim and centre, so the dark rim and the core follow the real outline
    if not(both or rough): t=np.array([0.,.10,.22,.45,.72,.90]);W=np.vstack([C*(1-q)+c*q for q in t]+[c]);F=[(k*NR+i,k*NR+(i+1)%NR,(k+1)*NR+(i+1)%NR,(k+1)*NR+i) for k in range(5) for i in range(NR)]+[(5*NR+i,5*NR+(i+1)%NR,6*NR) for i in range(NR)]
    put(cap,W,F,cr=np.r_[np.repeat(1+t,NR),2.] if not(both or rough) else np.zeros(len(W)));cap.data.polygons.foreach_set("use_smooth",[not(both or rough)]*len(cap.data.polygons))
S_B=S_OUT-.34;LF=S_IN+.62;LS=S_OUT+.56
# ---------- timeline ----------
hairlen=curve({1:(LF,),14.9:(LF,),15.1:(LS,),164:(LS,),186:(S_OUT+1.05,),206:(S_IN-.40,),214:(S_IN-.27,),219:(S_IN-.25,),222:(S_IN-.31,),225:(S_IN+.17,),228:(S_IN+.40,),258:(S_IN+.62,),300:(LTOT-.22,),338:(LTOT,),694.4:(LTOT,),694.6:(S_IN+.42,),787:(S_IN+.42,),868:(LF,),925:(LF,)})
sigma=curve({1:(.93,),14.9:(.93,),15.1:(0.,),694.6:(0.,),740:(0.,),766:(.07,),768.5:(.085,),773:(.74,),777.5:(.58,),782:(.67,),787:(.65,),835:(.72,),868:(.93,),925:(.93,)})
swell=curve({1:(0.,),240:(0.,),262:(.06,),345:(.10,),349:(.12,),362:(.78,),367:(.74,),400:(.76,),412:(1.,),418:(.97,),496:(.97,),501.6:(1.17,),506:(.30,),509:(.12,),514:(.24,),521:(.18,),568:(.17,),640:(.20,),646:(.24,),650:(.48,),656:(.44,),661:(.70,),667:(.65,),673:(.92,),694.4:(.90,),694.6:(.34,),787:(.32,),832:(0.,),925:(0.,)})
red=curve({1:(0.,),226:(0.,),262:(.30,),345:(.38,),380:(.42,),396:(1.,),500:(1.,),512:(.75,),535:(.26,),600:(.25,),642:(.36,),649:(.85,),655:(.55,),660:(.95,),666:(.62,),672:(1.,),694.4:(1.,),694.6:(.80,),787:(.78,),835:(0.,),925:(0.,)})
_op=curve({1:(0.,),241:(0.,),266:(1.,),508:(1.,),530:(0.,),569:(0.,),583:(1.,),803:(1.,),833:(0.,),925:(0.,)});opening=lambda f:smooth(float(_op(f)))
squash=lambda f:(1-.34*ss(400,414,f)) if f<694.5 else 1.
sunset=curve({1:(0.,),512:(0.,),538:(.85,),560:(.85,),580:(0.,),796:(0.,),836:(1.,),866:(.12,),884:(0.,),925:(0.,)})
razx=curve({1:(-2.05,),8:(-1.35,),15:(OUTX-.02,),24:(1.1,),34:(3.6,),46:(8.2,),48:(9.2,)})
V1=razx(2)-razx(1)
def razor_state(f):
    """x,y,z,yaw,pitch(0 = shaving, 1 = lying),visible"""
    if f<48: return razx(f),0.,.17,0.,0.,True
    if f<800: return 0,0,0,0,0,False
    k=ease_in(893,925,f,1.7);k=.10*ss(889,897,f)+.90*k;up=1.1*math.sin(math.pi*min(1,max(0,(f-889)/36)))
    dn=7.5*(1-ease_in(800,814,f,1.6))+.16*math.sin(math.pi*min(1,max(0,(f-814)/6)));return -.25+(razx(1)-V1+.25)*k,3.9*(1-k),.17+up+dn,math.radians(16)*(1-k),1-ss(889,906,f),True
CAM=curve({1:(-1.0,1.15,5.5,24,9,30),8:(-.64,1.05,4.9,22,7,30),15:(-.35,.85,4.5,16,7,32),24:(-.25,.70,4.1,8,8,36),36:(-.32,.48,3.3,0,9,44),50:(-.36,.34,2.9,-26,10,52),83:(-.34,.36,1.95,-2,7,62),96:(-.34,.40,1.80,8,6,64),109:(-.33,.38,1.95,13,7,62),118:(-.15,.42,2.7,8,9,52),134:(.12,.62,4.2,-4,10,38),150:(.15,.78,4.5,-12,9,38),164:(.08,.55,4.1,-13,10,44),180:(.02,.50,3.8,-10,9,50),196:(.12,.60,3.9,-4,8,50),214:(.22,.50,4.2,5,10,50),225:(.22,.42,4.15,7,11,50),240:(.28,.28,4.1,7,9,48),262:(.22,-.10,5.0,2,7,42),281:(.30,-.15,4.4,0,6,42),325:(.42,-.22,3.9,-4,6,46),338:(.42,-.15,4.0,-4,6,46),362:(.20,.05,5.2,-6,8,42),400:(.15,.05,5.4,-4,9,42),414:(.12,.0,5.5,-2,9,41),459:(-.12,-.30,6.6,6,10,38),492:(-.08,-.22,6.3,11,10,39),
 500:(.12,.25,5.2,10,10,43),504:(.14,.45,5.1,9,11,43),514:(.10,.80,5.0,6,15,43),530:(-.08,.42,4.3,2,16,44),550:(-.22,.42,3.7,-6,14,45),567:(-.34,.38,3.1,-14,13,46),575:(-.25,-.10,3.4,-6,16,46),584:(-.46,-.34,2.7,-5,7,46),605:(-.50,-.34,2.05,-9,6,50),630:(-.47,-.30,1.85,8,7,50),650:(-.25,-.22,3.2,6,7,46),676:(.05,-.05,4.9,6,8,42),688:(.20,-.02,5.0,6,8,42),695:(.75,.05,4.8,4,8,42),702:(.38,.12,4.5,1,9,44),726:(.32,.24,4.3,-4,10,46),760:(.38,.34,4.0,-8,10,46),769:(.62,.58,4.7,-8,10,44),775:(.62,.70,5.0,-8,10,44),787:(.52,.75,5.1,-6,10,44),815:(.42,.62,4.8,-10,8,44),838:(.30,.80,4.0,-13,6,42),868:(.12,1.25,4.4,-2,3,40),888:(-.05,1.25,5.0,8,4,36),908:(-.75,1.12,5.6,19,8,32),925:(-1.0,1.15,5.5,24,9,30)})
HITS=[(15,3,.010),(225,4,.012),(502,4,.014),(582,3,.007),(769,3,.005)]
def camera(f):
    ax,az_,d,az,el,lens=CAM(f);rig(G["cam"],(ax,0,az_),d,az,el,lens,0.,f,HITS,jit=0. if f<20 or f>900 else .0012*min(1,(f-20)/20,(900-f)/20),dof=(d-.1,max(2.2,.60*d)*(1-.62*ss(815,838,f)*(1-ss(884,904,f)))))
# ---------- extra objects ----------
def metal(name,col,rough,k=1.):
    def b_(nt,b):
        n=N(nt,"ShaderNodeTexNoise",Scale=14,Detail=5);nt.links.new(obc(nt,(1,12,1)),n.inputs["Vector"]);nt.links.new(ramp(nt,n.outputs[0],[(.3,rough*.7),(.7,rough*1.5)]),b.inputs["Roughness"])
    return mat(name,b_,**{"Base Color":lin(col),"Metallic":k})
def loft(prof,ys,scale=None):
    """closed profile (u,h) swept along y; returns V,F in (u,y,h)"""
    n=len(prof);V=[];F=[]
    for k,y in enumerate(ys):
        q=scale[k] if scale else 1.
        V+=[(u*q,y,h*q) for u,h in prof]
    F=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(ys)-1) for i in range(n)]+[tuple(range(n))[::-1],tuple((len(ys)-1)*n+i for i in range(n))];return V,F
def build_razor():
    """local axes: u = towards the cutting edge, h = along the handle; origin = cutting edge. World matrix turns h up and forwards"""
    em=D.objects.new("MX_Razor",None);coll("03_Props").objects.link(em);parts=[];ch=metal("chrome","#E2E5E9",.11);dk=metal("gun","#9299A3",.24);bl=metal("blade","#F1F4F7",.07)
    def add(nm,V,F,m,sm=True):
        o=obj("MX_Rz"+nm,V,F,m,"03_Props",sm);o.parent=em;parts.append(o);b=o.modifiers.new("B","BEVEL");b.width=.018;b.segments=3;b.limit_method="ANGLE";return o
    rz=P3+r"\assets\ingrown\razor_masteryogurt.blend"
    if os.path.exists(rz):   # "Realistic Safety Razor" by MasterYogurt (CC BY 4.0): blade along x, handle along z in the file
        with D.libraries.load(rz) as (a_,b_): b_.objects=list(a_.objects)
        L_=[o for o in b_.objects if o];C_={o:o for o in L_}
        def wm(o): return (wm(o.parent)@o.matrix_parent_inverse@o.matrix_basis) if o.parent else o.matrix_basis.copy()
        K=68.;dz=metal("rubber","#33373F",.46,0.)
        for o in L_:
            if o.type!="MESH": continue
            P=co(o.data);M_=np.array(wm(o));P=P@M_[:3,:3].T+M_[:3,3];me=o.data.copy();q=D.objects.new("MX_Rz"+o.name,me);coll("03_Props").objects.link(q);setco(me,np.c_[(P[:,1]-.0130)*K,P[:,0]*K,(.0497-P[:,2])*K])
            me.materials.clear();me.materials.append(dz if "Black" in o.name else bl if "Plane" in o.name else ch);q.parent=em;parts.append(q)
        for o in L_: D.objects.remove(o,do_unlink=True)
        G["razor"]=em;G["rzp"]=parts;print("RAZOR real model",len(parts),"parts");return
    w=.66;off=-w-.03;W_=2.35;t=np.linspace(0,math.pi,22);dome=[(off+w*math.cos(q),-.03-.34*math.sin(q)**.8) for q in t];cap=dome+[(off-w,-.005),(off+w,-.005)];ys=[-W_-.10,-W_-.04,-W_+.05]+list(np.linspace(-W_+.2,W_-.2,12))+[W_-.05,W_+.04,W_+.10];sc=[.55,.85,.97]+[1.]*12+[.97,.85,.55]
    V,F=loft(cap,ys,None);V=[((u-off)*sc[i//len(cap)]+off,y,h*sc[i//len(cap)]) for i,(u,y,h) in enumerate(V)];add("Cap",V,F,ch)
    add("Blade",*loft([(off-w-.05,.004),(off-w+.1,-.004),(off+w-.1,-.004),(0.,.004),(off+w-.1,.016),(off-w+.1,.016)],[-W_+.05,W_-.05]),bl,False)
    add("Plate",*loft([(off-w+.10,.03),(off+w-.10,.03),(off+w-.16,.17),(off-w+.16,.17)],[-W_,W_]),ch)
    V=[];F=[]
    for k in range(34):
        y=-W_+.10+k*(2*W_-.2)/33
        for sg in(1,-1):
            b=len(V);u0,u1=off+sg*(w-.16),off+sg*(w-.015)
            for yy in(y-.038,y+.038): V+=[(u0,yy,.03),(u1,yy,.035),(u1-sg*.03,yy,.105),(u0,yy,.16)]
            F+=[(b,b+1,b+2,b+3),(b+7,b+6,b+5,b+4),(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3)]
    add("Comb",V,F,ch,False)
    def lathe(nm,R_,m,nr=160,kn=0.):
        V=[];a=np.linspace(0,2*math.pi,nr,endpoint=False)
        for h,r in R_:
            for q in a: rr=r*(1+kn*(min(abs(math.sin(q*10+h*8.5)),abs(math.sin(q*10-h*8.5)))-.35)) if kn and 1.0<h<8.2 else r;V.append((off+rr*math.cos(q),rr*math.sin(q),h))
        F=tubefaces(len(R_),nr).tolist()+[tuple((len(R_)-1)*nr+i for i in range(nr))];return add(nm,V,F,m)
    lathe("Neck",[(.15,.30),(.22,.24),(.40,.20),(.60,.21),(.72,.30),(.80,.36),(.90,.36),(.95,.30)],ch);lathe("Grip",[(.93,.30)]+[(h,.34) for h in np.linspace(.98,8.2,260)]+[(8.3,.30)],dk,kn=.07);lathe("End",[(8.25,.30),(8.35,.40),(8.6,.42),(8.8,.36),(8.86,.2)],ch)
    G["razor"]=em;G["rzp"]=parts
def set_razor(f):
    x,y,z,yaw,lie,on=razor_state(f)
    for o in G["rzp"]: vis(o,on)
    if not on: return
    a=math.radians(50-41*lie);h=Vector((math.cos(a),0,math.sin(a)));u=Vector((math.sin(a),0,-math.cos(a)));M=Matrix.Identity(4)
    for r in range(3): M[r][0]=u[r];M[r][1]=(0,1,0)[r];M[r][2]=h[r]
    G["razor"].matrix_world=Matrix.Translation((x,y,z+.05*lie))@Matrix.Rotation(yaw,4,"Z")@M
def build_all():
    n=build();rnd=random.Random(11)
    for k in("st_back","st_front"): D.objects.remove(G[k],do_unlink=True)
    hm,cp=D.materials["MX_hair"],D.materials["MX_cap"]
    # vectorised hair field with per-hair height
    sp=[]
    for _ in range(6000):
        x,y=rnd.uniform(-6.2,6.6),rnd.uniform(-7.5,13)
        if abs(y)<.42 or math.hypot(x-OUTX,y)<.8 or math.hypot(x-TIPX,y)<.8 or (-9.<y<-1.1 and -3.4<x<4.6) or (-1.1<=y<0 and abs(x-.3)<1.7) or any(math.hypot(x-a,y-b)<(.66 if abs(b)<2.35 and abs(y)<2.35 else 1.12) for a,b in sp): continue
        sp.append((x,y))
    nr,nn=12,12;a=np.linspace(0,2*math.pi,nr,endpoint=False)
    for side in("back","front"):
        I=[s for s in sp if (s[1]>0)==(side=="back")];q=G["V_"+side];A=[];F=[];mi=[]
        H=dict(full=[],cut=[],grow=[],x=[],y=[],d=[])
        for i,(x,y) in enumerate(I):
            z0=float(q[np.argmin((q[:,0]-x)**2+(q[:,1]-y)**2),2]);r=rnd.uniform(.055,.074);lx,ly=rnd.uniform(-.03,.13),rnd.uniform(-.05,.05);ph=rnd.uniform(0,6.28);b=i*(nr*nn+1);strip=abs(y)<2.0;hf=rnd.uniform(2.0,3.0)
            H["full"].append(hf);H["cut"].append(rnd.uniform(.17,.30) if strip else hf);H["grow"].append(rnd.uniform(1.15,1.85) if strip else hf);H["x"].append(x);H["y"].append(y);H["d"].append(rnd.uniform(0,5)+1.2*abs(x))
            for t in np.linspace(0,1,nn)**.8: A+=[(x,y,z0,t,math.cos(v),math.sin(v),r,lx,ly,(1-math.cos(v-ph))/2,i) for v in a]
            A.append((x,y,z0,1,0,0,r,lx,ly,.5,i));F+=[tuple(b+j for j in f) for f in tubefaces(nn,nr).tolist()];mi+=[0]*((nn-1)*nr);k=b+(nn-1)*nr;F+=[(k+j,k+(j+1)%nr,b+nr*nn) for j in range(nr)];mi+=[1]*nr
        A=np.array(A);o=obj("MX_Field_"+side,A[:,:3],F,hm,"03_Props");o.data.materials.append(cp);o.data.polygons.foreach_set("material_index",mi);G["st_"+side]=o;G["A_"+side]=A;G["H_"+side]={k:np.array(v) for k,v in H.items()}
    # flying cut pieces
    G["fly"]=[];V,s=[],[];nt=24;S=np.linspace(0,1,nt);c=[(math.cos(v)*HR,math.sin(v)*HR) for v in np.linspace(0,2*math.pi,16,endpoint=False)]
    for k in S: V+=[(p+.05*k*k,q_,k) for p,q_ in c];s+=[k*2.4]*16
    F=tubefaces(nt,16).tolist()+[tuple(range(16))[::-1],tuple((nt-1)*16+i for i in range(16))];me=None
    for k in range(26):
        if me is None: o=obj("MX_Fly0",V,F,hm,"03_Props");attr(o,"s",s);me=o.data
        else: o=D.objects.new(f"MX_Fly{k}",me);coll("03_Props").objects.link(o)
        hero=k==0;x,y=(OUTX,-.07) if hero else (rnd.uniform(-1.6,3.2),rnd.choice((-1,1))*rnd.uniform(.5,1.85))
        G["fly"].append(dict(o=o,x=x,y=y,L=2.4 if hero else rnd.uniform(1.3,2.2),r=1. if hero else .75,v=(.10,-.095,.085) if hero else (rnd.uniform(.02,.12),rnd.uniform(-.05,.05),rnd.uniform(.05,.13)),w=(rnd.uniform(-.16,.16),.12 if hero else rnd.uniform(-.2,.2),rnd.uniform(-.1,.1)),t=15 if hero else None))
    ts=np.linspace(1,48,400);xs=np.array([razx(v) for v in ts]);G["tcut"]=lambda x:np.interp(x,xs,ts,left=-99,right=99)
    for q in G["fly"]:
        if q["t"] is None: q["t"]=float(G["tcut"](q["x"]))
    build_razor()
    # tweezers (BlenderKit, same as the skin tag reel)
    with D.libraries.load(P3+r"\assets\skintag\tweezers\fcd6df10.blend") as (a_,b_): b_.objects=["flat nose tweezers"]
    tw=b_.objects[0];tw.name="MX_Tweezers";tw.parent=None;coll("03_Props").objects.link(tw);al["teeth"](tw,.0575,.00036,30,.00003,.00006);W=co(tw.data);s=np.clip((W[:,1]+.0691)/.1375,0,1);W[:,2]-=.0014+.0091*s;bl=np.where(W[:,2]>0,1.,-1.);sb=np.linspace(0,1,15)
    inn=np.zeros(len(W))
    for sd in(-1.,1.):   # each arm closes by its own inner face
        ib=np.array([min([abs(z) for z,q,b in zip(W[:,2],s,bl) if b==sd and abs(q-c_)<.05] or [np.nan]) for c_ in sb]);ok=~np.isnan(ib);inn=np.where(bl==sd,np.interp(s,sb[ok],ib[ok]),inn)
    tw.data.materials.clear();tw.data.materials.append(metal("steel","#BCC2CB",.50));bv=tw.modifiers.new("B","BEVEL");bv.width=.00022;bv.segments=3;bv.limit_method="ANGLE";G.update(tw=tw,W=W,tws=s,bl=bl,inn=inn,jaw=None)
    # needle: tip at the origin, shaft along +z
    R_=[(0,.002),(.10,.012),(.35,.034),(.70,.050),(1.1,.056),(7.,.058)];V=[];a=np.linspace(0,2*math.pi,32,endpoint=False)
    for h,r in R_: V+=[(r*math.cos(v),r*math.sin(v),h) for v in a]
    G["needle"]=obj("MX_Needle",V,tubefaces(len(R_),32).tolist(),metal("needle","#DDE3EA",.12),"03_Props")
    V=[];R_=[(h,.30*(1+.04*math.sin(h*5))) for h in np.linspace(-4,4,40)]
    for h,r in R_: V+=[(r*math.cos(v),r*math.sin(v),h) for v in np.linspace(0,2*math.pi,48,endpoint=False)]
    o=obj("MX_WipeHair",V,tubefaces(40,48).tolist(),hm,"03_Props");attr(o,"s",np.repeat([h*.35+2 for h,_ in R_],48));o.visible_shadow=False;G["wipe"]=o
    # second hair object (pulled piece), outline, droplet, second group of cells
    G["pull"]=tubemesh("MX_PullHair",hm,"03_Props");G["pcap"]=tubemesh("MX_PullCap",cp,"03_Props");om=mat("outline",None,**{"Base Color":lin("#F5B88A"),"Emission Color":lin("#FFC08A"),"Emission Strength":2.2});G["line"]=tubemesh("MX_Outline",om,"03_Props");G["line"].visible_shadow=False
    V=[];F=[(i*16+j,i*16+(j+1)%16,(i+1)*16+(j+1)%16,(i+1)*16+j) for i in range(10) for j in range(16)]
    for i in range(11): V+=[(math.sin(math.pi*i/10)*math.cos(2*math.pi*j/16),math.sin(math.pi*i/10)*math.sin(2*math.pi*j/16),math.cos(math.pi*i/10)) for j in range(16)]
    G["drop"]=obj("MX_Drop",V,F,mat("blood",None,**{"Base Color":lin("#B30D16"),"Roughness":.08,"Coat Weight":1.}),"03_Props");G["cells2"]=[];bx,bz=np.interp(S_B,ARC,PATH[:,0]),np.interp(S_B,ARC,PATH[:,1])
    for k in range(16):
        o=D.objects.new(f"MX_CellB{k}",D.objects[f"MX_CellSrc{k%5}"].data);coll("03_Props").objects.link(o);r=rnd.uniform(.060,.095)
        for _ in range(300):
            t=rnd.uniform(-.35,math.pi+.35);q=rnd.uniform(.22,.42);ex,ez=bx+q*math.cos(t)*1.1,bz+.02+q*.85*math.sin(t)
            if all(math.hypot(ex-c_["e"][0],ez-c_["e"][2])>.82*(r+c_["r"]) for c_ in G["cells2"]): break
        G["cells2"].append(dict(o=o,e=(ex,-.14-.08*rnd.random(),ez),s=(rnd.choice((-1,1))*rnd.uniform(1.6,2.4)-.4,-.2,rnd.uniform(-1.3,-.4)),r=r,t0=rnd.uniform(618,630),t1=rnd.uniform(640,662),w=rnd.uniform(.04,.10),p=rnd.uniform(0,6.28),rot=(rnd.uniform(0,6),rnd.uniform(0,6),rnd.uniform(0,6))))
    return n,len(sp)
def set_cells(L,f,on,out=1.):
    for c in L:
        o=c["o"];u=min(1,max(0,(f-c["t0"])/(c["t1"]-c["t0"])));vis(o,on and f>c["t0"] and out>.02)
        if o.hide_render: continue
        k=1-(1-u)**2.2;s0,e0=np.array(c["s"]),np.array(c["e"]);p=s0+(e0-s0)*k;p[2]+=c["w"]*math.sin(u*9+c["p"])*(1-u)+.010*math.sin(f*.23+c["p"]);p[0]+=.010*math.cos(f*.19+c["p"]);o.location=p;o.rotation_euler=(c["rot"][0]+f*.02,c["rot"][1]+k*3,c["rot"][2]);q=.16*math.sin(f*.3+c["p"])*(1-.6*u);r=c["r"]*out;o.scale=(r*(1+q),r,r*(1-q))
LIFT=curve({496:(0.,),499:(.02,),501.7:(.20,),503:(.65,),506:(1.75,),510:(3.3,),516:(5.6,),520:(7.2,)})
def field(side,f):
    A=G["A_"+side];H=G["H_"+side];tc=G["tcut"](H["x"]);strip=np.abs(H["y"])<2.0
    if f<60: h=np.where(f>tc,H["cut"],H["full"])
    elif f<800: u=smooth((f-131-H["d"])/15);h=H["cut"]+(H["grow"]-H["cut"])*(u+.10*np.sin(np.pi*u)*(u<1))
    else:
        u=smooth((f-822)/44);h=H["grow"]+(H["full"]-H["grow"])*u
        if f>=921: h=np.where(strip&(H["x"]<razor_state(f)[0]),H["cut"],h)
    hh=h[A[:,10].astype(int)];t=A[:,3];r=A[:,6]*(1.15-.30*t);bv=np.minimum(2.4*A[:,6],.6*hh);x=A[:,0]+A[:,7]*t*t*hh+A[:,4]*r;y=A[:,1]+A[:,8]*t*t*hh+A[:,5]*r;z=A[:,2]-.06+t*(hh-bv*A[:,9]);return np.c_[x,y,z],t*hh
TN=24.
def pose(f):
    A=float(swell(f));SC["ing_red"]=float(red(f));SC["ing_sun"]=float(sunset(f));SC.update_tag();dn=dent(f) if f<300 else 0.;op=opening(f);q=squash(f)
    for k in("back","front","epi","derm"):
        V=G["V_"+k].copy();w=depthw(V[:,2]);cut=k in("epi","derm");r2=(V[:,0]-TIPX)**2+(0 if cut else V[:,1]**2);rim=.5*dn*np.exp(-((np.sqrt(r2)-.30)/.12)**2);V[:,2]+=bumpf(V[:,0],0*V[:,0] if cut else V[:,1],A)*w-(dn*(.62*np.exp(-r2/.13**2)+.38*np.exp(-r2/.42**2))-rim*.22)*w
        if 497<f<508 and k!="front": V[:,2]+=.35*ss(498,501.7,f)*(1-ss(501.9,504,f))*np.exp(-((V[:,0]-.15)/.35)**2-(0 if cut else (V[:,1]/.35)**2))*w
        if k=="front": V[:,1]-=1.6*op;V[:,2]-=7.5*op**1.6
        setco(G[k].data,V)
    for side in("back","front"):
        V,s=field(side,f);V[:,2]+=bumpf(G["A_"+side][:,0],G["A_"+side][:,1],A)
        if side=="front": V[:,1]-=1.6*op;V[:,2]-=7.5*op**1.6
        o=G["st_"+side];setco(o.data,V);setattr_f(o.data,"s",s+G["A_"+side][:,10]*.37)
    vis(G["sheath"],op>.02);vis(G["front"],op<.999);vis(G["st_front"],op<.999)
    # --- hero hair
    PA=path_s(float(sigma(f)));L=float(hairlen(f));broken=502<=f<694.5;lift=float(LIFT(f)) if 496<f<520 else 0.
    if broken: V,s=hg(PATH,S_B,1.,jag_end=True)
    else:
        V,s=hg(PA,L,q)
        if lift: V[...,2]+=min(lift,.2)*smooth((s-S_B)/.5)
    sethair(G["hair"],G["hcap"],V,s,rough=broken)
    on=502<=f<520;vis(G["pull"],on);vis(G["pcap"],on)
    if on:
        V,s=hg(PATH,LTOT,squash(501),smin=S_B,jag_start=True);V[...,2]+=.2*smooth((s-S_B)/.5);k=min(1,(f-502)/6);V[...,2]+=(1-np.exp(-(f-502)/1.2))*.10*np.sin(s*5);sethair(G["pull"],G["pcap"],V,s,True);M=Matrix.Translation((.06*(f-502),-.03*(f-502),lift-.2))@Matrix.Translation((.2,0,.7))@Matrix.Rotation(.045*(f-502),4,"Y")@Matrix.Translation((-.2,0,-.7));G["pull"].matrix_world=M;G["pcap"].matrix_world=M
    on=457<f<493;vis(G["line"],on)
    if on: V,s=hg(PATH,.15+(LTOT-.15)*ss(458,476,f),q,r=HR+.062*(1-ss(485,492,f))+.002,bevel=.5,flat=.45,dy=.035);put(G["line"],V.reshape(-1,3),TF)
    # --- tweezers
    tw=G["tw"];on=481<=f<521;vis(tw,on)
    if on:
        g=-.012+.50*(1-ss(490,499,f));TS=175.;j=round(g/TS,7)
        if j!=G["jaw"]: G["jaw"]=j;W=G["W"].copy();s=G["tws"];W[:,2]+=G["bl"]*(j*np.clip(s+.12,0,1)-G["inn"]+.0060*(1-np.exp(-(1-s)/.42)))*np.clip(s/.15,0,1);setco(tw.data,W)
        tilt=math.radians(14);ax=Vector((math.sin(tilt),-.16,math.cos(tilt))).normalized();tn=math.radians(TN);zj=Vector((math.cos(tn),math.sin(tn),-math.tan(tilt)*math.cos(tn)));zj=(zj-ax*zj.dot(ax)).normalized();yy=-ax;M=Matrix.Identity(4);X_=yy.cross(zj)
        for r in range(3): M[r][0]=X_[r];M[r][1]=yy[r];M[r][2]=zj[r]
        tip=Vector((.20+.06*max(0,f-502),YH-.02-.03*max(0,f-502),.56+lift))+ax*(5.2*(1-ease_out(481,496,f,2.4)));tw.matrix_world=Matrix.Translation(tip)@M@Matrix.Scale(TS,4)@Matrix.Translation((0,-.0684,0))
    # --- needle
    nd=G["needle"];on=708<=f<806;vis(nd,on)
    if on:
        dr=Vector((.60,-.62,.50)).normalized();i=ease_out(710,740,f,2.2);o_=ease_in(780,804,f,2.);tip=Vector((-.02,.33,.45+.16*ss(740,767,f)+.10*ss(768.5,774,f)))+dr*(4.6*(1-i)+5.5*o_);nd.matrix_world=Matrix.Translation(tip)@dr.to_track_quat("Z","Y").to_matrix().to_4x4()
    # --- droplet at the torn root
    dp=G["drop"];on=504<f<569;vis(dp,on)
    if on: r=.075*ss(504,516,f)*(1-.25*ss(540,568,f));dp.location=(OUTX,-.04,.03+float(bumpf(np.array(OUTX),np.array(0.),A)));dp.scale=(r,r,r*.6)
    set_cells(G["cells"],f,op>.04 and (f<535 or 694.5<=f<835),1-ss(508,525,f) if f<694 else .9*(1-ss(787,826,f)))
    for k,c in enumerate(G["cells"]):
        if f>=694.5 and k%2: vis(c["o"],False)
    set_cells(G["cells2"],f,op>.04 and 569<f<694.5)
    set_razor(f)
    for q_ in G["fly"]:
        u=f-q_["t"];on=0<=u<26 and f<60;o=q_["o"];vis(o,on)
        if on: v,w=q_["v"],q_["w"];o.matrix_world=Matrix.Translation((q_["x"]+v[0]*u,q_["y"]+v[1]*u,.45+v[2]*u-.0035*u*u+q_["L"]*.5))@Matrix.Rotation(w[0]*u,4,"X")@Matrix.Rotation(w[1]*u,4,"Y")@Matrix.Diagonal((q_["r"],q_["r"],q_["L"],1))@Matrix.Translation((0,0,-.5))
    # a glint runs up the cut face to the point of the spear
    gl=D.objects.get("MX_Glint")
    if gl is None: l_=D.lights.new("MX_Glint","POINT");l_.color=lin("#FFF6E0")[:3];l_.shadow_soft_size=.06;gl=D.objects.new("MX_Glint",l_);coll("06_Lights").objects.link(gl)
    u=(f-80)/18.;gl.data.energy=26.*math.sin(math.pi*u)**2 if 0<u<1 else 0.;gl.location=(OUTX+.30,-.62,.10+.75*max(0,min(1,u)))
    camera(f);w=G["wipe"];on=688<f<701;vis(w,on)
    if on: t=(f-694.5)/6.;w.matrix_world=G["cam"].matrix_world@Matrix.Translation((-.62*t,0,-.95))@Matrix.Rotation(math.radians(-90+7),4,"X")
    k=D.lights["MX_Key"];t=float(sunset(f));a,b=lin("#FFF1DF"),lin("#FFB46A");k.color=[a[i]+(b[i]-a[i])*t for i in range(3)]
