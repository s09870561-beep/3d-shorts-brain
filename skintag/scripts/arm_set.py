"""Real-size arm scene (S01-S02, S10-S14). Metres. Objects AR_*. Arm: CC0 Blender Studio Human Base Meshes v1.4.1, realistic male. Tweezers: BlenderKit fcd6df10 'Tweezers set', flat nose pair."""
import bpy,bmesh,math,random,numpy as np
from mathutils import Vector,Matrix,noise
from mathutils.bvhtree import BVHTree
R=r"D:\3d shorts";D=bpy.data;SC=bpy.context.scene
mx={"__name__":"macro"};exec(compile(open(R+r"\skintag\scripts\macro_set.py",encoding="utf8").read(),"macro_set.py","exec"),mx)
N,ramp,mixc,bump,obc,at,attr,lin,coll,light,nz=[mx[k] for k in("N","ramp","mixc","bump","obc","at","attr","lin","coll","light","nz")]
S=.0056                # macro tag units -> metres (enlarged like Zack's)
ANCH_X=.085            # tag position along the upper arm, from its shoulder end
TWAX=(.60,-.16,.78);TWJAW=(.50,-1,-.30)   # tip->handle direction, jaw opening direction
def wipe(keep=("AR_ArmBase",)):
    for o in [o for o in D.objects if o.name.startswith(("AR_","GEO-","Tweezer","MX_")) and o.name not in keep]: D.objects.remove(o,do_unlink=True)
    for c in(D.meshes,D.curves,D.materials,D.lights):
        for b in [b for b in c if b.name.startswith(("AR_","MX_")) and not b.users]: c.remove(b)
def co(me): a=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get("co",a);return a.reshape(-1,3)
def base():
    """dense arm, cut from the body, rotated so the upper arm runs along +X and its top ridge faces +Z"""
    if D.objects.get("AR_ArmBase"): return D.objects["AR_ArmBase"]
    with D.libraries.load(R+r"\assets\human_base_meshes\human-base-meshes-bundle-v1.4.1\human_base_meshes_bundle.blend") as (a,b): b.objects=["GEO-body_male_realistic"]
    o=b.objects[0];SC.collection.objects.link(o);m=o.modifiers[0];m.levels=m.render_levels=3;o.location=(0,0,0)
    dg=bpy.context.evaluated_depsgraph_get();dg.update();me=D.meshes.new_from_object(o.evaluated_get(dg));D.objects.remove(o,do_unlink=True)
    bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not(v.co.x>.135 and v.co.z>.70)],context="VERTS")
    a0,a1=Vector((.205,0,1.315)),Vector((.300,0,1.105));ax=(a1-a0).normalized();z=Vector((0,-1,0)).cross(ax).normalized()
    if z.x<0: z=-z
    y=z.cross(ax);M=Matrix((ax,y,z)).to_4x4()@Matrix.Translation(-a0);bm.transform(M);bm.to_mesh(me);bm.free()
    me.materials.clear();me.name="AR_ArmBase";o=D.objects.new("AR_ArmBase",me);coll("01_Terrain").objects.link(o);o.hide_render=True;o.hide_set(True);return o
def skin_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=28,Detail=5);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.30,"#8E5F4A"),(.52,"#A2715A"),(.74,"#B4866F")])
    m=N(nt,"ShaderNodeTexNoise",Scale=420,Detail=3);nt.links.new(obc(nt,(1,1,1)),m.inputs["Vector"]);c=mixc(nt,.35,c,ramp(nt,m.outputs[0],[(.35,"#7C4A38"),(.65,"#B98C78")]),"SOFT_LIGHT")
    # pale, pinker underside with a broken edge, like his arm
    w0=N(nt,"ShaderNodeTexNoise",Scale=240,Detail=5);nt.links.new(obc(nt,(1,1,1)),w0.inputs["Vector"]);ad=nt.nodes.new("ShaderNodeMath");ad.operation="MULTIPLY_ADD";nt.links.new(w0.outputs[0],ad.inputs[0]);ad.inputs[1].default_value=.30;nt.links.new(at(nt,"under"),ad.inputs[2])
    c=mixc(nt,ramp(nt,ad.outputs[0],[(.40,0.),(.90,.86)]),c,lin("#C69C8E"))
    c=mixc(nt,at(nt,"blanch"),c,lin("#E2BCAC"));c=mixc(nt,at(nt,"red"),c,lin("#8A231F"));nt.links.new(c,b.inputs["Base Color"])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=560,_feature="DISTANCE_TO_EDGE");w=nt.nodes.new("ShaderNodeVectorMath");w.operation="MULTIPLY_ADD";w.inputs[1].default_value=(.004,)*3
    nt.links.new(m.outputs[1],w.inputs[0]);nt.links.new(obc(nt,(.75,1.2,1.2)),w.inputs[2]);nt.links.new(w.outputs[0],v.inputs["Vector"])
    p=bump(nt,b,ramp(nt,v.outputs[0],[(.0,0.),(.22,1.)]),.13,.0004);f=N(nt,"ShaderNodeTexNoise",Scale=120,Detail=4);nt.links.new(obc(nt,(.55,1.3,1.3)),f.inputs["Vector"]);bump(nt,b,f.outputs[0],.70,.0024,p)
    nt.links.new(ramp(nt,f.outputs[0],[(.3,.40),(.7,.58)]),b.inputs["Roughness"])
