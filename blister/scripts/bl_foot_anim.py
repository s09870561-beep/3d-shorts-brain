"""Foot shots of the blister reel: f1-262 and f635-1098. pose(f) is a pure function of the frame."""
import os
_h=os.path.dirname(os.path.abspath(__file__));exec(compile(open(os.path.join(_h,"bl_foot.py"),encoding="utf8").read(),"bl_foot.py","exec"),globals())
X=-13.2                                  # the other foot of the same person
def fit_shoe(Q,me):
    """v3: make the shoe a real fit (root-local cm). Size: 28.2 cm outer for the 25 cm foot, centred on the foot's own axis.
    Then conform: no foot point may poke out of the upper, and the collar/tongue are pulled in to hug the ankle (lining 0.12 cm, outer 0.45 cm off the skin)."""
    fo=G["foot"];Pf=co(fo.data);bvF=BVHTree.FromPolygons([tuple(v) for v in Pf],[tuple(p.vertices) for p in fo.data.polygons])
    mid=lambda A,y0,y1,z0,z1:(lambda a:(a[:,0].min()+a[:,0].max())/2)(A[(A[:,1]>y0)&(A[:,1]<y1)&(A[:,2]>z0)&(A[:,2]<z1)])
    s=28.2/(Q[:,1].max()-Q[:,1].min());Q=Q*s;Q[:,2]-=Q[:,2].min()+3.6*s;Q[:,1]+=Pf[Pf[:,2]<8][:,1].max()+1.4-Q[:,1].max()
    fh,ff=mid(Pf,-6,-1,.5,4),mid(Pf,-19,-14,.5,4);sh,sf=mid(Q,-6,-1,.5,4),mid(Q,-21,-16,.5,4)
    a=-math.atan2((ff-fh)-(sf-sh),14.);c,s_=math.cos(a),math.sin(a);y0=-3.5;x,y=Q[:,0]-sh,Q[:,1]-y0;Q[:,0]=c*x+s_*y+fh;Q[:,1]=-s_*x+c*y+y0
    setco(me,Q);me.update();N_=np.empty(len(Q)*3,np.float32);me.vertices.foreach_get("normal",N_);N_=N_.reshape(-1,3)
    E=np.empty(len(me.edges)*2,np.int64);me.edges.foreach_get("vertices",E);E=E.reshape(-1,2);deg=np.bincount(E.ravel(),minlength=len(Q)).astype(float)[:,None]
    def nb(V): A=np.zeros_like(V);np.add.at(A,E[:,0],V[E[:,1]]);np.add.at(A,E[:,1],V[E[:,0]]);return A/np.maximum(deg,1)
    k=np.clip((7.5-Q[:,2])/3.5,.12,1.);up=Q[:,2]>.8
    for rnd in range(4):
        R=[bvF.find_nearest(Vector(v)) for v in Q];q=np.array([r[0][:] for r in R]);n=np.array([r[1][:] for r in R]);sd=((Q-q)*n).sum(1)
        T=np.where((N_*n).sum(1)<-.3,.12,.45)
        tgt=np.maximum(T,T+(sd-T)*k) if rnd==0 else np.maximum(sd,T)
        Dd=np.where(up[:,None],n*(tgt-sd)[:,None],0.)
        for _ in range(12 if rnd==0 else 4): Dd=.5*Dd+.5*nb(Dd);Dd[~up]=0.
        Q=Q+Dd
    R=[bvF.find_nearest(Vector(v)) for v in Q];sd=np.array([((Vector(v)-r[0]).dot(r[1])) for v,r in zip(Q,R)])
    print("SHOEFIT scale",round(s,3),"rot deg",round(math.degrees(a),2),"upper verts inside skin",int(((sd<0)&up).sum()),"of",int(up.sum()),flush=True)
    return Q
