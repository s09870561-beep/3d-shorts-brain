"""Arm set animation: S01-S02 (f1-120) and S10-S11, S13-S14 (f672-782, f824-931). build() once, then pose(frame)."""
import bpy,bmesh,math,random,sys,numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=r"D:\3d shorts";sys.path.insert(0,R+r"\skintag\scripts");import importlib,animlib;importlib.reload(animlib);from animlib import *
ar={"__name__":"arm"};exec(compile(open(R+r"\skintag\scripts\arm_set.py",encoding="utf8").read(),"arm_set.py","exec"),ar);mx=ar["mx"]
D=bpy.data;SC=bpy.context.scene;S=ar["S"];lin=mx["lin"];coll=mx["coll"];N=mx["N"];mixc=mx["mixc"];at=mx["at"];ramp=mx["ramp"];obc=mx["obc"];bump=mx["bump"]
X1,X2=.085,.172          # tag 1 (ripped) and tag 2 (frozen) along the arm
G={}
def src(b,n): return b.inputs[n].links[0].from_socket
def skin2(nt,b):
    ar["skin_b"](nt,b);c=src(b,"Base Color");r=src(b,"Roughness");w=at(nt,"wound");n=N(nt,"ShaderNodeTexNoise",Scale=900,Detail=4);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"])
    c=mixc(nt,w,c,ramp(nt,n.outputs[0],[(.3,"#4E0A0C"),(.6,"#8E1A1B"),(.8,"#B83A34")]));r=math_(nt,"SUBTRACT",r,math_(nt,"MULTIPLY",w,.28))
    # frost: grows outward from tag 2, ragged edge
    f=N(nt,"ShaderNodeTexNoise",Scale=420,Detail=6,Roughness=.65);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);e=math_(nt,"ADD",math_(nt,"SUBTRACT",oat(nt,"frost"),at(nt,"r2")),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",f.outputs[0],.5),.016));fr=ramp(nt,math_(nt,"MULTIPLY",e,130.),[(.0,0.),(.9,.88)])
    c=mixc(nt,fr,c,lin("#E3F2F8"));nt.links.new(c,b.inputs["Base Color"]);nt.links.new(r,b.inputs["Roughness"]);q=src(b,"Normal");bump(nt,b,math_(nt,"MULTIPLY",f.outputs[0],fr),.5,.0012,q)
def tag2(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=650,Detail=5);nt.links.new(obc(nt,(S,S,S)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.3,"#6A4034"),(.7,"#8E5D4C")]);c=mixc(nt,at(nt,"base"),c,lin("#A56C5A"))
    c=mixc(nt,oat(nt,"dark"),c,ramp(nt,n.outputs[0],[(.3,"#2A1B17"),(.7,"#4E362F")]));c=mixc(nt,math_(nt,"MULTIPLY",at(nt,"raw"),oat(nt,"torn")),c,ramp(nt,n.outputs[0],[(.3,"#5E0D0F"),(.55,"#A3201F"),(.75,"#D0655A")]))
    f=N(nt,"ShaderNodeTexNoise",Scale=420,Detail=6,Roughness=.65);nt.links.new(obc(nt,(S,S,S)),f.inputs["Vector"]);e=math_(nt,"ADD",math_(nt,"SUBTRACT",math_(nt,"MULTIPLY",oat(nt,"frost"),2.2),.75),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",f.outputs[0],.5),1.6));fr=ramp(nt,e,[(.25,0.),(.75,.94)])
    c=mixc(nt,fr,c,ramp(nt,f.outputs[0],[(.34,"#7FBCDA"),(.50,"#B5DDEE"),(.66,"#EAF6FB")]));nt.links.new(c,b.inputs["Base Color"]);p=bump(nt,b,n.outputs[0],.18,.0004/S);bump(nt,b,math_(nt,"MULTIPLY",f.outputs[0],fr),.55,.0011/S,p)
    nt.links.new(ramp(nt,n.outputs[0],[(.3,.30),(.7,.46)]),b.inputs["Roughness"])
def glove_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=160,Detail=4);nt.links.new(obc(nt,(1,1,.4)),n.inputs["Vector"]);nt.links.new(ramp(nt,n.outputs[0],[(.3,"#2E6FB8"),(.7,"#3F86CC")]),b.inputs["Base Color"]);bump(nt,b,n.outputs[0],.30,.0012);b.inputs["Roughness"].default_value=.40
def anchor(V,x): ok=abs(V[:,0]-x)<.004;k=np.flatnonzero(ok)[np.argmax(V[ok,2])];return Vector(V[k])
def lathe(name,prof,m,n=40):
    """profile [(axial,radius)] along +Z"""
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for z,r in prof for i in range(n)];F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    o=mx["obj"](name,V,F,m,"03_Props");b=o.modifiers.new("B","BEVEL");b.width=.0004;b.segments=2;b.limit_method="ANGLE";return o
def build():
    G.clear();ob=ar["base"]();ar["wipe"]();V=co(ob.data);A1,A2=anchor(V,X1),anchor(V,X2);me=ob.data.copy();me.name="AR_Arm";mk=mx["mat"];s=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
    MS=dict(skin=mk("ARskin",skin2,**s(.22,.004)),tag=mk("ARtag",tag2,**s(.12,.4)),metal=mk("ARmetal",ar["metal_b"],**{"Metallic":.65}),hair=mk("ARhair",None,**{"Base Color":lin("#6A4532"),"Roughness":.6,"Alpha":.62}),
      blood=mk("ARblood",None,**{"Base Color":lin("#8E0B10"),"Roughness":.08,"Coat Weight":.6}),glove=mk("ARglove",glove_b,**s(.10,.003)),steel=mk("ARsteel",None,**{"Base Color":lin("#B9C2C8"),"Metallic":.9,"Roughness":.28}),brass=mk("ARbrass",None,**{"Base Color":lin("#C79A55"),"Metallic":.9,"Roughness":.30}),body=mk("ARbody",None,**{"Base Color":lin("#E4EAEC"),"Roughness":.35}))
    bm=bmesh.new();bm.from_mesh(me)
    for A in(A1,A2):
        for rad in(.034,.020,.011):
            E=[e for e in bm.edges if ((e.verts[0].co+e.verts[1].co)/2-A).length<rad];bmesh.ops.subdivide_edges(bm,edges=E,cuts=1,use_grid_fill=True,smooth=.0)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free()
    V=co(me);me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.materials.append(MS["skin"]);arm=D.objects.new("AR_Arm",me);coll("01_Terrain").objects.link(arm)
    nr=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get("normal",nr);nr=nr.reshape(-1,3);setattr_f(me,"under",np.clip(1-(nr[:,2]-.02)/.95,0,1)*(nr[:,1]<.2));setattr_f(me,"r2",np.linalg.norm(V-np.array(A2),axis=1))
    for a in("blanch","red","wound"): setattr_f(me,a,np.zeros(len(V)))
    G.update(A1=A1,A2=A2,arm=arm,V0=V,d=V-np.array(A1),d2=V-np.array(A2),nr=nr)
    G["bvh"]=BVHTree.FromPolygons([Vector(v) for v in V],[p.vertices for p in me.polygons])
    # hairs -> mesh so they can ride on the moving skin
    ar["hairs"](arm,A1,MS["hair"]);h=D.objects["AR_Hair"];hm=D.meshes.new_from_object(h.evaluated_get(bpy.context.evaluated_depsgraph_get()));D.objects.remove(h,do_unlink=True)
    H=co(hm);isl=np.linalg.norm(H-np.array(A2),axis=1);hm.name="AR_HairM";h=D.objects.new("AR_Hair",hm);h.visible_shadow=False;coll("03_Props").objects.link(h)
    if not hm.materials: hm.materials.append(MS["hair"])
    G.update(hair=h,H0=H)
    # tag: static outline arrays, shaped per frame
    RW,LW,CX,TOP,nz=mx["RW"],mx["LW"],mx["CX"],mx["TOP"],mx["nz"];zz=np.linspace(-.22,TOP,90);nt=64;Z=np.repeat(zz,nt);T=np.tile(2*np.pi*np.arange(nt)/nt,len(zz));w=RW(Z)*(1+np.cos(T))/2+LW(Z)*(1-np.cos(T))/2
    lump=np.array([1+min(1,max(0,(z-.3)/.5))*(.50*nz(math.cos(t)*1.1,math.sin(t)*1.1,z*.9,1.,2)+.05*nz(math.cos(t)*2,math.sin(t)*2,z*1.8,1.3,2)) for z,t in zip(Z,T)])
    G.update(Z=Z,bx=np.cos(T)*w*lump*1.1*1.42,by=np.sin(T)*w*lump*1.1,cx=CX(Z));F=[(j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i) for j in range(len(zz)-1) for i in range(nt)]+[tuple(range(nt-1,-1,-1))]
    for i,nm in enumerate(("AR_Tag","AR_Tag2")):
        t=mx["obj"](nm,tagshape(0,0),F,MS["tag"],"03_Props");setattr_f(t.data,"base",np.clip(1-(Z-.02)/.55,0,1));setattr_f(t.data,"raw",np.clip((.10+.07*np.sin(T*3+1)+.05*np.sin(T*7)-Z)/.06,0,1));oprop(t,frost=0,dark=0,torn=0);G["tag%d"%(i+1)]=t
    # tweezers
    with D.libraries.load(R+r"\assets\skintag\tweezers\fcd6df10.blend") as (a,b): b.objects=["flat nose tweezers"]
    tw=b.objects[0];tw.name="AR_Tweezers";tw.parent=None;coll("03_Props").objects.link(tw);W=co(tw.data);s=np.clip((W[:,1]+.0691)/.1375,0,1);W[:,2]-=.0014+.0091*s;bl=np.where(W[:,2]>0,1.,-1.)
    sb=np.linspace(0,1,15);ib=np.array([min([abs(z) for z,q in zip(W[:,2],s) if abs(q-c)<.05] or [np.nan]) for c in sb]);ok=~np.isnan(ib);inn=np.interp(s,sb[ok],ib[ok]);tw.data.materials.clear();tw.data.materials.append(MS["metal"]);setattr_f(tw.data,"blade",bl)
    bv=tw.modifiers.new("Bevel","BEVEL");bv.width=.0003;bv.segments=2;bv.limit_method="ANGLE";G.update(tw=tw,W=W,tws=s,bl=bl,inn=inn,jaw=None)
    ax=Vector(ar["TWAX"]).normalized();z_=Vector(ar["TWJAW"]);z_=(z_-ax*z_.dot(ax)).normalized();yy=-ax;G["twR"]=Matrix((yy.cross(z_),yy,z_)).transposed().to_4x4();G["ax"]=ax
    # blood drops
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1);sp=D.meshes.new("AR_Sphere");bm.to_mesh(sp);bm.free();sp.polygons.foreach_set("use_smooth",[True]*len(sp.polygons));sp.materials.append(MS["blood"])
    for n in("bead","drop"): o=D.objects.new("AR_"+n,sp);coll("05_FX").objects.link(o);vis(o,False);G[n]=o
    # doctor: gloved hand holding a cryo pen
    hd,tips=hand(R,MS["glove"],CURL,SPREAD);coll("04_Characters").objects.link(hd);G["hand"]=hd;G["tips"]=tips
    pen=[lathe("AR_Pen0",[(0,.0008),(.0005,.0012),(.010,.0016),(.020,.0016),(.0205,.0032),(.027,.0040),(.0275,.0001)],MS["brass"]),lathe("AR_Pen1",[(.0265,.0001),(.0265,.0062),(.034,.0078),(.0345,.0070),(.037,.0070),(.0375,.0080),(.150,.0080),(.1505,.0001)],MS["body"]),lathe("AR_Pen2",[(.041,.0083),(.046,.0083)],MS["steel"])];G["pen"]=pen
    G["puff"]=cards(mx,"AR_Puff",54,puff_mat(mx,"AR_PuffM"),"05_FX")
    mx["world"]();G["key"],G["soft"],G["rim"]=lights(A1);mx["cam"](A1+Vector((0,-.2,.05)),A1,50,None,"AR_Cam").data.clip_start=.004;G["cam"]=D.objects["AR_Cam"];G["wb"]=[n for n in SC.world.node_tree.nodes if n.type=="BACKGROUND"]
    G["wb0"]=[n.inputs[1].default_value for n in G["wb"]];G["last"]=None;return dict(A1=tuple(A1),A2=tuple(A2),verts=len(V),tips={k:tuple(round(x,3) for x in v) for k,v in tips.items()})
