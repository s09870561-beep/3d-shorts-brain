"""Inside the heel skin: f256-640 of the blister reel. 1 unit = about 0.3 mm. Section plane y=0, camera on -y. pose(f) is a pure function of the frame.
Layers from the top: sock threads, dead skin (future roof), living skin (floor), red dermis, fat, heel bone. The split opens at z=ZI."""
import bpy,math,random,os,numpy as np
from mathutils import Vector,Matrix,noise
ROOT=r"D:\3d shorts"
bs={"__name__":"bs"};exec(compile(open(ROOT+r"\beesting\scripts\bs_set.py",encoding="utf8").read(),"bs_set.py","exec"),bs)
mx,al,ig=bs["mx"],bs["al"],bs["ig"]
N,ramp,mixc,bump,obc,at,lin,mat,obj,grid,attr,coll,nz=[mx[k] for k in "N ramp mixc bump obc at lin mat obj grid attr coll nz".split()]
curve,ss,ease_in,ease_out,rig,project,co,setco,setattr_f,math_,oat,oprop=[al[k] for k in "curve ss ease_in ease_out rig project co setco setattr_f math_ oat oprop".split()]
vis=lambda o,on:al["vis"](o,bool(on));smooth,sceneat=ig["smooth"],ig["sceneat"]
SC=bpy.context.scene;D=bpy.data;G={};sss=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
ZI,ZL,ZD,ZF=-.62,-1.25,-2.85,-4.05;W=15.
# ---------- time curves ----------
SH=curve({256:(0.,),300:(0.,),316:(1.15,),329:(-1.15,),341:(1.30,),353:(-1.35,),366:(1.75,),376:(2.15,),380:(1.2,),386:(.30,),393:(.65,),402:(.42,),424:(.30,),470:(0.,),640:(0.,)})
OR=curve({256:(.01,),364:(.01,),372:(.45,),376.5:(1.8,),379:(2.2,),384:(2.1,),424:(2.12,),440:(2.18,),484:(2.5,),640:(2.5,)})      # half width of the split
OH=curve({256:(0.,),364:(0.,),372:(.05,),376.5:(.42,),379:(.62,),384:(.46,),424:(.48,),440:(.55,),470:(1.45,),484:(2.15,),489:(1.98,),495:(2.05,),640:(2.05,)})
FL=curve({256:(0.,),430:(0.,),446:(.22,),466:(.80,),478:(1.,),640:(1.,)})
press=lambda f:ss(503,510,f)*(1-ss(516,522,f))+(-.16*math.sin((f-519)*.75)*math.exp(-(f-519)/7) if f>=519 else 0)
def dome(x,y,f):
    r2=(np.asarray(x)**2+(np.asarray(y)*1.0)**2)/OR(f)**2;p=press(f) if f>500 else 0.;d=np.clip(1-np.clip(r2,0,1)**1.25,0,1)**.62;d=d*(1-.46*p*np.exp(-np.asarray(x)**2/3.2));return OH(f)*d*(1+.05*p)
def floor_d(x,y,f): r2=(np.asarray(x)**2+np.asarray(y)**2)/OR(f)**2;return -.16*min(1,OH(f)/.5)*np.clip(1-r2,0,1)**.8
shw=lambda z:smooth((ZI+.02-np.asarray(z))/(ZI-ZL-.05)*1.0)          # 0 in the dead skin, 1 from the dermis down
# ---------- materials ----------
def corn_b(nt,b):
    K=nt.links.new;v=obc(nt,(.35,.35,3.2));n=N(nt,"ShaderNodeTexNoise",Scale=2.2,Detail=6,Roughness=.6);K(v,n.inputs["Vector"]);w=N(nt,"ShaderNodeTexWave",Scale=.75,Distortion=9.,Detail=4,_bands_direction="Z");w.inputs["Detail Scale"].default_value=1.6;K(obc(nt,(.55,.55,2.6)),w.inputs["Vector"])
    c=ramp(nt,w.outputs["Fac"],[(.0,"#C79A76"),(.45,"#E3BE9A"),(1.,"#F1D9B9")]);c=mixc(nt,.35,c,ramp(nt,n.outputs[0],[(.3,"#C08C66"),(.7,"#F7E2C4")]));K(mixc(nt,math_(nt,"MULTIPLY",at(nt,"dm"),.42),c,lin("#F0A94E")),b.inputs["Base Color"]);q=bump(nt,b,w.outputs["Fac"],.45,.06);bump(nt,b,n.outputs[0],.25,.04,q)
