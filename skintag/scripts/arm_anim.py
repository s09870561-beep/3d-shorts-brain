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
    f=N(nt,"ShaderNodeTexNoise",Scale=420,Detail=6,Roughness=.65);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);f2=N(nt,"ShaderNodeTexNoise",Scale=75,Detail=5,Roughness=.6,Distortion=.8);nt.links.new(obc(nt,(1,1,1)),f2.inputs["Vector"]);e=math_(nt,"ADD",math_(nt,"ADD",math_(nt,"SUBTRACT",oat(nt,"frost"),at(nt,"r2")),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",f.outputs[0],.5),.012)),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",f2.outputs[0],.5),.052));fr=ramp(nt,math_(nt,"MULTIPLY",e,62.),[(.0,0.),(.45,.50),(1.,.86)])
    c=mixc(nt,fr,c,lin("#E3F2F8"));nt.links.new(c,b.inputs["Base Color"]);nt.links.new(r,b.inputs["Roughness"]);q=src(b,"Normal");bump(nt,b,math_(nt,"MULTIPLY",f.outputs[0],fr),.5,.0012,q)
def tag2(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=650,Detail=5);nt.links.new(obc(nt,(S,S,S)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.3,"#5E3D35"),(.7,"#886055")]);c=mixc(nt,at(nt,"base"),c,lin("#A56C5A"))
    c=mixc(nt,oat(nt,"dark"),c,ramp(nt,n.outputs[0],[(.3,"#1C1213"),(.7,"#3C2A28")]));c=mixc(nt,math_(nt,"MULTIPLY",at(nt,"raw"),oat(nt,"torn")),c,ramp(nt,n.outputs[0],[(.3,"#2E0608"),(.55,"#5E1013"),(.75,"#8E2F2C")]))
    f=N(nt,"ShaderNodeTexNoise",Scale=420,Detail=6,Roughness=.65);nt.links.new(obc(nt,(S,S,S)),f.inputs["Vector"]);e=math_(nt,"ADD",math_(nt,"SUBTRACT",math_(nt,"MULTIPLY",oat(nt,"frost"),2.2),.75),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",f.outputs[0],.5),1.6));fr=ramp(nt,e,[(.25,0.),(.75,.94)])
    c=mixc(nt,fr,c,ramp(nt,f.outputs[0],[(.34,"#3F86B4"),(.50,"#7FBBDB"),(.68,"#DCEFF8")]));nt.links.new(c,b.inputs["Base Color"]);p=bump(nt,b,n.outputs[0],.07,.0004/S);bump(nt,b,math_(nt,"MULTIPLY",f.outputs[0],fr),.55,.0011/S,p)
    nt.links.new(ramp(nt,n.outputs[0],[(.3,.30),(.7,.46)]),b.inputs["Roughness"])
def glove_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=160,Detail=4);nt.links.new(obc(nt,(1,1,.4)),n.inputs["Vector"]);nt.links.new(ramp(nt,n.outputs[0],[(.3,"#5B86AE"),(.7,"#6F9AC0")]),b.inputs["Base Color"]);q=bump(nt,b,n.outputs[0],.25,.0010);w=N(nt,"ShaderNodeTexNoise",Scale=30,Detail=2,Distortion=1.6);nt.links.new(obc(nt,(1,1,2.4)),w.inputs["Vector"]);bump(nt,b,ramp(nt,w.outputs[0],[(.42,0.),(.50,1.),(.58,0.)]),.28,.0016,q);b.inputs["Roughness"].default_value=.34
def anchor(V,x): ok=abs(V[:,0]-x)<.004;k=np.flatnonzero(ok)[np.argmax(V[ok,2])];return Vector(V[k])
def lathe(name,prof,m,n=40):
    """profile [(axial,radius)] along +Z"""
    V=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for z,r in prof for i in range(n)];F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]
    o=mx["obj"](name,V,F,m,"03_Props");b=o.modifiers.new("B","BEVEL");b.width=.0004;b.segments=2;b.limit_method="ANGLE";return o
