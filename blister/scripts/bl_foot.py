"""Foot world of the blister reel. 1 unit = 1 cm. Person faces -y, heel at +y, sole at z=0, left foot centred on x=0. No keyframes: pose(frame) in bl_foot_anim.py sets everything.
Helpers come from beesting/bs_set.py (which loads ingrown + skintag); do not edit those."""
import bpy,bmesh,math,random,os,numpy as np
from mathutils import Vector,Matrix,noise
from mathutils.bvhtree import BVHTree
ROOT=r"D:\3d shorts"
bs={"__name__":"bs"};exec(compile(open(ROOT+r"\beesting\scripts\bs_set.py",encoding="utf8").read(),"bs_set.py","exec"),bs)
mx,al,ig=bs["mx"],bs["al"],bs["ig"]
N,ramp,mixc,bump,obc,at,lin,mat,obj,grid,attr,coll,nz=[mx[k] for k in "N ramp mixc bump obc at lin mat obj grid attr coll nz".split()]
curve,ss,ease_in,ease_out,rig,project,co,setco,setattr_f,vis,math_,oat,oprop=[al[k] for k in "curve ss ease_in ease_out rig project co setco setattr_f vis math_ oat oprop".split()]
vis=lambda o,on:al["vis"](o,bool(on))
smooth,sceneat=ig["smooth"],ig["sceneat"]
SC=bpy.context.scene;D=bpy.data;G={}
BM=ROOT+r"\assets\human_base_meshes\human-base-meshes-bundle-v1.4.1\human_base_meshes_bundle.blend"
sss=lambda w,r:{"Subsurface Weight":w,"Subsurface Radius":(1,.35,.2),"Subsurface Scale":r}
BR,BH=1.30,.80                      # blister radius and height
# ---------- materials ----------
def pb(m): return next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
def skin_col(nt):
    """living skin on a heel, colours in cm scale. returns colour socket + fine height sockets"""
    K=nt.links.new;v=obc(nt,(1,1,1));n=N(nt,"ShaderNodeTexNoise",Scale=.22,Detail=5);K(v,n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.30,"#BE8A72"),(.52,"#CFA18A"),(.74,"#DDB9A3")])
    m=N(nt,"ShaderNodeTexNoise",Scale=1.5,Detail=6,Roughness=.62);K(v,m.inputs["Vector"]);c=mixc(nt,.42,c,ramp(nt,m.outputs[0],[(.34,"#B97868"),(.52,"#D0A48E"),(.70,"#E4C6B3")]))
    f=N(nt,"ShaderNodeTexNoise",Scale=14,Detail=4);K(v,f.inputs["Vector"]);c=mixc(nt,math_(nt,"MULTIPLY",ramp(nt,f.outputs[0],[(.52,0.),(.74,1.)]),.22),c,lin("#A9604C"))
    # weight-bearing skin: pinker heel and sole edge, a little callus
    z=nt.nodes.new("ShaderNodeSeparateXYZ");t=N(nt,"ShaderNodeTexCoord");K(t.outputs["Object"],z.inputs[0]);h=math_(nt,"ADD",z.outputs[2],math_(nt,"MULTIPLY",m.outputs[0],2.2))
    c=mixc(nt,ramp(nt,math_(nt,"MULTIPLY",h,.1),[(.10,.50),(.36,.22),(.62,0.)]),c,lin("#CF8573"));c=mixc(nt,ramp(nt,math_(nt,"MULTIPLY",h,.1),[(.07,.35),(.17,0.)]),c,lin("#E2C6A6"));return c,n,m,f
def skin_relief(nt,b,f,k=1.):
    K=nt.links.new;w=nt.nodes.new("ShaderNodeVectorMath");w.operation="MULTIPLY_ADD";w.inputs[1].default_value=(.10,)*3;K(f.outputs[1],w.inputs[0]);K(obc(nt,(1.,1.,1.45)),w.inputs[2])
    v=N(nt,"ShaderNodeTexVoronoi",Scale=9.,_feature="DISTANCE_TO_EDGE");K(w.outputs[0],v.inputs["Vector"]);v2=N(nt,"ShaderNodeTexVoronoi",Scale=24.,_feature="DISTANCE_TO_EDGE");K(w.outputs[0],v2.inputs["Vector"])
    q=bump(nt,b,ramp(nt,v.outputs[0],[(0.,0.),(.16,1.)]),.30*k,.012);q=bump(nt,b,ramp(nt,v2.outputs[0],[(0.,0.),(.20,1.)]),.18*k,.006,q);g=N(nt,"ShaderNodeTexNoise",Scale=3.2,Detail=5);K(obc(nt,(1,1,2.2)),g.inputs["Vector"]);return bump(nt,b,g.outputs[0],.45*k,.06,q)
def foot_b(nt,b):
    K=nt.links.new;c,n,m,f=skin_col(nt)
    red=math_(nt,"MULTIPLY",at(nt,"inf"),oat(nt,"red"));c=mixc(nt,math_(nt,"MULTIPLY",red,.80),c,lin("#D1463C"))
    raw=math_(nt,"MULTIPLY",at(nt,"raw"),oat(nt,"raw"))
    d=N(nt,"ShaderNodeTexVoronoi",Scale=7.5);K(obc(nt,(1,1,1)),d.inputs["Vector"]);r1=N(nt,"ShaderNodeTexNoise",Scale=3.,Detail=6);K(obc(nt,(1,1,1)),r1.inputs["Vector"])
    rc=ramp(nt,r1.outputs[0],[(.28,"#C2323A"),(.50,"#DE5A58"),(.72,"#F08A80")]);rc=mixc(nt,ramp(nt,d.outputs["Distance"],[(.06,.75),(.24,0.)]),rc,lin("#A81C28"));rc=mixc(nt,math_(nt,"MULTIPLY",at(nt,"rimw"),.75),rc,lin("#F6DCC8"));c=mixc(nt,raw,c,rc);K(c,b.inputs["Base Color"])
    skin_relief(nt,b,f);ro=math_(nt,"SUBTRACT",ramp(nt,m.outputs[0],[(.3,.42),(.7,.60)]),math_(nt,"MULTIPLY",raw,.30));K(ro,b.inputs["Roughness"]);K(math_(nt,"MULTIPLY",raw,.9),b.inputs["Coat Weight"]);b.inputs["Coat Roughness"].default_value=.10
    b.inputs["Emission Color"].default_value=lin("#FF3A2E");K(math_(nt,"MULTIPLY",math_(nt,"MAXIMUM",raw,math_(nt,"MULTIPLY",red,.5)),oat(nt,"glow")),b.inputs["Emission Strength"])
    # x-ray: glass skin, milky at the outline
    lw=N(nt,"ShaderNodeLayerWeight",Blend=.35);g=ramp(nt,lw.outputs["Facing"],[(.0,.10),(.55,.22),(.92,.85)]);x=oat(nt,"xr");K(math_(nt,"ADD",math_(nt,"MULTIPLY",g,x),math_(nt,"SUBTRACT",1.,x)),b.inputs["Alpha"])
