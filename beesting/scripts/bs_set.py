"""World of the bee stinger reel. 1 unit = 1 mm. Section plane y=0, camera on -y, sting hole at the origin. No keyframes: pose(frame) in bs_anim.py sets everything.
Material helpers come from skintag/macro_set.py + animlib.py + ingrown/ing_set.py (do not edit those)."""
import bpy,math,random,os,numpy as np
from mathutils import Vector,Matrix,noise,kdtree
ROOT=r"D:\3d shorts"
ig={"__name__":"ing"};exec(compile(open(ROOT+r"\ingrown\scripts\ing_set.py",encoding="utf8").read(),"ing_set.py","exec"),ig)
mx,al=ig["mx"],ig["al"]
N,ramp,mixc,bump,obc,at,lin,mat,obj,grid,attr,coll,nz=[mx[k] for k in "N ramp mixc bump obc at lin mat obj grid attr coll nz".split()]
curve,ss,ease_in,ease_out,rig,project,co,setco,setattr_f,vis,math_,oat,oprop=[al[k] for k in "curve ss ease_in ease_out rig project co setco setattr_f vis math_ oat oprop".split()]
smooth,fatcells,redden,sceneat=[ig[k] for k in "smooth fatcells redden sceneat".split()]
SC=bpy.context.scene;D=bpy.data;G={}
sss=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
# ---------- arm skin: dense in the middle, coarse far out, rounded like a forearm ----------
def axis(d0,half,n,growto): s=np.geomspace(d0,growto,n);return np.r_[np.arange(0,half,d0),half+np.cumsum(s)]
def drop(x,y): return -np.maximum(0,np.abs(y-2)-6.)**2/75.-np.maximum(0,np.abs(x)-9.)**2/260.
def sheets():
    p=ROOT+r"\beesting\scripts\_skin_v2.npz"
    if os.path.exists(p): z=np.load(p);return {k:z[k] for k in z.files}
    h=axis(.034,3.6,62,1.35);X=np.r_[-h[:0:-1],h];Yb=np.r_[0,np.cumsum(np.geomspace(.02,.62,250))];Yf=-np.r_[0,np.cumsum(np.geomspace(.02,.55,170))]
    pr=np.random.default_rng(3);x1=X[-1]+1;P=np.c_[pr.uniform(-x1,x1,26000),pr.uniform(Yf[-1]-1,Yb[-1]+1,26000)];kd=kdtree.KDTree(len(P));[kd.insert((q[0]*.72,q[1]*1.25,0),i) for i,q in enumerate(P)];kd.balance()
    def top(x,y,far):
        wx=x+.22*nz(x,y,0,.9,2);wy=y+.16*nz(x+9,y,3,.9,2);q=kd.find_n((wx*.72,wy*1.25,0),2);e=min(1,(q[1][2]-q[0][2])/.50);e=e*e*(3-2*e)
        r=math.hypot(x,y);k=min(1,max(0,(r-.10)/.5));return (.040*e-.029)*(.35+.65*k)*far+(.16*nz(x,y,7,.33,2)+.30*nz(x,y,2,.07,2)*min(1,r/8))*k,e
    out=dict(X=X,Yb=Yb,Yf=Yf);gx=np.gradient(X)
    for n,Y in(("back",Yb),("front",Yf)):
        gy=np.abs(np.gradient(Y));Q=np.array([(x,y,*top(x,y,min(1.,.22/max(a,b)))) for y,b in zip(Y,gy) for x,a in zip(X,gx)]);Q[:,2]+=drop(Q[:,0],Q[:,1]);out[n]=Q
    np.savez_compressed(p,**out);return out
# ---------- small builders ----------
def tube_curve(name,paths,m,col="02_Cutters",res=3):
    cu=D.curves.new(name,"CURVE");cu.dimensions="3D";cu.bevel_depth=1.;cu.bevel_resolution=res;cu.resolution_u=6;cu.use_fill_caps=True
    for pts,rad in paths:
        s=cu.splines.new("BEZIER");s.bezier_points.add(len(pts)-1)
        for p,q,r in zip(s.bezier_points,pts,rad): p.co=q;p.radius=r;p.handle_left_type=p.handle_right_type="AUTO"
    o=D.objects.new(name,cu);cu.materials.append(m);coll(col).objects.link(o);return o