def top_b(nt,b):
    K=nt.links.new;v=N(nt,"ShaderNodeTexVoronoi",Scale=1.15,_feature="DISTANCE_TO_EDGE");n=N(nt,"ShaderNodeTexNoise",Scale=.6,Detail=5);K(obc(nt,(1,1,0)),n.inputs["Vector"]);w=nt.nodes.new("ShaderNodeVectorMath");w.operation="MULTIPLY_ADD";w.inputs[1].default_value=(.8,)*3;K(n.outputs[1],w.inputs[0]);K(obc(nt,(.7,1.2,0)),w.inputs[2]);K(w.outputs[0],v.inputs["Vector"])
    c=ramp(nt,n.outputs[0],[(.3,"#C98F76"),(.55,"#DDAF94"),(.75,"#EBCDB4")]);c=mixc(nt,ramp(nt,v.outputs[0],[(0.,.45),(.10,0.)]),c,lin("#A5664E"));am=ramp(nt,n.outputs[0],[(.3,"#E5A04E"),(.7,"#F8D48E")]);c=mixc(nt,math_(nt,"MULTIPLY",at(nt,"dm"),.85),c,am);K(c,b.inputs["Base Color"])
    bump(nt,b,ramp(nt,v.outputs[0],[(0.,0.),(.16,1.)]),.35,.10);K(math_(nt,"SUBTRACT",.50,math_(nt,"MULTIPLY",at(nt,"dm"),.34)),b.inputs["Roughness"]);K(at(nt,"dm"),b.inputs["Coat Weight"]);b.inputs["Coat Roughness"].default_value=.06
def live_b(nt,b):
    """living skin: plump pink cells with dark cores"""
    K=nt.links.new;n=N(nt,"ShaderNodeTexNoise",Scale=2.,Detail=3);K(obc(nt,(1,1,1)),n.inputs["Vector"]);w=nt.nodes.new("ShaderNodeVectorMath");w.operation="MULTIPLY_ADD";w.inputs[1].default_value=(.10,)*3;K(n.outputs[1],w.inputs[0]);rs=at(nt,"rx");cx=nt.nodes.new("ShaderNodeCombineXYZ");s=nt.nodes.new("ShaderNodeSeparateXYZ");K(obc(nt,(1,1,1)),s.inputs[0]);K(math_(nt,"SUBTRACT",s.outputs[0],rs),cx.inputs[0]);K(s.outputs[1],cx.inputs[1]);K(math_(nt,"MULTIPLY",s.outputs[2],1.15),cx.inputs[2]);K(cx.outputs[0],w.inputs[2])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=4.6,Randomness=.75);K(w.outputs[0],v.inputs["Vector"]);e=N(nt,"ShaderNodeTexVoronoi",Scale=4.6,Randomness=.75,_feature="DISTANCE_TO_EDGE");K(w.outputs[0],e.inputs["Vector"])
    c=ramp(nt,n.outputs[0],[(.3,"#E0707E"),(.6,"#F08F95"),(.8,"#F8B0AC")]);c=mixc(nt,ramp(nt,e.outputs[0],[(0.,.85),(.07,0.)]),c,lin("#A93248"));c=mixc(nt,ramp(nt,v.outputs["Distance"],[(.17,.85),(.26,0.)]),c,lin("#7A2050"));K(c,b.inputs["Base Color"]);bump(nt,b,ramp(nt,e.outputs[0],[(0.,0.),(.22,1.)]),.65,.08)
def under_b(nt,b):
    K=nt.links.new;n=N(nt,"ShaderNodeTexNoise",Scale=1.6,Detail=5);K(obc(nt,(1,1,1)),n.inputs["Vector"]);K(ramp(nt,n.outputs[0],[(.3,"#E5A050"),(.55,"#F8C674"),(.75,"#FFE4AC")]),b.inputs["Base Color"]);bump(nt,b,n.outputs[0],.4,.15);b.inputs["Emission Color"].default_value=lin("#FFC46A");b.inputs["Emission Strength"].default_value=.18
def bone_b(nt,b):
    K=nt.links.new;n=N(nt,"ShaderNodeTexNoise",Scale=.7,Detail=6);rs=nt.nodes.new("ShaderNodeTexCoord");K(rs.outputs["Object"],n.inputs["Vector"]);v=N(nt,"ShaderNodeTexVoronoi",Scale=2.3,Randomness=.95);K(rs.outputs["Object"],v.inputs["Vector"]);sp=nt.nodes.new("ShaderNodeSeparateXYZ");K(rs.outputs["Object"],sp.inputs[0]);dp=math_(nt,"MULTIPLY",ramp(nt,math_(nt,"MULTIPLY",sp.outputs[2],-.1),[(.46,0.),(.56,1.)]),1.)
    c=ramp(nt,n.outputs[0],[(.3,"#E9D6AE"),(.55,"#F8ECD0"),(.75,"#FFFAEC")]);po=math_(nt,"MULTIPLY",ramp(nt,v.outputs["Distance"],[(.16,1.),(.34,0.)]),dp);c=mixc(nt,math_(nt,"MULTIPLY",po,.85),c,lin("#B4705A"));c=mixc(nt,math_(nt,"MULTIPLY",sceneat(nt,"bl_hot"),.55),c,lin("#F5B88A"));K(c,b.inputs["Base Color"]);q=bump(nt,b,math_(nt,"SUBTRACT",1.,po),.8,.14);f=N(nt,"ShaderNodeTexNoise",Scale=7,Detail=4);K(rs.outputs["Object"],f.inputs["Vector"]);bump(nt,b,f.outputs[0],.2,.05,q)
    b.inputs["Emission Color"].default_value=lin("#FF9A4A");K(math_(nt,"MULTIPLY",sceneat(nt,"bl_hot"),.30),b.inputs["Emission Strength"])
