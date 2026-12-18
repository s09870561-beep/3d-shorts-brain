"""Extra props and time curves for S02-S03 and S06-S12. Runs inside the bs_anim.py namespace after bs_set.py."""
CS_=.5     # card and hand are drawn at half size next to the stinger, so both fit the frame
def card_b(nt,b):
    t=N(nt,"ShaderNodeTexCoord");s=nt.nodes.new("ShaderNodeSeparateXYZ");nt.links.new(t.outputs["Object"],s.inputs[0]);x,y,z=s.outputs
    c=ramp(nt,math_(nt,"ADD",math_(nt,"MULTIPLY",x,1/42.),math_(nt,"MULTIPLY",z,.012)),[(0.,"#1E4FB8"),(.55,"#2F7BE0"),(1.,"#49B3EE")])
    box=lambda x0,x1,z0,z1:math_(nt,"MULTIPLY",math_(nt,"MULTIPLY",math_(nt,"GREATER_THAN",x,x0),math_(nt,"LESS_THAN",x,x1)),math_(nt,"MULTIPLY",math_(nt,"GREATER_THAN",z,z0),math_(nt,"LESS_THAN",z,z1)))
    c=mixc(nt,box(4,10,12,17),c,lin("#E8C15A"));c=mixc(nt,box(0,42,20,24),c,lin("#23324F"))
    for k in range(4): c=mixc(nt,box(4+9*k,11+9*k,6.5,8.6),c,lin("#DCE9FA"))
    nt.links.new(c,b.inputs["Base Color"])
def make_card():
    import bmesh
    W_,H_,r,n=42.,27.,1.6,8;P=[]
    for cx,cz,a0 in((W_-r,H_-r,0),(r,H_-r,90),(r,r,180),(W_-r,r,270)): P+=[(cx+r*math.cos(math.radians(a0+90*i/n)),cz+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    m=len(P);V=[(x,-.2,z) for x,z in P]+[(x,.2,z) for x,z in P];F=[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(i,i+m,(i+1)%m+m,(i+1)%m) for i in range(m)]
    o=obj("BS_Card",V,F,mat("card",card_b,**{"Roughness":.32,"Coat Weight":.6,"Coat Roughness":.1}),"03_Props",False);b=o.modifiers.new("B","BEVEL");b.width=.07;b.segments=3;b.limit_method="ANGLE";return o
def make_hand():
    M=mat("hand",arm_b,Roughness=.5,**sss(.25,.35));base=dict(middle=(52,62,38),ring=(62,70,42),pinky=(66,72,44));out=[]
    for nm,ix,th,off in(("o",(22,34,20),(0,16,12),(.010,.034,.004)),("c",(34,44,26),(0,24,20),(.002,.0125,.003))):
        o,tips=al["hand"](ROOT,M,dict(index=ix,thumb=th,**base),{},"BS_Hand_"+nm,thumb_off=off);V=co(o.data);p=(np.array(tips["index"])+np.array(tips["thumb"]))/2;out.append((o,(V-p)*1000*CS_))
    o=out[0][0];D.objects.remove(out[1][0],do_unlink=True)
    for c in list(o.users_collection): c.objects.unlink(o)
    coll("04_Characters").objects.link(o);setattr_f(o.data,"h",np.full(len(o.data.vertices),.55));G["hand"],G["Ho"],G["Hc"]=o,out[0][1],out[1][1]
def make_banana():
    def bb(nt,b):
        c=ramp(nt,at(nt,"t"),[(0.,"#5A3B16"),(.06,"#C9A02E"),(.13,"#FFD83A"),(.88,"#FFD83A"),(.95,"#B7A53A"),(1.,"#4A3414")]);nt.links.new(c,b.inputs["Base Color"]);nt.links.new(c,b.inputs["Emission Color"]);b.inputs["Emission Strength"].default_value=.35
        nt.links.new(sceneat(nt,"bs_ban"),b.inputs["Alpha"])
    m=mat("banana",bb,Roughness=.35,**{"Coat Weight":.4});m.surface_render_method="DITHERED";n,k=70,30;a=np.linspace(0,2*math.pi,k,endpoint=False);V=[];T=[]
    for t in np.linspace(0,1,n):
        th=math.radians(202+136*t);c=np.array([2.15*math.cos(th),0,2.15*math.sin(th)+1.5]);q=np.array([math.cos(th),0,math.sin(th)]);w=.50*(math.sin(math.pi*min(1,max(0,.04+.92*t)))**.42);w=min(w,.16+3.2*max(0,t-.07)) if t<.2 else w;w=max(.11,w)
        rr=w*(1+.055*np.cos(5*a));V.append(c+np.outer(rr*np.cos(a),q)+np.outer(rr*np.sin(a)*.92,(0,1,0)));T+=[t]*k
    V=np.vstack(V+[[V[0].mean(0)],[V[-1].mean(0)]]);F=ig["tubefaces"](n,k).tolist()+[(j,n*k,(j+1)%k) for j in range(k)]+[((n-1)*k+j,(n-1)*k+(j+1)%k,n*k+1) for j in range(k)]
    o=obj("BS_Banana",V,F,m,"03_Props");attr(o,"t",T+[0,1]);return o
def make_skirt():
    """more arm, outside the detailed skin; only seen when the bees fly round (S07)"""
    X=np.r_[-np.geomspace(140,25.4,40),np.linspace(-24,24,17),np.geomspace(25.4,140,40)];Y=np.r_[-np.geomspace(90,26.8,24),np.linspace(-25,42,20),np.geomspace(43.2,120,24)];nx,ny=len(X),len(Y);Xg,Yg=np.meshgrid(X,Y);Z=drop(Xg,Yg)-.12
    V=np.c_[Xg.ravel(),Yg.ravel(),Z.ravel()];F=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1) if not(abs(X[i])<25.3 and abs(X[i+1])<25.5 and -26.7<Y[j] and Y[j+1]<43.1)]
    return obj("BS_Skirt",V,F,G["MS"]["skin"],"01_Terrain")