def lights(A):
    L=mx["light"];return L("AKey","SUN",A+Vector((.5,-.6,.9)),A,2.2,"#FFF6EC",math.radians(5)),L("ASoft","AREA",A+Vector((.05,-.45,-.02)),A-Vector((0,0,.03)),2.2,"#F3F6FF",(.5,.35)),L("ARim","AREA",A+Vector((-.25,.45,.35)),A,1.6,"#CFEFFF",(.4,.3))
GZ,HG=.95,.34
def tagshape(grip,tens,shr=0.):
    Z=G["Z"];sq=grip*.60*np.exp(-((Z-GZ)/.5)**2);x=G["bx"]*(1+sq*.45);y=G["by"]*(1-sq);lim=HG+.8*np.maximum(0,abs(Z-GZ)-.38)+9*(1-grip);y=np.sign(y)*np.minimum(abs(y),lim-.06*np.exp(-abs(y)))
    k=np.exp(-np.maximum(Z-.30,0)/.25)*tens;x=G["cx"]+x*(1-.30*k);y=y*(1-.30*k);z=Z*(1+.10*grip)+.35*tens*np.clip((Z+.1)/.6,0,1)
    if shr: f=1-.30*shr;x=G["cx"]*(1-.2*shr)+(x-G["cx"])*f*(1-.07*shr*np.sin(Z*7+np.arctan2(G["by"],G["bx"])*3));y=y*f;z=z*(1-.18*shr)
    return np.c_[x,y,z]