def shoe_collar(sp,M):
    """v3: the scan is ragged at the collar (torn flaps, stretched navy lining, torn pull tab). Cut it on a smooth collar line,
    drop the lining above it, and add a padded collar roll that hugs the ankle. The upper is toned to a neutral white sneaker."""
    me=sp.data;Q=co(me);fo=G["foot"];Pf=co(fo.data);bvF=BVHTree.FromPolygons([tuple(v) for v in Pf],[tuple(p.vertices) for p in fo.data.polygons])
    a=Pf[(Pf[:,2]>13)&(Pf[:,2]<15)];cx,cy=(a[:,0].min()+a[:,0].max())/2,(a[:,1].min()+a[:,1].max())/2
    phi=lambda P:np.arctan2(P[:,0]-cx,P[:,1]-cy)
    R=[bvF.find_nearest(Vector(v)) for v in Q];sd=np.array([(Vector(v)-r[0]).dot(r[1]) for v,r in zip(Q,R)]);fn=np.array([r[1][:] for r in R])
    ph=phi(Q);nb=72;bi=((ph+math.pi)/(2*math.pi)*nb).astype(int)%nb;near=(sd<1.2)&(Q[:,2]>3)
    rim=np.array([np.percentile(Q[near&(bi==b),2],85) if (near&(bi==b)).sum()>2 else np.nan for b in range(nb)]);g=~np.isnan(rim);xb=np.arange(nb)
    rim=np.interp(xb,np.r_[xb[g]-nb,xb[g],xb[g]+nb],np.r_[rim[g],rim[g],rim[g]])
    rim=np.array([np.median(np.take(rim,range(b-4,b+5),mode="wrap")) for b in range(nb)]);w=np.exp(-.5*(np.arange(-6,7)/2.5)**2);rim=np.array([(np.take(rim,range(b-6,b+7),mode="wrap")*w).sum()/w.sum() for b in range(nb)])
    rimat=lambda p:np.interp((p+math.pi)/(2*math.pi)*nb-.5,np.r_[-1,xb,nb],np.r_[rim[-1],rim,rim[0]])
    SEC=math.pi+.01
    bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table();kill=[]
    for f_ in bm.faces:
        ids=[v.index for v in f_.verts];c=Q[ids].mean(0);p_=math.atan2(c[0]-cx,c[1]-cy)
        top=abs(p_)<SEC and c[2]>rimat(np.array([p_]))[0]-.2 and sd[ids].mean()<2.5
        lining=c[2]>2.5 and sd[ids].mean()<1. and np.dot(np.array(f_.normal),fn[ids].mean(0))<-.3
        if top or lining: kill.append(f_)
    bmesh.ops.delete(bm,geom=kill,context="FACES");lose=[v for v in bm.verts if not v.link_faces];bmesh.ops.delete(bm,geom=lose,context="VERTS")
    # padded collar roll along the cut, from one side of the tongue round the heel to the other
    m=mat("shoe_collar",lambda nt,b:bump(nt,b,N(nt,"ShaderNodeTexNoise",Scale=90.,Detail=3.).outputs[0],.25,.03),**{"Base Color":lin("#C9CED3"),"Roughness":.88})
    me.materials.append(m);mi=len(me.materials)-1;ns_=14;RAD=.30;rings=[]
    for t in np.linspace(-math.pi,math.pi,180,endpoint=False):
        h=rimat(np.array([t]))[0]-.3;d=Vector((math.sin(t),math.cos(t),0.));hit=bvF.ray_cast(Vector((cx,cy,h))+d*15,-d)
        if hit[0] is None: continue
        r=RAD*(1-.25*smooth((abs(t)-2.3)/.6));rings.append((hit[0]+hit[1].normalized()*(.40+.05*r/RAD),r))
    C_=[np.array(c[:]) for c,_ in rings];n_=len(C_);C_=[(C_[i-1]+2*C_[i]+C_[(i+1)%n_])/4 for i in range(n_)];vs=[]
    for i,(c,(_,r)) in enumerate(zip(C_,rings)):
        tg=C_[(i+1)%n_]-C_[i-1];tg/=np.linalg.norm(tg);u=np.cross(tg,(0,0,1.));u/=np.linalg.norm(u);v=np.cross(u,tg)
        vs.append([bm.verts.new(tuple(c+r*(math.cos(k*2*math.pi/ns_)*u+math.sin(k*2*math.pi/ns_)*v))) for k in range(ns_)])
    for A_,B_ in zip(vs,vs[1:]+vs[:1]):
        for k in range(ns_): f_=bm.faces.new((A_[k],A_[(k+1)%ns_],B_[(k+1)%ns_],B_[k]));f_.material_index=mi;f_.smooth=True
    # inner lining band under the binding: what you see through the gap where the wall dips under the ankle bone
    ml=mat("shoe_lining",lambda nt,b:bump(nt,b,N(nt,"ShaderNodeTexNoise",Scale=60.,Detail=3.).outputs[0],.3,.03),**{"Base Color":lin("#D2D7DC"),"Roughness":.92,"Emission Color":lin("#C9CED4"),"Emission Strength":.35});me.materials.append(ml);ml_=len(me.materials)-1;band=[]
    for t in np.linspace(-math.pi,math.pi,180,endpoint=False):
        h0=rimat(np.array([t]))[0]-.3;d=Vector((math.sin(t),math.cos(t),0.));row=[]
        for dz in(0.,.7,1.4,2.1,2.8,3.5):
            hit=bvF.ray_cast(Vector((cx,cy,h0-dz))+d*15,-d)
            if hit[0] is None: break
            row.append(bm.verts.new(tuple(hit[0]+hit[1].normalized()*.16)))
        band.append(row if len(row)==6 else None)
    for A_,B_ in zip(band,band[1:]+band[:1]):
        if A_ and B_:
            for k in range(5): f_=bm.faces.new((A_[k],B_[k],B_[k+1],A_[k+1]));f_.material_index=ml_;f_.smooth=True
    bm.normal_update();bm.to_mesh(me);bm.free();me.update()
    # neutral white sneaker: take most of the scan's blue tint out so it reads against the blue background
    sm=me.materials[0];nt=sm.node_tree;b=pb(sm);l=b.inputs["Base Color"].links
    if l: src=l[0].from_socket;hs=N(nt,"ShaderNodeHueSaturation",Saturation=.42,Value=1.02);nt.links.new(src,hs.inputs["Color"]);nt.links.new(hs.outputs[0],b.inputs["Base Color"])
    print("SHOECOLLAR cut",len(kill),"faces, roll rings",len(rings),"rim z",rim.min().round(1),rim.max().round(1),flush=True)