def metal_b(nt,b):
    """dark brushed steel: fine scratches everywhere, serrations only on the inner jaw faces"""
    L=nt.links;M_=lambda op,x,y:(lambda m:(setattr(m,"operation",op),[L.new(v,m.inputs[i]) if hasattr(v,"node") else setattr(m.inputs[i],"default_value",v) for i,v in enumerate((x,y))],m.outputs[0])[-1])(nt.nodes.new("ShaderNodeMath"))
    sc=None
    for rot,sd in((.5,1.),(-.75,7.),(1.2,13.)):
        mp=nt.nodes.new("ShaderNodeMapping");mp.inputs["Rotation"].default_value=(0,0,rot);mp.inputs["Location"].default_value=(sd,sd,0);mp.inputs["Scale"].default_value=(1,.035,1);L.new(obc(nt,(1,1,1)),mp.inputs["Vector"])
        n=N(nt,"ShaderNodeTexNoise",Scale=2600,Detail=2);L.new(mp.outputs[0],n.inputs["Vector"]);t=ramp(nt,n.outputs[0],[(.66,0.),(.72,1.)]);sc=t if sc is None else M_("MAXIMUM",sc,t)
    tc=nt.nodes.new("ShaderNodeTexCoord");xo=nt.nodes.new("ShaderNodeSeparateXYZ");L.new(tc.outputs["Object"],xo.inputs[0]);xn=nt.nodes.new("ShaderNodeSeparateXYZ");L.new(tc.outputs["Normal"],xn.inputs[0])
    inner=M_("LESS_THAN",M_("MULTIPLY",xn.outputs[2],at(nt,"blade")),-.5);zone=M_("GREATER_THAN",xo.outputs[1],.0445);tooth=M_("SINE",M_("MULTIPLY",xo.outputs[1],6.2832/.0015),0.)
    ser=M_("MULTIPLY",M_("MULTIPLY",inner,zone),M_("GREATER_THAN",tooth,.35))
    c=mixc(nt,M_("MULTIPLY",sc,.16),lin("#4B403B"),lin("#8C817B"));c=mixc(nt,ser,c,lin("#5F544D"));L.new(c,b.inputs["Base Color"])
    n=N(nt,"ShaderNodeTexNoise",Scale=140,Detail=5);L.new(obc(nt,(1,1,1)),n.inputs["Vector"]);L.new(ramp(nt,n.outputs[0],[(.3,.30),(.7,.48)]),b.inputs["Roughness"]);p=bump(nt,b,sc,.12,.0001);bump(nt,b,ser,.9,.0009,p)
def mats():
    mk=mx["mat"];s=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
    def tb(nt,b):
        n=N(nt,"ShaderNodeTexNoise",Scale=650,Detail=5);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.3,"#6A4034"),(.7,"#8E5D4C")]);c=mixc(nt,at(nt,"base"),c,lin("#A56C5A"));nt.links.new(c,b.inputs["Base Color"])
        bump(nt,b,n.outputs[0],.18,.0004);nt.links.new(ramp(nt,n.outputs[0],[(.3,.30),(.7,.46)]),b.inputs["Roughness"])
    return dict(skin=mk("ARskin",skin_b,**s(.22,.004)),tag=mk("ARtag",tb,**s(.12,.002)),metal=mk("ARmetal",metal_b,**{"Metallic":.65}),hair=mk("ARhair",None,**{"Base Color":lin("#5E4030"),"Roughness":.6}))
