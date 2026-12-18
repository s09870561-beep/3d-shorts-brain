"""Real-size arm scene (S01-S02, S10-S14). Metres. Objects AR_*. Arm: CC0 Blender Studio Human Base Meshes v1.4.1, realistic male. Tweezers: BlenderKit 'Tweezer' by Aung Min Khant (royalty free)."""
import bpy,bmesh,math,random,numpy as np
from mathutils import Vector,Matrix,noise
from mathutils.bvhtree import BVHTree
R=r"D:\3d shorts";D=bpy.data;SC=bpy.context.scene
mx={"__name__":"macro"};exec(compile(open(R+r"\skintag\scripts\macro_set.py",encoding="utf8").read(),"macro_set.py","exec"),mx)
N,ramp,mixc,bump,obc,at,attr,lin,coll,light,nz=[mx[k] for k in("N","ramp","mixc","bump","obc","at","attr","lin","coll","light","nz")]
S=.0046                # macro tag units -> metres (tag about 13 mm tall, enlarged like Zack's)
ANCH_X=.085            # tag position along the upper arm, from its shoulder end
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
    n=N(nt,"ShaderNodeTexNoise",Scale=28,Detail=5);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.30,"#7E4836"),(.52,"#96604A"),(.74,"#A97461")])
    m=N(nt,"ShaderNodeTexNoise",Scale=420,Detail=3);nt.links.new(obc(nt,(1,1,1)),m.inputs["Vector"]);c=mixc(nt,.35,c,ramp(nt,m.outputs[0],[(.35,"#7C4A38"),(.65,"#B98C78")]),"SOFT_LIGHT")
    c=mixc(nt,at(nt,"red"),c,lin("#8E2A26"));c=mixc(nt,at(nt,"blanch"),c,lin("#E2BCAC"));nt.links.new(c,b.inputs["Base Color"])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=900,_feature="DISTANCE_TO_EDGE");w=nt.nodes.new("ShaderNodeVectorMath");w.operation="MULTIPLY_ADD";w.inputs[1].default_value=(.004,)*3
    nt.links.new(m.outputs[1],w.inputs[0]);nt.links.new(obc(nt,(.75,1.2,1.2)),w.inputs[2]);nt.links.new(w.outputs[0],v.inputs["Vector"])
    p=bump(nt,b,ramp(nt,v.outputs[0],[(.0,0.),(.22,1.)]),.16,.0004);f=N(nt,"ShaderNodeTexNoise",Scale=130,Detail=4);nt.links.new(obc(nt,(1,1,1)),f.inputs["Vector"]);bump(nt,b,f.outputs[0],.35,.0012,p)
    nt.links.new(ramp(nt,f.outputs[0],[(.3,.40),(.7,.58)]),b.inputs["Roughness"])