def extra():
    """second (mirrored) foot, sock, pulse rings, glint, and the stand with 83 people"""
    M=G["M"];R2=D.objects.new("BL_Root2",None);coll("01_Terrain").objects.link(R2);R2.matrix_world=Matrix.Translation((X,0,0))@Matrix.Scale(-1,4,(1,0,0));G["root2"]=R2
    me=G["foot"].data.copy();me.name="BL_Foot2";o=D.objects.new("BL_Foot2",me);coll("04_Characters").objects.link(o);o.parent=R2;setco(me,G["Pfoot"]+G["Nfoot"]*G["crater"][:,None]);oprop(o,raw=1,red=.8,xr=0,glow=0);G["foot2"]=o
    # sock: the foot pushed outwards, knitted
    P=G["Pfoot"];V,F,_,Vl,Fl=foot_base();bv=G["bv"];nn=np.array([bv.find_nearest(Vector(v))[1][:] for v in V]);k=np.where(V[:,2]<21)[0];mp=-np.ones(len(V),int);mp[k]=np.arange(len(k));fc=[[int(mp[i]) for i in f if i>=0] for f in F if all(mp[i]>=0 for i in f if i>=0)]
    def knit(nt,b):
        K=nt.links.new;t=N(nt,"ShaderNodeTexCoord");s=nt.nodes.new("ShaderNodeSeparateXYZ");K(t.outputs["Object"],s.inputs[0]);an=math_(nt,"ARCTAN2",s.outputs[0],math_(nt,"ADD",s.outputs[1],4.));u=math_(nt,"MULTIPLY",an,13.);z=math_(nt,"MULTIPLY",s.outputs[2],4.2)
        fu=math_(nt,"ABSOLUTE",math_(nt,"SUBTRACT",math_(nt,"FRACT",u),.5));v=math_(nt,"FRACT",math_(nt,"ADD",z,math_(nt,"MULTIPLY",fu,1.5)));h=math_(nt,"MULTIPLY",math_(nt,"SINE",math_(nt,"MULTIPLY",v,math.pi)),math_(nt,"SUBTRACT",1.,math_(nt,"MULTIPLY",fu,1.3)))
        st=math_(nt,"GREATER_THAN",math_(nt,"FRACT",math_(nt,"MULTIPLY",s.outputs[2],.32)),.80);c=mixc(nt,st,lin("#E9EEF2"),lin("#F08A3C"));K(mixc(nt,math_(nt,"SUBTRACT",1.,h),c,mixc(nt,.45,c,lin("#5B6672"))),b.inputs["Base Color"]);bump(nt,b,h,.9,.08);b.inputs["Roughness"].default_value=.86
        lw=N(nt,"ShaderNodeLayerWeight",Blend=.4);a=oat(nt,"a");K(math_(nt,"MULTIPLY",a,at(nt,"cut")),b.inputs["Alpha"])
    M["sock"]=mat("sock",knit,**sss(.1,.1));M["sock"].surface_render_method="DITHERED";so=obj("BL_Sock",V[k]+nn[k]*.16,fc,M["sock"],"03_Props");so.parent=G["root"];attr(so,"cut",np.ones(len(k)));G["sock"]=so;oprop(so,a=1);G["sockz"]=V[k][:,2];G["sockP"]=V[k]+nn[k]*.16;G["sockN"]=nn[k]
    # shoe: keep one of the pair, centre it on the foot
    sp=G["shoe"];lab,Ps=G["shoelab"],G["shoeP"];b0=np.array([(p[2][0]+p[3][0])/2 for p in G["shoeparts"]]);kp=G["shoeparts"][int(os.environ.get("SHOE","1"))][0];big={kp};cx=b0[int(os.environ.get("SHOE","1"))]
    bm=bmesh.new();bm.from_mesh(sp.data);bm.verts.ensure_lookup_table();side=[v for v in bm.verts if (v.co.x>0)!=(cx>0)];bmesh.ops.delete(bm,geom=side,context="VERTS");bm.to_mesh(sp.data);bm.free()
    Q=co(sp.data);Q[:,0]-=cx
    if Q[np.argsort(Q[:,2])[-60:],1].mean()<Q[:,1].mean(): Q[:,:2]*=-1
    k_=31.5/(Q[:,1].max()-Q[:,1].min());Q*=k_;Q[:,1]+=2.7-Q[:,1].max();Q[:,2]-=Q[:,2].min()+3.6;hb=Q[(Q[:,1]>-3)&(Q[:,2]<4)];Q[:,0]-=(hb[:,0].min()+hb[:,0].max())/2;Q[:,0]*=1.06;Q=fit_shoe(Q,sp.data);setco(sp.data,Q);shoe_collar(sp,M);sp.parent=G["root"];G["shoeQ"]=Q;sm=sp.data.materials[0];nt=sm.node_tree;b=pb(sm);nt.links.new(oat(nt,"a"),b.inputs["Alpha"]);sm.surface_render_method="DITHERED";sm.use_transparent_shadow=False;sp.data.polygons.foreach_set("use_smooth",[True]*len(sp.data.polygons));oprop(sp,a=1)
    # pulse rings and glint
    def glow_mat(n,col,st):
        m=D.materials.new("BL_"+n);m.use_nodes=True;nt=m.node_tree;nt.nodes.clear();e=N(nt,"ShaderNodeEmission",Color=lin(col),Strength=st);t=N(nt,"ShaderNodeBsdfTransparent");x=N(nt,"ShaderNodeMixShader");nt.links.new(oat(nt,"a"),x.inputs[0]);nt.links.new(t.outputs[0],x.inputs[1]);nt.links.new(e.outputs[0],x.inputs[2]);nt.links.new(x.outputs[0],N(nt,"ShaderNodeOutputMaterial").inputs[0]);m.surface_render_method="BLENDED";m.use_transparent_shadow=False;return m
    mr=glow_mat("ring","#FF3A2E",1.2);a=np.linspace(0,2*math.pi,96,endpoint=False);G["rings"]=[]
    for i in range(3): V_=np.r_[np.c_[np.cos(a),np.sin(a),0*a],np.c_[np.cos(a)*1.22,np.sin(a)*1.22,0*a]];o=obj(f"BL_Ring{i}",V_,[(j,(j+1)%96,96+(j+1)%96,96+j) for j in range(96)],mr,"05_Mechanisms");o.visible_shadow=False;vis(o,False);oprop(o,a=0);G["rings"].append(o)
    mg=glow_mat("glint","#FFFFFF",3.);V_=[];F_=[]
    for q in range(4): b0_=len(V_);t=q*math.pi/2;V_+=[(.07*math.cos(t+math.pi/2),.07*math.sin(t+math.pi/2),0),(-.07*math.cos(t+math.pi/2),-.07*math.sin(t+math.pi/2),0),(math.cos(t),math.sin(t),0)];F_.append((b0_,b0_+1,b0_+2))
    o=obj("BL_Glint",V_,F_,mg,"05_Mechanisms");o.visible_shadow=False;vis(o,False);oprop(o,a=0);G["glint"]=o
    crowd(Vl,Fl,M)
