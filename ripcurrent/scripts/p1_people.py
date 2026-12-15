"""Rigged cast built on the CC0 Blender Studio realistic male/female bodies (same topology). Re-runnable."""
import bpy,bmesh,math,numpy as np
from mathutils import Matrix,Vector
D=bpy.data;S=bpy.context.scene;COL=D.collections["03_Characters"]
J={"spine":((0,0,.93),(0,.01,1.04)),"spine.001":((0,.01,1.04),(0,.012,1.15)),"spine.002":((0,.012,1.15),(0,.02,1.27)),"spine.003":((0,.02,1.27),(0,.018,1.42)),"neck":((0,.018,1.42),(0,-.02,1.515)),"head":((0,-.02,1.515),(0,-.02,1.68)),
"shoulder.L":((.025,-.005,1.385),(.165,.008,1.35)),"upper_arm.L":((.165,.008,1.35),(.272,.022,1.125)),"forearm.L":((.272,.022,1.125),(.383,-.062,.895)),"hand.L":((.383,-.062,.895),(.412,-.098,.815)),
"thigh.L":((.092,-.008,.88),(.128,-.010,.48)),"shin.L":((.128,-.010,.48),(.170,.052,.085)),"foot.L":((.170,.052,.085),(.203,-.055,.028)),"toe.L":((.203,-.055,.028),(.222,-.115,.022))}
F={"f_middle":((.417,-.106,.802),(.431,-.125,.764),(.432,-.135,.740),(.430,-.148,.712)),"f_ring":((.418,-.089,.797),(.429,-.099,.757),(.428,-.106,.734),(.425,-.115,.706)),"f_index":((.409,-.123,.812),(.419,-.149,.780),(.420,-.160,.760),(.418,-.172,.738)),"f_pinky":((.411,-.069,.792),(.421,-.064,.760),(.423,-.062,.741),(.422,-.061,.718))}
for k,p in F.items():
    for i in range(3):J["%s.0%d.L"%(k,i+1)]=(p[i],p[i+1])
PAR={"spine":None,"spine.001":"spine","spine.002":"spine.001","spine.003":"spine.002","neck":"spine.003","head":"neck","shoulder.L":"spine.003","upper_arm.L":"shoulder.L","forearm.L":"upper_arm.L","hand.L":"forearm.L","thigh.L":"spine","shin.L":"thigh.L","foot.L":"shin.L","toe.L":"foot.L"}
for k in F:PAR.update({k+".01.L":"hand.L",k+".02.L":k+".01.L",k+".03.L":k+".02.L"})
R_=lambda n:n[:-1]+"R" if n and n.endswith(".L") else n
BM=D.objects["GEO-body_male_realistic"];BF=D.objects["GEO-body_female_realistic"]
vv=lambda o:np.array([v.co[:] for v in o.data.vertices])
def joints(sex):
    if sex=="m":return J
    a,b=vv(BM),vv(BF);d=b-a
    def mv(p):
        p=np.array(p);w=np.exp(-((a-p)**2).sum(1)/(2*.05**2 if p[2]<1.5 else 2*.06**2));w2=w+1e-12;q=p+(d*w2[:,None]).sum(0)/w2.sum();q[0]=0 if p[0]==0 else q[0];return tuple(q)
    return {k:(mv(h),mv(t)) for k,(h,t) in J.items()}
def armature(name,sex):
    a=D.armatures.new(name);o=D.objects.new(name,a);COL.objects.link(o);jj=joints(sex);vl=bpy.context.view_layer;vl.objects.active=o
    with bpy.context.temp_override(active_object=o,object=o,selected_objects=[o]):
        bpy.ops.object.mode_set(mode="EDIT");E={}
        for n,(h,t) in jj.items():
            for s in((1,-1) if n.endswith(".L") else (1,)):
                m=n if s==1 else R_(n);b=a.edit_bones.new(m);b.head=(h[0]*s,h[1],h[2]);b.tail=(t[0]*s,t[1],t[2]);b.roll=0;E[m]=b
        for n,p in PAR.items():
            if p:
                E[n].parent=E[p]
                if n.endswith(".L"):E[R_(n)].parent=E[R_(p)]
        bpy.ops.object.mode_set(mode="OBJECT")
    for b in a.bones:b.inherit_scale="NONE"
    return o