def ringmesh(name,C,A,B,m,nr=48,fn=None,par=None,col="03_Props"):
    """closed tube: centres C, half widths A (x) and B (y) per ring; fn(theta,i)->radius factor"""
    a=np.linspace(0,2*math.pi,nr,endpoint=False);V=[]
    for i,(c,ra,rb) in enumerate(zip(C,A,B)):
        k=fn(a,i/(len(C)-1)) if fn else 1.;V.append(np.c_[c[0]+np.cos(a)*ra*k,c[1]+np.sin(a)*rb*k,np.full(nr,c[2])])
    n=len(C);V=np.vstack(V+[[C[0]],[C[-1]]]);F=ig["tubefaces"](n,nr).tolist();F+=[(j,n*nr,(j+1)%nr) for j in range(nr)]+[((n-1)*nr+j,(n-1)*nr+(j+1)%nr,n*nr+1) for j in range(nr)]
    o=obj(name,V,F,m,col);o.parent=par;return o
def arm_b(nt,b):
    """human skin: peach with pink blotches and freckles, fine crossing lines instead of pads"""
    c=ramp(nt,at(nt,"h"),[(0.,"#C58A6C"),(.45,"#DDA888"),(1.,"#E6B799")]);n=N(nt,"ShaderNodeTexNoise",Scale=.55,Detail=5);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);c=mixc(nt,.45,c,ramp(nt,n.outputs[0],[(.32,"#C98672"),(.52,"#DDAA8C"),(.72,"#EBC6A8")]))
    fk=N(nt,"ShaderNodeTexVoronoi",Scale=.42);nt.links.new(obc(nt,(1,1.2,1)),fk.inputs["Vector"]);c=mixc(nt,ramp(nt,fk.outputs["Distance"],[(.07,.45),(.16,0.)]),c,lin("#8E5336"));G["skincol"]=1;nt.links.new(c,b.inputs["Base Color"])
    f=N(nt,"ShaderNodeTexNoise",Scale=16,Detail=5);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);q=bump(nt,b,f.outputs[0],.14,.03);v=N(nt,"ShaderNodeTexVoronoi",Scale=5.5,_feature="DISTANCE_TO_EDGE");w=nt.nodes.new("ShaderNodeVectorMath");w.operation="MULTIPLY_ADD";w.inputs[1].default_value=(.30,)*3;nt.links.new(f.outputs[1],w.inputs[0]);nt.links.new(obc(nt,(.75,1.35,1)),w.inputs[2]);nt.links.new(w.outputs[0],v.inputs["Vector"])
    bump(nt,b,ramp(nt,v.outputs[0],[(0.,0.),(.12,1.)]),.22,.016,q);nt.links.new(ramp(nt,f.outputs[0],[(.3,.50),(.7,.68)]),b.inputs["Roughness"])
# ---------- stinger materials ----------
def chitin_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=5,Detail=5);nt.links.new(obc(nt,(1,1,.25)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.30,"#8C3D10"),(.50,"#BF6A1C"),(.72,"#E39A3A")])
    lw=N(nt,"ShaderNodeLayerWeight",Blend=.40);c=mixc(nt,math_(nt,"MULTIPLY",lw.outputs["Facing"],.55),c,lin("#5A220A"));c=mixc(nt,at(nt,"edge"),c,lin("#F6C46A"));nt.links.new(c,b.inputs["Base Color"])
    f=N(nt,"ShaderNodeTexNoise",Scale=26,Detail=4);nt.links.new(obc(nt,(1,1,.12)),f.inputs["Vector"]);bump(nt,b,f.outputs[0],.16,.02);nt.links.new(ramp(nt,f.outputs[0],[(.3,.22),(.7,.42)]),b.inputs["Roughness"])
def muscle_b(nt,b):
    w=N(nt,"ShaderNodeTexWave",Scale=4.6,Distortion=3.4,Detail=3,_bands_direction="X");nt.links.new(obc(nt,(1,1,.22)),w.inputs["Vector"]);c=ramp(nt,w.outputs["Fac"],[(0.,"#8E332F"),(.5,"#A8473F"),(1.,"#BC6052")]);nt.links.new(c,b.inputs["Base Color"])
    q=bump(nt,b,w.outputs["Fac"],.30,.04);s=N(nt,"ShaderNodeTexWave",Scale=11,Distortion=.6,_bands_direction="Z");nt.links.new(obc(nt,(1,1,1)),s.inputs["Vector"]);bump(nt,b,s.outputs["Fac"],.10,.02,q)
    b.inputs["Emission Color"].default_value=lin("#FF7A5A");nt.links.new(math_(nt,"MULTIPLY",sceneat(nt,"bs_muscle"),.9),b.inputs["Emission Strength"])