NX,NZ,PX,PZ,HK=6,14,36.,30.,(2,6)          # 84 places, one empty = 83 people. HK = place of our hero
def crowd(Vl,Fl,M):
    k=np.where(Vl[:,2]<24)[0];mp=-np.ones(len(Vl),int);mp[k]=np.arange(len(k));fc=[[int(mp[i]) for i in f if i>=0] for f in Fl if all(mp[i]>=0 for i in f if i>=0)]
    HT=Matrix.Translation((0,-3.2,0))@Matrix.Rotation(math.radians(21),4,"Z")@Matrix.Translation((0,3.2,0));L=[]
    for c_,tone in (("A","#FFFFFF"),("B","#B98A6E"),("C","#7A4E38"),("D","#F2D2BE")):
        m=M["skin"].copy();m.name="MX_foot_"+c_;nt=m.node_tree;b=pb(m);src=b.inputs["Base Color"].links[0].from_socket
        if c_!="A": nt.links.new(mixc(nt,.55 if c_!="C" else .72,src,lin(tone)),b.inputs["Base Color"])
        o=obj("BL_LowFoot"+c_,Vl[k],fc,m,"04_Characters");L.append(o.data);D.objects.remove(o,do_unlink=True)
        hc=np.array(HT@Vector(G["C"]));dd=np.linalg.norm(Vl[k]-hc,axis=1)
        for n in("raw","rimw"): L[-1].attributes.new(n,"FLOAT","POINT")
        setattr_f(L[-1],"inf",np.exp(-(dd/5.6)**2))
    P=set_roof(1.);nr,na=64,128;I=[i*na+j for i in range(0,nr,7) for j in range(0,na,8)];q=len(range(0,nr,7));w=16;F2=[(i*w+j,i*w+(j+1)%w,(i+1)*w+(j+1)%w,(i+1)*w+j) for i in range(q-1) for j in range(w)]
    def amber(nt,b):
        lw=N(nt,"ShaderNodeLayerWeight",Blend=.45);nt.links.new(ramp(nt,lw.outputs["Facing"],[(.0,"#FFC23A"),(.45,"#FF9A2E"),(.9,"#E8432E")]),b.inputs["Base Color"]);b.inputs["Emission Color"].default_value=lin("#FF9A2E");b.inputs["Emission Strength"].default_value=.22
    crm=mat("crowdroof",amber,Roughness=.12,**{"Coat Weight":1.,"Coat Roughness":.04})
    C=np.array(G["C"]);o=obj("BL_LowRoof",(P[I]-C)*3.1,F2,crm,"04_Characters");attr(o,"r",G["roof"]["r"][I]);rm=o.data;D.objects.remove(o,do_unlink=True)
    wall=mat("curtain",None,**{"Base Color":lin("#DDE9F2"),"Roughness":1.,"Specular IOR Level":0.});flr=mat("bench",None,**{"Base Color":lin("#F3C98B"),"Roughness":1.,"Specular IOR Level":0.});rnd=random.Random(11);W=[];G["crowd"]=[];xm=X/2
    x0=xm-(HK[0]+.5)*PX;x1=x0+NX*PX
    for t in range(NZ):
        z=(t-HK[1])*PZ;V=[];nx=260;xs=np.linspace(x0-30,x1+30,nx)
        for j,zz in enumerate((17.5,18.,23.,PZ-2.6)): V+=[(x,4.2+(.55-.1*j)*math.sin(x*.62+t)+(.35-.08*j)*math.sin(x*1.37+t*2),z+zz) for x in xs]
        o=obj(f"BL_Curtain{t}",V,grid(nx,4),wall,"02_Cutters");so=o.modifiers.new("S","SOLIDIFY");so.thickness=.25;W.append(o)
        V=[(x,y,z+h) for h in(-2.4,-.02) for y in(-26.,6.5) for x in(x0-30,x1+30)];o=obj(f"BL_Bench{t}",V,[(0,2,3,1),(4,5,7,6),(2,6,7,3),(0,1,5,4),(0,4,6,2),(1,3,7,5)],flr,"02_Cutters");o.data.polygons.foreach_set("use_smooth",[False]*6);b=o.modifiers.new("B","BEVEL");b.width=.5;b.segments=3;W.append(o)
        for s in range(NX):
            if (s,t)==HK or (s,t)==(4,11): continue
            cx=x0+(s+.5)*PX+rnd.uniform(-3,3);c=rnd.choices(range(4),(5,3,2,3))[0];k_=rnd.uniform(.88,1.06);dst=math.hypot(s-HK[0],(t-HK[1])*.9)
            for sd in(1,-1):
                e=Matrix.Translation((cx+sd*7.4*k_,rnd.uniform(-1.5,.8),z))@Matrix.Rotation(math.radians(rnd.uniform(-2,9)*sd),4,"Z")@Matrix.Diagonal((sd*k_,k_,k_,1));o=D.objects.new(f"BL_Cr{t}_{s}_{sd}",L[c]);coll("04_Characters").objects.link(o);o.matrix_world=e;oprop(o,raw=0,red=0,xr=0,glow=0);W.append(o)
                if sd==(1 if rnd.random()<.6 else -1) or sd==-1 and not any(q_["k"]==(s,t) for q_ in G["crowd"]): r=D.objects.new(f"BL_CrR{t}_{s}",rm);coll("04_Characters").objects.link(r);oprop(r,full=1,red=.6);W.append(r);G["crowd"].append(dict(o=r,M=e@HT@Matrix.Translation(G["C"]),k=(s,t),d=dst,j=rnd.uniform(0,2.5),foot=o,e=e))
    for o in W:
        if o.name.startswith("BL_Curtain") or o.name==f"BL_Bench{HK[1]+1}" or o.name.startswith((f"BL_Cr{HK[1]+1}_",f"BL_CrR{HK[1]+1}_")): o.visible_shadow=False          # else their shadow jumps off the foot when the stand goes
    G["wallobjs"]=W