def ragged(P):
    Z=G["Z"];a=np.arctan2(G["by"],G["bx"]);k=np.clip((.10-Z)/.30,0,1);j=1+k*(.45*np.sin(a*5+1)+.30*np.sin(a*9+2.4)+.2*np.sin(Z*38+a*3));P=P.copy();P[:,0]=G["cx"]+(P[:,0]-G["cx"])*j*.85;P[:,1]*=j*.85;P[:,2]+=k*(.10*np.sin(a*4+.5)+.06*np.sin(a*7));return P
CURL=dict(index=(40,36,14),middle=(52,62,30),ring=(62,72,38),pinky=(64,72,38),thumb=(0,-8,-12));SPREAD={"index":0}
# ---------- timing ----------
tent=curve({1:0,6:.0002,10:.0018,18:.0052,26:.0071,30:.0074,32.5:.0090,34:.0100})
jaw_open=curve({1:.80,3:.55,7:0,8:0})
def tent_at(f):
    if f>=905: return 0.
    if f<34: return tent(f)
    u=f-34;return .0100*math.exp(-u/2.0)*math.cos(u*.95) if u<22 else 0.
# tweezers + tag after rip 1: offset (m), tilt about x (deg), tilt about z
lift=curve({34:(0,0,0,0,0),36:(.0010,-.0010,.0110,-4,3),40:(.0040,-.0040,.0260,-9,6),45:(.0025,-.0060,.0290,-8,4),52:(.0005,-.0120,.0330,-12,2),70:(-.0060,-.0330,.0420,-52,-6),92:(-.0070,-.0340,.0430,-58,-9),98:(-.0060,-.0320,.0450,-54,-9),112:(.0200,-.0150,.1200,-30,0)})
# camera: aim offset from the given anchor (x,y,z), distance, azimuth, elevation, lens, roll
C1=curve({1:(0,0,.0085,.206,-19,26,50,-6),10:(0,0,.0082,.202,-17,27,50,-7.5),33:(0,0,.0085,.186,-12.5,30,50,-10),40:(.001,0,.0125,.186,-11,28,50,-9),52:(0,-.003,.0215,.190,-9.5,23,50,-7),70:(-.003,-.022,.0395,.138,-7,12,48,-4),92:(-.003,-.024,.0405,.128,-5,10,48,-3),98:(-.002,-.018,.0350,.140,-5,14,47,-3),106:(0,0,.0100,.130,-8,34,42,12),113:(0,0,.0015,.070,-14,52,37,48),121:(0,0,.0005,.030,-20,64,35,95)})
C2=curve({668:(0,0,.002,.060,34,66,40,-170),680:(0,0,.004,.105,26,58,42,-118),690:(0,0,.010,.200,16,38,46,-42),702:(.020,0,.033,.300,9,23,50,-8),720:(.018,0,.030,.282,6,23,50,-7.5),741:(.010,0,.0200,.232,2,24,52,-7),765:(0,0,.0085,.168,-3,25,58,-6),783:(0,0,.008,.158,-5,25,60,-5.5),
  822:(0,0,.004,.040,-6,16,50,-4),830:(0,0,.005,.085,-6,20,56,-5),845:(0,0,.0068,.158,-6,25,60,-6),877:(0,0,.0068,.150,-8,25,60,-6),904:(0,0,.0055,.152,-10,26,58,-6),911:(0,0,.0055,.156,-11,26,57,-6)})