def roof_b(nt,b):
    """blister roof: our skin at the rim, thin amber film over fluid in the middle. Object prop full = 1 filled, 0 = drained (pale, dry, wrinkled). prop back: colour of the underside"""
    K=nt.links.new;c,n,m,f=skin_col(nt);r=at(nt,"r");am=ramp(nt,m.outputs[0],[(.30,"#E2A25C"),(.52,"#EDB877"),(.72,"#F6D09A")]);dr=ramp(nt,m.outputs[0],[(.30,"#DDB695"),(.70,"#F3DCC2")]);a2=mixc(nt,oat(nt,"full"),dr,am)
    e=math_(nt,"ADD",r,math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",m.outputs[0],.5),.16));c=mixc(nt,ramp(nt,e,[(.70,1.),(.97,0.)]),c,a2);red=math_(nt,"MULTIPLY",oat(nt,"red"),ramp(nt,e,[(.66,0.),(.95,.62)]));c=mixc(nt,red,c,lin("#D1463C"))
    bf=nt.nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"];c=mixc(nt,bf,c,mixc(nt,ramp(nt,m.outputs[0],[(.4,0.),(.7,.6)]),lin("#F0B9A0"),lin("#E58F80")));K(c,b.inputs["Base Color"])
    skin_relief(nt,b,f,.55);fu=oat(nt,"full");K(math_(nt,"ADD",ramp(nt,r,[(.60,.16),(1.,.50)]),math_(nt,"MULTIPLY",math_(nt,"SUBTRACT",1.,fu),.22)),b.inputs["Roughness"]);K(math_(nt,"MULTIPLY",ramp(nt,r,[(.72,1.),(1.,.05)]),math_(nt,"ADD",.25,math_(nt,"MULTIPLY",fu,.75))),b.inputs["Coat Weight"]);b.inputs["Coat Roughness"].default_value=.07
    K(oat(nt,"a"),b.inputs["Alpha"]);b.inputs["Emission Color"].default_value=lin("#FFB45A");K(math_(nt,"MULTIPLY",ramp(nt,r,[(.2,1.),(.9,0.)]),math_(nt,"MULTIPLY",oat(nt,"full"),.10)),b.inputs["Emission Strength"])
def bone_b(nt,b):
    K=nt.links.new;n=N(nt,"ShaderNodeTexNoise",Scale=.9,Detail=6);K(obc(nt,(1,1,1)),n.inputs["Vector"]);c=ramp(nt,n.outputs[0],[(.3,"#EBDCBC"),(.55,"#F7EED8"),(.75,"#FFFBF0")]);c=mixc(nt,math_(nt,"MULTIPLY",oat(nt,"hot"),1.05),c,ramp(nt,n.outputs[0],[(.3,"#E8742E"),(.6,"#F79A55"),(.8,"#FFC08A")]));lw=N(nt,"ShaderNodeLayerWeight",Blend=.35);c=mixc(nt,math_(nt,"MULTIPLY",math_(nt,"MULTIPLY",lw.outputs["Facing"],oat(nt,"hot")),.75),c,lin("#A8390F"));K(c,b.inputs["Base Color"]);f=N(nt,"ShaderNodeTexNoise",Scale=9,Detail=5);K(obc(nt,(1,1,1)),f.inputs["Vector"]);bump(nt,b,f.outputs[0],.22,.03)
    b.inputs["Emission Color"].default_value=lin("#FF9A4A");K(math_(nt,"MULTIPLY",oat(nt,"hot"),.16),b.inputs["Emission Strength"])
def steel_b(nt,b):
    n=N(nt,"ShaderNodeTexNoise",Scale=30,Detail=3);nt.links.new(obc(nt,(1,1,.05)),n.inputs["Vector"]);nt.links.new(ramp(nt,n.outputs[0],[(.3,.16),(.7,.30)]),b.inputs["Roughness"]);b.inputs["Base Color"].default_value=lin("#C9CDD2");b.inputs["Metallic"].default_value=.95
# ---------- geometry ----------
def append(names):
    with D.libraries.load(BM) as (a,b): b.objects=[n for n in a.objects if n in names or (callable(names) and names(n))]
    for o in b.objects: SC.collection.objects.link(o)
    bpy.context.view_layer.update();return b.objects
def foot_base():
    """left lower leg of the CC0 body, cut at 40 cm, moved so the foot sits on the origin. cached as npz"""
    p=ROOT+r"\blister\scripts\_foot.npz"
    if os.path.exists(p): z=np.load(p);return z["V"],z["F"],z["off"],z["Vl"],z["Fl"]
    o=append({"GEO-body_male_realistic"})[0];o.location=(0,0,0);out=[]
    for lv in(3,1):
        m=o.modifiers[0];m.levels=m.render_levels=lv;bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();me=D.meshes.new_from_object(o.evaluated_get(dg));bm=bmesh.new();bm.from_mesh(me);bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>.46 or v.co.x<.02],context="VERTS")
        bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.verts.ensure_lookup_table();bm.verts.index_update();V=np.array([v.co[:] for v in bm.verts])*100;F=np.array([[v.index for v in f.verts]+([-1] if len(f.verts)==3 else []) for f in bm.faces]);out.append((V,F));bm.free()
    V=out[0][0];low=V[V[:,2]<6];my=low[:,1].max();hl=low[low[:,1]>my-4];tl=low[low[:,1]<low[:,1].min()+6];hx=(hl[:,0].min()+hl[:,0].max())/2;tx=(tl[:,0].min()+tl[:,0].max())/2;D.objects.remove(o,do_unlink=True)
    off=np.array([hx,my,V[:,2].min()]);a=math.atan2(tx-hx,my-3-tl[:,1].mean());c_,s_=math.cos(-a),math.sin(-a);rot=lambda Q:(Q-off)@np.array([[c_,s_,0],[-s_,c_,0],[0,0,1]])
    np.savez_compressed(p,V=rot(V),F=out[0][1],off=off,Vl=rot(out[1][0]),Fl=out[1][1]);return foot_base()