def set_crowd(f,show):
    for o in G["wallobjs"]: vis(o,show)
    if not show: return
    for q in G["crowd"]:
        a=ss(0,5,f-(718+q["d"]*2.2+q["j"]))*(1+.28*math.exp(-max(0,f-(723+q["d"]*2.2+q["j"]))/3.)*math.sin(max(0,f-(723+q["d"]*2.2+q["j"]))*1.1)) if f<900 else 1.
        vis(q["o"],a>.02);oprop(q["foot"],red=min(1.,a)*1.6)
        if a>.02: q["o"].matrix_world=q["M"]@Matrix.Scale(max(a,.02),4)
    w=next(q for q in G["crowd"] if q["k"]==(3,4));a=10*math.sin((f-743)*1.15)*ss(742,745,f)*(1-ss(757,763,f));w["foot"].matrix_world=w["e"]@Matrix.Rotation(math.radians(a),4,"Z");
    if a: w["o"].matrix_world=w["foot"].matrix_world@w["e"].inverted()@w["M"]
def set_rings(f,hits,on):
    n=(G["root2"].matrix_world.to_3x3()@G["Nn"]).normalized();c=G["root2"].matrix_world@G["C"]
    for i,o in enumerate(G["rings"]):
        t=(f-hits[i])/16 if on and i<len(hits) else -1;v=0<t<1;vis(o,v)
        if v: s=1.4+2.6*(1-(1-t)**2);o.matrix_world=Matrix.Translation(c+n*(.75+.5*t))@n.to_track_quat("Z","Y").to_matrix().to_4x4()@Matrix.Scale(s,4);oprop(o,a=.75*(1-t)**1.3)