def slide(f): return 0. if f<911 else ss(910,933.5,f)/ss(910,933.5,931)
def camera(f):
    A1,A2=G["A1"],G["A2"]
    if f<=200: c=list(C1(f));A=A1;hits=((34,3.2,.012),)
    elif f<911: c=list(C2(f));A=A2;hits=()
    else: u=slide(f);a,b=C2(911),C1(1);c=list(a+(b-a)*u);A=A2.lerp(A1,u);hits=();c[3]+=.020*math.sin(math.pi*u)
    aim=A+Vector(c[:3]);foc=c[3]-.002;fs=6. if c[3]>.12 else 9.
    if 52<=f<=100: foc=(G["cam"].matrix_world.translation-G["tagc"]).length if G.get("tagc") else foc
    rig(G["cam"],aim,c[3],c[4],c[5],c[6],c[7],f,hits,.0009 if 1<f<920 else .0009*0,None);return c,A,foc,fs
def twmat(grab,g=None): m=Matrix.Translation(grab-G["ax"]*.0035)@G["twR"]@Matrix.Scale(1.7,4)@Matrix.Translation((0,-.0684,0));return (g@m) if g else m
def setjaw(op):
    j=round((HG*S+op*.0105)/1.7,7)
    if j==G["jaw"]: return
    G["jaw"]=j;W=G["W"].copy();s=G["tws"];W[:,2]+=G["bl"]*(j*np.clip(s*1.15,0,1)+.0003*np.sin(np.pi*s)-G["inn"])*np.clip(s/.15,0,1);setco(G["tw"].data,W)