fl=lambda F:[[int(i) for i in f if i>=0] for f in F]
def edgeR(th): return BR*(1+.055*np.sin(2*th+.6)+.035*np.sin(3*th+1.9)+.016*np.sin(7*th))
def build(wall=True):
    mx["wipe"]()
    for o in [o for o in D.objects if o.name.startswith("BL_")]: D.objects.remove(o,do_unlink=True)
    M=dict(skin=mat("foot",foot_b,**sss(.22,.35)),roof=mat("roof",roof_b,**sss(.35,.30)),bone=mat("bone",bone_b,Roughness=.48,**sss(.15,.2)),steel=mat("steel",steel_b),
      fluid=bs["membrane"]("fluid","#FFD68A",.55,.98,.04))
    M["fluid"].surface_render_method="BLENDED"
    for k in("skin","roof"): M[k].surface_render_method="DITHERED";M[k].use_transparent_shadow=False
    R_=D.objects.new("BL_Root",None);coll("01_Terrain").objects.link(R_);G["root"]=R_;G["M"]=M
    V,F,off,Vl,Fl=foot_base();bv=BVHTree.FromPolygons([tuple(v) for v in V],fl(F));G["bv"]=bv;G["off"]=off
    # blister centre: outer back of the heel
    a=math.radians(158);d=Vector((math.sin(a),-math.cos(a),.02)).normalized();h,n,_,_=bv.ray_cast(Vector((0,-3.2,4.7))+d*20,-d);C=h;Nn=n.normalized();up=Vector((0,0,1));U=up.cross(Nn).normalized();W=Nn.cross(U).normalized();G.update(C=C,Nn=Nn,U=U,W=W)
    def surf(u,v,lift=12.):
        p=C+U*u+W*v;h,n,_,_=bv.ray_cast(p+Nn*3,-Nn)
        if h is None: h,n,_,_=bv.find_nearest(p)
        return h
    G["surf"]=surf
    # hi-res foot with a dense zone round the blister
    me=D.meshes.new("BL_Foot");me.from_pydata([tuple(v) for v in V],[],fl(F));bm=bmesh.new();bm.from_mesh(me)
    for rad in(4.6,3.2,2.4):
        E=[e for e in bm.edges if ((e.verts[0].co+e.verts[1].co)/2-C).length<rad];bmesh.ops.subdivide_edges(bm,edges=E,cuts=1,use_grid_fill=True,smooth=.0)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bmesh.ops.smooth_vert(bm,verts=[v for v in bm.verts if (v.co-C).length<3.4],factor=.5,use_axis_x=True,use_axis_y=True,use_axis_z=True);bm.to_mesh(me);bm.free()
    P=co(me);dl=P-np.array(C);u,v,w=dl@np.array(U),dl@np.array(W),dl@np.array(Nn);th=np.arctan2(v,u);rr=np.hypot(u,v)/edgeR(th);near=np.abs(w)<2.2;rr=np.where(near,rr,9.)
    nzv=np.array([nz(*p,1.6,3) if q<1.35 else 0 for p,q in zip(P,rr)]);G["crater"]=-(.085+.03*nzv)*(1-smooth((rr-.86)/.12))-.0*rr;G["Pfoot"]=P.copy();nn=np.empty(len(P)*3,np.float32);me.vertices.foreach_get("normal",nn);G["Nfoot"]=nn.reshape(-1,3).astype(float)
    me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.materials.append(M["skin"]);o=D.objects.new("BL_Foot",me);coll("04_Characters").objects.link(o);o.parent=R_;G["foot"]=o
    attr(o,"raw",1-smooth((rr+.05*nzv-.90)/.05));attr(o,"rimw",np.exp(-((rr+.06*nzv-.86)/.07)**2));attr(o,"inf",np.exp(-np.maximum(rr-.9,0)**2/(.55**2)));oprop(o,raw=0,red=.55,xr=0,glow=0)
    # roof patch, polar grid: ring 0 = centre
    nr,na=64,128;q=np.r_[0,np.linspace(.02,1.04,nr-1)];A=np.linspace(0,2*math.pi,na,endpoint=False);RR,TT=np.meshgrid(q,A,indexing="ij");Re=edgeR(TT);uu,vv=RR*Re*np.cos(TT),RR*Re*np.sin(TT)
    S=np.array([surf(a,b)[:] for a,b in zip(uu.ravel(),vv.ravel())]);G["roof"]=dict(r=RR.ravel(),u=uu.ravel(),v=vv.ravel(),S=S,n1=np.array([nz(a*1.0,b*1.0,3.,1.3,3) for a,b in zip(uu.ravel(),vv.ravel())]),n2=np.array([nz(a*1.0,b*.6,8.,4.,3) for a,b in zip(uu.ravel(),vv.ravel())]))
    fc=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(nr-1) for j in range(na)];o=obj("BL_Roof",S,fc,M["roof"],"04_Characters");attr(o,"r",RR.ravel());o.parent=R_;oprop(o,full=1,red=.55,a=1.);G["roofo"]=o;sm=o.modifiers.new("T","SOLIDIFY");sm.thickness=.02;sm.offset=-1;G["roofm"]=sm
    # needle: tip at 0, body along +z
    z=np.r_[0,.04,.12,.3,.7,1.4,3,9,9.4];r=np.r_[.002,.010,.022,.040,.062,.075,.080,.080,.02];G["needle"]=bs["ringmesh"]("BL_Needle",[(0,0,t) for t in z],r,r,M["steel"],32,None,None)
    tweezers(M);skeleton(M);shoe();drops(M);plaster(M);germs(M)
    G["cam"]=mx["cam"]((0,30,6),(0,0,5),50,None,"BL_Cam");G["cam"].data.clip_start=.3;G["cam"].data.clip_end=4000
    L=mx["light"];L("Key","SUN",(8,10,14),(0,0,0),3.1,"#FFF2E0",math.radians(3));L("Soft","AREA",(-14,26,12),C,9000,"#EAF4FF",(14,9));L("Kick","AREA",(26,8,4),(0,-4,5),5200,"#FFE3C2",(8,12));L("Rim","AREA",(-18,-16,20),(0,-4,8),9000,"#D2ECFF",(10,10)).data.specular_factor=.3;G["lights"]=[D.objects["MX_"+k] for k in("Key","Soft","Kick","Rim")]
    D.lights["MX_Kick"].use_shadow=False
    for k in("ing_sun","ing_red","bs_muscle","bs_nerve","bs_spark"): SC[k]=0.
    LG=dict(g=[(0.,"#BFE3F2"),(.03,"#DDF3F8"),(.10,"#BFE9FA"),(.26,"#84CFF6"),(.50,"#47A8EC"),(.85,"#3D78D8")],glow="#FFF8DE",b=("#FFFFFF","#EAF8FF","#FFFFFF","#FFF3CC"),rl="#FFE2B0",rr="#A9CCFF");ig["LOOKS"]["foot"]=LG;ig["sky"]("foot",-2.4)
    # the sky pattern has its seam where these cameras look: turn the pattern half way round, the sun glow stays
    nt_=SC.world.node_tree;a_=next(n for n in nt_.nodes if n.type=="MATH" and n.operation=="ARCTAN2");tg_=[l.to_socket for l in a_.outputs[0].links if not(l.to_node.type=="MATH" and l.to_node.operation=="SUBTRACT")]
    i_=[a_.inputs[q].links[0].from_socket for q in(0,1)];a2_=math_(nt_,"ARCTAN2",math_(nt_,"MULTIPLY",i_[0],-1.),math_(nt_,"MULTIPLY",i_[1],-1.));[nt_.links.new(a2_,t) for t in tg_]
    for n in("MX_RimL","MX_RimR"): D.objects.remove(D.objects[n],do_unlink=True)
    _bg={"__name__":"bg"};exec(compile(open(ROOT+r"\blister\scripts\bl_bg.py",encoding="utf8").read(),"bl_bg.py","exec"),_bg);_bg["zack_bg"](SC)
    if wall: G["wall"]=None
    return len(D.objects)