def build(tent=0.,grip=1.,tilt=0.,pull=(.18,0,1.)):
    """tent = metres the skin is pulled up; grip 0..1 closes the tweezers"""
    ob=base();wipe();M=mats();me=ob.data.copy();me.name="AR_Arm";V=co(me)
    ok=(abs(V[:,0]-ANCH_X)<.004);k=np.flatnonzero(ok)[np.argmax(V[ok,2])];A=Vector(V[k])
    bm=bmesh.new();bm.from_mesh(me)
    for rad in(.034,.020,.011):
        E=[e for e in bm.edges if ((e.verts[0].co+e.verts[1].co)/2-A).length<rad];bmesh.ops.subdivide_edges(bm,edges=E,cuts=1,use_grid_fill=True,smooth=.0)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(me);bm.free()
    V=co(me).astype(float);d=V-np.array(A);r=np.sqrt(d[:,0]**2+d[:,1]**2+(d[:,2]*.8)**2);P=np.array(Vector(pull).normalized())
    g=np.exp(-np.maximum(r-.0011,0)/.0068);f=1+.16*np.sin(np.arctan2(d[:,1],d[:,0])*5+1.2)*np.exp(-((r-.009)/.005)**2);V+=np.outer(tent*g*f,P);q=tent/.010
    me.vertices.foreach_set("co",V.astype(np.float32).ravel());me.update();me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.materials.append(M["skin"])
    o=D.objects.new("AR_Arm",me);coll("01_Terrain").objects.link(o)
    ang=np.arctan2(d[:,1],d[:,0]);attr(o,"blanch",np.clip(q*.85*np.exp(-((r-.0055)/.0032)**2)*(.75+.25*np.sin(ang*3+1)),0,1));attr(o,"red",np.clip(q*.95*np.exp(-(np.hypot(d[:,0]+.0036,(d[:,1]+.0028)*.9)/.0036)**2),0,1))
    nr=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get("normal",nr);nr=nr.reshape(-1,3);attr(o,"under",np.clip(1-(nr[:,2]-.02)/.95,0,1)*(nr[:,1]<.2))
    up=Vector(P);T=A+up*(tent-.0004);U=(up*.35+Vector((0,0,1))).normalized() if tent else Vector((0,0,1))
    # small whole tag, same outline as the macro one; squeezed where the jaws hold it
    RW,LW,CX,TOP=mx["RW"],mx["LW"],mx["CX"],mx["TOP"];GZ=.95;HG=.34;zz=np.linspace(-.22,TOP,90);nt=64;TV=[];B=[]
    for z in zz:
        rr,l,c=float(RW(z)),float(LW(z)),float(CX(z))
        for i in range(nt):
            t=2*math.pi*i/nt;w=rr*(1+math.cos(t))/2+l*(1-math.cos(t))/2;lump=1+min(1,max(0,(z-.3)/.5))*(.50*nz(math.cos(t)*1.1,math.sin(t)*1.1,z*.9,1.,2)+.05*nz(math.cos(t)*2,math.sin(t)*2,z*1.8,1.3,2))
            x,y=c+math.cos(t)*w*lump*1.1,math.sin(t)*w*lump*1.1;x*=1.42;sq=grip*.60*math.exp(-((z-GZ)/.5)**2);y*=(1-sq);x*=1+sq*.45;lim=HG+.8*max(0,abs(z-GZ)-.38)+9*(1-grip);y=math.copysign(min(abs(y),lim-.06*math.exp(-abs(y))),y) if abs(y)>lim-.05 else y;TV.append((x,y,z*(1+.10*grip)));B.append(min(1,max(0,1-(z-.02)/.55)))
    F=[(j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i) for j in range(len(zz)-1) for i in range(nt)]
    tg=mx["obj"]("AR_Tag",TV,F,M["tag"],"03_Props");attr(tg,"base",B);rot=U.to_track_quat("Z","Y").to_matrix().to_4x4();tg.matrix_world=Matrix.Translation(T)@rot@Matrix.Scale(S,4)
    # tweezers: one blade in front of the tag, one behind; handle goes up and right like Zack's
    with D.libraries.load(R+r"\assets\skintag\tweezers\fcd6df10.blend") as (a,b): b.objects=["flat nose tweezers"]
    tw=b.objects[0];tw.name="AR_Tweezers";tw.parent=None;tw.matrix_world=Matrix();coll("03_Props").objects.link(tw);TS=1.7;W=co(tw.data).astype(float)
    s=np.clip((W[:,1]+.0691)/.1375,0,1);W[:,2]-=.0014+.0091*s;bl=np.where(W[:,2]>0,1.,-1.)
    want=(HG*S*grip+(1-grip)*.010)/TS
    # straight, nearly closed blades: replace the springy bow with an even wedge
    sb=np.linspace(0,1,15);ib=np.array([min([abs(z) for z,q_ in zip(W[:,2],s) if abs(q_-c)<.05] or [np.nan]) for c in sb]);ok_=~np.isnan(ib);inn=np.interp(s,sb[ok_],ib[ok_]);W[:,2]+=bl*(want*np.clip(s*1.15,0,1)+.0003*np.sin(np.pi*s)-inn)*np.clip(s/.15,0,1)
    tw.data.vertices.foreach_set("co",W.astype(np.float32).ravel());tw.data.update();tw.data.materials.clear();tw.data.materials.append(M["metal"]);attr(tw,"blade",bl)
    bv_=tw.modifiers.new("Bevel","BEVEL");bv_.width=.0003;bv_.segments=2;bv_.limit_method="ANGLE"
    ax=Vector(TWAX).normalized();zz_=Vector(TWJAW);zz_=(zz_-ax*zz_.dot(ax)).normalized();yy=-ax;m=Matrix((yy.cross(zz_),yy,zz_)).transposed().to_4x4()
    grab=T+rot.to_3x3()@Vector((float(CX(GZ))*S*1.2,0,GZ*S*1.1));tw.matrix_world=Matrix.Translation(grab-ax*.0035)@m@Matrix.Scale(TS,4)@Matrix.Translation((0,-.0684,0))
    hairs(o,A,M["hair"]);return dict(anchor=tuple(round(v,4) for v in A),tagfoot=tuple(T),verts=len(me.vertices),jaw=round(float(want*TS),5))
