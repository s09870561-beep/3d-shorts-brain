# cutaway inside the visible dragon: window in the chest + one clear machine (two fuels, one flap, one chamber)
from mathutils.bvhtree import BVHTree
exec(open(ROOT+"dragon/scripts/m_macro.py").read().split("n=NT(\"Talon\")")[0])      # tube()
def coll(n):
    c=D.collections.get(n)
    if not c: c=D.collections.new(n); sc.collection.children.link(c)
    return c
def link(o,c): coll(c).objects.link(o); return o
CN="05_Chest"; coll(CN)
for o in list(coll(CN).objects): D.objects.remove(o)
IN_=V((0,.86,.51)).normalized(); U=V((0,-IN_.z,IN_.y)); THB=1.95; C0=V(CHC)      # up along the chest, into the body, window centre
WA,WB,WP,WK=.40,.66,2.5,.10
def aw(u): return WA*(1+WK*u/WB)
SLW,SLC,SLH,SMK=.150,.58,.50,5.
def inside(x,u):
    e=(abs(x)/aw(u))**WP+(abs(u)/WB)**WP; q=(abs(x)/SLW)**4+(abs(u-SLC)/SLH)**4; e,q=min(e,12),min(q,12); return -math.log(exp(-SMK*e)+exp(-SMK*q))/SMK
def contour(th):
    c,s=cos(th),sin(th); lo,hi=0.,2.
    for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if inside(m*c,m*s)<1 else(lo,m)
    return lo*c,lo*s
# skin surface depth along the outline (n = distance out of the body from the window centre)
sv=[];sf=[]
dg=bpy.context.evaluated_depsgraph_get()
for k in("WY_Body","WY_head","WY_Membres"):
    e=W_[k].evaluated_get(dg); m=e.to_mesh(); b0=len(sv); sv+=[e.matrix_world@v.co for v in m.vertices]; sf+=[tuple(b0+i for i in p.vertices) for p in m.polygons]; e.to_mesh_clear()
BV_=BVHTree.FromPolygons(sv,sf); del sv,sf
def depth(x,u):
    p=C0+V((1,0,0))*x+U*u-IN_*.62; h=BV_.ray_cast(p,IN_,3.); return .62-h[3] if h[0] is not None else None
NTH=340; DN=[contour(2*pi*i/5000) for i in range(5001)]; AL=np.concatenate([[0],np.cumsum([math.dist(a,b) for a,b in zip(DN,DN[1:])])]); CT=[(float(np.interp(q,AL,[c[0] for c in DN])),float(np.interp(q,AL,[c[1] for c in DN]))) for q in np.linspace(0,AL[-1],NTH,endpoint=False)]; TH=[math.atan2(u,x) for x,u in CT]; nr=[depth(x*1.005,u*1.005) for x,u in CT]; print("rim depth",[None if v is None else round(v,2) for v in nr[::12]]); ok=[v for v in nr if v is not None]; nr=np.array([v if v is not None else np.median(ok) for v in nr]); 
nm_=np.array([np.median([nr[(i+j)%NTH] for j in range(-9,10)]) for i in range(NTH)]); k_=np.exp(-np.arange(-8,9)**2/18.); k_/=k_.sum(); ns=np.array([sum(nm_[(i+j)%NTH]*k_[j+8] for j in range(-8,9)) for i in range(NTH)]); print('midline depth by u',[(round(q,1),None if depth(.10,q) is None else round(depth(.10,q),2)) for q in np.arange(-.8,1.3,.1)]); print("centre depth",depth(.12,0),depth(.12,.4),depth(.12,-.4))
FRONT=max(v for v in(depth(.12,0),depth(-.12,0),depth(.12,.2)) if v is not None)
# ---- wound edge + cavity, one loft, coloured by depth
LAY=[(-.012,1.030,0.),(.006,1.012,.06),(.022,.992,.16),(.045,.978,.30),(.075,.968,.44),(.105,.962,.56),(.16,.985,.66),(.28,1.02,.74),(.42,1.0,.82),(.54,.90,.88),(.62,.70,.92),(.655,.42,.96),(.665,.18,1.),(.667,.02,1.)]
vs=[];dp=[]
for j,(d,s,a) in enumerate(LAY):
    f=ss(j,7,11)
    for i in range(NTH):
        x,u=CT[i]; w=.010*NZ.fractal(V((cos(TH[i])*3,sin(TH[i])*3,j*.6)),1.,2.,3); n_=min(ns[i],FRONT+.02)*(1-f)+FRONT*f-d*(1 if j<7 else 1); vs.append(C0+V((1,0,0))*(x*(s+w))+U*(u*(s+w))-IN_*(n_+w)); dp.append(a)