def weights():
    "bone heat on the male body, once; returned as matrix verts x bones"
    r=armature("_w","m");m=BM.data.copy();t=D.objects.new("_wm",m);S.collection.objects.link(t);bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:o.select_set(False)
    t.select_set(True);r.select_set(True);bpy.context.view_layer.objects.active=r;bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    W={}
    for g in t.vertex_groups:
        a=np.zeros(len(m.vertices),np.float32)
        for v in m.vertices:
            for q in v.groups:
                if q.group==g.index:a[v.index]=q.weight
        W[g.name]=a
    print("unweighted",int((sum(W.values())<.01).sum()));D.objects.remove(t);D.objects.remove(r);return W
def vcol(v,W,sex,rng=0):
    "skin multiplier: 1 = plain skin. reds at joints, lips, nipples, brows"
    n=len(v);c=np.ones((n,3));x,y,z=np.abs(v[:,0]),v[:,1],v[:,2];k=1. if sex=="m" else 1640/1684
    def spot(p,r,col,a):
        w=a*np.exp(-(((x-p[0])**2+(y-p[1])**2+(z-p[2])**2)/(r*r)));c[:]=c*(1-w[:,None])+c*np.array(col)*w[:,None]
    spot((.128,-.05,.48),.05,(1.05,.80,.74),.6);spot((.272,.05,1.125),.04,(1.05,.80,.74),.6);hand=W["hand.L"]+W["hand.R"]+sum(W[a] for a in W if a.startswith("f_"));c*=1-np.clip(hand,0,1)[:,None]*np.array((-.02,.12,.15))
    f=(y<-.085)&(z>1.44*k);ez=1.574 if sex=="m" else 1.534;mz=ez-.083
    def face(d,col,a):w=(a*np.clip(d,0,1)*f)[:,None];c[:]=c*(1-w)+c*np.array(col)*w
    bz=ez+.020+.004*np.sin(np.clip((x-.012)/.045,0,1)*3.1);face(np.exp(-((z-bz)/.0042)**2)*((x>.012)&(x<.058)),(.30,.25,.22),.9 if sex=="m" else .8)
    face(np.exp(-((z-mz)/.0075)**2-(x/.021)**4),(1.0,.62,.60),.85);face(np.exp(-((z-ez)/.012)**2-((x-.033)/.02)**2),(.80,.66,.64),.6);face(np.exp(-((z-ez+.045)/.014)**2-(x/.016)**2),(1.05,.82,.78),.6);face(np.exp(-((z-ez+.035)/.016)**2-((x-.045)/.02)**2),(1.08,.82,.76),.55)
    if sex=="m":face(np.exp(-((z-mz+.01)/.028)**4)*(1-np.exp(-((z-mz)/.008)**2-(x/.022)**4)),(.80,.78,.80),.6)
    ft=W["foot.L"]+W["foot.R"]+W["toe.L"]+W["toe.R"];c*=1-np.clip(ft,0,1)[:,None]*np.array((0,.10,.12));return c
