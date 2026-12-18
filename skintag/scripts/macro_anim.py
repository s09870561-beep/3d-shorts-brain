"""Giant-skin world animation: S03-S09 (f108-692) and S12 (f774-836). build() once, then pose(frame)."""
import bpy,bmesh,math,random,sys,numpy as np
from mathutils import Vector,Matrix,kdtree
R=r"D:\3d shorts";sys.path.insert(0,R+r"\skintag\scripts");import importlib,animlib;importlib.reload(animlib);from animlib import *
mx={"__name__":"macro"};exec(compile(open(R+r"\skintag\scripts\macro_set.py",encoding="utf8").read(),"macro_set.py","exec"),mx)
D=bpy.data;SC=bpy.context.scene;lin=mx["lin"];coll=mx["coll"];N=mx["N"];mixc=mx["mixc"];at=mx["at"];ramp=mx["ramp"];obc=mx["obc"];bump=mx["bump"];nz=mx["nz"];RW,LW,CX,TOP=mx["RW"],mx["LW"],mx["CX"],mx["TOP"]
G={};ZB=.20                      # height where the stalk tears
def src(b,n): return b.inputs[n].links[0].from_socket
def pbsdf(m): return next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
def basecol(nt,b): s=b.inputs["Base Color"];return s.links[0].from_socket if s.links else tuple(s.default_value)
def sceneat(nt,n): a=nt.nodes.new("ShaderNodeAttribute");a.attribute_type="VIEW_LAYER";a.attribute_name=n;return a.outputs["Fac"]
def dress(m,wipe=False,wound=False,frost=True,raw=False):
    """adds the animated layers to a still material: wound redness, frost, front wipe"""
    nt=m.node_tree;b=pbsdf(m);c=basecol(nt,b)
    if wound:
        n=N(nt,"ShaderNodeTexNoise",Scale=5,Detail=5);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);c=mixc(nt,at(nt,"sore"),c,lin("#B2392F"));c=mixc(nt,at(nt,"wound"),c,ramp(nt,n.outputs[0],[(.3,"#4A0A0C"),(.55,"#8A191A"),(.75,"#B6403A")]))
        if b.inputs["Roughness"].links: r=src(b,"Roughness");nt.links.new(math_(nt,"SUBTRACT",r,math_(nt,"MULTIPLY",at(nt,"wound"),.28)),b.inputs["Roughness"])
    if raw: c=mixc(nt,math_(nt,"MULTIPLY",at(nt,"raw"),sceneat(nt,"torn")),c,lin("#7E1214"))
    if frost:
        f=N(nt,"ShaderNodeTexNoise",Scale=3.4,Detail=7,Roughness=.68);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);fr=math_(nt,"MULTIPLY",ramp(nt,f.outputs[0],[(.36,.42),(.62,.90)]),sceneat(nt,"frost"));c=mixc(nt,fr,c,ramp(nt,f.outputs[0],[(.35,"#6FA9C8"),(.5,"#A9D3E6"),(.65,"#EAF6FB")]))
    nt.links.new(c,b.inputs["Base Color"]) if isinstance(c,bpy.types.NodeSocket) else None
    if wipe:
        # everything left of the travelling edge is gone; the edge itself glows peach
        g=N(nt,"ShaderNodeNewGeometry");x=nt.nodes.new("ShaderNodeSeparateXYZ");nt.links.new(g.outputs["Position"],x.inputs[0]);e=math_(nt,"SUBTRACT",x.outputs[0],sceneat(nt,"wipe"));al=math_(nt,"GREATER_THAN",e,0.);nt.links.new(al,b.inputs["Alpha"])
        gl=math_(nt,"LESS_THAN",e,.035);b.inputs["Emission Color"].default_value=lin("#FFC48A");nt.links.new(math_(nt,"MULTIPLY",gl,2.2),b.inputs["Emission Strength"])
def resample(pts,rad,k=5):
    P=np.array(pts,float);n=len(P);d=np.zeros_like(P);d[1:-1]=(P[2:]-P[:-2])/2;d[0]=P[1]-P[0];d[-1]=P[-1]-P[-2];o=[];r=[]
    for i in range(n-1):
        for j in range(k): t=j/k;o.append((2*t**3-3*t*t+1)*P[i]+(t**3-2*t*t+t)*d[i]+(-2*t**3+3*t*t)*P[i+1]+(t**3-t*t)*d[i+1]);r.append(rad[i]+(rad[i+1]-rad[i])*t)
    o.append(P[-1]);r.append(rad[-1]);return np.array(o),np.array(r)
def tubes(name,paths,m,s0=None,ns=12,col="03_Props",k=5,y=None):
    """mesh tubes that remember their centre line, so the radius can pulse. s = distance along the tree from its root"""
    V=[];C=[];S=[];F=[];b=0;ends=[]
    for q,(pts,rad) in enumerate(paths):
        P,r=resample(pts,rad,k);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
        if q==0 or not ends: s=0.
        else: dd=[np.linalg.norm(e[0]-P[0],axis=1) for e in ends];i=int(np.argmin([x.min() for x in dd]));s=ends[i][1][int(np.argmin(dd[i]))] if dd[i].min()<.12 else 0.
        ends.append((P,L+s));T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;u=np.cross(T,(0,1,0));u/=np.linalg.norm(u,axis=1)[:,None]+1e-9;w=np.cross(T,u)
        for i in range(len(P)):
            for a in range(ns): an=2*math.pi*a/ns;V.append(P[i]+(u[i]*math.cos(an)+w[i]*math.sin(an))*r[i]);C.append(P[i]);S.append(L[i]+s)
        for i in range(len(P)-1):
            for a in range(ns): F.append((b+i*ns+a,b+i*ns+(a+1)%ns,b+(i+1)*ns+(a+1)%ns,b+(i+1)*ns+a))
        F.append(tuple(b+a for a in range(ns))[::-1]);F.append(tuple(b+(len(P)-1)*ns+a for a in range(ns)));b+=len(P)*ns
    o=mx["obj"](name,V,F,m,col);setattr_f(o.data,"s",S);return o,np.array(V),np.array(C),np.array(S)