def skin(f):
    t=tent_at(f);w=ss(34,36,f) if f<400 else 0.;m2=ss(905,909,f);heal=1.;key=(round(t,6),round(w,3),round(m2,3))
    if key==G["last"]: return
    G["last"]=key;P=np.array(Vector((.18,0,1)).normalized())
    def field(d):
        r=np.sqrt(d[:,0]**2+d[:,1]**2+(d[:,2]*.8)**2);g=np.exp(-np.maximum(r-.0011,0)/.0068)*(1+.16*np.sin(np.arctan2(d[:,1],d[:,0])*5+1.2)*np.exp(-((r-.009)/.005)**2));z=-.0013*np.exp(-(r/.0017)**4)+.0005*np.exp(-((r-.0025)/.0008)**2)
        return r,np.outer(t*g,P)+np.c_[np.zeros((len(d),2)),z*w]
    d=G["d"];r,dv=field(d);me=G["arm"].data;setco(me,G["V0"]+dv);q=max(0,t)/.010;ang=np.arctan2(d[:,1],d[:,0]);n=np.sin(ang*5+.6)*.12+np.sin(ang*3)*.10;r2=np.linalg.norm(G["d2"],axis=1)
    setattr_f(me,"blanch",np.clip(q*.85*np.exp(-((r-.0055)/.0032)**2)*(.75+.25*np.sin(ang*3+1)),0,1))
    setattr_f(me,"red",np.clip(q*.95*np.exp(-(np.hypot(d[:,0]+.0036,(d[:,1]+.0028)*.9)/.0036)**2)+w*.55*np.exp(-(r/.0052)**2)+m2*.42*np.exp(-(r2/.0022)**2),0,1))
    setattr_f(me,"wound",w*np.clip((.0022*(1+n)-r)/.0004,0,1));setco(G["hair"].data,G["H0"]+field(G["H0"]-np.array(G["A1"]))[1])