pulse=lambda f,hits,d=7.: sum(math.exp(-(f-h)/d)*min(1,(f-h+1)/2) for h in hits if f>=h)
# ---------- camera keys: frame -> aim offset from the blister (right, up, out), distance, azimuth, elevation, lens ----------
F1=(-.05,-.35,0,8.4,163,9,50)            # the first view; the last frame ends on it too
CA=curve({1:F1,5:(-.05,-.35,0,7.7,163,9,50),14:(0,-.15,0,9.0,164,10,50),22:(0,-.3,0,8.1,166,11,52),30:(0,-.2,0,7.6,166,12,52),43:(.15,.75,0,11.6,164,10,52),55:(.05,.35,0,10.6,162,11,52),70:(0,-.35,0,9.0,160,14,54),98:(0,-.35,0,7.5,157,18,55),121:(0,-.30,0,5.8,155,23,56),127:(0,-.1,0,6.6,154,21,56),
  148:(0,2.2,-5,44,128,6,48),172:(0,2.2,-5,40,122,6,50),196:(0,.6,-2.5,27,108,6,54),216:(0,.4,-2.0,25,104,6,55),230:(0,1.2,-2.5,30,108,5,52),246:(0,.2,-.5,17,122,5,55),262:(0,0,0,3.2,158,10,55)})
CB=curve({635:(0,.4,0,13,160,10,50),643:(0,.7,0,14.5,161,9,50),722:(9.,24.,0,455,179,1.0,36),758:(2.,14.,0,285,179,1.5,36),777:(-7.0,1.4,0,47,180,6,50),806:(-7.0,1.2,0,42.5,180,6,50),832:(-4.2,.9,0,31,178,6,50),846:(0,.9,0,10.8,160,2,58),858:(0,.6,0,13.4,160,4,57),892:(0,.45,0,10.9,158,8,57),916:(0,-.35,0,10.6,157,6,62),950:(0,-.5,0,10.0,156,6,64),968:(0,.1,0,11.2,159,8,62),1008:(.1,.3,0,11.6,161,9,60),1063:(.4,1.6,0,22,163,8,52),1082:(.3,1.4,0,19.5,164,8,52),1098:F1})
def cam(f):
    d_=float((CA if f<600 else CB)(f)[3]);k_=1-ss(70,180,d_)
    for n_,e_ in(("MX_Soft",9000),("MX_Kick",5200),("MX_Rim",9000)): D.lights[n_].energy=e_*k_+.001
    r,u,o,d,az,el,ln=[float(q) for q in (CA if f<600 else CB)(f)];a=math.radians(az);rt=Vector((math.cos(a),math.sin(a),0))
    if f>=600: # distances over two decades: move evenly in log space
        ks=[635,650,735,763,777,832,852]
    aim=G["C"]+rt*(-r if 700<f<700 else 0)+Vector((r if f>=640 else 0,0,u))+(rt*r if f<640 else Vector((0,0,0)))+Vector((0,o,0))
    if f>1063: aim=aim.lerp(G["C"]+rt*r+Vector((0,o,u)),ss(1063,1098,f))      # end exactly on the f1 view
    hits=[(5,4,.011),(38,3,.009),(147,3,.006),(227,3,.010),(719,2,.003),(936,2,.004),(1069,2,.004)];rig(G["cam"],aim,d,az,el,ln,0,f,hits,.0006)
    c=G["cam"].data;tele=d<60;c.dof.use_dof=bool(tele)
    if tele: c.dof.focus_distance=max(1.,(G["cam"].matrix_world.translation-(G["C"]+Vector((-7.5 if 776<f<834 else 0,0,0)))).length-.6);c.dof.aperture_fstop=(.35 if d<20 else .9)*d/14*.5*(1+1.8*(1-ss(128,140,f) if f<600 else ss(1084,1096,f)))