def curvepaths(o): return [([tuple(p.co) for p in s.bezier_points],[p.radius for p in s.bezier_points]) for s in o.data.splines]
def split(o,keep,name):
    """copy of o with only the faces where keep(face centre) is true; returns object + rest coords"""
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[f for f in bm.faces if not keep(f.calc_center_median())],context="FACES");me=D.meshes.new(name);bm.to_mesh(me);bm.free();me.materials.append(o.data.materials[0]);n=D.objects.new(name,me);coll("03_Props").objects.link(n);return n
def glowmat(m,attr_expr): pass
def build():
    G.clear();info=mx["build"]();ob=D.objects;M={k:D.materials["MX_"+k] for k in("skin","tag","core","epi","derm","deep","artery","nerve","deepvein","hair")}
    ART=curvepaths(ob["MX_Artery"]);NER=curvepaths(ob["MX_Nerves"]);HAIR=curvepaths(ob["MX_Hairs"])
    for n in("MX_Artery","MX_Nerves"): D.objects.remove(ob[n],do_unlink=True)
    # front half of the world, wiped away at "inside"
    sk=ob["MX_Skin"];V0=co(sk.data);nx,ny=420,300;Yc=V0.reshape(ny,nx,3)[:,0,1];X=V0[:nx,0]
    pr=np.random.default_rng(8);P=np.c_[pr.uniform(-7.6,7.6,620),pr.uniform(-15.6,.6,620)];pr=np.random.default_rng(3);Pb=np.c_[pr.uniform(-7.6,7.6,620),pr.uniform(-.6,15.6,620)];P=np.r_[P[P[:,1]<-.45],Pb[Pb[:,1]<1.2]]
    kd=kdtree.KDTree(len(P));[kd.insert((p[0]*.72,p[1]*1.25,0),i) for i,p in enumerate(P)];kd.balance();V=[];H=[]
    top0=V0[:nx,2]
    for j,y in enumerate(-Yc):
        for i,x in enumerate(X):
            wx=x+.22*nz(x,y,0,.9,2);wy=y+.16*nz(x+9,y,3,.9,2);q=kd.find_n((wx*.72,wy*1.25,0),2);e=min(1,(q[1][2]-q[0][2])/.50);e=e*e*(3-2*e);b=.16*nz(x,y,7,.33,2);r=math.hypot(x,y);k=min(1,max(0,(r-.45)/.6))
            f=min(1,-y/.25);e2=e*(1-.45*f)+.30*f;z=(.062*e2-.045)*(.35+.65*k)+b*(1+.35*f)*k+.10*math.exp(-max(0,r-.28)/.16);z=top0[i]*(1-f)+z*f;V.append((x,y,z));H.append(e2)
    ms=M["skin"].copy();ms.name="MX_skinF";fs=mx["obj"]("MX_FrontSkin",V,mx["grid"](nx,ny,True),ms,"01_Terrain");setattr_f(fs.data,"h",H)
    bo=ob["MX_TagBody"];mt=M["tag"].copy();mt.name="MX_tagF";nT,nZ=190,150;VF,BF=mx["tagpts"]([2*math.pi*k/nT for k in range(nT)],np.linspace(-.05,TOP,nZ));VF=np.array(VF);cF=CX(VF[:,2]);VF[:,0]=cF+(VF[:,0]-cF)*1.004;VF[:,1]*=1.004;VF[-nT:,2]+=.004
    ft=mx["obj"]("MX_FrontTag",VF,[(j*nT+i,j*nT+(i+1)%nT,(j+1)*nT+(i+1)%nT,(j+1)*nT+i) for j in range(nZ-1) for i in range(nT)],mt,"03_Props");setattr_f(ft.data,"base",BF);G["VF"]=VF
    # front hairs, some close to the camera's path
    rnd=random.Random(12);HF=[]
    for cx,cy,n in((3.6,-2.2,2),(5.6,-1.2,2),(2.0,-3.9,1),(6.2,-3.4,1),(-1.6,-3.2,2),(-3.4,-1.4,2),(4.6,.9,2),(-2.6,-5.6,1),(.4,-6.8,1)):
        for k in range(n):
            x,y=cx+rnd.uniform(-.28,.28),cy+rnd.uniform(-.2,.2);h=rnd.uniform(2.6,3.6);bx,by=rnd.uniform(-.12,.18),rnd.uniform(-.08,.1);r=rnd.uniform(.036,.050);HF.append(([(x+bx*t*t*1.4,y+by*t*t,-.12+h*t) for t in(0,.04,.3,.65,1)],[r*1.35,r*1.08,r,r*.62,.006]))
    mh=M["hair"].copy();mh.name="MX_hairF";hf,*_=tubes("MX_FrontHair",HF,mh)
    hw,*_=tubes("MX_WipeHair",[([(0,0,-.2),(0,0,0),(.02,0,1.2),(.05,0,2.4),(.1,0,3.4)],[.085,.07,.06,.04,.006])],M["hair"],ns=20)
    # split at the tear line
    jag=lambda x,y:ZB+.060*math.sin(x*11+1)+.030*math.sin(x*26+y*9)
    up=lambda c:c.z>jag(c.x,c.y);lo=lambda c:c.z<=jag(c.x,c.y);A_,AV,AC,AS=tubes("MX_ArtAll",ART,M["artery"],ns=14)
    parts={}
    for n,o in(("Body",bo),("Face",ob["MX_TagFace"])): parts[n+"T"]=split(o,up,"MX_"+n+"Top");parts[n+"B"]=split(o,lo,"MX_"+n+"Bot");D.objects.remove(o,do_unlink=True)
    for n,kp in(("ArtT",lambda c:c.z>ZB+.05),("ArtB",lambda c:c.z<=ZB+.05)): parts[n]=split(A_,kp,"MX_"+n)
    D.objects.remove(A_,do_unlink=True);G["parts"]=parts;G["P0"]={k:co(o.data) for k,o in parts.items()}
    kdA=kdtree.KDTree(len(AV));[kdA.insert(v,i) for i,v in enumerate(AV)];kdA.balance();G["ArtC"]={};G["ArtS"]={}
    for k in("ArtT","ArtB"): idx=[kdA.find(v)[1] for v in G["P0"][k]];G["ArtC"][k]=AC[idx];G["ArtS"][k]=AS[idx]
    for k in("BodyT","BodyB","FaceT","FaceB"): z=G["P0"][k][:,2];setattr_f(parts[k].data,"raw",np.clip((ZB+.17-z)/.12,0,1) if k[-1]=="T" else np.clip((z-ZB+.20)/.12,0,1))
    for k in("ArtT","ArtB"): setattr_f(parts[k].data,"gl",np.zeros(len(G["P0"][k])));setattr_f(parts[k].data,"brk",np.exp(-((G["P0"][k][:,2]-.27)/.15)**2))
    nv,NV,NC,NS=tubes("MX_Nerves",NER,M["nerve"],ns=8);setattr_f(nv.data,"lit",np.zeros(len(NV)));G.update(nerve=nv,NV0=NV,NR=np.hypot(NC[:,0],NC[:,2]+.1))
    # materials: animated layers
    for m,k in((M["skin"],dict(wound=True)),(ms,dict(wipe=True)),(M["tag"],dict(raw=True)),(mt,dict(wipe=True)),(M["core"],dict(raw=True)),(M["epi"],dict(wound=True)),(M["derm"],dict(wound=True)),(M["deep"],{}),(mh,dict(wipe=True,frost=False))): dress(m,**k)
    nt=M["artery"].node_tree;b=pbsdf(M["artery"]);c=mixc(nt,sceneat(nt,"dead"),lin("#B0161B"),lin("#33161B"));c=mixc(nt,math_(nt,"MULTIPLY",sceneat(nt,"frost"),.30),c,lin("#8FC1D8"));c=mixc(nt,math_(nt,"MULTIPLY",sceneat(nt,"pale"),at(nt,"brk")),c,lin("#EDB9AC"));vn=N(nt,"ShaderNodeTexNoise",Scale=6,Detail=4,Distortion=.5);nt.links.new(obc(nt,(1,1,.5)),vn.inputs["Vector"]);c=mixc(nt,.45,c,ramp(nt,vn.outputs[0],[(.3,.34),(.7,.66)]),"OVERLAY");bump(nt,b,vn.outputs[0],.12,.02);nt.links.new(c,b.inputs["Base Color"]);b.inputs["Emission Color"].default_value=lin("#FF4A3A");nt.links.new(math_(nt,"MULTIPLY",at(nt,"gl"),1.5),b.inputs["Emission Strength"])
    nt=M["nerve"].node_tree;b=pbsdf(M["nerve"]);l=at(nt,"lit");nt.links.new(mixc(nt,l,lin("#CDA84E"),lin("#FFD93A")),b.inputs["Base Color"]);nt.links.new(math_(nt,"MULTIPLY",l,2.6),b.inputs["Emission Strength"])
    # things that stretch with the pull
    G["soft"]={}
    for n in("MX_Skin","MX_Epidermis","MX_Dermis"):
        o=ob[n];G["soft"][n]=(o,co(o.data));me=o.data
        for a in("wound","sore"): setattr_f(me,a,np.zeros(len(me.vertices)))
    G.update(fs=fs,ft=ft,hf=hf,hw=hw,top=top0,X=X)
    # peach outline of the stalk: tube mesh, revealed along its length
    gm=D.materials.new("MX_peach");gm.use_nodes=True;nt=gm.node_tree;nt.nodes.clear();e=N(nt,"ShaderNodeEmission",Color=lin("#FFB878"),Strength=1.7);nt.links.new(e.outputs[0],N(nt,"ShaderNodeOutputMaterial").inputs[0]);G["peach"]=gm;G["outline"]=None
    # giant tweezers
    with D.libraries.load(R+r"\assets\skintag\tweezers\fcd6df10.blend") as (a,b): b.objects=["flat nose tweezers"]
    tw=b.objects[0];tw.name="MX_Tweezers";tw.parent=None;coll("03_Props").objects.link(tw);teeth(tw,.0480,.00036,56,.00016,.00013);W=co(tw.data);s=np.clip((W[:,1]+.0691)/.1375,0,1);W[:,2]-=.0014+.0091*s;bl=np.where(W[:,2]>0,1.,-1.);sb=np.linspace(0,1,15);ib=np.array([min([abs(z) for z,q in zip(W[:,2],s) if abs(q-c)<.05] or [np.nan]) for c in sb]);ok=~np.isnan(ib)
    src_=open(R+r"\skintag\scripts\arm_set.py",encoding="utf8").read();q0=src_.index("def metal_b");q1=src_.index("def mats()");ns=dict(mx);ns["N"]=N;exec(src_[q0:q1].replace("6.2832/.0015","6.2832/.00072"),ns);m=mx["mat"]("metal",ns["metal_b"],Metallic=.55);tw.data.materials.clear();tw.data.materials.append(m);setattr_f(tw.data,"blade",bl);bv=tw.modifiers.new("B","BEVEL");bv.width=.00022;bv.segments=3;bv.limit_method="ANGLE";G.update(tw=tw,W=W,tws=s,bl=bl,inn=np.interp(s,sb[ok],ib[ok]),jaw=None)
    # blood: one liquid sheet on the skin and one on the cut face; both are height fields rebuilt every frame
    BM=mx["mat"]("blood",None,**{"Base Color":lin("#7E070C"),"Roughness":.06,"Coat Weight":.8,"Coat Roughness":.03,"Subsurface Weight":.10,"Subsurface Radius":(1,.1,.05),"Subsurface Scale":.05})
    gx,gy=np.meshgrid(np.linspace(-2.3,2.3,400),np.linspace(-.012,1.5,150));G["bx"],G["by"]=gx.ravel(),gy.ravel();G["bt"]=mx["obj"]("MX_BloodTop",np.c_[G["bx"],G["by"],G["bx"]*0-3],mx["grid"](400,150),BM,"05_FX")
    gx,gz=np.meshgrid(np.linspace(-.85,.85,230),np.linspace(-1.25,.30,210));G["fx"],G["fz"]=gx.ravel(),gz.ravel();G["bf"]=mx["obj"]("MX_BloodFace",np.c_[G["fx"],G["fx"]*0+.3,G["fz"]],mx["grid"](230,210),BM,"05_FX")
    Y=G["Yc"]=Yc*-1 if Yc[-1]<0 else Yc;ix=np.clip((G["bx"]+7)/14*(nx-1),0,nx-1.001);yy=np.maximum(G["by"],0);jy=np.clip(np.searchsorted(Y,yy,side="right")-1,0,ny-2);G["bi"]=(jy,ix.astype(int),(yy-Y[jy])/(Y[jy+1]-Y[jy]),ix-ix.astype(int))
    germs();G["puff"]=cards(mx,"MX_Puff",16,puff_mat(mx,"MX_PuffM"),"05_FX")
    mx["world"]();mx["lights"]();mx["cam"]((1.05,-8,1.9),(.1,0,.85));G["cam"]=ob["MX_Cam"];G["cam"].data.clip_start=.05
    for n in("torn","wipe","frost","dead","pale"): SC[n]=0.
    place_wipehair();return info
