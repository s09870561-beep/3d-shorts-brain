"""Sea + sand meshes, materials, sky, sun. Geometry is a pure function of time (water.py). Re-runnable.
sea_update(t) moves the sea; set_focus(cx,cy,fx,fy) chooses where the mesh is densest."""
import bpy,sys,math,importlib,numpy as np
D=bpy.data;S=bpy.context.scene;SCR=r"D:\3d shorts\ripcurrent\scripts"
if SCR not in sys.path:sys.path.insert(0,SCR)
import water,nodes;importlib.reload(water);importlib.reload(nodes);W=water;NT=nodes.NT
A="D:/3d shorts/assets/ripcurrent/";TX=A+"tex/"

def kill(n,coll):
    if n in coll:coll.remove(coll[n])
def axis(c,fine,half,n):
    "n positions round c, spacing `fine` in the middle, reaching +-half"
    s=np.linspace(-1,1,n);lo,hi=.01,14.
    for _ in range(60):
        b=(lo+hi)/2;a=half/math.sinh(b)
        if a*b*2/n>fine:lo=b
        else:hi=b
    return c+half/math.sinh(b)*np.sinh(b*s)
def grid(name,X,Y,mat,col):
    nx,ny=len(X),len(Y);o=D.objects.get(name);me=D.meshes.new(name)
    i=np.arange((nx-1)*(ny-1));q=i+i//(nx-1);f=np.stack([q,q+1,q+nx+1,q+nx],1).astype(np.int32)
    me.vertices.add(nx*ny);me.loops.add(f.size);me.polygons.add(len(f));me.loops.foreach_set("vertex_index",f.ravel())
    me.polygons.foreach_set("loop_start",np.arange(0,f.size,4,dtype=np.int32));me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth",np.ones(len(f),bool));me.materials.append(mat)
    if o:old=o.data;o.data=me;D.meshes.remove(old)
    else:o=D.objects.new(name,me);D.collections[col].objects.link(o)
    return o
def put(me,n,v):
    a=me.attributes.get(n) or me.attributes.new(n,"FLOAT","POINT");a.data.foreach_set("value",np.asarray(v,np.float32).ravel())

# ---------------------------------------------------------------- materials
def mat(name):
    m=D.materials.get(name) or D.materials.new(name);m.use_nodes=True;return m,NT(m.node_tree)
def time_node(n):
    return n.n("ShaderNodeValue",name="TIME").outputs[0]
def val(n,name,v=0.):
    q=n.n("ShaderNodeValue",name=name);q.outputs[0].default_value=v;return q.outputs[0]
def cutaway(n,sh,x):
    "nothing is drawn on the near side of x = CUT"
    return n.n("ShaderNodeMixShader",{0:n.m("LESS_THAN",x,val(n,"CUT",-9999.)),1:sh,2:n.n("ShaderNodeBsdfTransparent").outputs[0]}).outputs[0]