def nerve_b(nt,b):
    b.inputs["Base Color"].default_value=lin("#F3E6B8");b.inputs["Emission Color"].default_value=lin("#A8DCFF");t=N(nt,"ShaderNodeTexCoord");s=nt.nodes.new("ShaderNodeSeparateXYZ");nt.links.new(t.outputs["Object"],s.inputs[0])
    v=math_(nt,"FRACT",math_(nt,"ADD",math_(nt,"MULTIPLY",s.outputs[2],1.1),sceneat(nt,"bs_spark")));p=ramp(nt,v,[(.0,.10),(.80,.10),(.93,1.),(1.,.10)]);nt.links.new(math_(nt,"MULTIPLY",math_(nt,"MULTIPLY",p,sceneat(nt,"bs_nerve")),7.),b.inputs["Emission Strength"])
def membrane(name,col,lo,hi,rough=.18):
    """thin wet skin: clear when seen straight on, milky at the edges"""
    m=mat(name,None,**{"Base Color":lin(col),"Roughness":rough,"Coat Weight":.8,"Coat Roughness":.06});nt=m.node_tree;b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED");lw=N(nt,"ShaderNodeLayerWeight",Blend=.42)
    n=N(nt,"ShaderNodeTexNoise",Scale=3.2,Detail=4);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);bump(nt,b,n.outputs[0],.14,.05);a=math_(nt,"ADD",ramp(nt,lw.outputs["Facing"],[(.05,lo),(.80,hi)]),math_(nt,"MULTIPLY",ramp(nt,n.outputs[0],[(.5,0.),(.75,1.)]),.12));nt.links.new(a,b.inputs["Alpha"]);m.surface_render_method="DITHERED";m.use_transparent_shadow=False;return m
# ---------- stinger: local z up, tip at 0, bulb from 2.0 ----------
BZ=2.05
def blade(side,m,par):
    """one lancet: rounded strip, nine hooked barbs on the outer edge that point back up"""
    n=520;Z=np.linspace(0,BZ+.28,n);nb=9;z0,z1=.10,1.28;u=(Z-z0)/(z1-z0)*nb;s=np.where((u>0)&(u<nb),np.modf(np.clip(u,0,nb))[0],0.);s=np.where(s<.86,(s/.86)**1.5,np.clip((1-s)/.14,0,1))*((u>0)&(u<nb))
    base=.020+.085*smooth(Z/.75)+.035*smooth((Z-1.1)/.9);amp=.072*(1-.35*np.clip(u/nb,0,1));th=.030+.055*smooth(Z/.8);k=24;a=np.linspace(0,2*math.pi,k,endpoint=False);V=[];E=[]
    for z,b_,q,h_ in zip(Z,base,s*amp,th):
        w=(np.cos(a)+1)/2;o_=w**2.2;V.append(np.c_[side*(.022+b_*w+q*o_),-.035+np.sin(a)*h_*(1-.55*o_*min(1,q/.04)),z+.075*(q/.072)*o_]);E.append(np.clip(q/.06,0,1)*o_)
    V=np.vstack(V);F=ig["tubefaces"](n,k).tolist();c=len(V);V=np.vstack([V,[side*.012,-.035,-.07]]);F+=[(j,c,(j+1)%k) for j in range(k)]
    if side<0: F=[f[::-1] for f in F]
    o=obj("BS_Blade"+("R" if side>0 else "L"),V,F,m,"03_Props");attr(o,"edge",np.r_[np.concatenate(E),.6]);o.parent=par;return o