def build():
    G.clear();ob=ar["base"]();ar["wipe"]();V=co(ob.data);A1,A2=anchor(V,X1),anchor(V,X2);me=ob.data.copy();me.name="AR_Arm";mk=mx["mat"];s=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
    MS=dict(skin=mk("ARskin",skin2,**s(.22,.004)),tag=mk("ARtag",tag2,**s(.12,.4)),metal=mk("ARmetal",ar["metal_b"],**{"Metallic":.65}),hair=mk("ARhair",None,**{"Base Color":lin("#6A4532"),"Roughness":.6,"Alpha":.62}),
      blood=mk("ARblood",None,**{"Base Color":lin("#8E0B10"),"Roughness":.08,"Coat Weight":.6}),glove=mk("ARglove",glove_b,**s(.10,.003)),steel=mk("ARsteel",None,**{"Base Color":lin("#B9C2C8"),"Metallic":.9,"Roughness":.28}),brass=mk("ARbrass",None,**{"Base Color":lin("#B8BEC4"),"Metallic":1.,"Roughness":.22}),body=mk("ARbody",None,**{"Base Color":lin("#E4EAEC"),"Roughness":.35}))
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
    CX,TOP=mx["CX"],mx["TOP"];zz=np.linspace(-.22,TOP,120);nt=110;T=np.tile(2*np.pi*np.arange(nt)/nt,len(zz));VT,_=mx["tagpts"](2*np.pi*np.arange(nt)/nt,zz);VT=np.array(VT);Z=VT[:,2];cx=CX(np.repeat(zz,nt))
    Zg=np.repeat(zz,nt);w0=mx["RW"](Zg)*(1+np.cos(T))/2+mx["LW"](Zg)*(1-np.cos(T))/2;G.update(Z=Z,bx=(VT[:,0]-cx)*1.30,by=VT[:,1]*1.0,cx=cx,sx=np.cos(T)*w0*1.30,sy=np.sin(T)*w0*1.1);F=[(j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i) for j in range(len(zz)-1) for i in range(nt)]+[tuple(range(nt-1,-1,-1))]
    for i,nm in enumerate(("AR_Tag","AR_Tag2")):
        t=mx["obj"](nm,tagshape(0,0),F,MS["tag"],"03_Props");setattr_f(t.data,"base",np.clip(1-(Z-.02)/.55,0,1));setattr_f(t.data,"raw",np.clip((.10+.07*np.sin(T*3+1)+.05*np.sin(T*7)-Z)/.06,0,1));oprop(t,frost=0,dark=0,torn=0);G["tag%d"%(i+1)]=t
    # tweezers
    with D.libraries.load(R+r"\assets\skintag\tweezers\fcd6df10.blend") as (a,b): b.objects=["flat nose tweezers"]
    tw=b.objects[0];tw.name="AR_Tweezers";tw.parent=None;coll("03_Props").objects.link(tw);teeth(tw,.0445,.00075,32,.00030,.00016);W=co(tw.data);s=np.clip((W[:,1]+.0691)/.1375,0,1);W[:,2]-=.0014+.0091*s;bl=np.where(W[:,2]>0,1.,-1.)
    sb=np.linspace(0,1,15);ib=np.array([min([abs(z) for z,q in zip(W[:,2],s) if abs(q-c)<.05] or [np.nan]) for c in sb]);ok=~np.isnan(ib);inn=np.interp(s,sb[ok],ib[ok]);tw.data.materials.clear();tw.data.materials.append(MS["metal"]);setattr_f(tw.data,"blade",bl)
    bv=tw.modifiers.new("Bevel","BEVEL");bv.width=.0003;bv.segments=2;bv.limit_method="ANGLE";G.update(tw=tw,W=W,tws=s,bl=bl,inn=inn,jaw=None)
    ax=Vector(ar["TWAX"]).normalized();z_=Vector(ar["TWJAW"]);z_=(z_-ax*z_.dot(ax)).normalized();yy=-ax;G["twR"]=Matrix((yy.cross(z_),yy,z_)).transposed().to_4x4();G["ax"]=ax
    # blood drops
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=32,v_segments=20,radius=1);sp=D.meshes.new("AR_Sphere");bm.to_mesh(sp);bm.free();sp.polygons.foreach_set("use_smooth",[True]*len(sp.polygons));sp.materials.append(MS["blood"])
    for n in("bead","drop"): o=D.objects.new("AR_"+n,sp);coll("05_FX").objects.link(o);vis(o,False);G[n]=o
    th=mx["obj"]("AR_Thread",[(0,0,0)]*(NR_*8),[(j*8+i,j*8+(i+1)%8,(j+1)*8+(i+1)%8,(j+1)*8+i) for j in range(NR_-1) for i in range(8)],mk("ARthread",None,**{"Base Color":lin("#7A1216"),"Roughness":.16,"Coat Weight":.6}),"05_FX");vis(th,False);G["thread"]=th
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1);im=D.meshes.new("AR_Speck");bm.to_mesh(im);bm.free();im.materials.append(mk("ARspeck",None,**{"Base Color":lin("#E8F6FC"),"Roughness":.3,"Emission Color":lin("#F4FCFF"),"Emission Strength":.7}));G["speck"]=[]
    for i in range(90): o=D.objects.new("AR_Speck%02d"%i,im);coll("05_FX").objects.link(o);o.visible_shadow=False;vis(o,False);G["speck"].append(o)
    if TORSO:
        with D.libraries.load(R+r"\assets\human_base_meshes\human-base-meshes-bundle-v1.4.1\human_base_meshes_bundle.blend") as (a,b): b.objects=["GEO-body_male_realistic"]
        bd=b.objects[0];bd.name="AR_Torso";coll("01_Terrain").objects.link(bd);bd.matrix_world=Matrix.Translation(TORSO)@Matrix.Rotation(math.radians(35),4,"Z");bd.data.materials.clear();bd.data.materials.append(MS["skin"])
    # doctor: gloved hand holding a cryo pen
    hd,tips=hand(R,MS["glove"],CURL,SPREAD);coll("04_Characters").objects.link(hd);G["hand"]=hd;G["tips"]=tips
    pen=[lathe("AR_Pen0",[(0,.0008),(.0005,.0012),(.010,.0016),(.020,.0016),(.0205,.0032),(.027,.0040),(.0275,.0001)],MS["brass"]),lathe("AR_Pen1",[(.0265,.0001),(.0265,.0062),(.034,.0078),(.0345,.0070),(.037,.0070),(.0375,.0080),(.150,.0080),(.1505,.0001)],MS["body"]),lathe("AR_Pen2",[(.041,.0083),(.046,.0083)],MS["steel"])];G["pen"]=pen
    G["puff"]=cards(mx,"AR_Puff",120,puff_mat(mx,"AR_PuffM"),"05_FX")
    mx["world"]();G["key"],G["soft"],G["rim"]=lights(A1);mx["cam"](A1+Vector((0,-.2,.05)),A1,50,None,"AR_Cam").data.clip_start=.004;G["cam"]=D.objects["AR_Cam"];G["wb"]=[n for n in SC.world.node_tree.nodes if n.type=="BACKGROUND"]
    G["wb0"]=[n.inputs[1].default_value for n in G["wb"]];G["last"]=None;return dict(A1=tuple(A1),A2=tuple(A2),verts=len(V),tips={k:tuple(round(x,3) for x in v) for k,v in tips.items()})