def build_base(sex,level):
    "joined body + eyes at the wanted multires level, with weights, colours; returns a fresh object"
    src=BM if sex=="m" else BF;o=D.objects.new("_b",src.data.copy());S.collection.objects.link(o)
    for b in WW:
        g=o.vertex_groups.new(name=b);a=WW[b]
        for i in np.nonzero(a>.005)[0]:g.add([int(i)],float(a[i]),"REPLACE")
    ez=1.574 if sex=="m" else 1.534;q=vv(src);dd=np.sqrt(((np.abs(q[:,0])-.033)/.021)**2+((q[:,2]-ez-.0065)/.0085)**2);k=np.clip(1-dd,0,1)*(q[:,1]<-.10);q[:,2]-=.0048*np.sqrt(k);q[:,1]-=.0006*k;o.data.vertices.foreach_set("co",q.astype(np.float32).ravel())
    at=o.data.attributes.new("tone","FLOAT_VECTOR","POINT");at.data.foreach_set("vector",vcol(vv(src),WW,sex).astype(np.float32).ravel())
    if level:
        s=o.modifiers.new("s","SUBSURF");s.levels=level;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();m=D.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);o.modifiers.clear();o.data=m
    for a in[a.name for a in o.data.attributes if a.name in("custom_normal","sharp_face",".sculpt_face_set")]:o.data.attributes.remove(o.data.attributes[a])
    return o
def piece(o,name,mat,cuts,keep,off,smooth=0):
    "copy of the skin, cut by planes [(point,normal)] for clean hems, kept where keep(co,dominant bone), pushed outwards"
    t=D.objects.new(name,o.data.copy());S.collection.objects.link(t);me=t.data;gn=[g.name for g in o.vertex_groups]
    for g in gn:t.vertex_groups.new(name=g)
    bm=bmesh.new();bm.from_mesh(me)
    for p,n in cuts:bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=p,plane_no=n,dist=1e-4)
    dl=bm.verts.layers.deform.active;dom={}
    for v in bm.verts:
        d=v[dl];dom[v]=gn[max(d.keys(),key=lambda k:d[k])] if len(d) else ""
    def ok(f):
        c=f.calc_center_median();b=[dom[v] for v in f.verts];return keep(c,max(set(b),key=b.count))
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if not ok(f)],context="FACES");bm.normal_update()
    for _ in range(smooth):bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if not v.is_boundary],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True)
    bm.normal_update();nn=[(v,v.normal.copy()) for v in bm.verts]
    for v,k in nn:v.co+=k*(off(v.co) if callable(off) else off)
    bm.to_mesh(me);bm.free();me.materials.clear();me.materials.append(mat);me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool));return t
def skin(name,c,rough=.5):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;n=NT(m.node_tree);t=n.n("ShaderNodeAttribute",attribute_name="tone").outputs["Vector"];uv=n.vm("MULTIPLY",n.n("ShaderNodeTexCoord").outputs["Generated"],(1.,.35,1.9))
    a=n.n("ShaderNodeTexNoise",{"Vector":uv,"Scale":9.,"Detail":4.}).outputs[0];b=n.n("ShaderNodeTexNoise",{"Vector":uv,"Scale":330.,"Detail":2.}).outputs[0]
    col=n.vm("MULTIPLY",n.vm("MULTIPLY",n.mix(n.mr(a,.35,.65),(c[0]*.93,c[1]*.84,c[2]*.80,1),(min(c[0]*1.05,.8),c[1]*1.06,c[2]*1.08,1)),t),n.xyz(*[n.mr(b,.3,.7,.95,1.04)]*3))
    bm=n.n("ShaderNodeBump",{"Strength":.25,"Distance":.001,"Height":b}).outputs[0];p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":col,"Roughness":n.mr(a,.3,.7,rough-.06,rough+.08),"Normal":bm,"Specular IOR Level":.45});n.n("ShaderNodeOutputMaterial",(p.outputs[0],));return m
def cloth(name,c,rough=.78,stripe=None):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;n=NT(m.node_tree);uv=n.n("ShaderNodeUVMap").outputs[0];col=(*c,1)
    if stripe:col=n.mix(n.m("GREATER_THAN",n.m("FRACT",n.m("MULTIPLY",n.n("ShaderNodeSeparateXYZ",(uv,)).outputs[0],stripe[0])),.55),col,(*stripe[1],1))
    w=n.n("ShaderNodeTexNoise",{"Vector":uv,"Scale":14.,"Detail":3.}).outputs[0];bm=n.n("ShaderNodeBump",{"Strength":.5,"Distance":.012,"Height":w}).outputs[0];p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":col,"Roughness":rough,"Normal":bm,"Specular IOR Level":.3});n.n("ShaderNodeOutputMaterial",(p.outputs[0],));return m