def tweezers(M):
    with D.libraries.load(ROOT+r"\assets\skintag\tweezers\fcd6df10.blend") as (a,b): b.objects=["flat nose tweezers"]
    o=b.objects[0];o.name="BL_Tweezers";o.parent=None;o.matrix_world=Matrix();coll("03_Props").objects.link(o);W=co(o.data);s=np.clip((W[:,1]+.0691)/.1375,0,1);W[:,2]-=.0014+.0091*s;bl=np.where(W[:,2]>0,1.,-1.);sb=np.linspace(0,1,15)
    ib=np.array([min([abs(z) for z,q_ in zip(W[:,2],s) if abs(q_-c)<.05] or [np.nan]) for c in sb]);ok=~np.isnan(ib);inn=np.interp(s,sb[ok],ib[ok]);o.data.materials.clear();o.data.materials.append(M["steel"]);me=o.data;G["tw"]=dict(o=o,W=W,s=s,bl=bl,inn=inn);me.polygons.foreach_set("use_smooth",[False]*len(me.polygons));bv=o.modifiers.new("B","BEVEL");bv.width=.0003;bv.segments=2;bv.limit_method="ANGLE"
def set_tweezers(tip,axis,jaw,gap,show=True):
    """tip world position, axis tip->handle, jaw opening direction, gap half opening in cm"""
    t=G["tw"];o=t["o"];vis(o,show)
    if not show: return
    W=t["W"].copy();s=t["s"];TS=66.;W[:,2]+=t["bl"]*((gap/TS)*np.clip(s*1.15,0,1)+.0003*np.sin(np.pi*s)-t["inn"])*np.clip(s/.15,0,1);setco(o.data,W)
    ax=Vector(axis).normalized();z=Vector(jaw);z=(z-ax*z.dot(ax)).normalized();y=-ax;o.matrix_world=Matrix.Translation(tip)@Matrix((y.cross(z),y,z)).transposed().to_4x4()@Matrix.Scale(TS,4)@Matrix.Translation((0,-.0684,0))