fs=[(j*NTH+i,j*NTH+(i+1)%NTH,(j+1)*NTH+(i+1)%NTH,(j+1)*NTH+i) for j in range(len(LAY)-1) for i in range(NTH)]
n=NT("V2_Wound"); P_=n.n("ShaderNodeNewGeometry").outputs["Position"]; t=n.noise(P_,14,4); f_=n.noise(P_,60,3); fib=n.noise(n.vf("MULTIPLY",P_,(9.,60.,60.)),1.,3); dd=n.f("ADD",n.attr("wdepth"),n.f("MULTIPLY",n.f("SUBTRACT",t,.5),.07)); c=n.ramp(dd,[(.0,(.020,.016,.015)),(.09,(.040,.022,.018)),(.13,(.50,.30,.22)),(.27,(.66,.42,.30)),(.33,(.42,.075,.055)),(.52,(.30,.035,.030)),(.62,(.20,.025,.022)),(.80,(.085,.012,.013)),(1.,(.035,.007,.009))]); c=n.mix(n.f("MULTIPLY",n.mr(fib,.35,.65),n.mr(dd,.3,.4,0,.45)),c,(.11,.012,.013)); WM=n.fin(n.bsdf(col=c,rough=n.mr(f_,.3,.7,.22,.50),coat=.5,coatr=.12,nrm=n.bump(n.f("ADD",t,n.f("MULTIPLY",f_,.35)),.6,.012),ec=(1,.16,.02),es=n.f("MULTIPLY",n.mr(dd,.6,1.),n.prop("cav_glow"))))
o=mesh("CH_Wound",vs,fs,WM,CN); a=o.data.attributes.new("wdepth","FLOAT","POINT"); a.data.foreach_set("value",np.array(dp,np.float32))
# ---- machine root: local units as in the old inside set, 1 unit = ISC metres, local y=0 is the cut plane
ISC=.135; FRONT=max(v for v in(depth(.12,0),depth(-.12,0),depth(.12,.2)) if v is not None); print('front',FRONT); IR=D.objects.new("CHEST_ROOT",None); link(IR,CN); R3=M((V((1,0,0)),IN_,U)).transposed(); IR.matrix_world=M.Translation(C0+U*(-.02)-IN_*(FRONT-.07))@R3.to_4x4()@M.Scale(ISC,4)
def ob(o,par=None): o.parent=par or IR; return o
def prof(z,tab):
    for (z0,r0),(z1,r1) in zip(tab,tab[1:]):
        if z0<=z<=z1: t=(z-z0)/(z1-z0); t=t*t*(3-2*t); return r0+(r1-r0)*t
    return tab[0][1] if z<tab[0][0] else tab[-1][1]