def hair_mat(name,c):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;n=NT(m.node_tree);P=n.n("ShaderNodeAttribute",attribute_name="rest").outputs["Vector"];sp=n.n("ShaderNodeSeparateXYZ",(P,));a=n.m("ARCTAN2",sp.outputs[0],n.m("ADD",sp.outputs[1],.03))
    q=n.n("ShaderNodeTexNoise",{"Vector":n.xyz(n.m("MULTIPLY",a,22.),n.m("MULTIPLY",sp.outputs[2],16.),n.m("MULTIPLY",sp.outputs[1],9.)),"Scale":1.,"Detail":5.,"Roughness":.75}).outputs[0]
    col=n.mix(n.mr(q,.35,.68),(*[v*.4 for v in c],1),(*[min(v*1.9,.8) for v in c],1));bm=n.n("ShaderNodeBump",{"Strength":1.,"Distance":.010,"Height":q}).outputs[0];p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":col,"Roughness":.45,"Normal":bm});n.n("ShaderNodeOutputMaterial",(p.outputs[0],));return m
def eye_mat():
    m=D.materials.get("M_Eye") or D.materials.new("M_Eye");m.use_nodes=True;n=NT(m.node_tree);P=n.n("ShaderNodeAttribute",attribute_name="eye").outputs["Vector"];sp=n.n("ShaderNodeSeparateXYZ",(P,));r=n.m("SQRT",n.m("ADD",n.m("POWER",sp.outputs[0],2.),n.m("POWER",sp.outputs[2],2.)))
    c=n.ramp(n.m("DIVIDE",r,.0145,clamp=True),[(0.,(.01,.01,.01)),(.18,(.012,.010,.01)),(.21,(.05,.028,.016)),(.44,(.08,.05,.028)),(.49,(.03,.025,.025)),(.54,(.40,.36,.34)),(1.,(.38,.28,.26))]);p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":c,"Roughness":.08});n.n("ShaderNodeOutputMaterial",(p.outputs[0],));return m
def eyes(sex):
    out=[]
    for s in"LR":
        e=D.objects["GEO-body_%smale_realistic.eye.%s"%("" if sex=="m" else "fe",s)];me=e.data.copy();v=np.array([x.co[:] for x in me.vertices]);a=me.attributes.new("eye","FLOAT_VECTOR","POINT");a.data.foreach_set("vector",v.astype(np.float32).ravel())
        me.transform(Matrix.Translation(EYE[sex,s]));t=D.objects.new("eye",me);S.collection.objects.link(t);g=t.vertex_groups.new(name="head");g.add(list(range(len(v))),1.,"REPLACE");me.materials.clear();me.materials.append(eye_mat());me.polygons.foreach_set("use_smooth",np.ones(len(me.polygons),bool));out.append(t)
    return out
def join(parts,name):
    with bpy.context.temp_override(active_object=parts[0],object=parts[0],selected_objects=parts,selected_editable_objects=parts):bpy.ops.object.join()
    parts[0].name=parts[0].data.name=name;return parts[0]