def skeleton(M):
    """foot bones + shin bones of the same bundle, scaled into our foot"""
    keep=("foot_","tibula","fibula","metatarsal")+tuple(f"{a}.{i}." for a in("proximal","middle","distal") for i in range(1,6));S=append(lambda n:"skeletion" in n and n.endswith(".L") and any(k in n for k in keep)) if False else None
    with D.libraries.load(BM) as (a,b): b.objects=[n for n in a.objects if "skeletion" in n]
    for o in b.objects: SC.collection.objects.link(o)
    bpy.context.view_layer.update();parts=[]
    for o in [o for o in D.objects if "skeletion" in o.name and o.name.endswith(".L") and any(k in o.name for k in keep) and not any(k in o.name for k in("thumb","index","ring","little","middle.middle","proximal.middle","distal.middle"))]:
        dg=bpy.context.evaluated_depsgraph_get()
        for m in o.modifiers:
            if m.type=="SUBSURF": m.levels=m.render_levels=3
        bpy.context.view_layer.update();me=D.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()));P=(np.c_[co(me),np.ones(len(me.vertices))]@np.array(o.matrix_world).T)[:,:3];P[:,0]+=7.4105;parts.append((o.name.replace("GEO-skeletion.",""),me,P*100))
    for o in [o for o in D.objects if "skeletion" in o.name]: D.objects.remove(o,do_unlink=True)
    A=np.vstack([p for n,_,p in parts if not n.startswith("leg")]);Vf=G["Pfoot"];lo=Vf[Vf[:,2]<3.2];fy=(lo[:,1].min()+.55,lo[:,1].max()-.75);k=(fy[1]-fy[0])/(A[:,1].max()-A[:,1].min());G["skfit"]=k;y0=A[:,1].max();x0=A[:,0].mean();z0=A[:,2].min();toe=lo[lo[:,1]<lo[:,1].min()+6][:,0].mean()
    G["bones"]=[]
    for n,me,P in parts:
        Q=(P-np.array([x0,y0,z0]))*k;Q[:,2]=Q[:,2]+.55;Q[:,1]+=fy[1];y=Q[:,1]
        yb=np.linspace(lo[:,1].min()+.6,lo[:,1].max()-.6,40);cx=G.setdefault("cx",np.array([(lambda s:(s.min()+s.max())/2)(Vf[(np.abs(Vf[:,1]-t)<1.2)&(Vf[:,2]<3.5)][:,0]) for t in yb]));sk=A[:,1];
        if "bx" not in G:
            At=(A-np.array([x0,y0,z0]))*k;At[:,1]+=fy[1];G["bx"]=np.array([(lambda s:(s.min()+s.max())/2 if len(s) else np.nan)(At[np.abs(At[:,1]-t)<1.2][:,0]) for t in yb]);ok=~np.isnan(G["bx"]);G["bx"]=np.interp(yb,yb[ok],G["bx"][ok])
        sh=np.interp(y,yb,G["cx"]-G["bx"])
        if n.startswith("leg"): sh=np.full(len(y),np.interp(-5.5,yb,G["cx"]-G["bx"]))
        Q[:,0]+=sh
        if "zb" not in G:
            zz=np.arange(6.,44.,1.5);sc=lambda X_,z_:X_[np.abs(X_[:,2]-z_)<1.2];cen=lambda X_:np.r_[(X_[:,0].min()+X_[:,0].max())/2,(X_[:,1].min()+X_[:,1].max())/2];LB=np.vstack([(p_-np.array([x0,y0,z0]))*k+np.array([0,fy[1],.55]) for n_,_,p_ in parts if n_.startswith("leg")]);LB[:,0]+=np.interp(-5.5,yb,G["cx"]-G["bx"]);back=lambda X_:X_[X_[:,1]>-12]
            G["zb"]=(zz,np.array([cen(back(sc(Vf,z_)))-cen(sc(LB,z_)) if len(sc(LB,z_)) else [np.nan]*2 for z_ in zz]),np.array([cen(sc(LB,z_)) if len(sc(LB,z_)) else [np.nan]*2 for z_ in zz]))
            for a_ in(1,2):
                for c_ in(0,1): y_=G["zb"][a_][:,c_];g_=~np.isnan(y_);y_[:]=np.interp(zz,zz[g_],y_[g_])
        if n.startswith("leg") or "talus" in n:
            zz,dc,cc=G["zb"]
            if n.startswith("leg"):
                for c_ in(0,1): m_=np.interp(Q[:,2],zz,cc[:,c_]);Q[:,c_]=m_+(Q[:,c_]-m_)*.80
            for c_ in(0,1): Q[:,c_]+=np.interp(Q[:,2],zz,dc[:,c_])*(1. if n.startswith("leg") else .6)
        setco(me,Q);me.materials.clear();me.materials.append(M["bone"]);me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.polygons.foreach_set("material_index",[0]*len(me.polygons));o=D.objects.new("BL_Bone_"+n,me);coll("05_Mechanisms").objects.link(o);o.parent=G["root"];oprop(o,hot=0);vis(o,False);G["bones"].append(o)
        if "calcaneus" in n: G["heelbone"]=o
def shoe():
    with D.libraries.load(ROOT+r"\assets\blister\shoe_bk_raw.blend") as (a,b): b.objects=list(a.objects)
    o=b.objects[0];SC.collection.objects.link(o);bpy.context.view_layer.update();me=o.data;P=(np.c_[co(me),np.ones(len(me.vertices))]@np.array(o.matrix_world).T)[:,:3]*100
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();lab=np.full(len(bm.verts),-1);k=0
    for v in bm.verts:
        if lab[v.index]>=0: continue
        st=[v];lab[v.index]=k
        while st:
            q=st.pop()
            for e in q.link_edges:
                w=e.other_vert(q)
                if lab[w.index]<0: lab[w.index]=k;st.append(w)
        k+=1
    G["shoeparts"]=[(i,int((lab==i).sum()),P[lab==i].min(0).round(1).tolist(),P[lab==i].max(0).round(1).tolist()) for i in range(k) if (lab==i).sum()>400];bm.free()
    setco(me,P);o.parent=None;o.matrix_world=Matrix();o.name="BL_Shoe";G["shoe"]=o;G["shoelab"]=lab;G["shoeP"]=P
def drops(M):
    ico=lambda n,sub:bs["tube_curve"] and None
    me=D.meshes.new("BL_drop");bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1.);bm.to_mesh(me);bm.free();me.polygons.foreach_set("use_smooth",[True]*len(me.polygons));me.materials.append(M["fluid"]);rnd=random.Random(4);G["drops"]=[]
    for i in range(46):
        o=D.objects.new(f"BL_Drop{i:02d}",me);coll("05_Mechanisms").objects.link(o);o.visible_shadow=False;vis(o,False);G["drops"].append(dict(o=o,t=abs(rnd.gauss(0,3.2)),sp=rnd.uniform(.55,1.25),a=rnd.gauss(0,.22),b=rnd.gauss(0,.22),r=rnd.uniform(.035,.12)))
    # run-down path on the skin below the blister
    P=[];Q=[]
    for i in range(60):
        v=-BR*.86-i*.075;h=G["surf"](.12*math.sin(i*.16),v);n=G["bv"].find_nearest(h)[1];P.append(h[:]);Q.append(n[:])
    G["run"]=(np.array(P),np.array(Q));o=obj("BL_Run",[(0,0,0),(1,0,0),(0,1,0)],[(0,1,2)],M["fluid"],"05_Mechanisms");o.parent=G["root"];G["runo"]=o