def ground(x,y):
    h=G["bvh"].ray_cast(Vector((x,y,.2)),Vector((0,0,-1)));return h[0],h[1]
def tagrot(U):
    z=Vector((0,0,1));U0=(Vector((.18,0,1)).normalized()*.35+z).normalized();spin=z.rotation_difference(U0).inverted()@U0.to_track_quat("Z","Y");return (z.rotation_difference(U)@spin).to_matrix().to_4x4()
def pose(f):
    A1,A2=G["A1"],G["A2"];t=tent_at(f);late=f>900;up=Vector((.18,0,1)).normalized();skin(f)
    # tag 1 + tweezers
    grip=ss(4,9,f) if not late else 0.;tt=t if f<34 else (0. if late else .0100);T=A1+up*(max(tt,0)-.0004)*(1 if not late else 0)-Vector((0,0,.0004 if late else 0));q=min(1,max(0,tt)/.004);U=(up*.35*q+Vector((0,0,1))).normalized();rot=tagrot(U)
    ten=.0 if late else (ss(8,33,f)*.8 if f<34 else .8*math.exp(-(f-34)/1.5));tag=G["tag1"];vis(tag,f<120 or f>880);tg=Matrix.Translation(T)@rot@Matrix.Scale(S,4)
    setco(tag.data,ragged(tagshape(grip,ten)) if 34<=f<200 else tagshape(grip,ten));grab=T+rot.to_3x3()@Vector((float(mx["CX"](GZ))*S*1.2,0,GZ*S*1.1+.35*S*ten*.9));g=None
    if 34<=f<200: l=lift(f);g=Matrix.Translation(grab+Vector(l[:3]))@Matrix.Rotation(math.radians(l[3]),4,"X")@Matrix.Rotation(math.radians(l[4]),4,"Z")@Matrix.Translation(-grab)
    tag.matrix_world=(g@tg) if g else tg;oprop(tag,torn=1. if 34<=f<200 else 0.);G["tagc"]=tag.matrix_world@Vector((0,0,.8))
    tw=G["tw"];vis(tw,f<120 or f>=918);off=0. if f<900 else 0.
    if f>=900: setjaw(.80);tw.matrix_world=twmat(grab+G["ax"]*(.0060+.130*(1-ease_out(917,932.5,f,2.2))+.0))
    else: setjaw(jaw_open(f));tw.matrix_world=twmat(grab+G["ax"]*.0060*(1-ss(0,7,f)),g)
    # blood: bead in the hole, one drop off the torn stalk
    b=G["bead"];k=ss(40,86,f) if f<200 else 0;vis(b,k>.02)
    if k>.02: b.matrix_world=Matrix.Translation(A1+Vector((.0002,-.0003,-.0012+.0012*k)))@Matrix.Diagonal((.0017*k+.0003,.0016*k+.0003,.0011*k+.0002,1))
    dp=G["drop"];on=56<=f<92;end=tag.matrix_world@Vector((0,0,-.24));
    if f<74: s_=.00095*ss(54,73,f);p=end+Vector((0,0,-s_*.7));sc=(s_,s_,s_*1.25)
    else: u=(f-74)/30;p=(lift(74) is not None and G.get("dropv",end))-Vector((0,0,.5*2.6*u*u+.0007));sc=(.0009,.0009,.00115)
    if f<74: G["dropv"]=end.copy()
    elif "dropv" not in G: G["dropv"]=end.copy()
    h=ground(p.x,p.y)[0];on=on and not(h and p.z<h.z);vis(dp,on)
    if on: dp.matrix_world=Matrix.Translation(p)@Matrix.Diagonal((*sc,1))
    # tag 2: frozen, dark, falls
    t2=G["tag2"];fr=ss(722,751,f)*(1-ss(800,820,f));dk=ss(833,848,f);vis(t2,600<f and f<932);sh=ss(833,850,f)*.75+.25*ss(868,900,f);setco(t2.data,tagshape(0,0,sh));oprop(t2,frost=fr,dark=dk);oprop(G["arm"],frost=.034*ss(724,762,f)*(1-ss(800,820,f))-.02)
    n2=Vector((0,0,1));base=A2-Vector((0,0,.0004));tilt=0;pos=base
    if f>=893:
        tilt=-14*ss(893,904,f)
        if f>904:
            u=f-904;yy=-.0022*u-.00022*u*u;gr,gn=ground(A2.x-.0006*u,A2.y+yy);gr=gr or (A2+Vector((0,-.05,-.06)));hop=.0052*abs(math.sin(math.pi*min(1,u/5)))*(1 if u<5 else 0)+.0028*(math.sin(math.pi*(u-5)/4) if 5<=u<9 else 0);tilt=-14-100*ss(0,5,u)-14*max(0,u-5);pos=Vector((gr.x,gr.y,gr.z+hop+.0030*ss(1,5,u)))
    t2.matrix_world=Matrix.Translation(pos)@Matrix.Rotation(math.radians(-tilt),4,"X")@Matrix.Scale(S,4)
    c,A,foc,fs=camera(f);G["cam"].data.dof.use_dof=True;G["cam"].data.dof.focus_distance=max(.01,foc);G["cam"].data.dof.aperture_fstop=fs
    doctor(f);vapour(f)
    # weeks pass: the sun crosses twice
    k=0.;warm=0.;sx,sy,sz=.5,-.6,.9
    if 876<f<900: u=((f-877)/11.)%1.;k=ss(876.2,882.5,f)*(1-ss(896,899,f));a=(u-.5)*2.3;sx,sy,sz=(1-k)*.5+k*math.sin(a)*1.0,-.6,(1-k)*.9+k*(.12+.85*math.cos(a));warm=k*abs(a)/1.15
    G["key"].rotation_euler=(-Vector((sx,sy,sz))).to_track_quat("-Z","Y").to_euler();G["key"].data.energy=2.2*(1+.15*k-.55*warm*k);G["key"].data.color=tuple(np.array(lin("#FFF6EC")[:3])*(1-warm*.8)+np.array(lin("#FFB778")[:3])*warm*.8)
    for n,v in zip(G["wb"],G["wb0"]): n.inputs[1].default_value=v*(1-.16*warm)