def attr(n,a):return n.n("ShaderNodeAttribute",attribute_name=a).outputs["Fac"]
def build_sea_mat():
    m,n=mat("M_Sea");P=n.n("ShaderNodeNewGeometry").outputs["Position"];t=time_node(n)
    dep,solid,life,streak=[attr(n,a) for a in("dep","solid","life","streak")]
    sp=n.n("ShaderNodeSeparateXYZ",(P,));x,y=sp.outputs[0],sp.outputs[1]
    def tx(f,sc,ox=0.,oy=0.,rot=False,rawy=None):
        yy=rawy or y;u,v=(yy,x) if rot else (x,yy)
        return n.img(TX+f,n.xyz(n.m("ADD",n.m("DIVIDE",u,sc),ox),n.m("ADD",n.m("DIVIDE",v,sc),oy))).outputs[0]
    # foam
    warp=n.m("MULTIPLY",n.m("SUBTRACT",tx("soft.png",31.),.5),1.)
    l=n.m("ADD",n.m("MULTIPLY",tx("foam_lace.png",14.,warp),.72),n.m("MULTIPLY",tx("foam_lace.png",4.7,.37,warp,True),.28))
    e0=n.m("ADD",n.m("MULTIPLY",life,.80),.12);lace=n.m("MULTIPLY",n.mr(l,e0,n.m("ADD",e0,.20),smooth=True),n.mr(life,1.,.86))
    ys=n.m("SUBTRACT",y,n.m("MULTIPLY",t,W.RIP));st=n.m("MULTIPLY",n.mr(n.img(TX+"foam_lace.png",n.xyz(n.m("ADD",n.m("DIVIDE",x,24.),n.m("MULTIPLY",tx("soft.png",26.),.14)),n.m("DIVIDE",ys,95.))).outputs[0],.80,1.0,smooth=True),n.m("MULTIPLY",n.m("MULTIPLY",streak,.50),n.mr(n.img(TX+"soft.png",n.xyz(n.m("DIVIDE",x,30.),n.m("DIVIDE",ys,60.))).outputs[0],.42,.62)))
    lump=tx("billow.png",2.1,.1,n.m("MULTIPLY",t,.5));lump2=tx("billow.png",.62,.3)
    sol=n.mr(n.m("ADD",solid,n.m("MULTIPLY",n.m("SUBTRACT",tx("foam_lump.png",1.9,.2,n.m("MULTIPLY",t,.6)),.5),n.m("MULTIPLY",n.m("SUBTRACT",1.,solid),n.mr(solid,0.,.2,0.,1.2)))),.25,.70,smooth=True)
    foam=n.m("MAXIMUM",n.m("MAXIMUM",sol,n.m("MULTIPLY",lace,.93)),st)
    # colour of the water by depth, matched to the aerial photo of Panama City Beach
    f=n.m("POWER",n.m("DIVIDE",dep,7.,clamp=True),.5)
    cloud=n.m("MULTIPLY",n.m("SUBTRACT",tx("soft.png",90.,.2),.5),.16)
    wc=n.ramp(n.m("ADD",f,cloud),[(0.,(.50,.46,.34)),(.20,(.22,.42,.33)),(.36,(.045,.310,.260)),(.50,(.010,.215,.205)),(.66,(.004,.125,.145)),(1.,(.003,.055,.092))])
    edge=n.m("ADD",attr(n,"edge"),n.m("MULTIPLY",n.m("SUBTRACT",tx("soft.png",13.,.4),.5),3.));dye=n.m("MULTIPLY",n.mr(edge,.8,-2.2,smooth=True),n.m("MULTIPLY",val(n,"DYE"),n.mr(tx("soft.png",19.,.1),.25,.6,.72,1.)));wc=n.mix(dye,wc,(.015,.46,.085,1))
    glow=n.mr(attr(n,"hgt"),.25,1.0);wc=n.mix(n.m("MULTIPLY",glow,.55),wc,(.05,.43,.36,1))
    fc=n.mix(n.m("ADD",n.m("MULTIPLY",lump,.6),n.m("MULTIPLY",lump2,.4)),(.50,.60,.64,1),(.80,.80,.79,1));fc=n.mix(n.m("MULTIPLY",dye,.45),fc,(.25,.75,.30,1))
    col=n.mix(foam,wc,fc)
    # ripples, heights in metres: only the reflection sees these
    ch=lambda sc,a,u,v,r=False:n.m("MULTIPLY",n.img(TX+"chop.png",n.xyz(n.m("ADD",n.m("DIVIDE",y if r else x,sc),n.m("MULTIPLY",t,u)),n.m("ADD",n.m("DIVIDE",x if r else y,sc),n.m("MULTIPLY",t,v)))).outputs[0],a)
    h=n.m("ADD",n.m("ADD",ch(9.,.17,.02,.07),ch(3.3,.052,-.05,.11,True)),n.m("ADD",ch(1.15,.013,.1,.22),ch(31.,.40,.006,.03,True)))
    cam=n.n("ShaderNodeCameraData");far=cam.outputs["View Distance"]
    bmp=n.n("ShaderNodeBump",{"Strength":n.mr(far,40.,900.,1.,.25),"Distance":1.,"Height":h}).outputs[0]
    fb=n.n("ShaderNodeBump",{"Strength":1.,"Distance":1.,"Height":n.m("ADD",n.m("MULTIPLY",lump,.12),n.m("MULTIPLY",lump2,.04))}).outputs[0]
    geo=n.n("ShaderNodeNewGeometry");I=geo.outputs["Incoming"];iz=n.m("ABSOLUTE",n.n("ShaderNodeSeparateXYZ",(I,)).outputs[2])
    ct=n.m("SQRT",n.m("SUBTRACT",1.,n.m("DIVIDE",n.m("SUBTRACT",1.,n.m("MULTIPLY",iz,iz)),1.77)))      # path through the water after refraction
    path=n.m("DIVIDE",dep,ct);op=n.m("SUBTRACT",1.,n.m("EXPONENT",n.m("MULTIPLY",path,n.m("MULTIPLY",val(n,"ABSORB",.62),-1.))))
    up=n.vm("NORMALIZE",n.vm("ADD",n.vm("SCALE",geo.outputs["Normal"],None,None),(0,0,1.)));up.node.inputs[0].links[0].from_node.inputs[0].links[0].from_node.inputs["Scale"].default_value=.55
    body=n.n("ShaderNodeBsdfDiffuse",{"Color":wc,"Normal":up}).outputs[0]
    tint=n.ramp(n.m("DIVIDE",path,4.,clamp=True),[(0.,(.96,.98,.97)),(.20,(.60,.90,.84)),(1.,(.16,.70,.66))]);clear=n.n("ShaderNodeBsdfTransparent",{"Color":tint}).outputs[0]
    water_=n.n("ShaderNodeMixShader",{0:op,1:clear,2:body}).outputs[0]
    fr=n.n("ShaderNodeFresnel",{"IOR":1.33,"Normal":bmp}).outputs[0];fr=n.m("MULTIPLY",fr,n.mr(dep,0.,.05))
    ro=n.m("ADD",.045,n.mr(far,40.,1200.,0.,.22));gl=n.n("ShaderNodeBsdfGlossy",{"Color":(1,1,1,1),"Roughness":ro,"Normal":bmp}).outputs[0]
    wet=n.n("ShaderNodeMixShader",{0:n.m("MINIMUM",fr,.85),1:water_,2:gl}).outputs[0]
    fm=n.n("ShaderNodeBsdfPrincipled",{"Base Color":fc,"Roughness":.75,"Normal":fb,"Subsurface Weight":0.}).outputs[0]
    allw=n.n("ShaderNodeMixShader",{0:n.m("MULTIPLY",foam,n.mr(dep,.0,.02)),1:wet,2:fm}).outputs[0]
    hz=n.n("ShaderNodeEmission",{"Color":(.30,.56,.80,1),"Strength":1.},name="HAZE").outputs[0];k=n.m("MULTIPLY",n.m("SUBTRACT",1.,n.m("EXPONENT",n.m("DIVIDE",far,-6500.))),.85)
    mx=n.n("ShaderNodeMixShader",{0:k,1:allw,2:hz}).outputs[0]
    ow=val(n,"OUTW",.35);ol=n.m("MULTIPLY",val(n,"OUTL"),n.mr(n.m("ABSOLUTE",attr(n,"edge")),ow,n.m("MULTIPLY",ow,.6)));fl=n.m("MULTIPLY",val(n,"OUTF"),n.mr(attr(n,"edge"),.1,-.4))
    mx=n.n("ShaderNodeMixShader",{0:n.m("MAXIMUM",ol,fl),1:mx,2:n.n("ShaderNodeEmission",{"Color":(.92,.42,.16,1),"Strength":1.5}).outputs[0]}).outputs[0]
    n.n("ShaderNodeOutputMaterial",(cutaway(n,mx,x),));return m
