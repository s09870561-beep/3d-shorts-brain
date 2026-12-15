import bpy,math,random,bmesh,numpy as np
from mathutils import Vector,Matrix
D=bpy.data; sc=bpy.context.scene; SX=-1400.0; H=34.0
col=lambda n:D.collections[n]
for n in ("TERRAIN","PYRAMID","SUN","DUMMY"):
    if n in D.objects: D.objects.remove(D.objects[n])
for o in [o for o in D.objects if o.name.startswith("scat_")]: D.objects.remove(o)
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(7)
WV=[(2*math.pi/l,a,rng.uniform(0,6.28),rng.uniform(0,6.28)) for l,a in zip(np.geomspace(28,700,16),np.geomspace(.22,7,16))]
def hgt(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float)
    h=sum(a*np.sin(k*(x*math.cos(t)+y*math.sin(t))+p+1.3*np.sin(k*.37*(y*math.cos(t)-x*math.sin(t)))) for k,a,t,p in WV)
    r=np.hypot(x,y); flat=sst(22,170,r)
    corr=.35+.65*sst(40,260,np.abs(y))
    h=np.minimum(h,9+.2*h)*flat*corr
    mtn=sst(520,1500,np.abs(y))+sst(1250,2300,x)+sst(-1900,-2600,x)
    rid=np.abs(np.sin(x/310+1.2*np.sin(y/420)))*.6+np.abs(np.sin(y/270+x/520))*.4
    h=h+np.clip(mtn,0,1.3)*(35+95*rid)
    # sniper plateau with a broken cliff edge
    e=SX+7+2.2*np.sin(y/5.3)+1.1*np.sin(y/1.9)+(np.abs(y)**1.5)/60
    pl=1-sst(0,9,x-e); pl=pl*(1-.0*x)
    loc=np.hypot(x-SX,y)
    top=H+(.35*np.sin(x/3.1+y/4)+.25*np.sin(y/2.3))*sst(6,22,loc)+sst(25,140,loc)*6*np.sin(x/60+y/45)
    return h*(1-pl)+top*pl
def axis(c,spec):
    pts={0.0}
    out=[0.0]; s=0.0
    for L,st in spec:
        n=int(L/st); out+= [s+st*(i+1) for i in range(n)]; s=out[-1]
    return np.array(out)
half=axis(0,[(14,.7),(40,2),(150,6),(600,24),(2600,80)])
ys=np.concatenate([-half[::-1][:-1],half])
a=axis(0,[(16,.7),(40,2.5),(160,8),(500,24)]); 
xs=np.unique(np.round(np.concatenate([SX+a[a<700],SX-a[a<700],[SX-900,SX-1200,SX-1600],-a[a<700],a[a<700],np.arange(760,3600,70)]),2))
xs=np.sort(xs); xs=xs[np.concatenate([[True],np.diff(xs)>.3])]
X,Y=np.meshgrid(xs,ys,indexing="ij"); Z=hgt(X,Y)
nx,ny=X.shape; V=np.stack([X,Y,Z],-1).reshape(-1,3)
i=np.arange(nx-1)[:,None]*ny+np.arange(ny-1)[None]; F=np.stack([i,i+ny,i+ny+1,i+1],-1).reshape(-1,4)
me=D.meshes.new("Terrain"); me.vertices.add(len(V)); me.vertices.foreach_set("co",V.ravel())
me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,4)); me.update(calc_edges=True)
me.polygons.foreach_set("use_smooth",np.ones(len(F),bool)); ter=D.objects.new("TERRAIN",me); col("01_Terrain").objects.link(ter)
print("terrain",len(F))
# ---- haze group
def haze(nt,shader_out,out_node,k=2600,mx=.8):
    N=nt.nodes; cd=N.new("ShaderNodeCameraData"); m=N.new("ShaderNodeMath"); m.operation="DIVIDE"; m.inputs[1].default_value=-k
    e=N.new("ShaderNodeMath"); e.operation="EXPONENT"; s=N.new("ShaderNodeMath"); s.operation="SUBTRACT"; s.inputs[0].default_value=1
    q=N.new("ShaderNodeMath"); q.operation="MULTIPLY"; q.inputs[1].default_value=mx
    em=N.new("ShaderNodeEmission"); em.inputs[0].default_value=(.62,.70,.80,1); em.inputs[1].default_value=.85; mix=N.new("ShaderNodeMixShader")
    L=nt.links.new; L(cd.outputs["View Distance"],m.inputs[0]); L(m.outputs[0],e.inputs[0]); L(e.outputs[0],s.inputs[1]); L(s.outputs[0],q.inputs[0]); L(q.outputs[0],mix.inputs[0]); L(shader_out,mix.inputs[1]); L(em.outputs[0],mix.inputs[2]); L(mix.outputs[0],out_node.inputs[0])