DU,DENT,NK=(.22,.10),.20,1.45          # where the needle pushes, dent on f1, needle thickness in the hook
NDL=Vector((.62,.62,.48))                # needle direction, tip -> eye
def pose(f):
    C,U,W,Nn=G["C"],G["U"],G["W"],G["Nn"];root=G["root"]
    root.matrix_world=Matrix();ta=math.radians((21+17*ss(766,777,f))*(1-ss(833,845,f))) if 630<=f<850 else 0.;TU=Matrix.Translation((0,-3.2,0))@Matrix.Rotation(ta,4,"Z")@Matrix.Translation((0,3.2,0))
    if 630<=f<850: root.matrix_world=TU;G["root2"].matrix_world=Matrix.Translation((X,0,0))@Matrix.Scale(-1,4,(1,0,0))@TU
    S1=f<131;xr=0.;heel=0.;hot=0.
    second=630<=f<850;vis(G["foot2"],second and f>=0);crowd_on=630<=f<850;set_crowd(f,crowd_on);set_rings(f,(799,812,825),766<f<850);oprop(G["foot2"],raw=1. if f>=760 else 0.,glow=.10+.40*pulse(f,(799,812,825)) if f>=760 else 0.,red=.85 if f>=760 else 0.)
    if second and G.get("_f2")!=(f>=760): G["_f2"]=f>=760;setco(G["foot2"].data,G["Pfoot"]+(G["Nfoot"]*G["crater"][:,None] if f>=760 else 0))
    vis(G["shoe"],False);vis(G["sock"],231<=f<600);set_strips(0.);vis(G["glint"],False);set_germs(f,False) if not 51<f<147 else None;oprop(G["roofo"],a=1.);G["roofo"].visible_shadow=True;G["tw"]["o"].visible_shadow=True;G["needle"].visible_shadow=24<f<1085;set_jet(f,9999,C,Nn);ndl=False;tw=None;run=(0,0,1);vis(G["roofo"],True)
    if f<260:
        full=curve({1:(1.,),4.6:(1.,),7:(.70,),13:(.46,),26:(.30,),40:(.22,)})(f);du=DU;rag=0.;ph0=0.;hand=None
        dent=(DENT+.16*ss(1,4.4,f))*(1-ss(4.6,6.2,f));q=ss(4.4,6.5,f)*(1-ss(9,14,f))*.45;out=ease_in(9,22,f,2)*16
        if f<24: tip=Vector(G["surf"](*du))+Nn*(BH*.955-dent-q);a=NDL.normalized();needle_at(tip+a*out,a,True,NK)
        else: needle_at((0,0,0),Vector((0,0,1)),False)
        if f<60: set_jet(f,4.5,Vector(G["surf"](*du))+Nn*(BH*.9),Nn*.8+(G["cam"].matrix_world.translation-C).normalized()*.5+Vector((-.25,0,.30)),k=.62,big=1.5)
        lift=.06*ss(22,24,f)+.09*ss(25,30,f)+.025*math.sin(f*2.1)*ss(23,25,f)*(1-ss(28,30,f));rp=curve({30:(.15,),34:(.30,),38:(.72,),43:(1.22,)})(f) if f>=30 else 0.
        wob=.10*math.sin((f-5)*1.15)*math.exp(-max(0,f-5)/7) if 5<=f<40 else 0
        if f>=36: rag=ss(36,44,f);ph0=(f-36)*.42
        if f>=43:
            mv=ease_out(43,53,f,3);ex=ease_in(50,65,f,2);off=U*(.75*mv-9*ex)+Vector((0,0,.35*mv+10*ex))+Nn*(1.0*mv+3.*ex);sw=math.radians(8*math.sin((f-43)*.5)*math.exp(-(f-43)/14)-14*ex)
            P0=set_roof(full,1.22,rag=1.,ph0=ph0);ed=roof_edge(P0);hand=Matrix.Translation(Vector(ed)+off)@Matrix.Rotation(sw,4,Nn)@Matrix.Translation(-Vector(ed))
        hits=(39,64,86,104,121);P=set_roof(full,rp,dent if rp==0 else 0.,du,lift if rp==0 else 0.,hand,1.,wob,rag=rag,ph0=ph0);oprop(G["roofo"],a=1-.22*rag);set_raw(1. if f>=22 else 0.,.03+.30*pulse(f,hits) if f>=30 else .10*pulse(f,(5,),4.),.85+.25*ss(86,122,f))
        G["roofo"].visible_shadow=f<35;G["tw"]["o"].visible_shadow=False
        if f>=66: vis(G["roofo"],False)
        ax=Nn*.80+Vector((0,0,1.0))-U*.10
        if 10<=f<66:
            e=roof_edge(P);ap=(1-ease_out(10,21,f,3))*11;set_tweezers(e+Nn*.02+Vector(ax).normalized()*ap-Vector(ax).normalized()*.15,ax,U,.03+.50*(1-ss(19,22,f)));tw=1
        run=(min(.97,ease_out(6,44,f,2)*1.0),1.-.55*ss(70,120,f),1.)
        set_germs(f,51<f<147)
        # shoe comes up from below and swallows the heel
        if f>=131:
            t=ease_in(131,147,f,1.6);s=G["shoe"];z=-26*(1-t);rub=sum(math.exp(-((f-h)/2.6)**2) for h in (157,163,169));fa=ease_in(172,182,f,2);fb=ease_out(171,176,f,2);ye=2.2*min(1.,(1-t)/.2);s.matrix_local=Matrix.Translation((0,.15*rub+ye+2.0*fb+2.*fa,z-.6*rub-2.2*fb-52*fa))@Matrix.Rotation(math.radians(-7*(1-t)-12*fa),4,"X");vis(s,f<183)
            xr=ss(176,192,f)*(1-0*f);oprop(s,a=1);run=(0,0,1) if f>146 else (.97,.45,1.)
            if f>=150: vis(G["roofo"],False)
            hot=.75*math.exp(-((f-183)/6)**2);heel=ss(190,197,f)*(.85+.15*math.sin((f-197)*.5)*math.exp(-max(0,f-197)/10));set_raw(1. if f<150 else 0.,.30*pulse(f,(122,)),1.10-.55*ss(131,150,f)+.4*ss(154,170,f))
            # one step: heel lifts, then comes down hard; pivot under the ball of the foot
            an=curve({205:(0.,),212:(6.,),221:(17.,),224:(15.,),227:(0.,),229.5:(-1.2,),232:(0.,)})(f);pv=Vector((0,-17.5,0));root.matrix_world=Matrix.Translation(pv)@Matrix.Rotation(math.radians(-an),4,"X")@Matrix.Translation(-pv)
            if f>=231:
                k=ease_out(231,245,f,2);P=G["sockP"];top=-2+25*k;so=G["sock"];z_=G["sockz"];setattr_f(so.data,"cut",smooth((top-z_)/.25));setco(so.data,P+G["sockN"]*(.10*np.exp(-((top-z_)/.5)**2))[:,None]);oprop(so,a=1.);xr=(1-ss(236,246,f));pass
        set_run(*run)
    else:
        kept=764<=f<833
        full=curve({635:(1,),763:(1,),764:(.66,),832:(.66,),852:(1.,),935:(1.,),939:(.86,),967:(.40,),1012:(.36,),1042:(1.,),1098:(1.,)})(f);sw=curve({635:(1.,),833:(1.,),846:(1.10,),869:(1.11,),874:(1.22,),883:(1.21,),888:(1.34,),935:(1.34,),967:(1.1,),1042:(1.,),1098:(1.,)})(f);grow=ss(712,719,f)*(1+.25*math.sin(max(0,f-719)*1.1)*math.exp(-max(0,f-719)/3.5)) if f<764 else 1.
        vis(G["roofo"],grow>.03 and f>=700 or f>=764);th=pulse(f,(870,884,898),6.);wob=.05*pulse(f,(853,870,884,898),5.)*math.sin(f*1.2)+.10*pulse(f,(1069,),5)*math.sin((f-1069)*1.1)
        du=(.10,-BR*.90);dent=0.;lift=0.;P=None
        if 893<=f<962:
            a=Vector((.30,.80,-.28)).normalized();ap=curve({893:(15.,),914:(2.2,),926:(1.7,),932:(.35,),936:(-.30,),942:(-.22,),946:(.2,),961:(16.,)})(f);t0=Vector(G["surf"](*du))+Nn*(.30*sw);needle_at(t0+a*ap,a);dent=.10*ss(931,935,f)*(1-ss(936,938,f))
            g=math.exp(-((f-927)/3.2)**2)
            if g>.03: o=G["glint"];vis(o,True);p=t0+a*(ap+1.1);R3=G["cam"].matrix_world.to_3x3();G["_gl"]=(p,g)
        elif f>=1085:
            q=ease_out(1085,1098,f,2);a=NDL.normalized();tip=Vector(G["surf"](*DU))+Nn*(BH*.955);needle_at(tip-Nn*DENT*ss(1094,1098,f)+a*14*(1-q),a,True,NK);dent=DENT*ss(1094,1098,f);du=DU
        else: needle_at((0,0,0),(0,0,1),False)
        if 968<=f<1009:
            lift=.11*ss(981,989,f)*(1-ss(994,997,f));
        P=set_roof(full,0.,dent,du,lift,None,sw*grow,wob);set_raw(0.,0.,(.0 if f<712 else .55+.30*ss(1080,1098,f))+.35*min(1,th)+(.4*ss(984,992,f)*(1-ss(998,1008,f)) if f>960 else 0))
        oprop(G["foot"],glow=.35*min(1.2,th)+(.5*ss(984,992,f)*(1-ss(998,1010,f))))
        if 968<=f<1006:
            ax=Vector(Nn*.6+Vector((0,0,-.25))+U*.95).normalized();e=roof_edge(P);ap=(1-ease_out(966,981,f,3))*12+ease_in(995,1004,f,2)*22;set_tweezers(e+Nn*.02+ax*(ap-.12),ax,Vector((0,0,1)),.03+.35*(1-ss(978,982,f))+.5*ss(994,996,f));tw=1
        set_run(ease_out(938,972,f,2)*.46,1-ss(1000,1030,f),.8) if 938<=f<1030 else set_run(0)
        set_strips(ease_out(1066,1081,f,2)*(1-ease_in(1087,1097.5,f,1.7)) if f>=1066 else 0.)
    md="w" if 630<=f<850 else "s" if 140<=f<186 else "";ft=G["foot"]
    if md or G.get("_md"):
        B_=G["Pfoot"]+G["Nfoot"]*(G["crater"]*(1. if (22<=f<150) else 0.))[:,None]
        if md=="w": B_[:,2]=np.minimum(B_[:,2],26.)
        if md=="s": B_=B_-G["Nfoot"]*((1-ss(175,179,f))*1.25*smooth((6.5-B_[:,2])/3.)*smooth((-5.5-B_[:,1])/4.))[:,None]
        setco(ft.data,B_);G["_raw"]=None
    G["_md"]=md
    if md=="w": B_=co(G["foot2"].data);B_[:,2]=np.minimum(B_[:,2],26.);setco(G["foot2"].data,B_)
    if tw is None: set_tweezers((0,0,0),(0,1,0),(1,0,0),.1,False)
    set_xray(xr,hot,heel);cam(f)
    if not G["glint"].hide_render: p,g=G["_gl"];G["glint"].matrix_world=Matrix.Translation(p)@G["cam"].matrix_world.to_3x3().to_4x4()@Matrix.Rotation(math.radians(20+f*3),4,"Z")@Matrix.Scale(.85*g,4);oprop(G["glint"],a=g)
    bpy.context.view_layer.update()
def build_all(): n=build();extra();return n,len(D.objects)