def stinger():
    R_=D.objects.new("BS_Stinger",None);coll("03_Props").objects.link(R_);T=D.objects.new("BS_Tissue",None);coll("03_Props").objects.link(T);T.parent=R_
    M=dict(ch=mat("chitin",chitin_b,**sss(.22,.10),**{"Coat Weight":.9,"Coat Roughness":.08}),mu=mat("muscle",muscle_b,Roughness=.34,**sss(.30,.12),**{"Coat Weight":.7,"Coat Roughness":.12}),ne=mat("ganglion",nerve_b,Roughness=.35),sac=membrane("sac","#FFE9C4",.03,.55),
      ven=mat("venom",None,**{"Base Color":lin("#F0A010"),"Roughness":.10,"Coat Weight":1.,"Emission Color":lin("#FFA81A"),"Emission Strength":.30},**sss(.5,.25)),tis=membrane("tissue","#F6D9C4",.45,.95,.3))
    G["M"]=M;Z=np.linspace(.10,BZ,60);r=.016+.075*smooth(Z/.9)+.030*smooth((Z-1.0)/.9);G["stylet"]=ringmesh("BS_Stylet",[(0,.045,z) for z in Z],r*1.05,r*.9,M["ch"],28,None,R_)
    z=np.linspace(0,1,40);br=.105+.155*np.sin(np.pi*np.clip(z*1.02,0,1))**.8;G["bulb"]=ringmesh("BS_Bulb",[(0,.06,BZ-.04+.80*q) for q in z],br,br*.9,membrane("bulb","#D9781E",.10,.85),40,None,R_)
    G["blL"],G["blR"]=blade(-1,M["ch"],R_),blade(1,M["ch"],R_)
    # venom on its way: a gold thread in the groove between the blades, drops that run down it, two cup valves in the bulb, and the cloud it makes in the skin
    q_=np.linspace(0,1,30);G["groove"]=ringmesh("BS_Groove",[(0,-.052,.02+(BZ+.1)*t) for t in q_],.020+0*q_,.020+0*q_,M["ven"],12,None,R_);G["pool"]=ringmesh("BS_Pool",[(0,.05,BZ+.02+.62*t) for t in q_],.80*np.interp(q_,z,br),.66*np.interp(q_,z,br),M["ven"],28,None,R_)
    def blob(n,m,par,sub=3):
        me=D.meshes.new(n);import bmesh;bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=sub,radius=1.);bm.to_mesh(me);bm.free();me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.materials.append(m);o=D.objects.new(n,me);coll("03_Props").objects.link(o);o.parent=par;return o
    M["glowd"]=mat("venomdrop",None,**{"Base Color":lin("#FFC21A"),"Roughness":.10,"Coat Weight":1.,"Emission Color":lin("#FFD23C"),"Emission Strength":.9});G["drops"]=[blob(f"BS_Drop{k}",M["glowd"],R_) for k in range(4)];M["val"]=mat("valve",None,**{"Base Color":lin("#FFE3B0"),"Roughness":.25,"Coat Weight":.8})
    for sd in(-1,1): t_=np.linspace(0,1,14);G["val%+d"%sd]=ringmesh("BS_Valve%+d"%sd,[(sd*.105,-.10,.20*t) for t in t_],.020+.075*(1-t_)**.6,.020+.070*(1-t_)**.6,M["val"],24,None,R_)
    rb=random.Random(12);G["cloud"]=[];M["glow"]=mat("venomglow",None,**{"Base Color":lin("#FFC21A"),"Roughness":.12,"Coat Weight":1.,"Emission Color":lin("#FFC81E"),"Emission Strength":.95})
    for k in range(110):
        a=rb.uniform(0,6.28);q=rb.random()**.6;G["cloud"].append(dict(o=blob(f"BS_Cloud{k}",M["glow"],None,2),a=a,q=q,r=rb.uniform(.045,.105)*(1.25-.6*q),p=k%3,y=rb.uniform(-.10,-.02)))
    # the two arms that carry the blades out to the muscle plates
    for sd in(-1,1): G["arm%+d"%sd]=tube_curve("BS_Arm%+d"%sd,[([(sd*.10,-.04,BZ+.20),(sd*.22,-.05,BZ+.52),(sd*.50,-.06,BZ+.86),(sd*.86,.0,BZ+.80),(sd*1.02,.05,BZ+.52)],[.050,.052,.056,.060,.050])],M["ch"],"03_Props");G["arm%+d"%sd].parent=R_
    # muscle: three overlapping spindles each side
    for sd in(-1,1):
        for k,(x,y,zc,w,h,tl) in enumerate(((.66,.10,BZ+.95,.25,.60,-.34),(.93,.20,BZ+.78,.22,.52,-.10),(.50,.30,BZ+1.10,.22,.56,-.50))):
            q=np.linspace(0,1,36);pr=np.sin(np.pi*np.clip(q,.02,.98))**.72;o=ringmesh(f"BS_Muscle{sd:+d}{k}",[(0,0,(t-.5)*2*h) for t in q],w*pr,w*.72*pr,M["mu"],40,lambda a,t:1+.05*np.sin(a*7+t*3),T);o.location=(sd*x,y,zc);o.rotation_euler=(0,sd*tl,0);G[f"mu{sd:+d}{k}"]=o
    # venom sac and what is in it
    q=np.linspace(0,1,64);pr=np.sin(np.pi*np.clip(q,.004,.996)**.80)**.62;C=[(.10*math.sin(t*2.6),.02+.10*t,t*1.75) for t in q];lump=lambda a,t:1+.035*np.sin(a*3+t*5)+.02*np.sin(a*5-t*9)
    s=ringmesh("BS_Sac",C,.56*pr,.50*pr,M["sac"],64,lump,T);s.location=(.02,.04,BZ+.66);G["sac"]=s;G["V_sac"]=co(s.data)
    v=ringmesh("BS_Venom",C,.505*pr,.445*pr,M["ven"],64,lump,T);v.location=s.location;G["venom"]=v;G["V_ven"]=co(v.data)
    # nerve bundle: a chain of beads with threads down to the muscles
    P=[];B=[(-.30,-.40,BZ+1.66,.15),(-.20,-.47,BZ+1.38,.125),(-.12,-.44,BZ+1.13,.105)]
    for x,y,z_,r_ in B:
        q=np.linspace(0,1,20);w=np.sqrt(np.clip(1-(2*q-1)**2,0.002,1));o=ringmesh(f"BS_Gang{len(P)}",[(x,y,z_+(t-.5)*2*r_*.95) for t in q],r_*w*1.15,r_*w*.8,M["ne"],28,None,T);P.append(o)
    th=[([(B[0][0],B[0][1],B[0][2]),(-.25,-.46,BZ+1.52),(B[1][0],B[1][1],B[1][2]),(-.16,-.47,BZ+1.25),(B[2][0],B[2][1],B[2][2])],[.05]*5)]
    for k,(b_,e) in enumerate(((0,(-.95,-.02,BZ+1.35)),(0,(.45,-.28,BZ+1.95)),(1,(-.82,-.08,BZ+1.0)),(1,(.62,-.12,BZ+1.28)),(2,(-.55,-.12,BZ+.72)),(2,(.50,-.14,BZ+.80)),(0,(-.50,.05,BZ+2.35)))):
        x,y,z_,_=B[b_];th.append(([(x,y,z_),(x+(e[0]-x)*.35,y-.07,z_+(e[2]-z_)*.15+.05),(x+(e[0]-x)*.72,(y*.4+e[1]*.6)-.08,z_+(e[2]-z_)*.65),e],[.034,.026,.020,.012]))
    G["threads"]=tube_curve("BS_Threads",th,M["ne"],"03_Props");G["threads"].parent=T;G["gang"]=P
    # torn edge: pale ragged film round the top
    rnd=random.Random(8);V=[];F=[]
    for k in range(9):
        a=2*math.pi*k/9+rnd.uniform(-.15,.15);L=rnd.uniform(.15,.42);w=rnd.uniform(.07,.15);ox,oy=math.cos(a)*.62,.15+math.sin(a)*.42;b=len(V);lean=rnd.uniform(-.25,.25)
        for i in range(9):
            t=i/8;ww=w*(1-t)**.7;x=ox+math.cos(a)*.22*math.sin(t*2)+lean*t*t;y=oy+math.sin(a)*.2*math.sin(t*2);z_=BZ+1.35+L*t+.05*math.sin(t*7+k);V+=[(x-ww*math.sin(a),y+ww*math.cos(a),z_),(x+ww*math.sin(a),y-ww*math.cos(a),z_)]
        F+=[(b+2*i,b+2*i+1,b+2*i+3,b+2*i+2) for i in range(8)]
    o=obj("BS_Torn",V,F,M["tis"],"03_Props");o.parent=T;m_=o.modifiers.new("S","SOLIDIFY");m_.thickness=.018;G["torn"]=o;G["root"],G["tissue"]=R_,T