def yarn_b(c1):
    def f(nt,b):
        K=nt.links.new;u=N(nt,"ShaderNodeUVMap");w=N(nt,"ShaderNodeTexWave",Scale=1.,Distortion=1.2,Detail=2,_bands_direction="DIAGONAL");mp=N(nt,"ShaderNodeMapping",Scale=(46.,3.,1.));K(u.outputs[0],mp.inputs[0]);K(mp.outputs[0],w.inputs["Vector"]);n=N(nt,"ShaderNodeTexNoise",Scale=9,Detail=5);K(obc(nt,(1,1,1)),n.inputs["Vector"])
        c=mixc(nt,ramp(nt,w.outputs["Fac"],[(.1,.75),(.6,0.)]),lin(c1),lin("#7C8794"));c=mixc(nt,math_(nt,"MULTIPLY",sceneat(nt,"bl_grip"),.75),c,lin("#FFC233"));K(c,b.inputs["Base Color"]);q=bump(nt,b,w.outputs["Fac"],.8,.10);bump(nt,b,n.outputs[0],.4,.04,q);b.inputs["Roughness"].default_value=.85
        b.inputs["Emission Color"].default_value=lin("#FFB020");K(math_(nt,"MULTIPLY",sceneat(nt,"bl_grip"),.35),b.inputs["Emission Strength"])
    return f
def strand_b(nt,b):
    K=nt.links.new;st=sceneat(nt,"bl_strain");K(mixc(nt,st,lin("#F6C9A8"),lin("#FFFFFF")),b.inputs["Base Color"]);b.inputs["Emission Color"].default_value=lin("#FFF1DC");K(math_(nt,"ADD",.10,math_(nt,"MULTIPLY",st,.55)),b.inputs["Emission Strength"]);b.inputs["Roughness"].default_value=.3
# ---------- build ----------
def sheet(name,X,Y,m,flip=False,col="01_Terrain"):
    Xg,Yg=np.meshgrid(X,Y);V=np.c_[Xg.ravel(),Yg.ravel(),0*Xg.ravel()];o=obj(name,V,grid(len(X),len(Y),flip),m,col);return dict(o=o,x=V[:,0].copy(),y=V[:,1].copy())
def face(name,X,z0,z1,nv,m,y=0.):
    """strip of the cut face between heights z0(x) and z1(x)"""
    T=np.linspace(0,1,nv)[:,None];Z=z0+(z1-z0)*T;Xg=np.broadcast_to(X,Z.shape);o=obj(name,np.c_[Xg.ravel(),np.full(Z.size,y),Z.ravel()],grid(len(X),nv,True),m,"02_Cutters");return dict(o=o,x=Xg.ravel().copy(),z=Z.ravel().copy(),t=np.broadcast_to(T,Z.shape).ravel().copy(),y=np.full(Z.size,y))