def germs():
    """rod bacteria: capsule with a skirt of fine hairs"""
    bm=bmesh.new();bmesh.ops.create_uvsphere(bm,u_segments=20,v_segments=16,radius=.5)
    for v in bm.verts: v.co.z+=(.62 if v.co.z>0 else -.62) if abs(v.co.z)>1e-4 else 0;v.co*=1+.05*math.sin(v.co.z*9+math.atan2(v.co.y,v.co.x)*3)
    rnd=random.Random(6)
    def whisk(p,d,L,r):
        x=d.orthogonal().normalized();y=d.cross(x);pr=None;ph=rnd.random()*6
        for i in range(5):
            t=i/4;c=p+d*L*t+x*math.sin(t*5+ph)*L*.12;rr=r*(1-.8*t);ring=[bm.verts.new(c+(x*math.cos(a)+y*math.sin(a))*rr) for a in(0,2.09,4.19)]
            if pr: [bm.faces.new((pr[k],pr[(k+1)%3],ring[(k+1)%3],ring[k])) for k in range(3)]
            pr=ring
    for _ in range(34): a=rnd.random()*6.283;z=rnd.uniform(-.75,.75);d=Vector((math.cos(a),math.sin(a),z*.35)).normalized();whisk(Vector((math.cos(a)*.47,math.sin(a)*.47,z)),d,rnd.uniform(.35,.6),.022)
    for k in range(3): whisk(Vector((.1*(k-1),0,-1.05)),Vector((.15*(k-1),.1,-1)).normalized(),1.5,.035)
    me=D.meshes.new("MX_Germ");bm.to_mesh(me);bm.free();me.polygons.foreach_set("use_smooth",[True]*len(me.polygons))
    def gb(nt,b):
        n=N(nt,"ShaderNodeTexNoise",Scale=3,Detail=4);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);nt.links.new(ramp(nt,n.outputs[0],[(.3,"#5A6A38"),(.55,"#979C55"),(.75,"#D8D0A2")]),b.inputs["Base Color"]);bump(nt,b,n.outputs[0],.35,.08)
    me.materials.append(mx["mat"]("germ",gb,Roughness=.34,**{"Subsurface Weight":.45,"Subsurface Radius":(.7,1,.35),"Subsurface Scale":.05,"Coat Weight":.45,"Coat Roughness":.12}));G["germ"]=[]
    NG=84
    for i in range(NG):
        o=D.objects.new("MX_Germ%02d"%i,me);coll("04_Characters").objects.link(o);vis(o,False);th=rnd.uniform(.12,math.pi-.12);t0=604+rnd.uniform(0,1)**1.05*52;G["germ"].append(dict(o=o,th=th,t0=t0,r0=rnd.uniform(1.7,2.7),v=rnd.uniform(.050,.072),s=rnd.uniform(.046,.066),w=rnd.random()*6,rb=.33*math.sqrt((i*.618)%1*.95+.05),tb=.25+2.65*((i*.7549)%1),spin=rnd.uniform(-1,1)))