src=open(ROOT+"dragon/scripts/m_inner.py").read(); s0=src.index("def half("); s1_=src.index("def flesh("); exec(src[s0:s1_].replace('cgroup="05_Inner"','cgroup=CN'))
s0=src.index("def flesh("); s1_=src.index("MUS=flesh("); exec(src[s0:s1_]); s0=src.index("def membr("); s1_=src.index("LW=liquid("); exec(src[s0:s1_])
MUS2=flesh("V2_Muscle",(.085,.013,.013),(.27,.060,.048),stri=1,scale=2.2); CUT2=flesh("V2_CutEdge",(.46,.19,.14),(.70,.38,.29),.40,5.,.4,blood=.10); GUL2=flesh("V2_Throat",(.15,.028,.026),(.40,.12,.095),scale=2.6); VAL2=flesh("V2_Valve",(.50,.17,.15),(.74,.36,.30),.24,3.2,.8,blood=.25); [setattr(x.inputs["Strength"],"default_value",.28) for m_ in(VAL2,CUT2) for x in m_.node_tree.nodes if x.type=="BUMP"]
n=NT("V2_Bone"); P_=n.tc("Object"); t=n.noise(P_,2.4,4); f_=n.noise(P_,18,3); px_,py_,pz_=n.sep(P_)[0:3]; pore=n.rgb(n.img(AST+"tex/bone_pores.png",n.vf("SCALE",n.comb(px_,pz_,0.),sc=.42),True))[0]; cs=n.attr("cutf"); c=n.ramp(t,[(.25,(.42,.32,.21)),(.75,(.74,.62,.46))]); c=n.mix(n.f("MULTIPLY",n.f("MULTIPLY",pore,.88),cs),c,(.17,.045,.030)); hot_=n.f("MULTIPLY",n.f("MINIMUM",n.f("MULTIPLY",n.prop("cham_hot"),1.1),.86),n.f("SUBTRACT",1.,n.f("MULTIPLY",cs,.7))); c=n.mix(hot_,c,(.070,.016,.009)); sct=n.mr(n.sep(P_)[2],.3,2.4,1.,.55); BON2=n.fin(n.bsdf(col=c,rough=n.mr(f_,.3,.7,.40,.70),nrm=n.bump(n.f("ADD",n.f("MULTIPLY",t,.7),n.f("ADD",n.f("MULTIPLY",f_,.35),n.f("MULTIPLY",n.f("MULTIPLY",pore,cs),-.55))),.6,.06),ec=(1,.085,.004),es=n.f("MULTIPLY",n.f("MULTIPLY",n.prop("cham_hot"),n.mr(n.noise(P_,1.3,5,.65),.36,.66,.25,1.7)),n.f("SUBTRACT",1.,cs))))
def half2(nm,inner,thick,mats,z0,z1,**k):
    o=half(nm,inner,thick,mats,z0,z1,**k); a=o.data.attributes.new("cutf","FLOAT","CORNER"); v=np.zeros(len(o.data.loops),np.float32)
    for p in o.data.polygons:
        if p.material_index==1:
            for l in p.loop_indices: v[l]=1
        pass
    a.data.foreach_set("value",v); return o
# chamber, throat
CH=[(.40,1.02),(.75,1.28),(1.5,1.62),(2.35,1.72),(3.2,1.45),(3.9,.98),(4.4,.74)]; rnd_=lambda x:math.sqrt(max(0.,1-(1-min(1.,max(0.,x)))**2)); half2("CH_Chamber",CH,lambda z:(.36+.07*sin(z*2.2))*(.24+.76*rnd_((z-.30)/.75)),(BON2,BON2,BON2),.30,4.45,K=110,S=80,nz=.05,nf=2.4)
THY=lambda z:THB*ss(z,4.2,6.4)
TT=[(4.1,.72),(4.9,.60),(9,.58)]; half2("CH_Throat",TT,.20,(GUL2,CUT2,MUS2),4.25,8.6,K=90,S=44,nz=.04,nf=2.,center=lambda z:(0.,THY(z)))
# two separate fuel pipes, side by side, each with its own port; a thick wall between them
PX,PR=.54,.335
for s in(-1,1): half2(f"CH_Port{s}",[(-1.05,.315),(-.4,.32),(.2,PR),(.46,PR+.06)],lambda z:.205,(VAL2,CUT2,VAL2),-1.02,.46,K=60,S=44,nz=.018,nf=2.,center=lambda z,s=s:(s*PX,-.016 if s<0 else -.021),seed=s*3)
ob(tube("CH_Collar",[(1.10*cos(a),1.10*sin(a)+.030,.20) for a in[pi*j/40 for j in range(41)]],lambda t:.15,CUT2,CN,24))
def liq(name,ca,cb,em,lv):
    n=NT(name); P0_=n.tc("Object"); P_=n.vf("SUBTRACT",P0_,n.comb(0.,0.,n.prop("flow"))); t=n.noise(P_,2.0,3,dist=1.4); b_=n.vor(P_,9,"F1"); c=n.ramp(t,[(.3,ca),(.7,cb)]); c=n.mix(n.mr(b_,.10,.05,0,.6),c,tuple(min(.85,x*1.5+.12) for x in cb)); sh=n.bsdf(col=c,rough=.06,coat=1.,coatr=.02,ec=c,es=em,nrm=n.bump(t,.25,.06)); x_,y_,z_=n.sep(P0_)[0:3]; m=n.fin(n.mixs(n.f("LESS_THAN",n.f("ADD",z_,n.f("MULTIPLY",n.f("SINE",n.f("ADD",n.f("MULTIPLY",x_,7.),n.f("MULTIPLY",n.prop("flow"),9.))),.035)),n.prop(lv)),n.transp(),sh)); m.surface_render_method="DITHERED"; return m