TORSO=("spine","spine.001","spine.002","spine.003","shoulder.L","shoulder.R","neck")
def person(name,sex,sk,hair,wear,scale=1.,level=0,long_hair=False):
    """wear: dict with shorts/shirt/suit/top materials"""
    for n in(name,name+"_rig"):
        if n in D.objects:D.objects.remove(D.objects[n])
    jj=joints(sex);z=lambda m:m if sex=="m" else m*.974;o=build_base(sex,level);o.data.materials.clear();o.data.materials.append(sk);P=[o];arm=lambda b:b.startswith(("upper_arm","forearm","hand","f_"))
    if "shorts" in wear:
        a,b=z(wear.get("leg",.60)),z(.985);P.append(piece(o,"s",wear["shorts"],[((0,0,a),(0,0,1)),((0,0,b),(0,-.12,1))],lambda c,d:not arm(d) and c.z>a and c.z<b+.12*c.y and abs(c.x)<.24,lambda c:.006+.016*max(0,min(1,(z(.86)-c.z)/.2)),1 if not level else 3))
    if "shirt" in wear:
        e=Vector(jj["upper_arm.L"][0]);f=Vector(jj["forearm.L"][0]);sl=e.lerp(f,wear.get("sleeve",.62));ax=(f-e).normalized();mir=lambda v:Vector((-v.x,v.y,v.z));lo=z(.93);nk=Vector((0,-.03,z(1.415)));nn=Vector((0,-.35,1)).normalized()
        def ks(c,d):
            q=Vector((abs(c.x),c.y,c.z))
            if arm(d):return (q-sl).dot(ax)<0
            return d in TORSO+("thigh.L","thigh.R") and c.z>lo and (c-nk).dot(nn)<0
        P.append(piece(o,"t",wear["shirt"],[(sl,ax),(mir(sl),mir(ax)),((0,0,lo),(0,0,1)),(nk,nn)],ks,lambda c:.0105 if c.z<z(1.0) else .007,2))
    if "suit" in wear:
        up=z(1.27)
        def kk(c,d):
            x=abs(c.x)
            if arm(d):return False
            if c.z<z(.80)+.62*max(0,x-.02)+(.03 if c.y>0 else 0) :return False
            if c.z>up+ (.0 if c.y<0 else -.10):return .045<x<.085 and d in TORSO and c.z<z(1.43)
            return abs(c.x)<.22
        P.append(piece(o,"b",wear["suit"],[((0,0,up),(0,0,1)),((0,0,up-.10),(0,0,1)),((.045,0,0),(1,0,0)),((-.045,0,0),(1,0,0)),((.085,0,0),(1,0,0)),((-.085,0,0),(1,0,0)),((.02,0,z(.80)),(-.62,0,1)),((-.02,0,z(.80)),(.62,0,1))],kk,.004,1))
    k=z(1.684)-1.684
    def hk(c,d):
        x=abs(c.x);y=c.y-(0. if sex=="m" else .0);zz=c.z-k;zm=float(np.interp(y,[-.165,-.13,-.085,-.045,-.01,.03,.06],[1.665,1.632,1.60,1.575,1.545,1.50,1.485]));ear=x>.070 and zz<1.590 and -.055<y<.02;return d in("head","neck") and zz>zm and not ear
    h=piece(o,"h",hair,[],hk,lambda c:.006+.018*max(0,min(1,(c.z-k-1.56)/.09)),1)
    a=h.data.attributes.new("rest","FLOAT_VECTOR","POINT");q=np.array([v.co[:] for v in h.data.vertices])-np.array((0,0,1.57+k));a.data.foreach_set("vector",q.astype(np.float32).ravel())
    if long_hair:
        # ponytail / wet hair falling down the back: the back rows of the cap pulled down along the neck
        bm=bmesh.new();bm.from_mesh(h.data);low=[v for v in bm.verts if v.is_boundary and v.co.y>0.0];ed=[e for e in bm.edges if e.is_boundary and all(v in low for v in e.verts)]
        for i in range(7):
            r=bmesh.ops.extrude_edge_only(bm,edges=ed);ed=[e for e in r["geom"] if isinstance(e,bmesh.types.BMEdge)];vs=[v for v in r["geom"] if isinstance(v,bmesh.types.BMVert)]
            for v in vs:v.co+=Vector((-v.co.x*.07,.008-.004*i,-.042));v[bm.verts.layers.float_vector["rest"]]+=Vector((0,0,-.042))
        bm.to_mesh(h.data);bm.free();g=h.vertex_groups["spine.003"];hg=h.vertex_groups["head"]
        for v in h.data.vertices:
            if v.co.z<z(1.46):w=min(1,(z(1.46)-v.co.z)/.15);[g_.add([v.index],0.,"REPLACE") for g_ in h.vertex_groups if g_ not in(g,hg)];g.add([v.index],w,"REPLACE");hg.add([v.index],1-w,"REPLACE")
        h.data.polygons.foreach_set("use_smooth",np.ones(len(h.data.polygons),bool))
        s=h.modifiers.new("s","SOLIDIFY");s.thickness=.02;s.offset=0;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();m=D.meshes.new_from_object(h.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg);h.modifiers.clear();h.data=m
    bm=bmesh.new();bm.from_mesh(o.data);dl=bm.verts.layers.deform.active;gn=[g.name for g in o.vertex_groups]
    dm={v:(gn[max(v[dl].keys(),key=lambda q:v[dl][q])] if len(v[dl]) else "") for v in bm.verts}
    def cov(f):
        c=f.calc_center_median();d=dm[f.verts[0]]
        if any(arm(dm[v]) for v in f.verts):return False
        if "shorts" in wear and z(wear.get("leg",.60))+.035<c.z<z(.985)-.05+.12*c.y:return True
        if "shirt" in wear and z(.93)+.03<c.z<z(1.36) and abs(c.x)<.15:return True
        return "suit" in wear and z(.90)<c.z<z(1.15)
    bmesh.ops.delete(bm,geom=[f for f in bm.faces if cov(f)],context="FACES");bm.to_mesh(o.data);bm.free()
    P.append(h);P+=eyes(sex);b=join(P,name)
    for c in list(b.users_collection):c.objects.unlink(b)
    COL.objects.link(b);r=armature(name+"_rig",sex);b.parent=r;m=b.modifiers.new("Armature","ARMATURE");m.object=r;r.scale=(scale,)*3;return name,len(b.data.polygons)