def build():
    mx["wipe"]()
    for o in [o for o in D.objects if o.name.startswith("BM_")]: D.objects.remove(o,do_unlink=True)
    rng=np.random.default_rng(5);rnd=random.Random(3)
    M=dict(top=mat("top",top_b,**sss(.25,.5)),corn=mat("corn",corn_b,Roughness=.5,**sss(.30,.3)),live=mat("live",live_b,Roughness=.24,**sss(.25,.2),**{"Coat Weight":.9,"Coat Roughness":.06}),under=mat("under",under_b,Roughness=.28,**sss(.4,.3),**{"Coat Weight":.6}),
      derm=mat("derm",mx["derm_b"],Roughness=.20,**sss(.12,.08),**{"Coat Weight":1.,"Coat Roughness":.05}),fat=mat("fat",ig["fat_b"],Roughness=.24,**sss(.30,.16),**{"Coat Weight":.7,"Coat Roughness":.09}),bone=mat("bone",bone_b,Roughness=.42,**sss(.15,.2)),
      y1=mat("yarnA",yarn_b("#F3F6F9"),**sss(.1,.1)),y2=mat("yarnB",yarn_b("#F08A3C"),**sss(.1,.1)),strand=mat("strand",strand_b),art=mat("artery",None,**{"Base Color":lin("#C8161E"),"Roughness":.2,"Coat Weight":.8,"Emission Color":lin("#E0202A"),"Emission Strength":.12}),
      drop=mat("drop",None,**{"Base Color":lin("#FFC02E"),"Roughness":.08,"Coat Weight":1.,"Emission Color":lin("#FFC233"),"Emission Strength":.55}),nuc=mat("nuc",None,**{"Base Color":lin("#8A2060"),"Roughness":.3,"Emission Color":lin("#C03A80"),"Emission Strength":.25}))
    G["M"]=M
    # fluid: clear honey with a brighter rim
    m=mat("fluid",None,**{"Base Color":lin("#FFD982"),"Roughness":.05,"Coat Weight":1.,"Coat Roughness":.03,"Emission Color":lin("#FFD98A"),"Emission Strength":.45});nt=m.node_tree;b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED");n=N(nt,"ShaderNodeTexNoise",Scale=.7,Detail=3);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);nt.links.new(math_(nt,"ADD",math_(nt,"MULTIPLY",at(nt,"rim"),.50),ramp(nt,n.outputs[0],[(.35,.08),(.7,.20)])),b.inputs["Alpha"]);bump(nt,b,n.outputs[0],.2,.2);m.surface_render_method="BLENDED";m.use_transparent_shadow=False;M["fluid"]=m
    # cell skin: see-through pink bag
    def cell_b(nt,b):
        n=N(nt,"ShaderNodeTexNoise",Scale=2.2,Detail=4);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);tc=N(nt,"ShaderNodeTexCoord");vt=nt.nodes.new("ShaderNodeVectorTransform");vt.vector_type="NORMAL";vt.convert_from="OBJECT";vt.convert_to="WORLD";nt.links.new(tc.outputs["Object"],vt.inputs[0]);ge=nt.nodes.new("ShaderNodeNewGeometry");dt=nt.nodes.new("ShaderNodeVectorMath");dt.operation="DOT_PRODUCT";nm=nt.nodes.new("ShaderNodeVectorMath");nm.operation="NORMALIZE";nt.links.new(vt.outputs[0],nm.inputs[0]);nt.links.new(nm.outputs[0],dt.inputs[0]);nt.links.new(ge.outputs["Incoming"],dt.inputs[1])
        e=math_(nt,"ADD",math_(nt,"SUBTRACT",1.,math_(nt,"ABSOLUTE",dt.outputs["Value"],0.)),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",n.outputs[0],.5),.05))
        nt.links.new(ramp(nt,e,[(.0,"#7E1E5C"),(.075,"#93286A"),(.10,"#EE7F92"),(.35,"#F58E9C"),(.75,"#FBC0BE")]),b.inputs["Base Color"]);bump(nt,b,n.outputs[0],.25,.1);b.inputs["Emission Color"].default_value=lin("#FF8A98");b.inputs["Emission Strength"].default_value=.10
    M["cell"]=mat("cell",cell_b,Roughness=.16,**sss(.3,.1),**{"Coat Weight":1.,"Coat Roughness":.05})
    X=np.r_[np.linspace(-W,-4.4,60)[:-1],np.linspace(-4.4,4.4,330),np.linspace(4.4,W,60)[1:]];Y=np.r_[0,np.cumsum(np.geomspace(.02,1.2,120))];Y=Y[Y<26];G["X"]=X
    wav=np.array([.10*nz(x,0,0,.5,3)+.035*nz(x,0,4,2.2,2) for x in X]);G["wav"]=wav
    t=sheet("BM_Top",X,Y,M["top"]);t["h"]=np.array([.10*nz(x,y,0,.5,3)+.035*nz(x,y,4,2.2,2) for x,y in zip(t["x"],t["y"])]);G["top"]=t
    Yc=Y[Y<4.6];G["ceil"]=sheet("BM_Ceiling",X[59:-59],Yc,M["under"],True,"02_Cutters");q=sheet("BM_Floor",X[59:-59],Yc,M["live"],False,"02_Cutters");q["h"]=np.array([.05*nz(x,y,9,2.6,2) for x,y in zip(q["x"],q["y"])]);G["floor"]=q
    iw=np.array([.05*nz(x,3,2,.9,2) for x in X]);G["corn"]=face("BM_Corn",X,wav,ZI+0*X,22,M["corn"]);G["live"]=face("BM_Live",X,ZI+0*X,ZL+iw*2,26,M["live"])
    Xd=np.linspace(-W*.75,W*.75,1500);nd=170;zt=np.interp(Xd,X,ZL+iw*2);zb=ZD+.10*np.sin(Xd*1.3)+.08*np.sin(Xd*3.1+1);T_=np.linspace(0,1,nd)[:,None];Zd=zt+(zb-.1-zt)*T_;Xg=np.broadcast_to(Xd,Zd.shape);rel,gap,hue=mx["cells"](Xg*.8,Zd*.8+.7);Yd=.05-.075*rel*np.clip(T_/.03,0,1);V=np.c_[Xg.ravel(),Yd.ravel(),Zd.ravel()];o=obj("BM_Dermis",V,grid(1500,nd,True),M["derm"],"02_Cutters");attr(o,"gap",gap.ravel());attr(o,"hue",hue.ravel());attr(o,"inf",np.zeros(len(V)));G["derm"]=dict(o=o,V=V)
    Xf=np.linspace(-7.,7.,760);nf=110;T_=np.linspace(0,1,nf)[:,None];zt=np.interp(Xf*1.55,Xd,zb)/1.55;Zf=zt+(ZF/1.55-.1-zt)*T_;Xg=np.broadcast_to(Xf,Zf.shape);e,gp,hu=ig["fatcells"](Xg,Zf-.2,rng);Yf_=.13-.30*e.reshape(Zf.shape)*np.clip(T_/.02,0,1)-.06*smooth(T_/.15);V=np.c_[Xg.ravel()*1.55,Yf_.ravel(),Zf.ravel()*1.55];o=obj("BM_Fat",V,grid(760,nf,True),M["fat"],"02_Cutters");attr(o,"gap",gp);attr(o,"hue",hu);G["fat"]=dict(o=o,V=V)
    # heel bone: rounded slab
    nb=64;T_=np.linspace(0,1,nb);V=[]
    for q_ in T_:
        a=min(1,q_/.16);V+=[(x,.25-.62*math.sin(a*math.pi/2),ZF+.10*math.sin(x*.5)-.5*(1-math.cos(a*math.pi/2))*.6-6.5*max(0,q_-.10)) for x in np.linspace(-W-3,W+3,240)]
    o=obj("BM_Bone",V,grid(240,nb,True),M["bone"],"05_Mechanisms");G["bone"]=o
    # arrow that rides on the bone and shows which way it slides
    Q=[(-1.5,-.17),(.55,-.17),(.55,-.48),(1.5,0.),(.55,.48),(.55,.17),(-1.5,.17)];V=[(x,y_,z) for y_ in(-.62,-.80) for x,z in Q];k=len(Q);ar=obj("BM_Arrow",V,[list(range(k)),list(range(2*k-1,k-1,-1))]+[(i,i+k,(i+1)%k+k,(i+1)%k) for i in range(k)],mat("arrow",None,**{"Base Color":lin("#FFFFFF"),"Roughness":.35,"Emission Color":lin("#FFFFFF"),"Emission Strength":.35}),"03_Props");ar.data.polygons.foreach_set("use_smooth",[False]*len(ar.data.polygons));bv=ar.modifiers.new("B","BEVEL");bv.width=.05;bv.segments=3;G["arrow"]=ar
    # capillary loops in the dermis, tips just under the living skin
    P=[];G["cap"]=[]
    for x0 in np.arange(-9,9.1,1.28):
        x0+=rnd.uniform(-.2,.2);h=ZL-.12+rnd.uniform(-.06,.04);w=rnd.uniform(.12,.18);P.append(([(x0-w*1.6,-.10,ZD+.15),(x0-w,-.11,ZD+.75),(x0-w*.9,-.12,h-.35),(x0,-.13,h),(x0+w*.9,-.12,h-.35),(x0+w,-.11,ZD+.75),(x0+w*1.8,-.10,ZD+.12)],[.085,.072,.055,.050,.058,.075,.09]));G["cap"].append((x0,h))
    P.append(([(x,-.13,ZD+.08+.10*math.sin(x*.9)) for x in np.linspace(-11,11,24)],[.13*(1+.1*math.sin(i*1.7)) for i in range(24)]));G["caps"]=bs["tube_curve"]("BM_Caps",P,M["art"])
    # strands that tie the roof to the floor
    G["strands"]=[];nS=66;xs=np.linspace(-4.1,4.1,nS)
    for i,x in enumerate(xs):
        o=obj(f"BM_Strand{i:02d}",[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)],M["strand"],"05_Mechanisms");x=x+rnd.uniform(-.03,.03);G["strands"].append(dict(o=o,x=x,y=rnd.uniform(-.10,-.05),b=371.5+abs(x)*2.6+rnd.uniform(-1.2,1.2),r=rnd.uniform(.020,.034),z0=ZI+rnd.uniform(.10,.24),z1=ZI-rnd.uniform(.18,.34),p=rnd.uniform(0,6)))
    # sock: plain weave, threads along x and threads along y whose cut ends face us
    TH=.27;S1=[];S2=[];st=.92;ny=13;A=D.objects.new("BM_Sock",None);coll("03_Props").objects.link(A);G["sock"]=A
    for j in range(ny): S1.append(([(x,.12+j*st,.62+(.25 if (i+j)%2 else -.25)) for i,x in enumerate(np.arange(-W,W+.1,st))],[TH]*len(np.arange(-W,W+.1,st))))
    for i,x in enumerate(np.arange(-W+st/2*0,W+.1,st)): S2.append(([(x,-.28 if j<0 else .12+j*st,.62-(.25 if (i+max(j,0))%2 else -.25)) for j in range(-1,ny)],[TH]*(ny+1)))
    for n_,S_,m_ in(("BM_YarnX",S1,M["y1"]),("BM_YarnY",S2,M["y2"])):
        o=bs["tube_curve"](n_,S_,m_,"03_Props",8);o.parent=A
    # drops of fluid that climb from the vessels
    def ball(n,m,sub=3):
        import bmesh;me=D.meshes.new(n);bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.);bm.to_mesh(me);bm.free();me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.materials.append(m);return me
    md_=ball("BM_drop",M["drop"]);G["drops"]=[]
    caps=[c for c in G["cap"] if abs(c[0])<2.3]
    for i in range(90):
        o=D.objects.new(f"BM_Drop{i:02d}",md_);coll("05_Mechanisms").objects.link(o);c=rnd.choice(caps);G["drops"].append(dict(o=o,c=c,t0=428+30*(i/90)**.8+rnd.uniform(-2,2),dx=rnd.uniform(-.5,.5),r=rnd.uniform(.055,.115),w=rnd.uniform(0,6),d=rnd.uniform(11,16)))
    # floating specks in the fluid
    G["spk"]=[]
    for i in range(40): o=D.objects.new(f"BM_Speck{i:02d}",md_);coll("05_Mechanisms").objects.link(o);G["spk"].append(dict(o=o,u=rnd.uniform(-.85,.85),v=rnd.uniform(.12,.92),y=rnd.uniform(.05,1.6),r=rnd.uniform(.020,.045),p=rnd.uniform(0,6)))
    # fluid body: front window + top skin
    nx,nzv=150,24;G["fl"]=dict(u=np.tile(np.linspace(-1,1,nx),nzv),t=np.repeat(np.linspace(0,1,nzv),nx));o=obj("BM_Fluid",np.c_[G["fl"]["u"],0*G["fl"]["u"],G["fl"]["t"]],grid(nx,nzv),M["fluid"],"05_Mechanisms");G["fl"]["o"]=o
    attr(o,"rim",0*G["fl"]["u"])
    # new cells on the floor: layer 0 sleeps there, 1-4 are its daughters
    mc,mn=ball("BM_cell",M["cell"],4),ball("BM_nuc",M["nuc"],2);G["cells"]=[]
    for ly in range(5):
        for j in range(3):
            for i in range(23):
                x=(i-11)*.285+(.14 if (ly+j)%2 else 0)+rnd.uniform(-.035,.035);y=(.015 if j==0 else .10+j*.30)+rnd.uniform(-.04,.04)*(.3 if j==0 else 1.);a=abs(x);tb=0 if ly==0 else (556+a*24+rnd.uniform(-2,2)) if ly==1 else ((578,591,601)[ly-2]+a*(13,9,6)[ly-2]+rnd.uniform(-3,3))
                if ly>=1 and j>0: tb=max(tb,558+a*22+j*5+ly*5)
                if ly==4 and rnd.random()<.35: continue
                o=D.objects.new(f"BM_Cell{ly}_{j}_{i}",mc);n_=D.objects.new(f"BM_Nuc{ly}_{j}_{i}",mn)
                for q_ in(o,n_): coll("05_Mechanisms").objects.link(q_);q_.visible_shadow=q_ is o
                G["cells"].append(dict(o=o,n=n_,x=x,y=y,ly=ly,t=tb,p=rnd.uniform(0,6),s=rnd.uniform(.90,1.10)))
    G["cam"]=mx["cam"]((0,-14,2),(0,0,0),50,None,"BM_Cam");G["cam"].data.clip_start=.05;mx["lights"]()
    for n,k in(("MX_Soft",5.),("MX_Rim",14.),("MX_Strip",4.5),("MX_Spark",5.)):
        if n in D.lights: D.lights[n].energy*=k
    for n,l in(("MX_Soft",(-7,-11,6)),("MX_Strip",(6,-10,-1)),("MX_Spark",(-3,-13,6)),("MX_Rim",(-5,11,9))): D.objects[n].location=l
    D.lights["MX_Key"].energy=2.6;[setattr(D.lights[q_],"specular_factor",.08) for q_ in("MX_Strip","MX_Soft","MX_Spark") if q_ in D.lights];D.lights["MX_Spark"].use_shadow=False
    l=D.lights.new("MX_In","POINT");l.shadow_soft_size=.5;l.use_shadow=False;l.energy=0;G["inl"]=D.objects.new("MX_In",l);coll("06_Lights").objects.link(G["inl"])
    for k,v in(("ing_sun",0.),("ing_red",0.),("bs_muscle",0.),("bs_nerve",0.),("bs_spark",0.),("bl_hot",0.),("bl_grip",0.),("bl_strain",0.)): SC[k]=v
    ig["LOOKS"]["foot"]=dict(g=[(0.,"#BFE3F2"),(.03,"#DDF3F8"),(.10,"#BFE9FA"),(.26,"#84CFF6"),(.50,"#47A8EC"),(.85,"#3D78D8")],glow="#FFF8DE",b=("#FFFFFF","#EAF8FF","#FFFFFF","#FFF3CC"),rl="#FFE2B0",rr="#A9CCFF");ig["sky"]("foot",.12);bs["unseam"]();_bg={"__name__":"bg"};exec(compile(open(ROOT+r"\blister\scripts\bl_bg.py",encoding="utf8").read(),"bl_bg.py","exec"),_bg);_bg["zack_bg"](SC);return len(D.objects)