LQ={-1:liq("V2_FuelWhite",(.55,.54,.50),(.80,.79,.75),.30,"lvl_w"),1:liq("V2_FuelCyan",(.004,.20,.32),(.02,.52,.66),.85,"lvl_c")}
def loft(nm,cx,z0,z1,rad,mat,S=28,K=24):
    vs=[];fs=[]
    for k in range(K+1):
        z=z0+(z1-z0)*k/K
        for i in range(S+1): a=pi*i/S; vs.append((cx+rad*cos(a),.015+rad*sin(a),z+(.03*sin(a*2+cx*5)+.035*cos(a*1.+cx) if k==K else 0)))
        for i in range(1,9): vs.append((cx-rad+2*rad*i/9,.015,z+(.02*sin(i*1.7+cx) if k==K else 0)))
    R_=S+9
    for k in range(K):
        for i in range(R_): a=k*R_+i; b=k*R_+(i+1)%R_; fs.append((a,b,b+R_,a+R_))
    fs.append(tuple(range(K*R_,K*R_+R_))); return ob(mesh(nm,vs,fs,mat,CN))
SX,SZ,SH,SR=1.40,-3.62,2.5,1.12; MT=membr("V2_Sac",(.60,.36,.31),.16)
for s in(-1,1):
    loft(f"CH_Liq{s}",s*PX,-1.02,.27,.318,LQ[s])
    P0,P1,P2,P3_=V((s*(SX-.12),.60,SZ+SH*.5-.30)),V((s*(SX-.05),.50,SZ+SH*.5+.75)),V((s*PX,.16,-1.95)),V((s*PX,.10,-.98)); pts=[((1-t)**3*P0+3*(1-t)**2*t*P1+3*(1-t)*t*t*P2+t**3*P3_) for t in[k/40 for k in range(41)]]; ob(tube(f"CH_Tube{s}",pts,lambda t:.40+.04*t,MT,CN,24)); ob(tube(f"CH_Flow{s}",pts,lambda t:.31,LQ[s],CN,20))
    ob(tube(f"CH_Ring{s}",[(s*PX+.42*cos(a),.42*sin(a)+.04,-1.02) for a in[2*pi*j/40 for j in range(41)]],lambda t:.09,CUT2,CN,12))
    K_,S_=44,52; pr=lambda t:SR*(sin(pi*min(1,max(0,t))**.74))**.62*(1-.22*t)+.02
    for nm,kx,mt,top in(("Sac",1.,MT,1.),("Fuel",.93,LQ[s],.80)):
        vs=[];fs=[]
        for k in range(K_+1):
            t=k/K_*top; z=SZ-SH/2+SH*t
            for i in range(S_): a=2*pi*i/S_; r_=pr(t)*kx*(1+.10*NZ.fractal(V((cos(a)*1.3+s*5,sin(a)*1.3,z*.5)),1.,2.,3)+.018*sin(9*a+z*.6)*sin(pi*t)); vs.append((s*(SX-.12*t*t)+r_*cos(a),.75+r_*sin(a)*.75,z+(0 if k<K_ or top==1 else .03*sin(a*2))))
        for k in range(K_):
            for i in range(S_): a=k*S_+i; b=k*S_+(i+1)%S_; fs.append((a,b,b+S_,a+S_))
        fs.append(tuple(range(K_*S_,K_*S_+S_))); ob(mesh(f"CH_{nm}{s}",vs,fs,mt,CN))