def ringz(x,y): q=G["V_back"] if y>=0 else G["V_front"];return float(q[G["kdb" if y>=0 else "kdf"].find((x,y,0))[1],2])
def rings(name,specs,m):
    V=[];F=[]
    for x,y,R,r in specs:
        b=len(V);n=56
        for i in range(n):
            a=2*math.pi*i/n;px,py=x+R*math.cos(a),y+R*math.sin(a);z=ringz(px,py)+.03
            for j in range(6): t=2*math.pi*j/6;V.append((px+r*math.cos(t)*math.cos(a),py+r*math.cos(t)*math.sin(a),z+.6*r*math.sin(t)))
        F+=[(b+i*6+j,b+((i+1)%n)*6+j,b+((i+1)%n)*6+(j+1)%6,b+i*6+(j+1)%6) for i in range(n) for j in range(6)]
    return obj(name,V,F,m,"05_FX")
def mini():
    """one static copy of the torn-off stinger, for the side by side test"""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();V=[];F=[];MI=[];ms=[]
    for o in [G["stylet"],G["bulb"],G["pool"],G["blL"],G["blR"],G["arm-1"],G["arm+1"],G["sac"],G["venom"],G["threads"],*G["gang"]]+[G[f"mu{s:+d}{k}"] for s in(-1,1) for k in range(3)]:
        e=o.evaluated_get(dg);me=e.to_mesh();M=G["root"].matrix_world.inverted()@o.matrix_world;b=len(V);V+=[tuple(M@v.co) for v in me.vertices];mt=o.data.materials[0]
        if mt not in ms: ms.append(mt)
        F+=[tuple(b+i for i in p.vertices) for p in me.polygons];MI+=[ms.index(mt)]*len(me.polygons);e.to_mesh_clear()
    o=obj("BS_Mini0",V,F,ms[0],"03_Props");[o.data.materials.append(m) for m in ms[1:]];o.data.polygons.foreach_set("material_index",MI);o2=D.objects.new("BS_Mini1",o.data);coll("03_Props").objects.link(o2);return [o,o2]