CM=curve({256:(0,.62,2.6,0,12,50),262:(0,.60,3.4,0,11,50),276:(0,-1.5,13.2,-4,5,46),296:(0,-1.9,14.6,-3,4,46),322:(0,-1.95,12.6,2,4,46),353:(0,-1.75,10.6,4,4,47),370:(0,-.75,7.0,2,3,52),384:(0,-.62,6.3,0,3,54),411:(.15,-.50,3.5,-9,6,54),428:(0,-.60,6.2,-6,4,54),446:(0,-.50,9.4,-4,5,52),482:(0,.35,15.2,2,8,50),503:(0,.60,15.8,5,9,50),529:(0,.30,13.8,6,8,50),556:(0,-.48,4.0,-5,5,50),590:(.05,-.30,3.3,4,5,50),622:(0,.10,8.0,6,6,50),640:(0,5.2,9.5,3,10,48)})
def pose(f):
    A=SH(f);SC["bl_hot"]=ss(294,304,f)*(1-ss(352,372,f));SC["bl_grip"]=ss(262,266,f)*(1-ss(284,300,f))*(.65+.35*math.sin((f-264)*.45));SC["bl_strain"]=ss(356,368,f)*(1-.85*ss(380,400,f))
    W_=G["wav"];X=G["X"]
    t=G["top"];dd=dome(t["x"],t["y"],f);lift=curve({256:(.10,),262:(.0,),266:(-.07,),405:(-.07,),414:(0.,),432:(7.5,),496:(7.5,),503:(OH(503)+.12,),510:(0.,),640:(0.,)})(f)
    if f>=503: lift=float(dome(0.,0.,f))+.02 if f<517 else float(dome(0.,0.,517))+ease_in(516,530,f,2)*9
    grip=.07*ss(262,266,f)*(1-ss(405,414,f));wv=grip*np.cos(t["x"]*math.pi/.92)*np.cos((t["y"]-.12)*math.pi/.92)*(t["y"]<12);setco(t["o"].data,np.c_[t["x"],t["y"],t["h"]+dd-wv]);dm=smooth(dd/max(.9,OH(f)*.55))*ss(440,478,f);setattr_f(t["o"].data,"dm",dm)
    c=G["corn"];dx=dome(c["x"],0,f);setco(c["o"].data,np.c_[c["x"],c["y"]-.05*np.sin(np.pi*c["t"]),c["z"]+dx-grip*np.cos(c["x"]*math.pi/.92)*(1-c["t"])]);setattr_f(c["o"].data,"dm",smooth(dx/.9)*ss(440,478,f))
    q=G["ceil"];setco(q["o"].data,np.c_[q["x"],q["y"],ZI+dome(q["x"],q["y"],f)]);q=G["floor"];fx=A*float(shw(ZI));Zf=ZI+floor_d(q["x"],q["y"],f)+q["h"]*ss(372,380,f)-.004;setco(q["o"].data,np.c_[q["x"],q["y"],Zf]);setattr_f(q["o"].data,"rx",0*q["x"])
    q=G["live"];w=shw(q["z"]);fl=floor_d(q["x"],0,f);setco(q["o"].data,np.c_[q["x"]+A*w*(1.),q["y"]-.06*np.sin(np.pi*q["t"]),q["z"]+fl*(1-q["t"])]);setattr_f(q["o"].data,"rx",A*w)
    for k in("derm","fat"): V=G[k]["V"];k_=shw(V[:,2]);U=V.copy();U[:,0]+=A*k_;setco(G[k]["o"].data,U)
    G["bone"].location=(A*1.12,0,0);G["caps"].location=(A,0,0)
    v=(SH(f+1)-SH(f-1))/2;g=max(-1.,min(1.,v/.10)) if 299<f<377 else 0.;ar=G["arrow"];vis(ar,abs(g)>.04)
    if abs(g)>.04: ar.matrix_world=Matrix.Translation((A*1.12,0,-5.35))@Matrix.Diagonal((g,1,.55+.45*abs(g),1))
    # strands
    for s in G["strands"]:
        o=s["o"];b=s["b"];br=f>=b;xt=s["x"];zt=s["z0"]+float(dome(xt,0,f));xb=s["x"]+A*.85;zb=s["z1"]+float(floor_d(xb,0,f));on=(f<b+16 or abs(s["x"])<OR(f)*1.02) and f<452;on=on and f>=292;vis(o,on)
        if not on: continue
        g=ss(292,304,f);n=14;u=np.linspace(0,1,n);P0=np.array([xt,s["y"],zt]);P1=np.array([xb,s["y"],zb])
        if not br: C_=P0+(P1-P0)*u[:,None];C_[:,0]+=.03*np.sin(u*math.pi*2+s["p"])*(1-min(1,abs(A)/1.5));r=s["r"]*g*(1-.45*min(1,np.linalg.norm(P1-P0)/2.6)*np.sin(u*math.pi));Vv,Ff=tube(C_,r)
        else:
            e=1-math.exp(-(f-b)/2.2);L=.46-.26*e;wg=.16*math.sin((f-b)*1.1+s["p"])*math.exp(-(f-b)/6.);d0=np.array([A*.35*(1-e)+wg,0,-1.]);d0/=np.linalg.norm(d0);d1=np.array([-A*.35*(1-e)-wg,0,1.]);d1/=np.linalg.norm(d1);fa=1-ss(424,450,f);cu_=np.c_[.10*np.sin(u*2.4+s["p"])*u,0*u,0*u]
            a_=tube(P0+d0*(u*L*fa)[:,None]+cu_,s["r"]*(1-.55*u)*fa);b_=tube(P1+d1*(u*L*.8*fa)[:,None]-cu_,s["r"]*(1-.55*u)*fa);Vv=np.vstack([a_[0],b_[0]]);Ff=np.vstack([a_[1],b_[1]+len(a_[0])])
        ig["put"](o,Vv,Ff)
    # sock
    S=G["sock"];vis_=f<432 or 496<=f<531
    for o in S.children: vis(o,vis_)
    S.matrix_world=Matrix.Translation((0,0,lift+.02))@Matrix.Rotation(math.radians(3*ss(414,432,f)),4,"Y")
    # fluid
    F=G["fl"];lv=FL(f);o=F["o"];vis(o,lv>.01);R=OR(f)*.995
    if lv>.01:
        x=F["u"]*R;lo=ZI+floor_d(x,0,f);hi=ZI+dome(x,0,f);top=lo.min()+(hi.max()-lo.min())*lv+.05*np.sin(x*2.2+f*.45)*(1-lv)*2*min(1,lv*5);hz=np.minimum(hi,np.maximum(lo,top));z=lo+(hz-lo)*F["t"];setco(o.data,np.c_[x,np.full(len(x),-.015),z]);e=np.minimum(F["t"],1-F["t"])*np.maximum(hz-lo,1e-3);setattr_f(o.data,"rim",np.exp(-e/.10))
    for s in G["spk"]:
        on=lv>.9;vis(s["o"],on)
        if on: x=s["u"]*R*.95;lo=ZI+float(floor_d(x,0,f));hi=ZI+float(dome(x,0,f));z=lo+(hi-lo)*(s["v"]+.03*math.sin(f*.05+s["p"]));s["o"].matrix_world=Matrix.Translation((x+.05*math.sin(f*.04+s["p"]*2),s["y"]*.4+.05,z))@Matrix.Scale(s["r"]*ss(470,486,f),4)
    for s in G["drops"]:
        a=(f-s["t0"])/s["d"];on=0<a<1;vis(s["o"],on)
        if on: x0,h=s["c"];z=h+.05+(ZI+.05-h+.35*OH(f))*a**1.2;r=s["r"]*min(1,a*5,(1-a)*5+.2);s["o"].matrix_world=Matrix.Translation((x0+A+s["dx"]*a+.05*math.sin(a*9+s["w"]),-.16,z))@Matrix.Diagonal((r*.85,r*.85,r*1.35,1))
    # cells
    for c in G["cells"]:
        wk=ss(540,556,f);a=ease_out(c["t"],c["t"]+11,f,3) if c["ly"] else 1.;on=f>=528 and (a>0 if c["ly"] else wk>0) and (c["ly"]==0 or f>c["t"]);vis(c["o"],on);vis(c["n"],False)
        if not on: continue
        x=c["x"];y=c["y"];z0=ZI+float(floor_d(x,y,f))+.06;z=z0+.205*max(0,c["ly"]-1+a) if c["ly"] else z0;s=.155*c["s"];sq=0.
        if c["ly"]==0: s*=.35+.65*wk
        st=math.sin(a*math.pi)*.45 if c["ly"] else 0.;ch=.04*math.sin(f*.11+c["p"]);M_=Matrix.Translation((x+.02*math.sin(f*.07+c["p"]),y,z));c["o"].matrix_world=M_@Matrix.Diagonal((s*(1.0-.25*st+ch),s*.95,s*(.92+st-ch)*(.5+.5*a),1));k=s*.42*(.6+.4*a);c["n"].matrix_world=M_@Matrix.Diagonal((k,k,k*(1+st),1))
    G["inl"].location=(0,.9,ZI+.5*OH(f)+.1);G["inl"].data.energy=70*ss(440,480,f)+25*ss(376,384,f)*(1-ss(430,450,f));G["inl"].data.color=(1.,.80,.50) if f>440 else (1.,.55,.45)
    x,z,d,az,el,ln=[float(v) for v in CM(f)];x+=A*.10*(f<400);rig(G["cam"],(x,0,z),d,az,el,ln,0,f,[(264,3,.004),(376,3,.011),(510,3,.005)],.0008);cd=G["cam"].data;cd.dof.use_dof=True;cd.dof.focus_distance=d;cd.dof.aperture_fstop=d*.10
    bpy.context.view_layer.update()
def tube(C_,r,nr=10):
    C_=np.asarray(C_);n=len(C_);r=np.broadcast_to(r,n);T=np.gradient(C_,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;B=np.array([0,-1.,0]);S_=np.cross(T,B);S_/=np.linalg.norm(S_,axis=1)[:,None]+1e-9;a=np.linspace(0,2*math.pi,nr,endpoint=False);V=(C_[:,None]+S_[:,None]*(np.cos(a)[None,:,None]*r[:,None,None])+B[None,None]*(np.sin(a)[None,:,None]*r[:,None,None])).reshape(-1,3);return V,ig["tubefaces"](n,nr)
def build_all(): return build()