# ---- the flap: one soft leaf ON THE CHAMBER SIDE, hinged left. The blast presses it down onto both ports
n=NT("V2_Flap"); P_=n.tc("Object"); t=n.noise(P_,6,4); vn=n.f("ABSOLUTE",n.f("SUBTRACT",n.noise(P_,2.1,3,dist=1.3),.5)); vein=n.mr(vn,.035,.008,smooth=True); hot=n.prop("flap_hot"); c=n.mix(n.f("MULTIPLY",vein,.8),n.ramp(t,[(.3,(.30,.016,.020)),(.7,(.52,.045,.042))]),(.14,.006,.010)); FLM2=n.fin(n.bsdf(col=c,rough=.30,coat=.7,coatr=.20,nrm=n.bump(n.f("ADD",t,n.f("MULTIPLY",vein,.5)),.5,.03),ec=n.mix(vein,(1,.10,.01),(.8,.02,.01)),es=n.f("MULTIPLY",n.f("MULTIPLY",hot,.45),n.mr(n.attr("topf"),0,1,.35,1.))))
BLK_=D.collections.get("LL_noflap") or D.collections.new("LL_noflap")      # the leaf throws no hard shadow from the light inside the fire
def flap(shut=1.,press=1.):
    NX,NY=110,30; L=2.36; vs=[];tp_=[]; cl=[]; a0=R(72)*(1-shut); bend=R(30)*(1-shut); st=16
    for i in range(NX+1):
        u=1-(1-i/NX)**1.5; q_=L*u; x=z=0.
        for j in range(st): a=a0-bend*(j+.5)/st*u; x+=cos(a)*q_/st; z+=sin(a)*q_/st
        cl.append((u,x,z))
    for q in(0,1):
        for i,(u,x,z) in enumerate(cl):
            p0,p1=cl[max(0,i-1)],cl[min(NX,i+1)]; tl=math.hypot(p1[1]-p0[1],p1[2]-p0[2]); tx,tz=(p1[1]-p0[1])/tl,(p1[2]-p0[2])/tl; X=-1.16+x; tipr=rnd_((1-u)*L/.16)
            for j in range(NY+1):
                y=(j/NY)**1.7*math.sqrt(max(.0004,1.17**2-(-1.16+L*u)**2))*.97; v=y/1.17; dm=-.17*press*sum(exp(-(((X-c_)/.27)**2+(y/.30)**2)**1.3) for c_ in(-PX,PX))*shut; th=.25*(1-.42*u)*(1-.35*v); ro=tipr*(.03+.97*rnd_(y/.11)); w_=th*(.5+.5*ro*(1 if q else -1)); edge=.05*(2*u-1)**6; vs.append((X-tz*w_,y+.0,.50+z+dm+edge+tx*w_)); tp_.append(q)
    N_=(NX+1)*(NY+1); fs=[]; g=lambda q,i,j:q*N_+i*(NY+1)+j
    for i in range(NX):
        for j in range(NY): fs.append((g(1,i,j),g(1,i+1,j),g(1,i+1,j+1),g(1,i,j+1))); fs.append((g(0,i,j),g(0,i,j+1),g(0,i+1,j+1),g(0,i+1,j)))
        for j in(0,NY): f=(g(0,i,j),g(0,i+1,j),g(1,i+1,j),g(1,i,j)); fs.append(f if j==0 else f[::-1])
    for j in range(NY):
        for i in(0,NX): f=(g(0,i,j),g(1,i,j),g(1,i,j+1),g(0,i,j+1)); fs.append(f if i==0 else f[::-1])
    o=ob(mesh("CH_Flap",vs,fs,FLM2,CN)); BLK_.objects.link(o); BLK_.collection_objects[list(BLK_.objects).index(o)].light_linking.link_state="EXCLUDE"; a=o.data.attributes.new("topf","FLOAT","POINT"); a.data.foreach_set("value",np.array(tp_,np.float32)); return o