# ---------- bee ----------
def bee(i=0):
    with D.libraries.load(ROOT+r"\assets\beesting\bee.blend") as (a,b): b.objects=["BEE_Rig","BEE_Mesh"]
    r=next(o for o in b.objects if o.type=="ARMATURE");m=next(o for o in b.objects if o.type=="MESH")
    for o in(r,m): o.name=f"BS_{o.name}{i}";coll("04_Characters").objects.link(o)
    bpy.context.view_layer.update();r.hide_render=True;m.data.polygons.foreach_set("use_smooth",[True]*len(m.data.polygons));W=r.matrix_world.copy();ax=W.to_3x3().inverted()
    for mt in m.data.materials:
        for n in mt.node_tree.nodes:
            if n.type=="BSDF_PRINCIPLED" and not n.inputs["Emission Color"].links: n.inputs["Emission Strength"].default_value=0
            elif n.type=="BSDF_PRINCIPLED": [mt.node_tree.links.remove(l) for l in list(n.inputs["Emission Color"].links)];n.inputs["Emission Strength"].default_value=0
        nt=mt.node_tree;pb=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED");q=pb.inputs["Roughness"]
        if q.links and not mt.name.startswith("Wing"):      # dry fur and shell, no sparkles
            mr=N(nt,"ShaderNodeMapRange");nt.links.new(q.links[0].from_socket,mr.inputs[0]);mr.inputs[3].default_value=.55;mr.inputs[4].default_value=.92;nt.links.new(mr.outputs[0],q);pb.inputs["Specular IOR Level"].default_value=.22
        if mt.name.startswith("Wing"): mt.surface_render_method="DITHERED"
    nm={}
    for b_ in r.data.bones: nm[b_.name.rsplit("_",1)[0]]=b_.name
    Ry={b_.name:b_.matrix_local.to_3x3() for b_ in r.data.bones};return dict(rig=r,mesh=m,W=W,ax=ax,nm=nm,B=Ry)