rs=random.Random(4);SP=[((i-3)*3.5+rs.uniform(-.35,.35)*(j!=3),(j-3)*3.4+rs.uniform(-.35,.35)*(j!=3)) for j in range(10) for i in range(7)];SO=sorted(range(70),key=lambda k:math.hypot(SP[k][0],SP[k][1]*.8)+rs.uniform(0,2.2)*(k!=24));SP=[SP[k] for k in SO]
POP=[749.]+[763+46*(k/69)**.85 for k in range(1,70)]
def build_extra():
    for s in("back","front"):
        q=G["V_"+s];kd=kdtree.KDTree(len(q));[kd.insert((v[0],v[1],0),i) for i,v in enumerate(q)];kd.balance();G["kd"+s[0]]=kd
    G["skirt"]=make_skirt();G["sun2"]=mx["light"]("Back","AREA",(10,75,60),(0,12,0),1.,"#FFE9D2",(60,60));G["sun2"].data.use_shadow=False;G["sun3"]=mx["light"]("Fwd","SUN",(3,-6,3),(0,0,0),1.,"#FFF1DF",.2);G["sun3"].data.use_shadow=False;G["card"]=make_card();make_hand();G["ban"]=make_banana();G["mini"]=mini();pen=mat("pen",None,**{"Base Color":lin("#3B3FA8"),"Roughness":.7});G["pen"]=rings("BS_Pen",[(x,y,1.62,.07) for x,y in SP],pen)
    tg=mat("target",None,**{"Base Color":lin("#FF2A2A"),"Emission Color":lin("#FF2020"),"Emission Strength":2.2});G["tgt"]=[rings("BS_Target0",[(0,0,3.2,.42)],tg),rings("BS_Target1",[(0,0,6.0,.42)],tg)]
    pm=al["puff_mat"](mx,"BS_puff","#FFE56A",1.15);G["puffs"]=al["cards"](mx,"BS_Puff",64,pm,"05_FX");G["pr"]=[(rs.uniform(0,6.28),rs.random(),rs.uniform(.7,1.25),rs.uniform(-1,1)) for _ in range(64)]
    G["inf0"]={};G["wi"]={}
    for k in("back","front"):
        a=np.empty(len(G[k].data.vertices),np.float32);G[k].data.attributes["inf"].data.foreach_get("value",a);G["inf0"][k]=a;setattr_f(G[k].data,"pale",0*a);V=G["V_"+k]
        G["wi"][k]={}
    SC["bs_ban"]=0.;G["wset"]=False
def near(k,x,y,R):
    key=(round(x,3),round(y,3),R);c=G["wi"][k]
    if key not in c: V=G["V_"+k];q=np.hypot(V[:,0]-x,V[:,1]-y);i=np.flatnonzero(q<R);c[key]=(i,q[i])
    return c[key]
def pop(f,t,n=7): u=(f-t)/n;return 0. if u<=0 else 1.+(.28*math.exp(-u*3.2)*math.sin(u*6.)-math.exp(-u*5.))
def weals(f):
    """(x,y,radius,height,red) of every bump on the skin"""
    W=[]
    if 739<=f<908.5:
        out=1-ss(833,842,f)
        for k,((x,y),t) in enumerate(zip(SP,POP)):
            p=pop(f,t)*out
            if p>.002 and not(f>=841 and y==0 and abs(abs(x)-3.5)<.01): W.append((x,y,1.25,.42*p,p))
        if f>=846: g=ease_out(847,866,f,2.2)*(1-ss(867,873,f));[W.append((x,0,1.35,.62*g,g)) for x in(-3.5,3.5)]
        if f>=880: W.append((-3.5,0,.85,.22*ease_out(881,889,f),.6*ease_out(881,889,f)));g=ss(880,905,f);W.append((3.5,0,1.2+1.3*g,1.15*g,g))
    if f>=1040: g=ease_out(1062,1076,f,2.2)*(1-ss(1082,1098,f));W.append((0,0,2.6,.75*g,.8*g))
    return [w for w in W if w[3]>.001]
wealshape=lambda q:np.clip(1-q**2,0,1)**1.5*(1-.25*np.exp(-(q/.35)**2))
# ---------- S11 pull-out, and S12 playing it backwards ----------
tmap=lambda f:f if f<981 else max(926.,980-(f-981)*54/15.)
LIFT=curve({926:(0.,),946:(0.,),953:(.12,),957:(.50,),962:(1.10,),966:(4.6,),972:(8.6,),980:(9.8,)})
HZ=curve({926:(30.,),931:(26.,),941:(2.4,),943:(1.72,),980:(1.72,)})
def drain_(f):
    if f<981: return float(drain(f))
    return .07+.93*ss(982,996,f) if f<999 else float(DR2(f))