# ---------- timing ----------
PULL=curve({405:0,411:.02,417:.40,423:.50,427:.46,432:.12,437:.02,441:.05,448:.40,452:.55,455:.20,459:.24,466:.56,474:.74,481:.90})
SLIP=curve({450.5:0,454:.20,458:.15,463:0})
def pull_at(f):
    if f<405 or f>700: return 0.
    if f<482: p=PULL(f);return p+p*(.026*math.sin(f*2.3)+.018*math.sin(f*3.7+1))*ss(409,415,f)
    u=f-482;return .90*math.exp(-u/4.6)*math.cos(u*.74) if u<40 else 0.
def open_at(f): return .46*ss(468,481.5,f) if f<482 else .46      # tissue of the stalk parts first; the vessel alone still holds
def off(f): u=max(0,f-482);return (.10*u+.085*u*u) if u<14 else 18.        # flight of the torn tag
def sway(f): return .075*math.sin((f-186)*.105)*ss(182,200,f)*(1-ss(262,290,f))
def swayx(z,f): return sway(f)*np.clip((np.asarray(z)-.08)/1.5,0,1.8)**1.5
JAW=curve({399:1.0,403:.62,406:0})
TWY=curve({396:5.2,399:3.8,403:.7,406:0})
hole=lambda f:ss(482,487,f) if f<700 else 0.
wipe_at=lambda f:-9. if f<261 else (-2.0+5.2*((1-.5)*ss(261,283,f)+.5*min(1,(f-261)/22)) if f<283 else 20.)
PER=21.
def beat(f): return (f-292)/PER
# aim xyz, distance, azimuth, elevation, lens, roll
C=curve({108:(0,0,.35,2.0,112,64,28,-150),116:(.05,0,.80,4.2,104,40,26,-70),123:(.3,0,1.05,7.4,97,17,26,-20),131:(.45,0,1.25,8.1,89,6.6,27,-3),142:(.45,0,1.33,8.2,79,6.2,28,0),160:(.30,0,1.32,7.8,64,6.0,28,0),180:(.05,0,1.26,6.9,52,5.0,29,0),
  196:(0,0,1.12,5.6,46,3.6,32,0),205:(0,0,.92,4.3,42,2.6,36,1),212:(.02,0,.66,2.75,38,2.2,40,1.5),231:(.02,0,.60,2.62,27,1.8,40,0),256:(.02,0,.62,2.80,14,2.0,40,-1),262:(.03,0,.66,3.1,8,2.4,40,-1),274:(.06,0,.95,4.9,-13,3.4,40,0),288:(.08,0,1.14,5.9,-18,4.0,40,0),308:(.09,0,1.10,5.4,-10,3.6,40,0),334:(.06,0,.86,4.6,6,3.2,40,0),
  350:(.05,0,.10,5.0,9,5.4,39,0),366:(.10,0,.80,7.9,11,7.6,40,0),384:(.10,0,.84,7.7,6,7.0,40,0),398:(.10,0,.88,7.6,1,6.6,40,0),411:(.10,0,.98,7.3,-2,6.2,41,-1),424:(.10,0,1.10,6.9,-5,5.8,42,-2),438:(.10,0,1.02,7.1,-3,6,42,0),452:(.10,0,1.16,7.0,2,5.6,42,1.5),466:(.10,0,1.32,7.1,5,5.2,42,2),481:(.10,0,1.78,7.6,9,4.4,42,3),488:(.06,0,1.30,7.4,9,6.4,42,0),501:(.04,0,.45,5.7,8,13,42,0),
  530:(.02,0,.08,4.2,2,24,40,0),552:(0,.02,-.04,3.7,-4,32,40,0),570:(0,.05,-.04,3.95,-8,35,38,0),590:(0,.08,-.02,4.1,-7,33,37,0),612:(0,.10,-.04,3.8,-1,34,37,0),640:(0,.06,-.10,3.0,7,37,37,0),668:(0,.05,-.12,2.65,13,39,37,-2),676:(0,.04,-.12,2.55,12,42,38,24),686:(0,.02,-.12,2.0,4,56,38,130),694:(0,0,-.12,1.3,-4,66,38,210)})