def bone(b,n,axis_,deg):
    """turn a bone about an axis given in the bee's own rest space (x back, y right, z up)"""
    pb=b["rig"].pose.bones[b["nm"][n]];L=b["B"][pb.name];a=(b["ax"]@Vector(axis_)).normalized();pb.rotation_mode="QUATERNION";pb.rotation_quaternion=(L.inverted()@Matrix.Rotation(math.radians(deg),3,a)@L).to_quaternion()
ABD=["BeeAbdomen1_032","BeeAbdomen2_033","BeeAbdomen3_034","BeeAbdomen4_035","BeeAbdomen5_036","BeeAbdomen6_037"]
def set_bee(b,tip,head_az,curl=45.,pitch=0.,roll=0.,flap=None,legs=0.,f=0.,gape=0.,twitch=1.):
    """tip = where the end of the abdomen sits; head_az = compass direction of the head (deg, 0 = +x, 90 = +y)"""
    for k,n in enumerate(ABD): bone(b,n,(0,1,0),curl*(.06,.14,.20,.22,.20,.18)[k]+twitch*1.2*math.sin(f*.55-k*.7))
    bone(b,"BeeAbdomenSting_Up_038",(0,1,0),-gape);bone(b,"BeeAbdomenSting_Dwn_039",(0,1,0),gape)
    for s,sg in(("R",1),("L",-1)):
        a=8. if flap is None else 62*flap+6;sw=0. if flap is None else 48
        for w,q in(("Frnt",1.),("Bck",.85)):
            n=f"BeeWing_{w}_{s}_04{dict(Frnt=dict(R=0,L=1),Bck=dict(R=2,L=3))[w][s]}";pb=b["rig"].pose.bones[b["nm"][n]];L=b["B"][pb.name];X=(b["ax"]@Vector((1,0,0))).normalized();Z_=(b["ax"]@Vector((0,0,1))).normalized()
            R=Matrix.Rotation(math.radians(sg*a*q),3,X)@Matrix.Rotation(math.radians(sg*sw),3,Z_);pb.rotation_mode="QUATERNION";pb.rotation_quaternion=(L.inverted()@R@L).to_quaternion()
    for s,sg in(("L",-1),("R",1)):
        c=0 if s=="L" else 1
        for n,amt in((f"Bee{s}LegFront2_0{46+8*c}",30),(f"Bee{s}LegMid2_0{62+8*c}",34),(f"Bee{s}LegBack2_0{78+8*c}",26)): bone(b,n,(1,0,0),-sg*(legs*amt+(2.5*math.sin(f*.8+amt) if legs else 0)))
    for s in "LR": bone(b,"BeeHornL2_07" if s=="L" else "BeeHornR2_012",(0,1,0),6*math.sin(f*.37+(1 if s=="L" else 0)))
    H=Matrix.Rotation(math.radians(head_az-180),4,"Z")@Matrix.Rotation(math.radians(roll),4,"X")@Matrix.Rotation(math.radians(pitch),4,"Y");r=b["rig"];r.matrix_world=H@b["W"];bpy.context.view_layer.update()
    t=r.matrix_world@r.pose.bones[b["nm"]["BeeAbdomenSting_Up_038"]].head;r.matrix_world=Matrix.Translation(Vector(tip)-t)@r.matrix_world