def plaster(M):
    """two strips that fold out from under the blister and lie on the skin"""
    def pl_b(nt,b):
        K=nt.links.new;u=N(nt,"ShaderNodeUVMap");v=N(nt,"ShaderNodeTexVoronoi",Scale=2.6,Randomness=0.);K(u.outputs[0],v.inputs["Vector"]);hole=ramp(nt,v.outputs["Distance"],[(.13,1.),(.17,0.)]);n=N(nt,"ShaderNodeTexNoise",Scale=3,Detail=4);K(obc(nt,(1,1,1)),n.inputs["Vector"])
        c=ramp(nt,n.outputs[0],[(.3,"#E39A72"),(.7,"#F0B48C")]);K(mixc(nt,hole,c,lin("#B8694A")),b.inputs["Base Color"]);bump(nt,b,math_(nt,"SUBTRACT",1.,hole),.5,.02);b.inputs["Roughness"].default_value=.52
    m=mat("plaster",pl_b,**sss(.10,.08));G["strips"]=[]
    for sd in(-1,1):
        nu,nv=70,26;U_=np.linspace(0,1,nu);V_=np.linspace(-1,1,nv);L=5.4;HW=1.12;Q=[];UV=[]
        for a in U_:
            x=a*L;wd=HW*math.sqrt(max(0.,1-max(0.,(x-(L-HW))/HW)**2)) if x>L-HW else HW
            for b in V_: Q.append((x,b*max(wd,.02)));UV.append((x,b*max(wd,.02)))
        S=np.empty((nu,nv,3));Nm=np.empty((nu,nv,3));st=L/(nu-1)
        for j,b in enumerate(V_):
            p=G["surf"](sd*BR*.72,b*HW);t=G["U"]*sd;wl=1.
            for i in range(nu):
                n=G["bv"].find_nearest(p)[1];S[i,j]=p;Nm[i,j]=n;t=(t-n*t.dot(n)).normalized();p=G["bv"].find_nearest(p+t*st)[0]
        for i in range(nu):       # round end: pull the rows together
            mc=S[i].mean(0);q_=max(Q[i*nv+nv-1][1]/HW,.02);S[i]=mc+(S[i]-mc)*q_
        for _ in range(3): Nm[:,1:-1]=(Nm[:,:-2]+2*Nm[:,1:-1]+Nm[:,2:])/4;Nm[1:-1]=(Nm[:-2]+2*Nm[1:-1]+Nm[2:])/4
        Nm/=np.linalg.norm(Nm,axis=2)[:,:,None];S,Nm=S.reshape(-1,3),Nm.reshape(-1,3);fc=grid(nv,nu,sd<0);o=obj(f"BL_Strip{sd:+d}",S,fc,m,"03_Props");me=o.data;uv=me.uv_layers.new(name="UVMap");li=np.empty(len(me.loops),np.int32);me.loops.foreach_get("vertex_index",li);uv.data.foreach_set("uv",np.array(UV)[li].astype(np.float32).ravel());o.parent=G["root"];s_=o.modifiers.new("S","SOLIDIFY");s_.thickness=.07;s_.offset=1;vis(o,False);G["strips"].append(dict(o=o,S=S,N=Nm,x=np.array(Q)[:,0],y=np.array(Q)[:,1],sd=sd,L=L))
# ---------- posing pieces ----------
def set_roof(full=1.,rip=0.,dent=0.,dpos=(0,0),lift=0.,hand=None,swell=1.,wob=0.,k=None,rag=0.,ph0=0.):
    """full 1..0 drains, rip 0..1.25 curls it off from below, lift raises the lower edge a little, hand = matrix that carries the torn flap"""
    R_=G["roof"];r,u,v=R_["r"],R_["u"],R_["v"];C,U,W,Nn=[np.array(G[q]) for q in("C","U","W","Nn")];H=BH*swell*(.10+.90*full)
    h=H*np.clip(1-np.clip(r,0,1)**2.5,0,1)**.60*(1+.05*R_["n1"]*full);wr=(1-full)*np.clip(1-r**4,0,1);h=h+wr*(.045*R_["n2"]+.10*R_["n1"])+.012*(r<1.0)
    if wob: h*=1+wob*(1-r*r)
    if dent: dd=np.hypot(u-dpos[0],v-dpos[1]);h=h-dent*np.exp(-(dd/.26)**2)+dent*.10*np.exp(-((dd-.55)/.25)**2)
    h=np.where(r>=1.,-.03,h);P=R_["S"]+np.outer(h,Nn)
    if rip>0 or lift>0:
        s=rip if rip>0 else lift;a=v;a0=-BR*1.08+(2.35*BR)*s;l=a0-a;on=l>0;rc=.30+.25*s;ph=np.minimum(l/rc,2.05);ex=np.maximum(l-rc*2.05,0);da=a0-rc*np.sin(ph)+ex*math.cos(math.pi-2.05);dh=rc*(1-np.cos(ph))+ex*math.sin(2.05)
        # flat frame at the curl line
        i0=np.array(G["C"])+np.outer(u,U)+np.outer(np.full(len(u),a0),W);base=np.array([0.]*3);bow=-((u**2+a0**2)*.055);F=i0+np.outer(np.minimum(h,.22)+bow,Nn)+np.outer(da-a0,W)+np.outer(dh,Nn);P=np.where(on[:,None],F,P)
    if rag>0:      # thin wet skin hanging from the grip: gathered at the tweezers, folded, free end curling
        i=int(np.argmin(v+abs(u)*.6));T=P[i].copy();sl=v-v[i];D_=-W*.86-Nn*.18+U*.22+U*.16*math.sin(ph0);D_/=np.linalg.norm(D_);A_=U-D_*(U@D_);A_/=np.linalg.norm(A_);F_=np.cross(D_,A_);F_*=np.sign(F_@Nn)
        q=np.clip(sl/1.5,0,1);q=q*q*(3-2*q);fo=(.17*np.sin(u*4.6+sl*1.1+.6)+.08*np.sin(u*9.5-sl*1.9+2.))*(.35+.65*q)*(1.1-.3*q);cu=np.maximum(sl-1.9,0)
        R=T+np.outer(sl*.95-.30*cu**2,D_)+np.outer(u*(.24+.56*q)+.10*np.sin(sl*2.1+ph0*1.3)*q,A_)+np.outer(fo+.16*np.sin(sl*1.9-ph0*1.7)*q+.42*cu**1.5,F_);P=P*(1-rag)+R*rag
    if hand is not None: Q=np.c_[P,np.ones(len(P))]@np.array(hand).T;P=Q[:,:3]
    setco(G["roofo"].data,P);oprop(G["roofo"],full=full);return P