C12=curve({770:(.02,0,.42,3.0,10,3.5,42,0),790:(.02,0,.38,2.75,7,3.0,42,0),822:(.02,0,.34,2.5,3,2.6,43,0),830:(.02,0,.55,1.7,1,2.2,44,0),838:(.02,0,.9,.75,0,2,44,0)})
def camera(f):
    c=list(C(f) if f<730 else C12(f));rig(G["cam"],c[:3],c[3],c[4],c[5],c[6],c[7],f,((482,5.,.026),(406,2.6,.006),(418,3.,.004),(454,2.4,.006),(517,2.,.004)),.0024)
    d=G["cam"].data.dof;d.use_dof=True;d.focus_distance=max(.2,c[3]-.1);d.aperture_fstop=float(np.interp(f,(108,200,231,262,300,366),(.9,.9,1.1,1.0,.8,.75)));return c
def place_wipehair():
    """one hair that slides past the lens at f200"""
    camera(200);M=G["cam"].matrix_world;p=M@Vector((.02,0,-.95));G["hw"].matrix_world=Matrix.Translation((p.x,p.y,-.15))
def field(V,a,sides=.62):
    """upward stretch of everything around the stalk"""
    r=np.hypot(V[:,0],V[:,1]*1.0);dep=np.where(V[:,2]<0,np.exp(np.minimum(V[:,2],0)/.75),1.);return a*np.exp(-np.maximum(r-.22,0)/sides)*dep
def ss_a(t): t=np.clip(t,0,1);return t*t*(3-2*t)
def crater(x,y,h):
    r=np.hypot(x,y*1.05);an=np.arctan2(y,x);R_=.335*(1+.10*np.sin(an*3+.7)+.06*np.sin(an*7));k=np.clip(1-(r/R_)**2.6,0,1);rim=np.exp(-((r-R_*1.16)/.085)**2);return r,R_,(-.47*k**.75+.060*rim*(1+.5*np.sin(an*5)))*h