PENDIR=Vector((.62,-.30,.72)).normalized()     # from the tag up to the hand
HROLL=132.
def doctor(f):
    on=694<f<782;H=G["hand"]
    for o in [H]+G["pen"]: vis(o,on)
    if not on: return
    A2=G["A2"];e=1-ease_out(696,711,f,3);out=ease_in(764,782,f,2);w=.0010*math.sin(f*.21);tip=A2+Vector((.001,0,.0085))+PENDIR*(.024+.17*e+.10*out)+Vector((w,0,w*.6))
    z=PENDIR;x=Vector((0,-1,0));x=(x-z*x.dot(z)).normalized();M=Matrix((x,z.cross(x),z)).transposed().to_4x4();M=Matrix.Translation(tip)@M
    for o in G["pen"]: o.matrix_world=M
    H.matrix_world=M@Matrix.Rotation(math.radians(HROLL),4,"Z")@G["handfit"]
def fit_hand():
    """pen-grip: the pinch of thumb and index sits on the pen barrel, 48 mm from the tip; the barrel rests in the web of the thumb"""
    t=G["tips"];P=(t["index"]+t["thumb"])/2;web=Vector((.040,.030,-.045));z=(web-P).normalized();x=(t["index"]-t["thumb"]);x=(x-z*x.dot(z)).normalized();B=Matrix((x,z.cross(x),z)).transposed().to_4x4();B.translation=P;G["handfit"]=Matrix.Translation((0,0,.043))@B.inverted()