def roof_edge(P): i=int(np.argmin(G["roof"]["v"]+abs(G["roof"]["u"])*.6));return Vector(P[i])
def set_raw(a,glow=0.,red=.55):
    f=G["foot"];setco(f.data,G["Pfoot"]+G["Nfoot"]*(G["crater"]*a)[:,None]) if G.get("_raw")!=a else None;G["_raw"]=a;oprop(f,raw=1. if a>0 else 0.,glow=glow,red=red)
def set_run(t,fade=1.,w=1.):
    """fluid that has run down the heel: t = length 0..1, w = width"""
    o=G["runo"];on=t>.01 and fade>.02;vis(o,on)
    if not on: return
    P,Q=G["run"];n=max(5,int(len(P)*t));P,Q=P[:n],Q[:n];k=np.arange(n)/(n-1);r=w*(.085+.15*np.exp(-((1-k)/.06)**2)+.12*np.exp(-(k/.10)**2))*(1+.18*np.sin(k*23+1))*np.clip((1-k)/.02,0,1)**.5*np.clip((k+.004)/.07,0,1)**.5*fade;r[-1]=.004;T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None];B=np.cross(T,Q);a=np.linspace(0,2*math.pi,18,endpoint=False)
    X=(P[:,None]+Q[:,None]*(np.sin(a)[None,:,None]*r[:,None,None]*.62)+B[:,None]*(np.cos(a)[None,:,None]*r[:,None,None]*1.15)).reshape(-1,3);ig["put"](o,X,ig["tubefaces"](n,18))
def set_jet(f,f0,o0,d,n=46,k=1.,big=1.):
    """droplets leaving the hole from frame f0"""
    d=Vector(d).normalized();s=d.orthogonal().normalized();t=d.cross(s)
    for i,q in enumerate(G["drops"]):
        a=(f-f0-q["t"])/30;on=i<n and 0<a<.75;vis(q["o"],on)
        if on: v=(d+s*q["a"]+t*q["b"])*38*q["sp"]*k;p=Vector(o0)+v*a+Vector((0,0,-490*a*a*.35));r=q["r"]*big*min(1,a*18)*max(0,1-max(0,a-.5)*4);q["o"].matrix_world=Matrix.Translation(p)@v.to_track_quat("Z","Y").to_matrix().to_4x4()@Matrix.Diagonal((r,r,r*(1+1.1*math.exp(-a*7)),1))
def set_strips(t):
    for s in G["strips"]:
        vis(s["o"],t>.003)
        if t<=.003: continue
        x=s["x"];L=s["L"];front=L*1.04*t;l=np.maximum(x-front,0);on=x>front;R0=.13+.030*max(0.,L-front);r=R0-.030*l;th=np.log(R0/np.maximum(r,.05))/.030      # a little roll that unrolls over the skin
        S=s["S"];P=S+s["N"]*.02;sel=np.where(on)[0]
        if len(sel):
            nv=26;xs=np.linspace(0,L,70);ii=min(69,max(0,np.searchsorted(xs,front)));ii0=max(0,ii-1);row=S.reshape(70,nv,3)[ii0];nr_=s["N"].reshape(70,nv,3)[ii0];tg=(S.reshape(70,nv,3)[min(69,ii0+1)]-S.reshape(70,nv,3)[max(0,ii0-1)]);tg/=np.linalg.norm(tg,axis=1)[:,None]+1e-9;c=np.arange(len(S))%nv
            da=r*np.sin(th);dh=R0-r*np.cos(th);Q=row[c]+tg[c]*da[:,None]+nr_[c]*(dh+.02)[:,None];P=np.where(on[:,None],Q,P)
        setco(s["o"].data,P)
def set_xray(x,hot=0.,heel=None,shoe_a=None):
    oprop(G["foot"],xr=x);on=x>.01
    for o in G["bones"]: vis(o,on);oprop(o,hot=hot if o is not G["heelbone"] else (heel if heel is not None else hot))
def needle_at(tip,axis,show=True,k=1.):
    o=G["needle"];vis(o,show);o.matrix_world=Matrix.Translation(Vector(tip))@Vector(axis).to_track_quat("Z","Y").to_matrix().to_4x4()@Matrix.Diagonal((k,k,1,1))