def pose(f):
    f=float(f);inS12=f>730;p=pull_at(f);h=hole(f);c=camera(f)
    fr=1. if inS12 else 0.;SC["frost"]=fr*.85;SC["dead"]=ss(801,814,f) if inS12 else 0.;SC["torn"]=ss(466,474,f) if not inS12 else 0.;SC["pale"]=.85*ss(462,481,f)*(1-ss(483,490,f)) if f<600 else 0.;SC["wipe"]=float(wipe_at(f)) if f<290 else 20.;SC.update_tag();bpy.context.view_layer.update_tag() if hasattr(bpy.context.view_layer,"update_tag") else None
    front=f<286
    for o in(G["fs"],G["ft"],G["hf"]): vis(o,front)
    vis(G["hw"],f<214)
    # --- soft world ---
    key=(round(p,5),round(h,4),round(ss(586,675,f) if f<730 else 0,3),round(ss(482,500,f),3))
    if key!=G.get("last"):
        G["last"]=key;sw=key[2]
        for n,(o,V) in G["soft"].items():
            W=V.copy();W[:,2]+=field(V,p);dy=V[:,1] if n=="MX_Skin" else np.zeros(len(V));r,R_,cz=crater(V[:,0],dy,h)
            if n=="MX_Skin": W[:,2]+=cz;wn=np.clip((R_*1.03-r)/.05,0,1)*h;so=np.clip(1.25-(r-R_)/(.34+.35*sw),0,1)*h*(.35+.60*sw)*(r>R_*.9);W[:,2]+=.13*sw*np.exp(-((r-R_*1.45)/.26)**2)*h
            else:
                t=G["top"];ti=np.interp(V[:,0],G["X"],t);dep=ti-V[:,2];W[:,2]+=cz*np.exp(-np.maximum(dep,0)/.55)+.13*sw*np.exp(-((r-R_*1.45)/.26)**2)*h*np.exp(-np.maximum(dep,0)/.4);wn=np.clip((R_*1.05-r)/.06,0,1)*h*np.clip(1-dep/.5,0,1);so=np.clip(1.2-(r-R_)/(.30+.3*sw),0,1)*h*(.25+.60*sw)*np.exp(-np.maximum(dep,0)/.5)
            if n=="MX_Skin": G["skz"]=W[:,2].reshape(300,420)
            setco(o.data,W);setattr_f(o.data,"wound",wn);setattr_f(o.data,"sore",np.clip(so,0,.85))
        W=G["NV0"].copy();W[:,2]+=field(W,p);r,_,cz=crater(W[:,0],np.zeros(len(W)),h);W[:,2]+=cz*np.exp(-np.maximum(-W[:,2],0)/.5)*.9;setco(G["nerve"].data,W)
    lit=ss(368,374,f);wv=(f-369)*.16;L=np.clip((wv-G["NR"])/.35,0,1)*(.45+.55*np.exp(-np.maximum(wv-G["NR"],0)/2.2)) if 366<f<700 else np.zeros(len(G["NR"]));L=L*(1+.9*(ss(477,483,f)-ss(490,505,f)) if f>470 else 1);setattr_f(G["nerve"].data,"lit",np.clip(L,0,1.6));G["nerve"].data.update()
    # --- tag, stalk, vessel ---
    op=0. if inS12 or f<466 else open_at(f);gone=f>=482 and not inS12;o_=off(f) if gone else 0.;st=p if not gone else .92;vf=vis
    for k,o in G["parts"].items():
        V=G["P0"][k];topp=k[-1]=="T"
        if topp and gone and f>497: vf(o,False);continue
        vf(o,True);W=V.copy();isA=k.startswith("Art")
        if isA:
            Cn,S_=G["ArtC"][k],G["ArtS"][k];a=np.zeros(len(V))
            if 290<f<482: ph=beat(f)-S_/4.2/PER*9;fr_=ph-np.floor(ph);a=np.where(ph>0,np.exp(-((fr_-.14)/.085)**2),0)*(.55 if f>399 else 1.)*(1-ss(448,470,f))
            elif inS12:
                u=(f-783)-S_*2.6;a=.60*np.exp(-((u-3)/3.2)**2)
            if gone and not topp: a=.26*np.exp(-((((f-512)/21.)%1-.15)/.1)**2)*(f>508)*np.ones(len(V))
            setattr_f(o.data,"gl",a*(.20 if inS12 else .36));thin=1-(.34+.26*op/.46)*min(1,st/.9)*np.exp(-np.maximum(abs(V[:,2]-.25)-.25,0)/.35)*(0 if inS12 else 1);W=Cn+(V-Cn)*((1+.42*a)*(thin if not gone or topp else 1))[:,None]
        z=V[:,2];e=st if (topp or not gone) else p
        if not(gone and not topp):
            # stalk stretches: full lift above it, easing to the skin's own lift below
            s_=np.clip((z+.10)/.75,0,1);lift_=e*(.92+.55*s_*s_*(3-2*s_));low=field(V,e);W[:,2]+=np.where(z>.0,lift_,np.minimum(lift_,low+.0*z))
            if op: W[:,2]+=op*(ss_a((z-.06)/.42) if isA else 1.) if topp or isA else -.10*op/.46*np.clip((z+.05)/.2,0,1)
            nk=1-.36*min(1,e/.9)*np.exp(-((z-.24)/.24)**2)
            if not isA: cx=CX(z);W[:,0]=cx+(W[:,0]-cx)*nk;W[:,1]=W[:,1]*nk
            if topp and gone: W[:,2]+=o_;W[:,0]+=.05*(f-482)
        else:
            # what is left in the skin drops back and lies under the wound
            r,R_,cz=crater(V[:,0],np.zeros(len(V)),h)
            if isA: zt=ZB+.05;k_=(-.30-(-1.62))/(zt+1.62);W[:,2]=W[:,2]*(1-h)+(-1.62+(W[:,2]+1.62)*k_)*h+field(V,p);w_=np.clip((V[:,2]+1.0)/1.2,0,1)**2*math.exp(-(f-482)/6.);W[:,0]+=.22*w_*math.sin((f-482)*.95);W[:,2]+=.16*w_*math.cos((f-482)*.8)
            else: lim=np.interp(V[:,0],G["X"],G["top"])+cz-.015;W[:,2]=np.minimum(W[:,2]+field(V,p),(W[:,2]+field(V,p))*(1-h)+lim*h);W[:,1]=W[:,1] if k[0]=="F" else W[:,1]*(1-h*.5)
        if sway(f): W[:,0]+=swayx(V[:,2],f)
        setco(o.data,W)
    if front: W=G["VF"].copy();W[:,0]+=swayx(W[:,2],f);setco(G["ft"].data,W)
    # --- giant tweezers ---
    tw=G["tw"];on=396<=f<500;vf(tw,on)
    if on:
        g=.60+.5*JAW(f) if f<406 else .60;TS=250.;g+=.10*(SLIP(f)/.2 if 450<f<464 else 0);j=round(g/TS,7)
        if j!=G["jaw"]: G["jaw"]=j;W=G["W"].copy();s=G["tws"];W[:,2]+=G["bl"]*(j*np.clip(s*1.0+.12,0,1)-G["inn"]+.0042*(1-np.exp(-(1-s)/.07)))*np.clip(s/.15,0,1);setco(tw.data,W)
        tilt=math.radians(13);ax=Vector((math.sin(tilt),.20,math.cos(tilt))).normalized();tn=math.radians(38);zj=Vector((math.cos(tn),math.sin(tn),-math.tan(tilt)*math.cos(tn)));zj=(zj-ax*zj.dot(ax)).normalized();yy=-ax;Rm=Matrix((yy.cross(zj),yy,zj)).transposed().to_4x4();lz=1.22+op+(p*1.47+(SLIP(f) if f<470 else 0.) if f<482 else .90*1.47+o_);tip=Vector((float(CX(1.35))+.05*max(0,f-482),.10,lz-.05))+ax*TWY(f);tw.matrix_world=Matrix.Translation(tip)@Rm@Matrix.Scale(TS,4)@Matrix.Translation((0,-.0684,0))
    blood(f,h);bacteria(f);mist(f);outline(f)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def chain(X,Y,P,R_):
    """distance to a tapering chain of segments"""
    d=np.full(len(X),9.)
    for (a,ra),(b,rb) in zip(zip(P,R_),zip(P[1:],R_[1:])):
        vx,vy=b[0]-a[0],b[1]-a[1];t=np.clip(((X-a[0])*vx+(Y-a[1])*vy)/(vx*vx+vy*vy+1e-9),0,1);d=np.minimum(d,np.hypot(X-a[0]-vx*t,Y-a[1]-vy*t)-(ra+(rb-ra)*t))
    return d