# ---------- everything ----------
LG=dict(g=[(0.,"#8DB557"),(.035,"#A9CB6B"),(.075,"#D6E596"),(.115,"#FFF0C0"),(.18,"#CFEFF8"),(.32,"#7FD0F6"),(.55,"#3FA2EA"),(.85,"#3D6FD6")],glow="#FFF6D0",b=("#FFF6D8","#E8FFC0","#FFFFFF","#FFE39A"),rl="#FFE2B0",rr="#A9CCFF")
def build(nbees=1):
    mx["wipe"]()
    for o in [o for o in D.objects if o.name.startswith("BS_")]: D.objects.remove(o,do_unlink=True)
    rnd=random.Random(7);rng=np.random.default_rng(5)
    M=dict(skin=mat("skin",arm_b,**sss(.22,.20)),epi=mat("epi",mx["epi_b"],Roughness=.42,**sss(.3,.12)),derm=mat("derm",mx["derm_b"],Roughness=.20,**sss(.12,.08),**{"Coat Weight":1.,"Coat Roughness":.05}),
      fat=mat("fat",ig["fat_b"],Roughness=.24,**sss(.30,.16),**{"Coat Weight":.7,"Coat Roughness":.09}),hair=mat("hair",None,**{"Base Color":lin("#8A5E3C"),"Roughness":.42}),art=mat("artery",None,**{"Base Color":lin("#C2161C"),"Roughness":.22,"Coat Weight":.6}),vein=mat("vein",None,**{"Base Color":lin("#2F5FA8"),"Roughness":.24,"Coat Weight":.6}),
      nerve=mat("nerve",None,**{"Base Color":lin("#F2C92E"),"Roughness":.32,"Coat Weight":.3,"Emission Color":lin("#FFD23A"),"Emission Strength":.25}))
    redden(M["skin"],"#D2232B",.88,.06);nt_=M["skin"].node_tree;b_=next(n for n in nt_.nodes if n.type=="BSDF_PRINCIPLED");nt_.links.new(mixc(nt_,at(nt_,"pale"),b_.inputs["Base Color"].links[0].from_socket,lin("#F7DCCB")),b_.inputs["Base Color"]);redden(M["epi"],"#E8323C",.80,.05);redden(M["derm"],"#D40F1E",.62,.05);G["MS"]=M
    S=sheets();X=S["X"];nx=len(X);inf=lambda x,y,z:np.exp(-(x/1.25)**2-(y/1.25)**2-((np.minimum(z,0)+.25)/.95)**2*(z<-.25))
    for k,Y,fl in(("back",S["Yb"],False),("front",S["Yf"],True)):
        Q=S[k];o=obj("MX_Skin_"+k,Q[:,:3],grid(nx,len(Y),fl),M["skin"],"01_Terrain");attr(o,"h",Q[:,3]);attr(o,"inf",inf(Q[:,0],Q[:,1],0*Q[:,0]));G[k],G["V_"+k]=o,Q[:,:3].copy()
    tp=G["V_back"][:nx,2];srf=lambda x:np.interp(x,X,tp);G["srf"]=srf;W=9.
    Xe=np.linspace(-W,W,520);te=srf(Xe);w1=np.array([.17+.035*nz(x,0,1,1.1,2) for x in Xe]);w2=np.array([1.55+.09*math.sin(x*2.1+.6)+.10*nz(x,2,1,.8,2) for x in Xe])
    nv=14;T_=np.linspace(0,1,nv)[:,None];Z=te-w1*T_;Xg=np.broadcast_to(Xe,Z.shape);Y=-.035*np.sin(np.pi*np.clip(T_,0,1))**.5*np.ones_like(Z);V=np.c_[Xg.ravel(),Y.ravel(),Z.ravel()];o=obj("MX_Epidermis",V,grid(520,nv,True),M["epi"],"02_Cutters");attr(o,"inf",inf(V[:,0],0*V[:,0],V[:,2]));G["epi"],G["V_epi"]=o,V
    Xd=np.linspace(-W,W,1500);nd=210;zt=np.interp(Xd,Xe,te-w1);zb=np.interp(Xd,Xe,-w2-.12);T_=np.linspace(0,1,nd)[:,None];Zd=zt+(zb-zt)*T_;Xg=np.broadcast_to(Xd,Zd.shape);rel,gap,hue=mx["cells"](Xg,Zd);Yd=.050-.058*rel*np.clip(T_/.03,0,1);V=np.c_[Xg.ravel(),Yd.ravel(),Zd.ravel()]
    o=obj("MX_Dermis",V,grid(1500,nd,True),M["derm"],"02_Cutters");attr(o,"gap",gap.ravel());attr(o,"hue",hue.ravel());attr(o,"inf",inf(V[:,0],0*V[:,0],V[:,2]));G["derm"],G["V_derm"]=o,V
    Xf=np.linspace(-7,7,700);nf=200;T_=np.linspace(0,1,nf)[:,None];zt=-np.interp(Xf,Xe,w2);Zf=zt+(-5.2-zt)*T_;Xg=np.broadcast_to(Xf,Zf.shape);e,gp,hu=fatcells(Xg,Zf,rng);Yf_=.13-.20*e.reshape(Zf.shape)*np.clip(T_/.02,0,1)-.10*smooth(T_/.15);o=obj("MX_Fat",np.c_[Xg.ravel(),Yf_.ravel(),Zf.ravel()],grid(700,nf,True),M["fat"],"02_Cutters");attr(o,"gap",gp);attr(o,"hue",hu);G["fat"]=o
    # vessels and skin nerves on the cut face
    def wander(x,z,a,L,r,n,y=-.055):
        P=[];Q=[]
        for i in range(n+1): P.append((x,y,z));Q.append(r*(1-.72*i/n));a+=rnd.uniform(-.42,.42);x+=math.sin(a)*L/n;z=min(z+math.cos(a)*L/n,float(srf(x))-.30)
        return P,Q
    line=lambda z0,am,ph,r: ([(x,-.17,z0+am*math.sin(x*1.1+ph)+.05*math.sin(x*3.1+ph)) for x in np.linspace(-6,6,18)],[r*(1+.12*math.sin(i*1.7+ph)) for i in range(18)])
    AR=[line(-2.45,.10,.4,.055)];VE=[line(-2.78,.09,1.5,.062)];NV=[]
    for x0 in(-3.3,-2.3,-1.35,1.25,2.2,3.4): AR.append(wander(x0,-1.75,rnd.uniform(-.3,.3),1.4,.028,9));VE.append(wander(x0-.35,-1.75,rnd.uniform(-.3,.3),1.2,.026,9))
    for x0 in(-1.75,-.75,.72,1.75): NV.append(wander(x0,-1.75,-.25*np.sign(x0),1.45,.022,9,-.07))
    tube_curve("MX_Arteries",AR,M["art"]);tube_curve("MX_Veins",VE,M["vein"]);G["nerves"]=tube_curve("MX_Nerves",NV,M["nerve"])
    # fine arm hairs, lying one way
    for side in("back","front"):
        P=[];Q=G["V_"+side];kd=kdtree.KDTree(len(Q[::7]));[kd.insert((q[0],q[1],0),i) for i,q in enumerate(Q[::7])];kd.balance()
        for _ in range(200 if side=="back" else 46):
            x=rnd.uniform(-22,22);y=rnd.uniform(1.6,30) if side=="back" else rnd.uniform(-13,-2.2)
            if math.hypot(x,y)<3.0 or (side=="front" and (abs(x)<5.5 or y>-3.)): continue
            z=float(Q[::7][kd.find((x,y,0))[1],2]);L=rnd.uniform(3.5,7.5);f_=.5+.5*noise.noise(Vector((x*.12,y*.12,0)));r=rnd.uniform(.030,.048);c=rnd.uniform(-.25,.25)
            P.append(([(x+L*t*.80,y+L*(f_*.35*t+c*t*t),z-.1+L*(.42*math.sin(t*1.9)*.8)) for t in(0,.06,.35,.7,1)],[r*1.3,r,r*.85,r*.5,.004]))
        G["hairs_"+side]=tube_curve("MX_Hairs_"+side,P,M["hair"],"03_Props",2)
    stinger();G["bees"]=[bee(i) for i in range(nbees)]
    G["cam"]=mx["cam"]((0,-12,3),(0,0,1),40);mx["lights"]()
    for n,k in(("MX_Soft",2.4),("MX_Rim",5.),("MX_Strip",1.),("MX_Spark",1.)):
        if n in D.lights: D.lights[n].energy*=k
    mx["light"]("FaceFill","AREA",(-11,-9,5),(-7,1,2),900,"#FFF4E2",(5,4));mx["light"]("BeeRim","AREA",(4,11,9),(-2,2,4),1300,"#D6ECFF",(6,5)).data.specular_factor=.4
    for n in("MX_FaceFill","MX_BeeRim","MX_Spark"): D.lights[n].use_shadow=False      # 4 GB card: shadow buffer overflowed
    for k,v in(("ing_sun",0.),("ing_red",0.),("bs_muscle",0.),("bs_nerve",0.),("bs_spark",0.)): SC[k]=v
    ig["LOOKS"]["garden"]=LG;ig["sky"]("garden");unseam();return len(D.objects)
def unseam():
    """the sky pattern uses the compass angle, which jumps from +180 to -180 behind the camera; bend it back to 0 there"""
    nt=SC.world.node_tree;a=next(n for n in nt.nodes if n.type=="MATH" and n.operation=="ARCTAN2");tg=[l.to_socket for l in a.outputs[0].links if not(l.to_node.type=="MATH" and l.to_node.operation=="SUBTRACT")]
    b=math_(nt,"ABSOLUTE",a.outputs[0],0.);m=nt.nodes.new("ShaderNodeMapRange");m.interpolation_type="SMOOTHSTEP";nt.links.new(b,m.inputs["Value"])
    for k,v in(("From Min",1.6),("From Max",math.pi),("To Min",1.),("To Max",0.)): m.inputs[k].default_value=v
    o=math_(nt,"MULTIPLY",a.outputs[0],m.outputs[0]);[nt.links.new(o,t) for t in tg]