DR2=curve({999:(1.,),1022:(.62,),1047:(.03,),1100:(.03,)})
# ---------- cameras after the cutaway: where it stands, where it looks, lens ----------
def key0(f): ax,az_,d,az,el,lens=CAM(f);a,e=math.radians(az),math.radians(el);return (ax+math.sin(a)*math.cos(e)*d,-math.cos(a)*math.cos(e)*d,az_+math.sin(e)*d,ax,0,az_,lens)
CAM2=curve({481:key0(481),492:(.1,-8.2,2.2,0,0,1.5,49),513:(1.1,-12.8,4.3,0,.2,4.3,50),540:(-.5,-12.4,4.7,0,.3,4.8,50),551:(-1.2,-2,11.5,0,40,17.5,36),562:(0,6,15,0,54,19,33),571:(5,14,19,0,54,19,32),581:(25,46,28,0,40,16,31),592:(6,74,32,0,8,5,34),616:(1,66,28,0,3,1.5,35),628:(-17,26,14,0,0,2,38),639:(-16,1,5.5,0,0,2.,42),652:(-5,-14.6,3.5,.9,0,2.5,45),700:(-3.8,-15.2,3.7,.5,0,2.7,45),738.9:(-3.2,-15.6,3.8,.3,0,2.8,45)})
CAM3=curve({739:(-3,-27,7.5,-3.6,0,4.4,41),758:(-2.6,-27,8.5,-3.2,0,4.,41),774:(-1.2,-28,18,-1.4,2,2.,41),811:(0,-29.5,46,0,4.6,0,42),831:(1.6,-26.5,42.5,.2,4.6,0,42),841:(0,-25.5,9.,0,0,1.9,44),871:(0,-25.5,9.,0,0,1.9,44),893:(0,-23.8,8.6,0,0,1.6,44),908.4:(0,-23.6,8.5,0,0,1.6,44)})
K1=key0(1)
CAM4=curve({908.5:(-3.6,-15.4,3.5,.8,0,2.5,47),943:(-2.2,-14.6,3.2,0,0,2.6,49),954:(-2.1,-14.4,3.2,0,0,2.6,50),962:(-2,-14.4,4.3,0,0,4.2,50),972:(-1.6,-14.6,9.4,0,0,9.8,50),980:(-1.5,-14.6,10.4,0,0,10.8,50),996:(-1.3,-13.4,3.1,0,0,1.75,51),1022:(-4.4,-11.4,3.3,0,0,1.65,52),1047:(2.6,-10.9,2.7,0,0,1.6,52),1066:(-.7,-11.6,2.9,0,0,1.6,51),1084:(-5.2,-16.5,4.2,-2.4,0,2.,42),1100:K1})
def cam2(f):
    C=CAM2(f) if f<739 else CAM3(f) if f<908.5 else CAM4(f);loc,aim=Vector(C[:3]),Vector(C[3:6]);v=loc-aim;d=v.length;jt=.0012*min(1,max(0,(1100-f)/14.));far=545<f<640
    rig(G["cam"],aim,d,math.degrees(math.atan2(v.x,-v.y)),math.degrees(math.asin(v.z/d)),C[6],0.,f,HITS,jit=jt,dof=(d-.2,max(2.,.42*d)) if not far else (d,30.))
# ---------- props ----------
def card_scrape(o,x,y0,z,lean,yaw=0.):
    s=math.sin(math.radians(lean));c=math.cos(math.radians(lean));M=Matrix(((0,-c,s,0),(1,0,0,0),(0,s,c,0),(0,0,0,1)));o.matrix_world=Matrix.Translation((x,y0,z))@Matrix.Rotation(math.radians(yaw),4,"Z")@M