def lights(A):
    L=mx["light"];return L("AKey","SUN",A+Vector((.5,-.6,.9)),A,2.2,"#FFF6EC",math.radians(5)),L("ASoft","AREA",A+Vector((.05,-.45,-.02)),A-Vector((0,0,.03)),2.2,"#F3F6FF",(.5,.35)),L("ARim","AREA",A+Vector((-.25,.45,.35)),A,1.6,"#CFEFFF",(.4,.3))
import os;TORSO=eval(os.environ.get('TORSO','None'))
GZ,HG=.95,.34;NR_=14
def tagshape(grip,tens,shr=0.):
    Z=G["Z"];sm=grip*(.45+.40*np.exp(-((Z-GZ)/.8)**2));bx=G["bx"]*(1-sm)+G["sx"]*sm;by=G["by"]*(1-sm)+G["sy"]*sm;sq=grip*.45*np.exp(-((Z-GZ)/.6)**2);x=bx*(1+sq*.30);y=by*(1-sq);lim=HG+.55*np.maximum(0,np.sqrt((Z-GZ)**2+.04)-.42);y=y*(1-grip)+grip*lim*np.tanh(y/lim)
    k=np.exp(-np.maximum(Z-.30,0)/.25)*tens;x=G["cx"]+x*(1-.30*k);y=y*(1-.30*k);z=Z*(1+.10*grip)+.35*tens*np.clip((Z+.1)/.6,0,1)
    if shr: f=1-.40*shr;x=G["cx"]*(1-.2*shr)+(x-G["cx"])*f*(1-.15*shr*np.sin(Z*7+np.arctan2(G["by"],G["bx"])*3));y=y*f;z=z*(1-.32*shr);x=x+.42*shr*np.clip(Z/2.8,0,1)**2;y=y-.18*shr*np.clip(Z/2.8,0,1)**2
    return np.c_[x,y,z]