# ---- sand material
src=next(m for m in D.materials if m.name.startswith("sandy_gravel_02"))
im={k:next(n.image for n in src.node_tree.nodes if n.type=="TEX_IMAGE" and k in n.image.name.lower()) for k in ("diff","nor","rough")}
mt=D.materials.get("M_Sand") or D.materials.new("M_Sand"); mt.use_nodes=True; nt=mt.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N("ShaderNodeOutputMaterial"); b=N("ShaderNodeBsdfPrincipled"); tc=N("ShaderNodeTexCoord")
def tex(img,s,nc=False):
    mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(s,)*3; t=N("ShaderNodeTexImage"); t.image=img
    if nc: img.colorspace_settings.name="Non-Color"
    L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],t.inputs[0]); return t
def mixc(a,bb,f,blend="MIX"):
    m=N("ShaderNodeMix"); m.data_type="RGBA"; m.blend_type=blend
    cs=[s for s in m.inputs if s.type=="RGBA"]; fs=m.inputs[0]
    for sck,v in ((cs[0],a),(cs[1],bb),(fs,f)):
        if hasattr(v,"links"): L(v,sck)
        else: sck.default_value=v
    return next(s for s in m.outputs if s.type=="RGBA")
t1=tex(im["diff"],1/2.53); t2=tex(im["diff"],1/19.0)
ns=N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value=.018; ns.inputs["Detail"].default_value=4; L(tc.outputs["Object"],ns.inputs["Vector"])
rp=N("ShaderNodeValToRGB"); rp.color_ramp.elements[0].position=.32; rp.color_ramp.elements[0].color=(.50,.29,.15,1); rp.color_ramp.elements[1].position=.68; rp.color_ramp.elements[1].color=(.74,.54,.35,1); L(ns.outputs[0],rp.inputs[0])
g1=mixc(t1.outputs[0],t2.outputs[0],.4)
hs=N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=.55; hs.inputs["Value"].default_value=2.6; L(g1,hs.inputs["Color"])
c=mixc(rp.outputs[0],hs.outputs[0],.75,"MULTIPLY"); 
wv=N("ShaderNodeTexWave"); wv.inputs["Scale"].default_value=.16; wv.inputs["Distortion"].default_value=7; wv.inputs["Detail"].default_value=2; wv.inputs["Detail Scale"].default_value=.6; L(tc.outputs["Object"],wv.inputs["Vector"])
L(c,b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.92; b.inputs["Specular IOR Level"].default_value=.15
nm=N("ShaderNodeNormalMap"); nm.space="TANGENT"
bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.55; bp.inputs["Distance"].default_value=.05; L(t1.outputs[0],bp.inputs["Height"])
bp2=N("ShaderNodeBump"); bp2.inputs["Strength"].default_value=.35; bp2.inputs["Distance"].default_value=.35; L(wv.outputs[1],bp2.inputs["Height"]); L(bp.outputs[0],bp2.inputs["Normal"]); L(bp2.outputs[0],b.inputs["Normal"])
haze(nt,b.outputs[0],out); me.materials.append(mt)
# ---- pyramid: stepped courses, real size
def pyramid():
    bm=bmesh.new(); n=46; base=230.3/2; ht=138.5; st=ht/n
    for k in range(n):
        r=base*(1-k/n); 
        bmesh.ops.create_cube(bm,size=1,matrix=Matrix.Translation((0,0,st*(k+.5)))@Matrix.Diagonal((2*r,2*r,st,1)))
    m=D.meshes.new("Pyramid"); bm.to_mesh(m); o=D.objects.new("PYRAMID",m); col("01_Terrain").objects.link(o); return o
p=pyramid(); p.location=(900,0,-150); p.rotation_euler=(0,0,math.radians(33))
mp=D.materials.get("M_Pyramid") or D.materials.new("M_Pyramid"); mp.use_nodes=True; nt=mp.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N("ShaderNodeOutputMaterial"); b=N("ShaderNodeBsdfPrincipled"); tc=N("ShaderNodeTexCoord"); n1=N("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value=.12; n1.inputs["Detail"].default_value=5; L(tc.outputs["Object"],n1.inputs["Vector"])
r=N("ShaderNodeValToRGB"); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=(.36,.24,.13,1); r.color_ramp.elements[1].position=.7; r.color_ramp.elements[1].color=(.66,.49,.29,1); L(n1.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs["Base Color"]); b.inputs["Roughness"].default_value=.9
haze(nt,b.outputs[0],out,3600,.7); p.data.materials.append(mp)
# ---- scatter sources, decimated and centred
srcs=[]
for nme,ratio in (("namaqualand_boulder_03_LOD0",.05),("namaqualand_boulder_05_LOD0",.02),("wild_rooibos_bush_a",None),("wild_rooibos_bush_b",None),("wild_rooibos_bush_c",None)):
    o=D.objects.get(nme)
    if not o: continue
    if ratio and "dec" not in o:
        md=o.modifiers.new("d","DECIMATE"); md.ratio=ratio; dg=bpy.context.evaluated_depsgraph_get(); m2=D.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=m2; o["dec"]=1
    if "cen" not in o:
        co=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get("co",co); co=co.reshape(-1,3)
        co-= [(co[:,0].min()+co[:,0].max())/2,(co[:,1].min()+co[:,1].max())/2,co[:,2].min()]; o.data.vertices.foreach_set("co",co.ravel()); o.data.update(); o["cen"]=1
    for c in list(o.users_collection): c.objects.unlink(o)
    o.use_fake_user=True; srcs.append(o)
for m in D.materials:
    if m.name.startswith("wild_rooibos"):
        for n in m.node_tree.nodes:
            if n.type=="BSDF_PRINCIPLED": n.inputs["Roughness"].default_value=.85
random.seed(11); cnt=0
def put(s,x,y,sc_,sink=.12):
    global cnt
    o=D.objects.new(f"scat_{cnt:04d}",s.data); cnt+=1; col("01_Terrain").objects.link(o); z=float(hgt(x,y)); hh=s.dimensions.z*sc_
    o.location=(x,y,z-hh*sink); o.rotation_euler=(random.uniform(-.1,.1),random.uniform(-.1,.1),random.uniform(0,6.28)); o.scale=(sc_,)*3
B=srcs[:2]; S=srcs[2:]
def clearp(x,y):  # keep flight line, walker, sniper, cameras clear
    if abs(y)<1.3 and -120<x<40: return False
    if math.hypot(x,y)<3.6: return False
    if abs(x)<1.2 and -3<y<6: return False
    if SX-4.5<x<SX+3 and abs(y)<3.3: return False
    if SX<x<SX+90 and abs(y)<2.6 : return False
    return True
for cx,R,n in ((0,38,170),(SX-4,26,110),(-30,45,120)):
    k=0
    while k<n:
        rr=R*math.sqrt(random.random()); t=random.random()*6.28; x=cx+rr*math.cos(t); y=rr*math.sin(t)
        if not clearp(x,y): continue
        if cx==SX-4 and x>SX+6: continue
        k+=1
        if random.random()<.5: put(random.choice(B),x,y,random.choice((.12,.18,.25,.3,.5)) if random.random()<.9 else random.uniform(.7,1.1),.2)
        else: put(random.choice(S),x,y,random.uniform(.7,1.6),.03)
for k in range(260):
    x=random.uniform(SX+40,-60); y=random.gauss(0,60)
    if abs(y)<6: continue
    put(random.choice(B+S),x,y,random.uniform(1,3.2),.15)
for k in range(26): put(B[0],SX+9+random.uniform(0,7),random.uniform(-22,22),random.uniform(.6,1.8),.4)
print("scatter",cnt,[len(s.data.polygons) for s in srcs])
# ---- sun + sky + space world
li=D.lights.new("SUN","SUN"); li.energy=4.2; li.angle=.012; li.color=(1,.93,.82); so=D.objects.new("SUN",li); col("07_Camera_Light").objects.link(so)
so.rotation_euler=Vector((-.45,.62,-.66)).to_track_quat('-Z','Y').to_euler()
w=sc.world; w.use_nodes=True; nt=w.node_tree; env=next(n for n in nt.nodes if n.type=="TEX_ENVIRONMENT"); img=env.image
nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N("ShaderNodeOutputWorld"); tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); mp.name="SKYMAP"; mp.inputs["Rotation"].default_value=(0,0,math.radians(120)); env=N("ShaderNodeTexEnvironment"); env.image=img
L(tc.outputs["Generated"],mp.inputs[0]); L(mp.outputs[0],env.inputs[0])
cl=N("ShaderNodeVectorMath"); cl.operation="MINIMUM"; cl.inputs[1].default_value=(6,6,6); L(env.outputs[0],cl.inputs[0])
hs=N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=1.15; L(cl.outputs[0],hs.inputs["Color"])
bg=N("ShaderNodeBackground"); bg.inputs[1].default_value=.75; L(hs.outputs[0],bg.inputs[0])
vo=N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=170; L(tc.outputs["Generated"],vo.inputs["Vector"])
lt=N("ShaderNodeMath"); lt.operation="LESS_THAN"; lt.inputs[1].default_value=.075; L(vo.outputs["Distance"],lt.inputs[0])
sp=N("ShaderNodeSeparateColor"); L(vo.outputs["Color"],sp.inputs[0]); pw=N("ShaderNodeMath"); pw.operation="POWER"; pw.inputs[1].default_value=6; L(sp.outputs[0],pw.inputs[0])
mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; L(lt.outputs[0],mu.inputs[0]); L(pw.outputs[0],mu.inputs[1])
bs=N("ShaderNodeBackground"); bs.inputs[0].default_value=(.9,.95,1,1); L(mu.outputs[0],bs.inputs[1])
mx=N("ShaderNodeMixShader"); mx.name="SPACE"; mx.inputs[0].default_value=0; L(bg.outputs[0],mx.inputs[1]); L(bs.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0])
for a,v in (("sun_threshold",1e6),):
    try: setattr(w,a,v)
    except Exception as e: print(e)
# ---- Earth set
ea=D.objects["Sketchfab_model.002"] if "Sketchfab_model.002" in D.objects else D.objects["EARTH_ROOT"]; ea.name="EARTH_ROOT"; ea.location=(0,0,3000)
for o in [ea]+list(ea.children_recursive):
    for c in list(o.users_collection): c.objects.unlink(o)
    col("04_Props").objects.link(o)
    if o.type=="MESH":
        for p_ in o.data.polygons: p_.use_smooth=True
        s=o.modifiers.new("ss","SUBSURF") if not o.modifiers else o.modifiers[0]; s.levels=1; s.render_levels=2
# ---- render
r=sc.render
for e in ("BLENDER_EEVEE_NEXT","BLENDER_EEVEE"):
    try: r.engine=e; break
    except TypeError: pass
r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100; r.fps=30; sc.frame_start,sc.frame_end=1,1185
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.view_settings.exposure=.15
r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.image_settings.color_management="FOLLOW_SCENE"
bpy.ops.wm.save_mainfile()