CX1=curve({646:(75.,),652:(44.,),657:(24.,),666:(8.,),674:(1.9,),678:(1.5,),684:(4.6,),691:(2.6,),700:(-8.,),712:(-40.,)});CZ1=curve({646:(.1,),684:(.1,),689:(3.2,),693:(5.2,),712:(9.,)})
WA=903.5
def set_cardpose(f):
    o=G["card"];on=False;W=G.get("cardw")
    if W is None: W=G["cardw"]=o.copy();bpy.context.scene.collection.objects.link(W)      # the wipe has its own card, so the resting card is already there when it clears
    vis(W,False)
    for a,b,d in((734.5,743.5,1),(WA,913,-1)):      # the card sweeps past the lens and hides the change of place
        if a<=f<=b: u=(f-a)/(b-a);x=(5.5-53*u) if d>0 else (-47.5+53*u);W.matrix_world=G["cam"].matrix_world@Matrix.Translation((x,-12.,-5.))@Matrix.Rotation(math.radians(4*d),4,"Z")@Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)));vis(W,True)
    if 646<=f<712: on=True;card_scrape(o,float(CX1(f)),-4.2,float(CZ1(f)),34-10*ss(684,700,f),7*math.sin(f*.5)*ss(664,670,f)*(1-ss(690,696,f)))
    elif 834<=f<866: on=True;card_scrape(o,-19+15.2*ss(834,845,f)+3.2*ss(845,851,f),-2.6,.1+16*ease_in(848,862,f,2.),-34)
    elif 908.5<=f<946:
        on=True;t=max(0,f-929);card_scrape(o,5.2+1.35*t+.02*t*t-.5*ss(925,929,f),-4.2-.28*t,.1+.95*t,34)
        if t: p=o.matrix_world@Vector((21,0,13));o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(t*.24,4,Vector((.3,1,.2)).normalized())@Matrix.Translation(-p)@o.matrix_world
    vis(o,on)
def set_hand(P,open_,yaw=305.,tilt=0.,sc=.36/CS_):
    o=G["hand"];vis(o,P is not None)
    if P is None: return
    setco(o.data,G["Ho"]*open_+G["Hc"]*(1-open_));o.matrix_world=Matrix.Translation(P)@Matrix.Rotation(math.radians(tilt),4,"Y")@Matrix.Rotation(math.radians(yaw),4,"Z")@Matrix.Rotation(math.radians(-90),4,"X")@Matrix.Scale(sc,4)
HA=curve({697:(26.,),709:(5.6,),716:(4.4,),720:(5.0,),725:(4.3,),729:(5.0,),738:(18.,)})
def handpose(f):
    if 697<=f<739: return (0,-.1,float(HA(f))),.45+.45*ss(697,712,f)*(1-.75*(ss(713,717,f)-ss(718,721,f)+ss(722,725,f)-ss(726,729,f))),305.,3*math.sin(f*.5)
    if 739<=f<776: return tuple(Vector(BT(f))+Vector((-6.6,1.4,5.2))),-.42,305.,0.,1.
    if 834<=f<864: return (3.5+9*(1-ss(834,842,f)),-.1,2.1+20*(1-ease_out(833,842,f,2.4))+22*ease_in(846,863,f,1.8)),1-1.35*ss(841,845.5,f),305.,0.
    if 869<=f<896: return (-3.5-7*(1-ss(869,877,f)),-.1,2.1+20*(1-ease_out(868,877,f,2.4))+22*ease_in(880,895,f,1.8)),1-1.35*ss(876,879.5,f),305.,0.
    if f>=926:
        t=tmap(f)
        if t>927: return (0,-.1,float(HZ(t))+float(LIFT(t))),1-1.35*ss(939,944,t),305.,2*math.sin(t*.9)*ss(946,950,t)*(1-ss(962,966,t))
    return None,0.,0.,0.
BT=curve({739:(0.,0.,7.5),748:(0.,0.,.75),757:(0.,0.,.85),776:(-3.,4.,34.)})
def set_mini(f):
    for k,o in enumerate(G["mini"]):
        x=(-3.5,3.5)[k];on=831<=f<908.5 and not 862<f<867;vis(o,on)
        if not on: continue
        z=-.62;p=Vector((x,-.1,z));R=0.
        if f<867:
            p.z+=48*(1-ease_out(831,840,f,2.2))
            if f>846: t=f-846;p=p+(Vector((.10*t,1.3*t,.62*t)) if k==0 else Vector((0,0,22*ease_in(846,863,f,1.8))));R=.22*t if k==0 else 0.
        else:
            p.z+=14*(1-ease_out(867,874,f,2.6))
            if k==0 and f>880: p.z+=22*ease_in(880,895,f,1.8)
        o.matrix_world=Matrix.Translation(p)@Matrix.Rotation(R+.05,4,"Y")