def build_sand_mat():
    m,n=mat("M_Sand");P=n.n("ShaderNodeNewGeometry").outputs["Position"];sp=n.n("ShaderNodeSeparateXYZ",(P,));x,y,z=sp.outputs
    uv=lambda sc:n.vm("SCALE",P,None,None) if 0 else n.xyz(n.m("DIVIDE",x,sc),n.m("DIVIDE",y,sc))
    d=n.img(TX+"sand_03_diff_2k.jpg",uv(2.),False).outputs[0];nr=n.img(TX+"sand_03_nor_2k.jpg",uv(2.)).outputs[0];big=n.img(TX+"aerial_beach_02_diff_2k.jpg",uv(20.),False).outputs[0];bn=n.img(TX+"aerial_beach_02_nor_2k.jpg",uv(20.)).outputs[0]
    lum=lambda c:n.n("ShaderNodeRGBToBW",(c,)).outputs[0]
    v=n.m("MULTIPLY",n.mr(lum(d),.05,.30,.80,1.12),n.mr(lum(big),.08,.36,.86,1.10))
    dry=n.vm("SCALE",(.76,.690,.565),None,None);dry.node.inputs["Scale"].default_value=1.;m.node_tree.links.new(v,dry.node.inputs["Scale"])
    # real land from the aerial photo (0.4 m per pixel, shoreline row 1335)
    u=n.m("SUBTRACT",.5,n.m("DIVIDE",x,800.));w=n.m("SUBTRACT",1.,n.m("DIVIDE",n.m("ADD",1335.,n.m("DIVIDE",n.m("ADD",y,3.),.4)),2000.))
    ph=n.img(A+"aerial/A.png",n.xyz(u,w),False).outputs[0];ph=n.mix(1.,ph,(.86,.84,.80,1),"MULTIPLY")
    land=n.m("MULTIPLY",n.mr(y,-16.,-40.,smooth=True),n.mr(n.n("ShaderNodeCameraData").outputs["View Distance"],18.,60.))
    soft=n.img(TX+"soft.png",uv(17.)).outputs[0]
    wet=n.mr(n.m("ADD",z,n.m("MULTIPLY",n.m("SUBTRACT",soft,.5),.16)),.44,.30,smooth=True)
    c=n.mix(land,dry,ph);c=n.mix(wet,c,n.mix(1.,c,(.56,.50,.42,1),"MULTIPLY"))
    t=time_node(n);ca=lambda sc,u,v:n.img(TX+"caustic.png",n.xyz(n.m("ADD",n.m("DIVIDE",x,sc),n.m("MULTIPLY",t,u)),n.m("ADD",n.m("DIVIDE",y,sc),n.m("MULTIPLY",t,v)))).outputs[0]
    cau=n.m("MULTIPLY",n.m("MINIMUM",ca(4.1,.035,.05),ca(5.3,-.04,.03)),5.);wetd=n.mr(z,.02,-.35)
    q=n.vm("SCALE",c,None,None);m.node_tree.links.new(n.m("ADD",1.,n.m("MULTIPLY",n.m("SUBTRACT",cau,.62),n.m("MULTIPLY",wetd,.75))),q.node.inputs["Scale"]);c=n.vm("MINIMUM",q,(.8,.8,.8))
    nm=n.n("ShaderNodeNormalMap",{"Color":n.mix(.45,nr,bn),"Strength":n.m("ADD",.25,n.m("MULTIPLY",n.m("SUBTRACT",1.,wet),.55))}).outputs[0]
    rip=n.m("MULTIPLY",n.m("SINE",n.m("ADD",n.m("ADD",n.m("MULTIPLY",y,26.),n.m("MULTIPLY",x,4.)),n.m("MULTIPLY",n.img(TX+"soft.png",uv(5.)).outputs[0],46.))),n.mr(z,-.15,-.6,0.,.007));nm=n.n("ShaderNodeBump",{"Strength":.8,"Distance":1.,"Height":rip,"Normal":nm}).outputs[0]
    b=n.n("ShaderNodeBsdfPrincipled",{"Base Color":c,"Roughness":n.mr(wet,0.,1.,.92,.22),"Normal":nm});n.n("ShaderNodeOutputMaterial",(cutaway(n,b.outputs[0],x),));return m