FLP=flap(1.,1.); ob(tube("CH_Hinge",[(-1.17,-.030+.55*k/12,.555) for k in range(13)],lambda t:.105*(1-.3*t),FLM2,CN,24))
# ---- fire: a real volume that fills chamber and throat, pressed flat on the flap
n=NT("V2_Fire"); P_=n.tc("Object"); x,y,z=n.sep(P_)[0:3]; T=n.prop("v2t"); wp=n.vf("ADD",P_,n.vf("SCALE",n.vf("SUBTRACT",n.noise(n.vf("ADD",P_,n.comb(0.,0.,T)),.9,3,out="Color"),(.5,.5,.5)),sc=1.7)); r1=n.noise(wp,1.5,5,.62); rid=n.f("SUBTRACT",1.,n.f("MULTIPLY",n.f("ABSOLUTE",n.f("SUBTRACT",n.noise(wp,1.15,4,.6),.5)),5.))
rad=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",x,x),n.f("MULTIPLY",y,y))); zr=n.f("DIVIDE",n.f("SUBTRACT",z,2.2),2.0); egg=n.f("SQRT",n.f("ADD",n.f("POWER",n.f("DIVIDE",rad,1.62),2.),n.f("MULTIPLY",zr,zr))); body=n.f("MULTIPLY",n.mr(egg,1.02,.82,smooth=True),n.mr(z,.62,.72)); thr_=n.f("MULTIPLY",n.mr(n.f("SQRT",n.f("ADD",n.f("MULTIPLY",x,x),n.f("POWER",n.f("SUBTRACT",y,n.mr(z,4.2,6.4,0.,THB,True)),2.))),.60,.34,smooth=True),n.f("MULTIPLY",n.mr(z,3.6,4.2),n.mr(z,8.6,7.6))); msk=n.f("MAXIMUM",body,thr_)
tm=n.f("MULTIPLY",msk,n.f("ADD",n.f("MULTIPLY",n.mr(r1,.36,.68),.75),n.f("MULTIPLY",n.mr(rid,.25,1.),.55))); core=n.mr(egg,.9,.1,0,.28); tm=n.f("ADD",tm,n.f("MULTIPLY",msk,core)); flr=n.f("MULTIPLY",body,n.mr(z,1.15,.66,0,.45,True)); tm=n.f("ADD",n.f("ADD",tm,flr),n.f("MULTIPLY",msk,.30))
em=n.ramp(n.f("MULTIPLY",tm,.72),[(.10,(.30,.004,0)),(.26,(1,.020,.0)),(.46,(1,.058,.001)),(.70,(1,.135,.004)),(.90,(1,.30,.018)),(1.,(1,.56,.09))]); st_=n.f("MULTIPLY",n.f("ADD",.04,n.f("POWER",n.f("MAXIMUM",tm,0.),2.4)),n.f("MULTIPLY",n.prop("fire_gain"),.75)); sca=n.n("ShaderNodeVolumePrincipled"); n.put(sca.inputs["Color"],(.05,.03,.025)); n.put(sca.inputs["Density"],n.f("MULTIPLY",msk,n.mr(tm,.9,.2,38.,75.))); n.put(sca.inputs["Emission Color"],em); n.put(sca.inputs["Emission Strength"],st_)
FM=n.fin(vol=sca.outputs[0]); bb=[(a,b,c) for a in(-1.72,1.72) for b in(-.02,3.4) for c in(.5,8.6)]; FB=ob(mesh("CH_Fire",bb,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],FM,CN,False))
# ---- ribs on the cavity wall, vessels
def rimn(u,s):
    i=min(range(NTH),key=lambda i:(CT[i][1]-u)**2+(0 if CT[i][0]*s>0 else 9)); return ns[i],CT[i][0]
for k,u in enumerate(np.arange(-.30,.52,.205)):
    (n1,x1),(n2,x2)=rimn(u,-1),rimn(u,1); pts=[]
    for j in range(161): t=j/160; x=x1+(x2-x1)*(.03+.94*t); e_=(n1+(n2-n1)*t)-.075; b_=1-abs(2*t-1)**2.4; pts.append(C0+V((1,0,0))*x+U*(u-.05*b_)-IN_*(e_+(min(e_,FRONT)-.50-e_)*b_))
    tube(f"CH_Rib{k}",pts,lambda t:.030*(1+.12*abs(2*t-1))*(.15+.85*rnd_(min(t,1-t)/.030)),BON2,CN,32,lambda t:(.75,1.25))