def metal_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=260,Detail=6,Roughness=.7);nt.links.new(obc(nt,(.12,1,1)),n.inputs["Vector"]);nt.links.new(ramp(nt,n.outputs[0],[(.3,.26),(.7,.46)]),b.inputs["Roughness"]);bump(nt,b,n.outputs[0],.08,.0002)
def mats():
    mk=mx["mat"];s=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
    def tb(nt,b):
        n=N(nt,"ShaderNodeTexNoise",Scale=650,Detail=5);nt.links.new(obc(nt,(1,1,1)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.3,"#553229"),(.7,"#7E5142")]);c=mixc(nt,at(nt,"base"),c,lin("#B47A5C"));nt.links.new(c,b.inputs["Base Color"])
        bump(nt,b,n.outputs[0],.18,.0004);nt.links.new(ramp(nt,n.outputs[0],[(.3,.30),(.7,.46)]),b.inputs["Roughness"])
    return dict(skin=mk("ARskin",skin_b,**s(.22,.004)),tag=mk("ARtag",tb,**s(.12,.002)),metal=mk("ARmetal",metal_b,**{"Base Color":lin("#4A403C"),"Metallic":.85}),hair=mk("ARhair",None,**{"Base Color":lin("#6A4532"),"Roughness":.6,"Alpha":.62}))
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
    ang=np.arctan2(d[:,1],d[:,0]);attr(o,"blanch",np.clip(q*.85*np.exp(-((r-.0055)/.0032)**2)*(.75+.25*np.sin(ang*3+1)),0,1));attr(o,"red",np.clip(q*.65*np.exp(-(r/.0030)**2)+.10*np.exp(-(r/.006)**2),0,1))
    up=Vector(P);T=A+up*(tent-.0004);U=(up*.35+Vector((0,0,1))).normalized() if tent else Vector((0,0,1))
    # small whole tag, same outline as the macro one; squeezed where the jaws hold it
    RW,LW,CX,TOP=mx["RW"],mx["LW"],mx["CX"],mx["TOP"];zz=np.linspace(-.22,TOP,90);nt=64;TV=[];B=[]
    for z in zz:
        rr,l,c=float(RW(z)),float(LW(z)),float(CX(z))
        for i in range(nt):
            t=2*math.pi*i/nt;w=rr*(1+math.cos(t))/2+l*(1-math.cos(t))/2;lump=1+min(1,max(0,(z-.3)/.5))*(.50*nz(math.cos(t)*1.1,math.sin(t)*1.1,z*.9,1.,2)+.05*nz(math.cos(t)*2,math.sin(t)*2,z*1.8,1.3,2))
            x,y=c+math.cos(t)*w*lump*1.1,math.sin(t)*w*lump*1.1;sq=grip*.55*math.exp(-((z-1.05)/.42)**2);x*=(1-sq);y*=1+sq*.55;TV.append((x,y,z*(1+.10*grip)));B.append(min(1,max(0,1-(z-.02)/.55)))
    F=[(j*nt+i,j*nt+(i+1)%nt,(j+1)*nt+(i+1)%nt,(j+1)*nt+i) for j in range(len(zz)-1) for i in range(nt)]
    tg=mx["obj"]("AR_Tag",TV,F,M["tag"],"03_Props");attr(tg,"base",B);rot=U.to_track_quat("Z","Y").to_matrix().to_4x4();tg.matrix_world=Matrix.Translation(T)@rot@Matrix.Scale(S,4)
    # tweezers: jaws close on the tag from left and right, handle goes up and to the right like Zack's
    with D.libraries.load(R+r"\assets\skintag\tweezers\25bae22d.blend") as (a,b): b.objects=["Tweezer_mesh"]
    tw=b.objects[0];tw.name="AR_Tweezers";tw.parent=None;coll("03_Props").objects.link(tw);W=co(tw.data).astype(float);tip,end=-.09,.035
    s=np.clip((W[:,0]-tip)/(end-tip),0,1);half=abs(W[:,2]);jaw=np.median(half[s<.03]);want=(S*.50*grip+(1-grip)*.0085)/1.7;W[:,2]+=np.sign(W[:,2])*(want-jaw)*(1-s)**1.15
    tw.data.vertices.foreach_set("co",W.astype(np.float32).ravel());tw.data.update();tw.data.polygons.foreach_set("use_smooth",[True]*len(tw.data.polygons));tw.data.materials.clear();tw.data.materials.append(M["metal"])
    ax=Vector((.64,-.22,.74)).normalized();zz_=Vector((.42,-1,-.15));zz_=(zz_-ax*zz_.dot(ax)).normalized();yy=zz_.cross(ax);m=Matrix((ax,yy,zz_)).transposed().to_4x4()
    grab=T+rot.to_3x3()@Vector((float(CX(1.05))*S*(1-.5*grip),0,1.12*S));tw.matrix_world=Matrix.Translation(grab-ax*.004)@m@Matrix.Scale(1.7,4)@Matrix.Translation((-tip,0,0))
    hairs(o,A,M["hair"]);return dict(anchor=tuple(round(v,4) for v in A),tagfoot=tuple(T),verts=len(me.vertices),jaw=round(float(jaw),4))
def hairs(o,A,m,n=5200):
    """short body hair lying along the arm, rooted on the (tented) skin"""
    rnd=random.Random(5);me=o.data;me.calc_loop_triangles();bv=BVHTree.FromObject(o,bpy.context.evaluated_depsgraph_get()) if False else BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
    cu=D.curves.new("AR_Hair","CURVE");cu.dimensions="3D";cu.bevel_depth=1;cu.bevel_resolution=0;cu.resolution_u=3;k=0
    for _ in range(n*3):
        x=A.x+rnd.uniform(-.085,.16);y=rnd.uniform(-.075,.05);a=Vector((x,y,.12)) if rnd.random()<.5 else Vector((x,-.2,rnd.uniform(-.07,.06)));dr=Vector((0,0,-1)) if a.z>.1 else Vector((0,1,0))
        h,nn,_,_=bv.ray_cast(a,dr)
        if h is None or (h-A).length<.007: continue
        L=rnd.uniform(.003,.0085);f=.9*nz(h.x,h.y,h.z,22,2);t=Vector((1,f*.9+.35,-.25+f*.5));t=(t-nn*t.dot(nn)).normalized();sp=cu.splines.new("POLY");sp.points.add(3);w=rnd.uniform(-.25,.25);sd=nn.cross(t);rr=rnd.uniform(.000022,.000042)
        for i,p in enumerate(sp.points): u=i/3;q=h+t*L*u+sd*L*w*u*u+nn*(.0002+L*.07*math.sin(math.pi*min(1,u*.9+.05)));p.co=(*q,1);p.radius=rr*(1-.8*u)
        k+=1
        if k>=n: break
    cu.materials.append(m);ho=D.objects.new("AR_Hair",cu);ho.visible_shadow=False;coll("03_Props").objects.link(ho)
def lights(A):
    A=Vector(A);light("AKey","SUN",A+Vector((.5,-.6,.9)),A,2.1,"#FFF0DC",math.radians(5));light("ASoft","AREA",A+Vector((-.35,-.45,.15)),A,1.1,"#E6F3FF",(.35,.3));light("ARim","AREA",A+Vector((-.25,.45,.35)),A,1.6,"#CFEFFF",(.4,.3))
def cam(A,dist=.185,az=0.,el=9.,lens=50,up=.008,side=0.,roll=0.,dof=None):
    A=Vector(A);a,e=math.radians(az),math.radians(el);loc=A+Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)))*dist+Vector((side,0,up));o=mx["cam"](loc,A+Vector((side,0,up)),lens,dof,"AR_Cam");o.rotation_euler.rotate_axis("Z",math.radians(roll));o.data.clip_start=.004;return o