def build_world(strength=.62,rot=0.):
    w=D.worlds.get("W_Day") or D.worlds.new("W_Day");w.use_nodes=True;S.world=w;n=NT(w.node_tree)
    c=n.n("ShaderNodeTexCoord").outputs["Generated"];sp=n.n("ShaderNodeSeparateXYZ",(c,));up=n.xyz(sp.outputs[0],sp.outputs[1],n.m("MAXIMUM",sp.outputs[2],.012))
    r=n.n("ShaderNodeMapping",{"Vector":up,"Rotation":(0,0,rot)}).outputs[0]
    q=n.n("ShaderNodeTexEnvironment",{"Vector":r});q.image=D.images.load(A+"sky_day.hdr",check_existing=True)
    cl=n.vm("MINIMUM",q.outputs[0],(6.,6.,6.));cl=n.mix(n.mr(sp.outputs[2],.20,.0,0.,.88,True),cl,(.40,.66,.95,1));cl=n.mix(1.,cl,n.n("ShaderNodeRGB",name="TINT").outputs[0],"MULTIPLY");n.t.nodes["TINT"].outputs[0].default_value=(1,1,1,1);n.n("ShaderNodeOutputWorld",(n.n("ShaderNodeBackground",(cl,strength),name="BG").outputs[0],))
    if hasattr(w,"sun_threshold"):w.sun_threshold=1000