def trail(P,l):
    """first l units of a path, with a fat drop at its head"""
    o=[P[0]];left=l
    for a,b in zip(P,P[1:]):
        L=math.hypot(b[0]-a[0],b[1]-a[1])
        if left<=L: o.append((a[0]+(b[0]-a[0])*left/L,a[1]+(b[1]-a[1])*left/L));break
        o.append(b);left-=L
    return o
def wpath(x,y,dr,n,st,s1,s2,dn=0):
    P=[(x,y)]
    for i in range(n): a=dr+s1*math.sin(i*.55+dr*3)+s2*math.sin(i*1.4+1);x+=math.cos(a)*st;y+=math.sin(a)*st;P.append((x,max(.03,y) if not dn else y))
    return P
RUNS=[(wpath(.36,.12,.22,26,.06,.42,.20),.85,4,.088,24.),(wpath(-.34,.20,2.75,24,.06,-.45,.22),.62,9,.078,26.),(wpath(.12,.42,1.35,16,.06,.4,.3),.50,14,.068,22.)]
DRIP=[(wpath(-.27,.03,-1.60,24,.05,.16,.10,1),.78,5,.052,26.),(wpath(.31,.03,-1.50,20,.05,-.14,.12,1),.40,17,.040,24.)]
def blood(f,h):
    on=509<f<700;vis(G["bt"],on);vis(G["bf"],on)
    if not on: return
    gush=sum(math.exp(-((f-t)/4.5)**2)*a for t,a in((517,1.),(537,.85),(558,.6)));lvl=ss(509,527,f)*(1-.78*ss(564,604,f));z0=-.46+.47*lvl+.030*gush*(1-ss(560,570,f))
    sk=G["skz"];j,i,v,u=G["bi"];gr=(sk[j,i]*(1-u)+sk[j,i+1]*u)*(1-v)+(sk[j+1,i]*(1-u)+sk[j+1,i+1]*u)*v;X,Y=G["bx"],G["by"];r=np.hypot(X,Y*1.05);an=np.arctan2(Y,X)
    sp=1-math.exp(-max(0,f-518)/15.);ed=.335+(.10+.17*np.abs(np.sin(an*2.1+.5))**1.5+.06*np.sin(an*5+1)+.025*np.sin(an*11))*sp*1.7;d=r-ed if sp>0 else np.full(len(X),9.)
    for P,L,dl,w,ta in RUNS:
        l=L*(1-math.exp(-max(0,f-523-dl)/ta))
        if l>.02: T=trail(P,l);n=len(T);d=smin(d,chain(X,Y,T,[w*(1-.35*q/n+.15*math.sin(q*1.7)) for q in range(n-1)]+[w*1.15]),.09)
    film=.036*np.sqrt(np.clip(-d/.06,0,1))*(1-.25*ss(570,610,f));rip=.006*np.sin(r*38-f*.9)*math.exp(-max(0,f-512)/60)*(.3+gush);Z=np.where(d<0,gr+film,gr-.05)
    cup=np.where(r<.46,z0+rip-.02*np.clip(r/.335,0,1)**4*0,-9.);Z=np.maximum(Z,cup);setco(G["bt"].data,np.c_[X,Y,Z])
    # section face: the filled cup plus two runs down the flesh
    x,z=G["fx"],G["fz"];g0=np.interp(x,G["X"],sk[0]);top_=z0+rip[0]*0+.006*np.sin(x*26-f*.8)*gush;dc=np.maximum(np.maximum(z-top_,g0+.004-z)*.9,np.abs(x)-.44);d=dc
    for P,L,dl,w,ta in DRIP:
        l=L*(1-math.exp(-max(0,f-523-dl)/ta))
        if l>.02: T=trail(P,l);n=len(T);d=smin(d,chain(x,z,T,[w*(1-.40*q/n+.12*math.sin(q*1.9)) for q in range(n-1)]+[w*1.25]),.05)
    t=np.sqrt(np.clip(-d/.055,0,1))*.72+.28*np.sqrt(np.clip(1-(1-np.clip(-d/.24,0,1))**2,0,1));rp=.010*np.sin(x*9+f*.10)*np.sin(z*13-f*.16)*np.clip(-d/.06,0,1);setco(G["bf"].data,np.c_[x,np.where(d<0,-.030-.085*t+rp,.10),np.where(d<0,z,np.minimum(z,np.where((abs(x)<.44)&(top_>g0),top_+.003,g0-.025)))])