def vapour(f):
    A2=G["A2"];cam=G["cam"];tip=A2+Vector((.001,0,.0085))+PENDIR*.024;rnd=random.Random(3);P=G["puff"]
    for i,o in enumerate(P):
        a0,a1,a2,a3,a4=[rnd.random() for _ in range(5)]
        if i<44:
            t0=721+i*1.12;u=f-t0;L=24+8*a0
            if not(0<=u<L): vis(o,False);continue
            k=min(1,u/4.);hit=A2+Vector((0,0,.006));p=tip.lerp(hit,k);th=a1*6.283;v=max(0,u-3.5);rr=.030*(1-math.exp(-v/9))*(.5+a2);p=p+Vector((math.cos(th)*rr*1.2,math.sin(th)*rr*.7-.004*(v>0),.010*(1-math.exp(-v/12))*a3+.0006*v*a4));sz=.0022+.0050*k+.026*(1-math.exp(-v/11));a=(.46 if v<=0 else .30)*min(1,u/1.5)*(1-(u/L))**.8
            set_card(o,cam,p,sz,a,th+u*.02*(1 if a2>.5 else -1),i*3.17+f*.012)
        else:
            u=ss(763+a0*6,780,f)
            if u<=0 or f>784: vis(o,False);continue
            M=cam.matrix_world;c=M@Vector(((a1-.5)*.055,(a2-.5)*.10-.03*(1-u),-.085-.04*a3));set_card(o,cam,c,.035+.030*u,.75*u,a4*6+f*.008,i*3.17+f*.01)
def speed_points(f):
    """points whose screen motion decides how many blur samples a frame needs"""
    P=[G["A1"] if f<200 or f>=911 else G["A2"],(G["A1"] if f<200 or f>=911 else G["A2"])+Vector((.03,0,0))]
    if f<120: P.append(G["tagc"])
    if f>=918: P.append(G["tw"].matrix_world@Vector((0,.0684,0)))
    if 694<f<716 or 764<f<782: P.append(G["pen"][0].matrix_world.translation.copy())
    if 903<f<916: P.append(G["tag2"].matrix_world.translation.copy())
    return P

def subs(f): return 9 if 34<=f<=39 or 97<=f<=103 or 918<=f<=925 else 6 if 700<=f<=704 or 926<=f<=929 else 4 if 33<=f<=42 else 3 if 1<=f<=7 or 696<=f<=710 or 904<=f<=914 or 918<=f<=931 else 6 if 74<=f<=82 else 2 if 42<f<=62 else 1
def anchors(f): A=G["A1"].lerp(G["A2"],1.) if 200<f<911 else (G["A1"] if f<=200 else G["A2"].lerp(G["A1"],slide(f)));return [A,A+Vector((.03,0,0)),A+Vector((0,0,.03))]