def build_sun(d=(-.42,-.50,.76),e=4.2):
    from mathutils import Vector
    l=D.lights.get("L_Sun") or D.lights.new("L_Sun","SUN");o=D.objects.get("L_Sun") or D.objects.new("L_Sun",l)
    if o.name not in D.collections["07_Lights_Cam"].objects:D.collections["07_Lights_Cam"].objects.link(o)
    l.energy=e;l.color=(1,.955,.89);l.angle=.0093;o.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler();o.location=(0,0,50)
# ---------------------------------------------------------------- geometry
F={};PIT=[]        # PIT = [(x,y,radius,depth)] dug out of the sand
def dunes(x,y):return W.ss(-46,-58,y)*W.ss(-105,-78,y)*(1.1+4.2*W.samp("soft",x/61.,y/61.+.3)+1.2*W.samp("soft",x/17.,y/17.))
def set_focus(cx,cy,fx=.12,fy=.12,nx=520,ny=620,far=4200.,sand=None):
    X=axis(cx,fx,far,nx);Y=np.maximum(axis(cy,fy,far,ny),-14.);key=(nx,ny)
    if F.get("key")!=key or "SEA" not in D.objects:F["o"]=grid("SEA",X,Y,D.materials["M_Sea"],"02_Water");F["g"]=grid("SAND",axis(cx,.1,420.,360),axis(0,.1,420.,440),D.materials["M_Sand"],"01_Terrain");F["key"]=key
    F["xy"]=np.meshgrid(X.astype(np.float64),Y.astype(np.float64));sx,sy,sf=sand or (cx,min(cy,20.),max(fx,fy,.10));F["sxy"]=np.meshgrid(axis(sx,sf,420.,360),axis(sy,sf,420.,440));sand_update()
def sand_update():
    x,y=F["sxy"];z=W.bed(x,y)+.10*(W.samp("soft",x/21.,y/21.)-.5)*W.ss(3,-8,y)+.05*(W.samp("soft",x/6.,y/6.)-.5)*W.ss(2,-6,y)+dunes(x,y)
    for px,py,r,d in PIT:q=np.hypot(x-px,y-py)/r;z=z-d*np.exp(-q**2)+d*.28*np.exp(-((q-1.6)/.5)**2)
    g=F["g"].data;g.vertices.foreach_set("co",np.stack([x,y,z],-1).astype(np.float32).ravel());g.update()
def edge_sdf(x,y):
    c=1.6*np.sin(y/19.);w=6.4+5.2*W.ss(12,42,y)+.8*np.sin(y/13.+1)+4*W.ss(70,110,y);return np.maximum(np.abs(x-c)-w*.93,np.maximum(4.-y,y-104.))
def ground(x,y):
    "height of the sand at a point, the same surface the mesh has (without pits)"
    x=np.array([[float(x)]]);y=np.array([[float(y)]]);return float((W.bed(x,y)+.10*(W.samp("soft",x/21.,y/21.)-.5)*W.ss(3,-8,y)+.05*(W.samp("soft",x/6.,y/6.)-.5)*W.ss(2,-6,y)+dunes(x,y))[0,0])
def surf(x,y,t):
    "height of the water at a point"
    return float(W.sea(np.array([[float(x)]]),np.array([[float(y)]]),t)[0][0,0])
def sea_update(t,spray=True):
    x,y=F["xy"];z,s,e,b,zb,dy=W.sea(x,y,t);far=W.ss(1500,300,np.hypot(x,y-60));z=z*far;me=F["o"].data
    me.vertices.foreach_set("co",np.stack([x,y+dy,z],-1).astype(np.float32).ravel())
    put(me,"dep",np.maximum(z-zb,0));put(me,"solid",s*far);put(me,"life",1-(1-e)*far);put(me,"streak",W.rip_streaks(x,y,t));put(me,"hgt",z);put(me,"edge",edge_sdf(x,y));me.update()
    if spray:spray_update(t)
    D.objects["SPRAY"].hide_render=not spray
    for m in("M_Sea","M_Sand"):D.materials[m].node_tree.nodes["TIME"].outputs[0].default_value=t