BH=[((1,52,17),70,0.),((-11,61,25),130,1.7),((11,59,12.5),25,3.1)]
def set_bees(f):
    B=G["bees"];use=[False]*3;w=lambda k:math.sin(2*math.pi*(3.37*f+.31*k))
    if 70<=f<128:           # she is gone: small and far away in the sky
        t=f-70;use[0]=True;set_bee(B[0],(-.5-.16*t+.8*math.sin(t*.2),60+2.4*t,6.6+.24*t+.5*math.sin(t*.16)),100,curl=14,pitch=4,roll=10*math.sin(t*.14),flap=w(0),legs=1.,f=f,gape=20)
    if 526<=f<634:
        for k,(P,hz,ph) in enumerate(BH):
            use[k]=True;tr=ss(553+k,559+k,f);u=ease_in(572+2*k,634,f,1.9);P=Vector(P)+Vector((.9*math.sin(f*.11+ph),.6*math.cos(f*.09+ph),.8*math.sin(f*.17+ph)))*(1-u)+Vector((4*(k-1),0,34))*(1-ss(528+2*k,551+2*k,f));E=Vector((-2+3*k,15-2*k,9+2*k));Q=P+(E-P)*u
            if f>622: C=CAM2(f);R_=(Vector(C[3:6])-Vector(C[:3])).cross(Vector((0,0,1))).normalized();Q=Q-R_*24*ease_in(622,632,f,1.6)      # they veer out of the picture on the left instead of vanishing
            set_bee(B[k],Q,hz+(270-hz)*tr,curl=16,pitch=3-20*ss(572,582,f),roll=7*math.sin(f*.13+ph),flap=w(k),legs=1.,f=f+11*k,gape=8)
    if 739<=f<776: use[0]=True;q=BT(f);set_bee(B[0],(q[0],q[1],q[2]+1.1),163,curl=50,pitch=-4,flap=None,legs=.5+.5*math.sin(f*1.1)*(f>757),f=f*1.6,gape=14)
    if f>=1066:
        e=f-1099;u=ease_out(1066,1097,f,2.3);q=1-u;use[0]=True;set_bee(B[0],(13*q,-.04-5*q,2.57+13*q**1.6),163,curl=58-34*min(1,2*q),pitch=-6+8*min(1,2*q),flap=w(0) if f<1094 else None,legs=min(1,3*q),f=e,gape=14)
    for b,o in zip(B,use): vis(b["mesh"],o)
def set_scent(f):
    cam=G["cam"];on=484<f<566
    for k,(o,(ph,q,sz,sw)) in enumerate(zip(G["puffs"],G["pr"])):
        if not on: vis(o,False);continue
        t=f-(484+k*.42);a=0.
        if t>0:
            u=t/30.;z=3.4+5.2*(1-math.exp(-u*1.1));P=Vector((.25+.75*u*math.sin(ph+f*.07)*.9,.2+.3*math.cos(ph+f*.06),z));th=math.radians(202+136*(k+.5)/64);R=2.15+.20*sw;T=Vector((R*math.cos(th),.3+.2*sw,5.6+1.5+R*math.sin(th)));w=ss(511,521,f);P=P.lerp(T,w);b=max(0,f-540);P+=Vector((.05*b*sw,.16*b+.03*b*b,.22*b+.10*b*q));a=ss(0,8,t)*(.42-.16*w)*(1-ss(548,564,f));sz=sz*(.75+.5*min(1,u))*(1-.30*w)*(1+.05*b)
        al["set_card"](o,cam,P if t>0 else Vector((0,0,0)),sz,a,ph+f*.01,ph*3)
    g=ss(515,522,f)*(1-ss(540,547,f));SC["bs_ban"]=.92*g;vis(G["ban"],g>.01);s=.82+.18*pop(f,515,8) if f<540 else 1+.03*(f-540);G["ban"].matrix_world=Matrix.Translation((0,.3,5.6+.1*math.sin(f*.2)))@Matrix.Rotation(.10*math.sin(f*.15),4,"Y")@Matrix.Scale(s,4)