vn_=lambda t:abs(sin(t*pi*15))**.6; tube("CH_Spine",[C0+U*(-.66+1.70*k/220)-IN_*(FRONT-.585-.03*sin(k/220*pi)) for k in range(221)],lambda t:.040+.026*vn_(t),BON2,CN,28,lambda t:(1.35,.95))
for k in range(15):
    for s in(-1,1): u=-.66+1.70*(k+.5)/15; c_=C0+U*u-IN_*(FRONT-.575); tube(f"CH_SpineW{k}_{s}",[c_+V((s*(.02+.085*q),0,0))-U*(.018*q)-IN_*(-.02*q) for q in[i_/14 for i_ in range(15)]],lambda t:.021*(1-.45*t)*(.1+.9*rnd_((1-t)/.22)),BON2,CN,20)
r_=random.Random(4); VES=flesh("V2_Vessel",(.22,.01,.015),(.42,.04,.04),.2,4.,.8)
for k in range(10):
    s=1 if k%2 else -1; u0=r_.uniform(-.42,.30); q=r_.uniform(.10,.34); f1_,f2_=r_.uniform(3,6),r_.uniform(0,6); pts=[C0+V((1,0,0))*(s*(.36-.26*t+.018*sin(t*f1_*1.4+f2_)))+U*(u0+q*t+.030*sin(t*f1_+f2_))-IN_*(FRONT-.30-.26*t) for t in[j/50 for j in range(51)]]; tube(f"CH_Ves{k}",pts,lambda t:.0095*(1-.65*t),VES,CN,12)
# ---- lights that belong to the cutaway
def lampc(nm,loc,e,col_,size,typ="POINT",shadow=True):
    l=D.lights.new(nm,typ); l.energy=e; l.color=col_; l.shadow_soft_size=size; l.use_shadow=shadow; o=link(D.objects.new(nm,l),CN); return ob(o),setattr(o,"location",loc)
lampc("CHL_fire",(0,.55,2.2),4.5,(1,.40,.10),.10); D.objects["CHL_fire"].light_linking.blocker_collection=BLK_; lampc("CHL_fuel",(1.4,-1.5,-3.6),1.6,(.25,.80,1),.15,shadow=False)
bpy.context.view_layer.update(); print("CHEST built")
# ---- cut the skin with the same outline
def cutskin(m):
    if m.get("cut"): return
    m["cut"]=1; n=NT.__new__(NT); n.m=m; n.t=m.node_tree; o_=next(x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL"); s_=o_.inputs[0].links[0].from_socket; P_=n.vf("SUBTRACT",n.attr("wrest","Vector"),tuple(C0)); op=n.f("MAXIMUM",n.prop("wy_open"),.001); x=n.f("DIVIDE",n.sep(P_)[0],op); u=n.f("DIVIDE",n.vf("DOT_PRODUCT",P_,tuple(U)),op); d=n.vf("DOT_PRODUCT",P_,tuple(-IN_)); a=n.f("MULTIPLY",WA,n.f("ADD",1.,n.f("MULTIPLY",u,WK/WB))); pw=lambda v,e:n.f("POWER",n.f("ABSOLUTE",v),e)
    f1=n.f("MINIMUM",12.,n.f("ADD",pw(n.f("DIVIDE",x,a),WP),pw(n.f("DIVIDE",u,WB),WP))); f2=n.f("MINIMUM",12.,n.f("ADD",pw(n.f("DIVIDE",x,SLW),4.),pw(n.f("DIVIDE",n.f("SUBTRACT",u,SLC),SLH),4.))); f=n.f("DIVIDE",n.f("LOGARITHM",n.f("ADD",n.f("EXPONENT",n.f("MULTIPLY",f1,-SMK)),n.f("EXPONENT",n.f("MULTIPLY",f2,-SMK))),math.e),-SMK)
    g=n.f("MULTIPLY",n.f("LESS_THAN",f,1.),n.f("MULTIPLY",n.f("GREATER_THAN",d,-.80),n.f("LESS_THAN",d,.62))); n.t.links.new(n.mixs(g,s_,n.transp()),o_.inputs[0]); m.surface_render_method="DITHERED"
for k in("WY_Body","WY_head","WY_Membres"): cutskin(W_[k].data.materials[0])