def ctl(**k):
    "set the named controls in the sea and sand materials"
    for m in("M_Sea","M_Sand"):
        for a,v in k.items():
            q=D.materials[m].node_tree.nodes.get(a)
            if q:q.outputs[0].default_value=v
def light(d,e,c,tint=(1,1,1),haze=(.30,.56,.80),expo=.15):
    from mathutils import Vector
    o=D.objects["L_Sun"];o.rotation_euler=Vector(d).to_track_quat("Z","Y").to_euler();o.data.energy=e;o.data.color=c;S.world.node_tree.nodes["TINT"].outputs[0].default_value=(*tint,1);D.materials["M_Sea"].node_tree.nodes["HAZE"].inputs[0].default_value=(*haze,1);S.view_settings.exposure=expo
def spray_update(t):
    p,rad=W.spray(t);o=D.objects.get("SPRAY")
    if not o:
        o=D.objects.new("SPRAY",D.meshes.new("SPRAY"));D.collections["06_FX"].objects.link(o);m,n=mat("M_Spray")
        b=n.n("ShaderNodeBsdfPrincipled",{"Base Color":(.80,.80,.80,1),"Roughness":.35,"Emission Color":(.8,.9,1,1),"Emission Strength":.15});n.n("ShaderNodeOutputMaterial",(b.outputs[0],))
        g=D.node_groups.new("GN_Spray","GeometryNodeTree");g.interface.new_socket("Geometry",in_out="INPUT",socket_type="NodeSocketGeometry");g.interface.new_socket("Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry");q=NT(g)
        i=q.n("NodeGroupInput");ra=q.n("GeometryNodeInputNamedAttribute",{"Name":"rad"},data_type="FLOAT");mp=q.n("GeometryNodeMeshToPoints",{"Mesh":i.outputs[0],"Radius":ra.outputs[0]});sm=q.n("GeometryNodeSetMaterial",{"Geometry":mp.outputs[0],"Material":m});q.n("NodeGroupOutput",(sm.outputs[0],))
        o.modifiers.new("GN_Spray","NODES").node_group=g;o.visible_shadow=False
    me=o.data;me.clear_geometry();me.vertices.add(len(p));me.vertices.foreach_set("co",p.astype(np.float32).ravel());put(me,"rad",rad);me.update()
def camera(loc,look,lens=24,roll=0.):
    from mathutils import Vector
    r=D.objects["CAM_RIG_MASTER"];c=D.objects["CAM_Main"];r.location=loc;r.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat("-Z","Y").to_euler();r.rotation_euler.rotate_axis("Z",roll);c.location=(0,0,0);c.rotation_euler=(0,0,0);c.data.lens=lens;bpy.context.view_layer.update()
def build():
    build_sea_mat();build_sand_mat();build_world();build_sun();set_focus(0,40);sea_update(3.);print("sea built")

def comp(sat=1.22,con=.16):
    g=D.node_groups.get("COMP") or D.node_groups.new("COMP","CompositorNodeTree");g.nodes.clear();g.interface.clear();g.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor")
    L=g.links;a=g.nodes.new("CompositorNodeRLayers");gl=g.nodes.new("CompositorNodeGlare");o=g.nodes.new("NodeGroupOutput");hs=g.nodes.new("CompositorNodeHueSat")
    for k,v in(("Type","Fog Glow"),("Threshold",1.6),("Strength",.12),("Size",.5)):
        if k in gl.inputs:
            try:gl.inputs[k].default_value=v
            except Exception as e:print(k,e)
    hs.inputs["Saturation"].default_value=sat;cu=g.nodes.new("ShaderNodeVectorMath");cu.operation="MULTIPLY";cu.inputs[1].default_value=(1.02,1.0,.985)
    L.new(a.outputs["Image"],gl.inputs["Image"]);L.new(gl.outputs["Image"],hs.inputs["Image"]);L.new(hs.outputs["Image"],cu.inputs[0]);L.new(cu.outputs[0],o.inputs[0]);S.compositing_node_group=g;S.render.use_compositing=True