def hairs(o,A,m,n=3800):
    """short body hair lying along the arm, rooted on the (tented) skin"""
    rnd=random.Random(5);me=o.data;me.calc_loop_triangles();bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()) if False else BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
    cu=D.curves.new("AR_Hair","CURVE");cu.dimensions="3D";cu.bevel_depth=1;cu.bevel_resolution=0;cu.resolution_u=3;k=0
    for _ in range(n*3):
        x=A.x+rnd.uniform(-.085,.16);y=rnd.uniform(-.075,.05);a=Vector((x,y,.12)) if rnd.random()<.5 else Vector((x,-.2,rnd.uniform(-.07,.06)));dr=Vector((0,0,-1)) if a.z>.1 else Vector((0,1,0))
        h,nn,_,_=bv.ray_cast(a,dr)
        if h is None or (h-A).length<.007: continue
        if nn.z<.22 and rnd.random()<.82: continue
        L=rnd.uniform(.005,.0125);f=.9*nz(h.x,h.y,h.z,22,2);t=Vector((1,f*.9+.35,-.25+f*.5));t=(t-nn*t.dot(nn)).normalized();sp=cu.splines.new("POLY");sp.points.add(7);w=rnd.uniform(-.9,.9);w2=rnd.uniform(-.16,.16);sd=nn.cross(t);rr=rnd.uniform(.000032,.000055);ph=rnd.random()*6
        for i,p in enumerate(sp.points): u=i/7;q=h+t*L*(u-.18*abs(w)*u*u)+sd*L*(w*.45*u*u+w2*math.sin(u*5+ph)*u)+nn*(.0002+L*.20*math.sin(math.pi*min(1,u*.8+.05)));p.co=(*q,1);p.radius=rr*(1-.75*u)
        k+=1
        if k>=n: break
    cu.materials.append(m);ho=D.objects.new("AR_Hair",cu);ho.visible_shadow=False;coll("03_Props").objects.link(ho)
def lights(A):
    A=Vector(A);light("AKey","SUN",A+Vector((.5,-.6,.9)),A,2.2,"#FFF6EC",math.radians(5));light("ASoft","AREA",A+Vector((.05,-.45,-.02)),A-Vector((0,0,.03)),2.2,"#F3F6FF",(.5,.35));light("ARim","AREA",A+Vector((-.25,.45,.35)),A,1.6,"#CFEFFF",(.4,.3))
def cam(A,dist=.185,az=-12.,el=31.,lens=50,up=.007,side=0.,roll=0.,dof=None):
    A=Vector(A);a,e=math.radians(az),math.radians(el);loc=A+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist+Vector((side,0,up));o=mx["cam"](loc,A+Vector((side,0,up)),lens,dof,"AR_Cam");o.rotation_euler.rotate_axis("Z",math.radians(roll));o.data.clip_start=.004;return o