def ragged(P):
    Z=G["Z"];a=np.arctan2(G["by"],G["bx"]);k=np.clip((.10-Z)/.30,0,1);j=1+k*(.16*np.sin(a*3+1)+.10*np.sin(a*8+2.4)+.10*np.sin(Z*30+a*3))-.30*k**2;P=P.copy();P[:,0]=G["cx"]+(P[:,0]-G["cx"])*j*.85;P[:,1]*=j*.85;P[:,2]+=k*(.16*np.sin(a*3+.5)+.10*np.sin(a*7));return P
CURL=dict(index=(40,36,14),middle=(52,62,30),ring=(62,72,38),pinky=(64,72,38),thumb=(0,-8,-12));SPREAD={"index":0}
# ---------- timing ----------
tent=curve({1:0,6:.0002,10:.0018,18:.0052,26:.0071,30:.0074,32.5:.0090,34:.0100})
jaw_open=curve({1:.80,3:.55,7:0,8:0})
def tent_at(f):
    if f>=905: return 0.
    if f<34: t=tent(f);return t*(1+(.035*math.sin(f*2.4)+.025*math.sin(f*3.9+1))*ss(12,18,f))
    u=f-34;return .0100*math.exp(-u/3.4)*math.cos(u*.88) if u<32 else 0.
# tweezers + tag after rip 1: offset (m), tilt about x (deg), tilt about z
lift=curve({34:(0,0,0,0,0),36:(.0010,-.0010,.0110,-4,3),40:(.0040,-.0040,.0260,-9,6),45:(.0025,-.0060,.0290,-8,4),52:(.0005,-.0120,.0330,-12,2),70:(-.0060,-.0330,.0420,-52,-6),92:(-.0070,-.0340,.0430,-58,-9),98:(-.0060,-.0320,.0450,-54,-9),112:(.0200,-.0150,.1200,-30,0)})
# camera: aim offset from the given anchor (x,y,z), distance, azimuth, elevation, lens, roll
C1=curve({1:(0,0,.0085,.206,-19,26,50,-6),10:(0,0,.0082,.196,-15.5,27,50,-8),33:(0,0,.0085,.172,-7,30.5,50,-12),40:(.001,0,.0135,.186,-5,28,50,-8),52:(0,-.003,.0215,.182,-9.5,21,50,-5),70:(-.003,-.022,.0385,.124,-17,9,48,-2),92:(-.003,-.024,.0395,.108,-25,5,48,1),97:(-.002,-.018,.0350,.122,-24,12,47,3),104:(0,0,.0105,.130,-12,36,42,22),112:(0,0,.0015,.070,-14,52,37,78),121:(0,0,.0005,.028,-20,66,35,150)})
C2=curve({668:(0,0,.002,.048,40,68,40,-230),680:(0,0,.004,.100,30,60,42,-150),690:(0,0,.012,.215,18,37,46,-45),700:(.014,0,.030,.312,10,22,49,-5),706:(.018,0,.032,.306,8,22,50,-8),720:(.016,0,.0285,.268,3,23,50,-9),741:(.009,0,.0185,.212,-6,24.5,52,-7.5),765:(0,0,.0085,.156,-15,25.5,57,-4.5),783:(0,0,.008,.142,-19,26,60,-3.5),
  822:(0,0,.004,.034,-2,14,50,-2),830:(0,0,.005,.088,-3,19,56,-4),842:(0,0,.0070,.166,-4,24,59,-7),856:(0,0,.0070,.150,-10,25,60,-7),878:(0,0,.0064,.126,-22,23,60,-4),894:(0,0,.0056,.130,-20,24,59,-4.5),904:(0,0,.0050,.150,-14,26,58,-6),911:(0,0,.0052,.158,-11,27,57,-6)})