def ground(x,y,h):
    u=min(max((x+7)/14*419,0),418.99);i=int(u);u-=i;Y=G["Yc"];j=int(min(max(np.searchsorted(Y,y,side="right")-1,0),298));v=min(1,max(0,(y-Y[j])/(Y[j+1]-Y[j])));K=G["skz"];return float((K[j,i]*(1-u)+K[j,i+1]*u)*(1-v)+(K[j+1,i]*(1-u)+K[j+1,i+1]*u)*v)
def bacteria(f):
    for g in G["germ"]:
        o=g["o"];u=f-g["t0"]+26
        if f>700 or u<0: vis(o,False);continue
        vis(o,True);s=g["s"];d=g["v"]*(u*.55+max(0,u-14)*.5);r=max(g["rb"],g["r0"]-d);r=g["rb"]+(g["r0"]-g["rb"])*(1-min(1,d/(g["r0"]-g["rb"])));ar_=ss(0,1,1-(r-g["rb"])/.9);th=g["th"]+(g["tb"]-g["th"])*ar_+(.10+.16*ar_)*math.sin(f*.11+g["w"]);r=max(.02,r+.035*ar_*math.sin(f*.17+g["w"]*2))
        def P(r): x,y=math.cos(th)*r,max(.05,math.sin(th)*r);return Vector((x,y,ground(x,y,1)))
        p=P(r);q=P(max(.02,r-.07));t=(q-p);t=t.normalized() if t.length>1e-5 else Vector((0,-1,0));hop=.02*abs(math.sin(f*.35+g["w"]));w=.45*math.sin(f*.42+g["w"]);k=ss(0,1,1-(r-g['rb'])/.5);t=(t+Vector((math.cos(th+1.57),math.sin(th+1.57),0))*w+Vector((math.cos(g['w']*3),.6*math.sin(g['w']*3),.5*math.sin(g['w']*5)))*1.1*k).normalized();grow=ss(0,6,u)
        o.matrix_world=Matrix.Translation(p+Vector((0,0,s*.52+hop)))@t.to_track_quat("Z","Y").to_matrix().to_4x4()@Matrix.Rotation(f*.10*g["spin"],4,"Z")@Matrix.Diagonal((s*grow,s*grow,s*1.15*grow,1))
def mist(f):
    rnd=random.Random(5);cam=G["cam"]
    for i,o in enumerate(G["puff"]):
        a=[rnd.random() for _ in range(5)]
        if not 770<f<838: vis(o,False);continue
        M=cam.matrix_world;e=(1-ss(776,793,f)) if i<8 else 0;d=1.1+1.2*a[3] if i<8 else 2.0+.6*a[3]
        p=M@Vector(((a[1]-.5)*(1.1 if i<8 else 2.6)+.01*(f-780)*(a[2]-.5),(a[2]-.5)*1.7 if i<8 else -.75+.3*a[2],-d));set_card(o,cam,p,.7 if i<8 else .55,(.75*e if i<8 else .20),a[4]*6+f*.006,i*2.7+f*.008)
def outline(f):
    on=229<f<260
    if G["outline"]: vis(G["outline"][0],on)
    if not on: return
    if G["outline"] is None:
        # silhouette of the stalk as the lens sees it at f243
        camera(243);M=G["cam"].matrix_world;cl=M.translation.copy();rt=(M.to_3x3()@Vector((1,0,0)));rt.z=0;rt.normalize();V=G["VF"];pts=[]
        zs=np.linspace(.06,.78,15);L=[];R_=[]
        for z in zs:
            b=V[abs(V[:,2]-z)<.03];q=b[:,0]*rt.x+b[:,1]*rt.y;L.append(q.min()-.012);R_.append(q.max()+.012)
        to=Vector((cl.x,cl.y,0)).normalized()*.0
        pa=[tuple(rt*l+Vector((0,0,z))+to) for l,z in zip(L,zs)];pb=[tuple(rt*l+Vector((0,0,z))+to) for l,z in zip(R_,zs)]
        o,V_,C_,S_=tubes("MX_Outline",[(pa,[.021]*len(pa)),(pb,[.021]*len(pb))],G["peach"],ns=8,col="05_FX",k=3);o.visible_shadow=False;n=len(V_)//2;S_=np.r_[S_[:n],S_[:n]];G["outline"]=(o,V_,C_,S_/S_.max());camera(f)
    o,V,Cn,S=G["outline"];u=ss(231,244,f);a=np.clip((u*1.1-S)/.05,0,1)*(1-ss(253,259,f));W=Cn+(V-Cn)*a[:,None];W[:,0]+=swayx(Cn[:,2],f);setco(o.data,W)
def speed_points(f):
    P=[Vector((0,0,.3)),Vector((.6,0,0))]
    if 396<=f<500: P.append(G["tw"].matrix_world@Vector((0,.0684,0)))
    return P

def subs(f):
    """extra blur samples for fast objects (camera speed is measured separately)"""
    return 18 if 483<=f<=488 else 8 if 196<=f<=212 or 335<=f<=363 else 8 if 481<=f<=491 else 14 if 266<=f<=275 else 16 if 399<=f<=403 else 8 if 262<=f<=279 or 396<=f<=407 else 5 if 411<=f<=424 or 441<=f<482 else 4 if 424<f<441 else 3 if 262<=f<=286 or 604<=f<=668 or 509<=f<=545 else 2 if 182<=f<262 else 1
def anchors(f): return [Vector((0,0,.4)),Vector((.7,0,.0)),Vector((0,0,-.6))]