NG=30
def germs(M):
    """rod bacteria that crawl over the heel into the open wound"""
    def g_b(nt,b):
        K=nt.links.new;lw=N(nt,"ShaderNodeLayerWeight",Blend=.42);n=N(nt,"ShaderNodeTexNoise",Scale=9,Detail=3);K(obc(nt,(1,1,1)),n.inputs["Vector"]);c=ramp(nt,lw.outputs["Facing"],[(.0,"#4A8A20"),(.50,"#82B534"),(.92,"#E0F09A")]);K(mixc(nt,ramp(nt,n.outputs[0],[(.48,0.),(.62,.55)]),c,lin("#2F6E1C")),b.inputs["Base Color"]);bump(nt,b,n.outputs[0],.35,.03);b.inputs["Emission Color"].default_value=lin("#86BE3C");b.inputs["Emission Strength"].default_value=.10
    m=mat("germ",g_b,Roughness=.30,**{"Coat Weight":.8,"Coat Roughness":.10},**sss(.25,.06));rnd=random.Random(21);V=[];F=[];L_,R_=.30,.092;ns,na=22,14
    for i in range(ns):
        t=i/(ns-1);x=(t-.5)*(L_+2*R_);e=max(0.,abs(x)-L_/2);r=math.sqrt(max(0.,R_**2-e**2)) or .002;r*=1+.10*math.cos(t*math.pi*6)*(1-e/R_)
        for j in range(na): a=2*math.pi*j/na;V.append((x,r*math.cos(a),r*math.sin(a)))
    F+=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(ns-1) for j in range(na)]
    def hair(x0,a,ln,w,bx,seg=4):
        n0=len(V);o=np.array([0,math.cos(a),math.sin(a)]);s_=np.array([0,-math.sin(a),math.cos(a)])
        for k in range(seg+1):
            c=np.array([x0+bx*(k/seg)**2,0,0])+o*(R_*.85+ln*k/seg);q=w*(1-.75*k/seg)
            for d in(s_*q,np.array([q,0,0]),-s_*q,np.array([-q,0,0])): V.append(tuple(c+d))
        for k in range(seg):
            for j in range(4): F.append((n0+4*k+j,n0+4*k+(j+1)%4,n0+4*k+4+(j+1)%4,n0+4*k+4+j))
    for i in range(30): hair(rnd.uniform(-L_/2,L_/2),rnd.uniform(0,2*math.pi),rnd.uniform(.05,.10),.0075,-.03)
    n0=len(V)                                                # tail
    for k in range(19):
        x=-L_/2-R_*.9-.30*k/18;q=.016*(1-.7*k/18)
        for j in range(6): a=j*math.pi/3;V.append((x,q*math.cos(a),q*math.sin(a)))
    F+=[(n0+k*6+j,n0+k*6+(j+1)%6,n0+k*6+6+(j+1)%6,n0+k*6+6+j) for k in range(18) for j in range(6)]
    B_=np.array(V);G["germP"]=B_;G["germs"]=[];E_=[]
    while len(E_)<NG:                                        # where each one ends: spread over the wound
        for md in np.arange(.40,.16,-.02):
            ok=False
            for _ in range(60):
                a,r=rnd.uniform(0,2*math.pi),BR*.90*math.sqrt(rnd.random());q=(r*math.cos(a),r*math.sin(a))
                if all(math.hypot(q[0]-w[0],q[1]-w[1])>md for w in E_): ok=True;break
            if ok: break
        E_.append(q)
    E_.sort(key=lambda q:math.hypot(*q))
    for i,(x,y) in enumerate(E_):
        o=obj(f"BL_Germ{i:02d}",B_,F,m,"04_Characters");o.parent=G["root"];vis(o,False);a=math.atan2(y,x)+rnd.uniform(-.25,.25);G["germs"].append(dict(o=o,e=(x,y),a=a,r0=rnd.uniform(2.9,3.7),sw=rnd.uniform(-.35,.35),t0=53+i*.86+rnd.uniform(-1,2),T=rnd.uniform(34,41),ph=rnd.uniform(0,6.28),k=rnd.uniform(.88,1.22),tw=rnd.choice((-1,1))*rnd.uniform(.5,1.7)))
def germ_xy(g,f):
    t=np.clip((f-g["t0"])/g["T"],0,1);s=1-(1-t)**1.5;s+=.018*math.sin(f*1.15+g["ph"])*(t>0)*(1-t);x,y=g["e"];r1=math.hypot(x,y);a1=math.atan2(y,x);da=(g["a"]-a1+math.pi)%(2*math.pi)-math.pi+g["sw"];r=g["r0"]*(1-s)+r1*s;a=a1+da*(1-s);w=.028*t;return r*math.cos(a)+w*math.sin(f*.33+g["ph"]),r*math.sin(a)+w*math.cos(f*.29+g["ph"])
def set_germs(f,on):
    for g in G["germs"]:
        o=g["o"];s=on and f>g["t0"];vis(o,s)
        if not s: continue
        u,v=germ_xy(g,f);u2,v2=germ_xy(g,f+1.6);h=G["surf"](u,v);n=G["bv"].find_nearest(h)[1];rr=math.hypot(u,v)/edgeR(math.atan2(v,u));dp=-.10*(1-float(smooth((rr-.86)/.12)));dr=G["U"]*(u2-u)+G["W"]*(v2-v)
        if "d" not in g or dr.length>.02: g["d"]=dr.normalized() if dr.length>1e-6 else G["U"].copy()
        d=G["U"]*(g["a"] and math.cos(g["a"]+math.pi))+G["W"]*math.sin(g["a"]+math.pi);q=min(1.,dr.length/.05);d=(d.normalized()*(1-q)+(dr.normalized() if dr.length>1e-6 else d)*q);yaw=.22*math.sin(f*.55+g["ph"])+g["tw"]*float(smooth((f-g["t0"]-g["T"]*.35)/(g["T"]*.75)));x=(d-n*d.dot(n)).normalized();y=n.cross(x);x=(x*math.cos(yaw)+y*math.sin(yaw));y=n.cross(x)
        P=G["germP"].copy();t=P[:,0];w=f*.95+g["ph"];amp=.030+.10*np.clip((-t-.24)/.3,0,1);P[:,1]+=amp*np.sin(t*13+w);P[:,2]+=.020*np.sin(t*11+w*1.3);setco(o.data,P);b=.020*abs(math.sin(w*.5))
        o.matrix_local=Matrix.Translation(h+n*(dp+.080*g["k"]+b))@Matrix((x,y,n)).transposed().to_4x4()@Matrix.Scale(g["k"],4)
def loc(u,v,h=0.): return Vector(G["surf"](u,v))+G["Nn"]*h