def slide(f): return 0. if f<911 else ss(910,933.5,f)/ss(910,933.5,931)
def camera(f):
    A1,A2=G["A1"],G["A2"]
    if f<=200: c=list(C1(f));A=A1;hits=((34,4.2,.020),(7,1.8,.003))
    elif f<911: c=list(C2(f));A=A2;hits=((907,2.,.003),)
    else: u=slide(f);a,b=C2(911),C1(1);c=list(a+(b-a)*u);A=A2.lerp(A1,u);hits=();c[3]+=.020*math.sin(math.pi*u)
    aim=A+Vector(c[:3]);foc=c[3]-.002;fs=15.
    if 52<=f<=100: foc=(G["cam"].matrix_world.translation-G["tagc"]).length if G.get("tagc") else foc
    rig(G["cam"],aim,c[3],c[4],c[5],c[6],c[7],f,hits,.0019*ss(1,14,f)*(1-ss(896,916,f)),None);return c,A,foc,fs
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
    th=G["thread"];on=35<=f<120;vis(th,on);end=tag.matrix_world@Vector((0,0,-.16));tipw=end
    if on:
        ou=(tag.matrix_world.to_3x3()@Vector((0,0,-1))).normalized();L=.0030+.0012*ss(36,60,f);P=[];sw=.0007*math.sin(f*.23)+.0016*math.exp(-(f-35)/9.)*math.sin(f*.8)
        for j in range(NR_): u=j/(NR_-1);P.append(end+ou*L*.45*(u-.45*u*u)+Vector((sw*u*u+.00016*math.sin(u*7+1),.00013*math.sin(u*9),-L*u*u*.85)))
        C=[]
        for j,p in enumerate(P):
            t_=(P[min(j+1,NR_-1)]-P[max(j-1,0)]).normalized();x_=t_.orthogonal().normalized();y_=t_.cross(x_);rr=(.00036-.00014*j/(NR_-1))*(1+.18*math.sin(j*1.9))
            C+=[tuple(p+(x_*math.cos(k*math.pi/4)+y_*math.sin(k*math.pi/4))*rr) for k in range(8)]
        setco(th.data,np.array(C));tipw=P[-1]
    dp=G["drop"];on=50<=f<96
    if 74<=f<96 and "d74" not in G: G["d74"]=None;pose(73.99);G["d74"]=G["dropv"];pose(f);return
    if f<74: s_=.00092*ss(48,73,f);p=tipw+Vector((0,0,-s_*.8));sc=(s_,s_,s_*(1.15+.25*ss(66,74,f)));G["dropv"]=p.copy()
    else: u=(f-74)/30;p=(G.get("d74") or tipw)-Vector((0,0,.5*1.9*u*u));st=1.4+1.3*min(1,u*3);sc=(.00092/st**.35,.00092/st**.35,.00092*st**.8)
    h=ground(p.x,p.y)[0];on=on and not(h and p.z<h.z);vis(dp,on)
    if on: dp.matrix_world=Matrix.Translation(p)@Matrix.Diagonal((*sc,1))
    # tag 2: frozen, dark, falls
    t2=G["tag2"];fr=ss(722,751,f)*(1-ss(800,820,f));dk=.82*ss(834,850,f)+.18*ss(862,898,f);vis(t2,600<f and f<932);sh=.40*ss(834,854,f)+.60*ss(856,901,f);setco(t2.data,tagshape(0,0,sh));oprop(t2,frost=fr,dark=dk);oprop(G["arm"],frost=.034*ss(724,762,f)*(1-ss(800,820,f))-.02)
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
    A2=G["A2"];cam=G["cam"];tip=A2+Vector((.001,0,.0085))+PENDIR*.024;rnd=random.Random(3);P=G["puff"];hit=A2+Vector((0,0,.006))
    for i,o in enumerate(P):
        a0,a1,a2,a3,a4=[rnd.random() for _ in range(5)]
        if i<34:      # jet from the nozzle
            t0=720.5+i*1.35;u=f-t0;L=9+4*a0
            if not(0<=u<L): vis(o,False);continue
            k=min(1,u/3.6);p=tip.lerp(hit,k)+Vector(((a1-.5),(a2-.5),(a3-.5)))*.0035*k;set_card(o,cam,p,.0020+.0062*k+.0022*max(0,u-3.6),.62*min(1,u/1.2)*(1-u/L)**.7,a4*6+u*.05,i*3.17+f*.05)
        elif i<104:   # cloud that rolls outwards along the skin, some of it towards the lens
            j=i-34;t0=723+j*.70;u=f-t0;L=30+16*a0
            if not(0<=u<L): vis(o,False);continue
            th=a1*6.283;v=1-math.exp(-u/10.);rr=(.010+.048*a2)*v;x,y=math.cos(th)*rr*1.25,math.sin(th)*rr*.8-.006*v;q=hit+Vector((x,y,0));g=ground(min(max(q.x,.02),.30),q.y)[0];zb=(g.z if g else q.z-.02)+.004;q.z=max(zb,hit.z-.004-.03*a3*v)+.016*a3*v*a4+.0035*math.sin(u*.22+a0*6)*v
            sz=.008+(.020+.018*a3)*v;al=(.42+.26*a4)*min(1,u/3.)*(1-u/L)**.9;cl=cam.matrix_world.translation
            if y<.004: al*=1-.80*math.exp(-((q.x-hit.x)/.013)**2)*(1 if v>.15 else 0);q=cl+(q-cl)*.52;sz*=.52      # same picture, but clear of the arm: no cut lines
            else: q.z+=sz*.55;al*=1-.72*math.exp(-((q.x-hit.x)/.020)**2)
            set_card(o,cam,q,sz,al,th+u*.035*(1 if a2>.5 else -1),i*3.17+f*.022)
        else:         # closes over the lens for the hidden join
            u=ss(763+a0*7,781,f)
            if u<=0 or f>784: vis(o,False);continue
            M=cam.matrix_world;c=M@Vector(((a1-.5)*.060,(a2-.5)*.11-.035*(1-u),-.085-.04*a3));set_card(o,cam,c,.034+.030*u,.66*u,a4*6+f*.010,i*3.17+f*.014)
    for i,o in enumerate(G["speck"]):
        b0,b1,b2,b3,b4=[rnd.random() for _ in range(5)];t0=722+b0*40;u=f-t0;L=14+14*b1;on=0<=u<L;vis(o,on)
        if on: th=b2*6.283;v=1-math.exp(-u/7.);sz=(.00007+.00020*b3**3)*min(1,u/2)*(1-u/L)**.5;o.matrix_world=Matrix.Translation(hit+Vector((math.cos(th)*.045*v*(.3+b4),math.sin(th)*.035*v*(.3+b4),.004+.022*v*b1-.00003*u*u)))@Matrix.Rotation(u*.5,4,"X")@Matrix.Scale(sz,4)