EYE={("m","L"):(.033,-.122,1.574),("m","R"):(-.033,-.122,1.574),("f","L"):(.033,-.121,1.534),("f","R"):(-.033,-.121,1.534)}
def cast():
    global WW
    WW=weights()
    H={a:hair_mat("M_Hair_"+a,c) for a,c in(("dark",(.030,.020,.014)),("brown",(.095,.050,.026)),("blond",(.34,.21,.10)),("black",(.013,.012,.012)))}
    K={a:skin("M_Skin_"+a,c,r) for a,c,r in(("you",(.40,.225,.145),.42),("fair",(.47,.285,.20),.5),("tan",(.33,.18,.11),.5),("brown",(.20,.105,.062),.46),("dark",(.095,.050,.032),.42))}
    C={a:cloth("M_C_"+a,c,.8,s) for a,c,s in(("orange",(.66,.135,.008),None),("navy",(.035,.05,.10),None),("blue",(.09,.27,.44),(26.,(.70,.71,.68))),("yellow",(.64,.52,.17),None),("white",(.66,.69,.70),None),("green",(.07,.27,.19),None),("teal",(.04,.30,.33),None),("plum",(.22,.06,.16),None),("red",(.42,.05,.05),None),("grey",(.22,.24,.26),None))}
    print(person("YOU","m",K["you"],H["dark"],{"shirt":C["orange"],"shorts":C["navy"]},1.06,1))
    print(person("G1","m",K["fair"],H["brown"],{"shorts":C["blue"]},1.07))
    print(person("G2","m",K["dark"],H["black"],{"shorts":C["yellow"]},1.05))
    print(person("G3","m",K["tan"],H["black"],{"shirt":C["white"],"shorts":C["green"],"leg":.56},1.02))
    print(person("F1","f",K["tan"],H["dark"],{"suit":C["teal"]},1.02,0,True))
    print(person("F2","f",K["fair"],H["blond"],{"suit":C["plum"]},1.0,0,True))
    print(person("F3","f",K["brown"],H["black"],{"shirt":C["grey"],"shorts":C["navy"],"sleeve":.3,"leg":.68},.99,0,False))