def speed_points(f):
    """points whose screen motion decides how many blur samples a frame needs"""
    P=[G["A1"] if f<200 or f>=911 else G["A2"],(G["A1"] if f<200 or f>=911 else G["A2"])+Vector((.03,0,0))]
    if f<120: P.append(G["tagc"])
    if f>=918: P.append(G["tw"].matrix_world@Vector((0,.0684,0)))
    if 694<f<716 or 764<f<782: P.append(G["pen"][0].matrix_world.translation.copy())
    if 903<f<916: P.append(G["tag2"].matrix_world.translation.copy())
    return P

def subs(f): return 18 if 34<=f<=37 or 917<=f<=922 or 698<=f<=705 else 10 if 903<=f<=910 else 9 if 34<=f<=39 or 97<=f<=103 or 918<=f<=925 else 6 if 700<=f<=704 or 926<=f<=929 else 4 if 33<=f<=42 else 4 if 1<=f<=7 or 696<=f<=710 or 904<=f<=914 or 918<=f<=931 else 12 if 76<=f<=90 else 3 if 42<f<=72 or 8<=f<33 else 2 if 836<=f<=856 else 1
def anchors(f): A=G["A1"].lerp(G["A2"],1.) if 200<f<911 else (G["A1"] if f<=200 else G["A2"].lerp(G["A1"],slide(f)));return [A,A+Vector((.03,0,0)),A+Vector((0,0,.03))]
