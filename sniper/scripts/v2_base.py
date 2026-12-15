# sniper reel v2 look base: run on sniper_v1_backup.blend -> sniper_v2_base.blend
import bpy,math,random,bmesh,numpy as np
from mathutils import Vector as V,Matrix,Quaternion
D=bpy.data; sc=bpy.context.scene; SX=-1400.0; H=34.0; TX=r"D:\3d shorts\assets\polyhaven\sniper_v2"+"\\"
col=lambda n:D.collections[n]
# ---------- strip v1 animation / fx
for o in list(col("05_FX").objects)+list(col("06_Graphics").objects): D.objects.remove(o)
for a in list(D.actions): D.actions.remove(a)
for o in D.objects: o.hide_render=False; o.hide_viewport=False
ca=D.objects["Camera"]; rig=D.objects["CAM_RIG_MASTER"]; sun=D.objects["SUN"]
D.objects["EARTH_ROOT"].location=(0,0,-9000); D.objects["PYRAMID"].location=(900,0,-400)
# ---------- sky: find the sun in the HDRI, turn it to azimuth 125 (behind the sniper, off to the left of the flight)
img=D.images.load(TX+"qwantani_late_afternoon_puresky_4k.hdr",check_existing=True); w,h=img.size
px=np.empty(w*h*4,np.float32); img.pixels.foreach_get(px); px=px.reshape(h,w,4)[:,:,:3]; lum=px.sum(2)
iy,ix=np.unravel_index(lum.argmax(),lum.shape); azi=-((ix+.5)/w-.5)*2*math.pi; el=((iy+.5)/h-.5)*math.pi
AZ=math.radians(125); SD=V((math.cos(AZ)*math.cos(el),math.sin(AZ)*math.cos(el),math.sin(el))); sc["sundir"]=SD[:]
print("SUN el",math.degrees(el),"img az",math.degrees(azi),"peak",lum.max())
hb=np.minimum(px[int(h*.502):int(h*.53)],4).mean(0)        # horizon band, w x 3
roll=lambda a:hb[[int((.5-(azi+math.radians(a)+math.radians(k))/(2*math.pi))%1*w)%w for k in range(-25,26)]].mean(0)
HS,HA=roll(0),roll(180); print("horizon sun side",HS,"anti",HA)
tm=lambda c:[float(x)*1.45/(1+.95*float(np.dot(c,(.2126,.7152,.0722)))) for x in c]
sun.rotation_mode="QUATERNION"; sun.rotation_quaternion=(-SD).to_track_quat('-Z','Y'); sun.data.energy=6.2; sun.data.color=(1,.81,.58); sun.data.angle=.010
W=sc.world; nt=W.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N("ShaderNodeOutputWorld"); tc=N("ShaderNodeTexCoord"); mp=N("ShaderNodeMapping"); mp.inputs["Rotation"].default_value=(0,0,azi-AZ); env=N("ShaderNodeTexEnvironment"); env.image=img
L(tc.outputs["Generated"],mp.inputs[0]); L(mp.outputs[0],env.inputs[0]); cl=N("ShaderNodeVectorMath"); cl.operation="MINIMUM"; cl.inputs[1].default_value=(5,4.4,3.6); L(env.outputs[0],cl.inputs[0])
sp=N("ShaderNodeSeparateXYZ"); L(tc.outputs["Generated"],sp.inputs[0]); mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=-.05; mr.inputs[2].default_value=0; L(sp.outputs[2],mr.inputs[0])
mx=N("ShaderNodeMix"); mx.data_type="RGBA"; cs=[i for i in mx.inputs if i.type=="RGBA"]; cs[0].default_value=(.42,.27,.15,1); L(mr.outputs[0],mx.inputs[0]); L(cl.outputs[0],cs[1]); mo=next(o for o in mx.outputs if o.type=="RGBA")
def vm(op,a,b):
    m=N("ShaderNodeVectorMath"); m.operation=op
    for i,v in enumerate((a,b)):
        if hasattr(v,"links"): L(v,m.inputs[i])
        else: m.inputs[i].default_value=v
    return m.outputs[0]
h1=N("ShaderNodeHueSaturation"); h1.inputs["Saturation"].default_value=1.45; L(mo,h1.inputs["Color"]); bwv=N("ShaderNodeRGBToBW"); L(mo,bwv.inputs[0]); den=vm("ADD",vm("MULTIPLY",bwv.outputs[0],(.95,)*3),(1,)*3); cam=vm("DIVIDE",vm("MULTIPLY",h1.outputs[0],(1.45,)*3),den); zr=N("ShaderNodeValToRGB"); zr.color_ramp.interpolation="EASE"; zr.color_ramp.elements[0].position=.0; zr.color_ramp.elements[0].color=(.93,.98,1.06,1); zr.color_ramp.elements[1].position=.34; zr.color_ramp.elements[1].color=(.34,.60,1.0,1); L(sp.outputs[2],zr.inputs[0]); cam=vm("MULTIPLY",cam,zr.outputs[0]); cam=vm("MULTIPLY",cam,(1.18,)*3)
dn=N("ShaderNodeVectorMath"); dn.operation="DOT_PRODUCT"; dn.inputs[1].default_value=SD[:]; L(tc.outputs["Generated"],dn.inputs[0])
for pw_,cg in ((60,(1.0,.62,.30)),(9,(.10,.055,.02))):
    q=N("ShaderNodeMath"); q.operation="POWER"; q.inputs[1].default_value=pw_; mxz=N("ShaderNodeMath"); mxz.operation="MAXIMUM"; mxz.inputs[1].default_value=0; L(dn.outputs["Value"],mxz.inputs[0]); L(mxz.outputs[0],q.inputs[0]); cam=vm("ADD",cam,vm("MULTIPLY",q.outputs[0],cg))  # visible sky: compressed so the sun side keeps colour
lp=N("ShaderNodeLightPath"); mz=N("ShaderNodeMix"); mz.data_type="RGBA"; cz=[i for i in mz.inputs if i.type=="RGBA"]; L(lp.outputs["Is Camera Ray"],mz.inputs[0]); L(mo,cz[0]); L(cam,cz[1]); mo=next(o for o in mz.outputs if o.type=="RGBA"); ms=N("ShaderNodeMapRange"); ms.inputs[3].default_value=.50; ms.inputs[4].default_value=1.0; L(lp.outputs["Is Camera Ray"],ms.inputs[0])
bg=N("ShaderNodeBackground"); L(mo,bg.inputs[0]); L(ms.outputs[0],bg.inputs[1])
vo=N("ShaderNodeTexVoronoi"); vo.inputs["Scale"].default_value=170; L(tc.outputs["Generated"],vo.inputs["Vector"]); lt=N("ShaderNodeMath"); lt.operation="LESS_THAN"; lt.inputs[1].default_value=.075; L(vo.outputs["Distance"],lt.inputs[0])
bs=N("ShaderNodeBackground"); L(lt.outputs[0],bs.inputs[1]); sm_=N("ShaderNodeMixShader"); sm_.name="SPACE"; sm_.inputs[0].default_value=0; L(bg.outputs[0],sm_.inputs[1]); L(bs.outputs[0],sm_.inputs[2]); L(sm_.outputs[0],out.inputs[0])
W.sun_threshold=1e6
# ---------- shared aerial haze: warm toward the sun, cool away from it
g=D.node_groups.get("NG_Haze")
if g: D.node_groups.remove(g)
g=D.node_groups.new("NG_Haze","ShaderNodeTree"); g.interface.new_socket("Shader",in_out="INPUT",socket_type="NodeSocketShader"); g.interface.new_socket("Shader",in_out="OUTPUT",socket_type="NodeSocketShader")
N=g.nodes.new; L=g.links.new; gi=N("NodeGroupInput"); go=N("NodeGroupOutput"); cd=N("ShaderNodeCameraData")
def M(op,a,b=None):
    m=N("ShaderNodeMath"); m.operation=op
    for i,v in enumerate((a,b)):
        if v is None: continue
        if hasattr(v,"links"): L(v,m.inputs[i])
        else: m.inputs[i].default_value=v
    return m.outputs[0]
f=M("MULTIPLY",M("SUBTRACT",1.0,M("EXPONENT",M("DIVIDE",cd.outputs["View Distance"],-4200.0))),.92)
ge=N("ShaderNodeNewGeometry"); dt=N("ShaderNodeVectorMath"); dt.operation="DOT_PRODUCT"; dt.inputs[1].default_value=(-V((SD.x,SD.y,0)).normalized())[:]; L(ge.outputs["Incoming"],dt.inputs[0])
t=N("ShaderNodeMapRange"); t.inputs[1].default_value=-.2; t.inputs[2].default_value=1; t.interpolation_type="SMOOTHSTEP"; L(dt.outputs["Value"],t.inputs[0])
mc=N("ShaderNodeMix"); mc.data_type="RGBA"; cs=[i for i in mc.inputs if i.type=="RGBA"]; cs[0].default_value=(*[a*b for a,b in zip(tm(HA),(.80,.96,1.20))],1); cs[1].default_value=(*tm(HS),1); L(t.outputs[0],mc.inputs[0])
em=N("ShaderNodeEmission"); L(next(o for o in mc.outputs if o.type=="RGBA"),em.inputs[0]); mi=N("ShaderNodeMixShader"); L(f,mi.inputs[0]); L(gi.outputs[0],mi.inputs[1]); L(em.outputs[0],mi.inputs[2]); L(mi.outputs[0],go.inputs[0])
def haze(nt,src,out):
    n=nt.nodes.new("ShaderNodeGroup"); n.node_tree=g; nt.links.new(src,n.inputs[0]); nt.links.new(n.outputs[0],out.inputs[0])
# ---------- sand
mt=D.materials["M_Sand"]; nt=mt.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N("ShaderNodeOutputMaterial"); b=N("ShaderNodeBsdfPrincipled"); ge=N("ShaderNodeNewGeometry")
def tx(name,size,rot=0,nc=True):
    i=D.images.load(TX+name,check_existing=True); i.colorspace_settings.name="Non-Color" if nc else "sRGB"
    m=N("ShaderNodeMapping"); m.inputs["Scale"].default_value=(1/size,)*3; m.inputs["Rotation"].default_value=(0,0,rot); t=N("ShaderNodeTexImage"); t.image=i; t.interpolation="Cubic"; L(ge.outputs["Position"],m.inputs[0]); L(m.outputs[0],t.inputs[0]); return t.outputs[0]
def mix(a,bb,f,bl="MIX",ty="RGBA"):
    m=N("ShaderNodeMix"); m.data_type=ty; m.blend_type=bl if ty=="RGBA" else "MIX"; cs=[s for s in m.inputs if s.type==("RGBA" if ty=="RGBA" else "VALUE")]; cs=cs if ty=="RGBA" else cs[1:]
    for s_,v in ((cs[0],a),(cs[1],bb),(m.inputs[0],f)):
        if hasattr(v,"links"): L(v,s_)
        else: s_.default_value=v
    return next(s for s in m.outputs if s.type==("RGBA" if ty=="RGBA" else "VALUE"))
def noise(scale,det=3,lo=.35,hi=.65):
    n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=scale; n.inputs["Detail"].default_value=det; L(ge.outputs["Position"],n.inputs["Vector"]); r=N("ShaderNodeMapRange"); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; L(n.outputs[0],r.inputs[0]); return r.outputs[0]
nA,nB,nC=noise(.9),noise(.06,4),noise(.011,4)
dif=mix(tx("gravelly_sand_diff_2k.jpg",2.5,0,False),tx("gravelly_sand_diff_2k.jpg",3.7,1.1,False),nA)
dif=mix(dif,tx("gravelly_sand_diff_2k.jpg",23,.6,False),.35)
hs=N("ShaderNodeHueSaturation"); hs.inputs["Saturation"].default_value=.72; hs.inputs["Value"].default_value=1.55; L(dif,hs.inputs["Color"])
tint=mix((.80,.70,.52,1),(1.0,.93,.76,1),nB); tint=mix(tint,(.74,.56,.40,1),mix(0.0,nC,.45,ty="FLOAT")); c=mix(hs.outputs[0],tint,1.0,"MULTIPLY"); sxyz=N("ShaderNodeSeparateXYZ"); L(ge.outputs["Normal"],sxyz.inputs[0]); sl=N("ShaderNodeMapRange"); sl.inputs[1].default_value=.985; sl.inputs[2].default_value=.90; L(sxyz.outputs[2],sl.inputs[0]); rk=mix((.20,.125,.08,1),(.40,.27,.17,1),noise(.035,5,.38,.62)); c=mix(c,rk,sl.outputs[0]); L(c,b.inputs["Base Color"])
b.inputs["Roughness"].default_value=.93; b.inputs["Specular IOR Level"].default_value=.2
hgt_=mix(tx("gravelly_sand_disp_2k.jpg",2.5),tx("gravelly_sand_disp_2k.jpg",3.7,1.1),nA)
b1=N("ShaderNodeBump"); b1.inputs["Strength"].default_value=.8; b1.inputs["Distance"].default_value=.035; L(hgt_,b1.inputs["Height"])
b2=N("ShaderNodeBump"); b2.inputs["Strength"].default_value=.55; b2.inputs["Distance"].default_value=.9; cdn=N("ShaderNodeCameraData"); fd=N("ShaderNodeMapRange"); fd.inputs[1].default_value=4; fd.inputs[2].default_value=14; fd.inputs[4].default_value=.55; L(cdn.outputs["View Distance"],fd.inputs[0]); L(fd.outputs[0],b2.inputs["Strength"]); L(tx("sand_03_disp_2k.jpg",17,.4),b2.inputs["Height"]); L(b1.outputs[0],b2.inputs["Normal"]); L(b2.outputs[0],b.inputs["Normal"])
haze(nt,b.outputs[0],out)
# boulders / pyramid get the same air; bushes get dry colour and light passing through
for m in D.materials:
    if not m.node_tree: continue
    if m.name.startswith(("namaqualand","M_Pyramid","wild_rooibos")):
        n2=m.node_tree; o_=next(n for n in n2.nodes if n.type=="OUTPUT_MATERIAL"); pb=next((n for n in n2.nodes if n.type=="BSDF_PRINCIPLED"),None)
        if not pb: continue
        if m.name.startswith("wild"):
            lk=pb.inputs["Base Color"].links
            if lk:
                s_=lk[0].from_socket; h2=n2.nodes.new("ShaderNodeHueSaturation"); h2.inputs["Saturation"].default_value=.85; h2.inputs["Value"].default_value=2.6; n2.links.new(s_,h2.inputs["Color"]); n2.links.new(h2.outputs[0],pb.inputs["Base Color"])
        for n in [n for n in n2.nodes if n.type in("EMISSION","CAMERA")]: n2.nodes.remove(n)
        haze(n2,pb.outputs[0],o_)
for n in ("wild_rooibos_bush_d","wild_rooibos_bush_e"):   # stray asset sources parked at the origin
    if n in D.objects: D.objects.remove(D.objects[n])
for o in [o for o in D.objects if o.name.startswith("scat_") and ((-29<o.location.x<-.2 and abs(o.location.y)<2.3) or (math.hypot(o.location.x,o.location.y)<4.5))]: D.objects.remove(o)
# ---------- hero ground patch: real wind ripples + pebbles (terrain is flat z=0 within 22 m of the target)
for n in ("PATCH","PEBBLES"):
    if n in D.objects: D.objects.remove(D.objects[n])
st=.05; xs=np.arange(-21,13,st); ys=np.arange(-9,11,st); X,Y=np.meshgrid(xs,ys,indexing="ij")
sn=np.sin; warp=.55*sn(X*.83+1.1*sn(Y*.47))+.30*sn(X*1.9-Y*.9+2)+.16*sn(X*3.7+Y*2.2+1.3*sn(Y*1.7))
ph=2*math.pi*(Y+.18*X+warp*.42)/.30; rp=(.5+.5*sn(ph+.55*sn(ph)))**1.25
amp=.5+.5*sn(X*.52+1.7*sn(Y*.39+.6)); amp=np.clip(amp*1.35-.12,0,1)*.017
edge=np.clip(np.minimum.reduce([X+21,13-X,Y+9,11-Y])/2.5,0,1); swell=.018*sn(X*1.1+.7)*sn(Y*.9+1.9)
Z=(rp*amp+swell+.022)*edge-.012*(1-edge); nx,ny=X.shape
def grid(name,X,Y,Z,mat):
    nx,ny=X.shape; P=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(nx-1)[:,None]*ny+np.arange(ny-1)[None]; F=np.stack([i,i+ny,i+ny+1,i+1],-1).reshape(-1,4)
    me=D.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set("co",P.ravel()); me.loops.add(F.size); me.loops.foreach_set("vertex_index",F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start",np.arange(0,F.size,4,dtype=np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth",np.ones(len(F),bool))
    o=D.objects.new(name,me); col("01_Terrain").objects.link(o); me.materials.append(mat); return o
grid("PATCH",X,Y,Z,mt); gz=lambda x,y:float(Z[min(nx-1,max(0,int((x+21)/st))),min(ny-1,max(0,int((y+9)/st)))])
srcs=[o for o in D.objects if o.name.startswith("namaqualand_boulder")]; print("pebble src",[o.name for o in srcs])
parts=[]
for s in srcs[:2]:
    md=s.modifiers.new("d","DECIMATE"); md.ratio=min(1,110/len(s.data.polygons)); tmp=s.copy(); 
    if not s.users_collection: sc.collection.objects.link(s)
    dg=bpy.context.evaluated_depsgraph_get(); me=D.meshes.new_from_object(s.evaluated_get(dg)); s.modifiers.remove(md); D.objects.remove(tmp); 
    if sc.collection.objects.get(s.name): sc.collection.objects.unlink(s)
    k=max(v.co.length for v in me.vertices); parts.append((me,1/k))
random.seed(21); bm=bmesh.new()
for i in range(950):
    x=random.uniform(-20,12); y=random.gauss(0,2.6) if i%2 else random.uniform(-8,10)
    if math.hypot(x,y)<.28 or abs(y)>8.5: continue
    me,k=parts[i%len(parts)]; s=random.uniform(.008,.026) if random.random()<.88 else random.uniform(.03,.085); s=min(s,.016) if (-2.2<x<2.9 and -2.2<y<3.2) else s; n0=len(bm.verts); bm.from_mesh(me); bm.verts.ensure_lookup_table()
    M_=Matrix.Translation((x,y,gz(x,y)-s*.18))@Matrix.Rotation(random.random()*6.28,4,'Z')@Matrix.Rotation(random.uniform(-.5,.5),4,'X')@Matrix.Diagonal((s*k,s*k*random.uniform(.7,1.1),s*k*random.uniform(.6,1),1)); bmesh.ops.transform(bm,matrix=M_,verts=bm.verts[n0:])
me=D.meshes.new("PEBBLES"); 
pm=D.materials.new("M_Pebble"); pm.use_nodes=True; pn=pm.node_tree; pb_=next(n for n in pn.nodes if n.type=="BSDF_PRINCIPLED"); pb_.inputs["Roughness"].default_value=.85; pg=pn.nodes.new("ShaderNodeNewGeometry"); p1=pn.nodes.new("ShaderNodeTexNoise"); p1.inputs["Scale"].default_value=3.1; p1.inputs["Detail"].default_value=1; p2=pn.nodes.new("ShaderNodeTexNoise"); p2.inputs["Scale"].default_value=190; p2.inputs["Detail"].default_value=4
for q_ in (p1,p2): pn.links.new(pg.outputs["Position"],q_.inputs["Vector"])
pa=pn.nodes.new("ShaderNodeMath"); pa.operation="MULTIPLY_ADD"; pa.inputs[1].default_value=.35; pn.links.new(p2.outputs[0],pa.inputs[0]); pn.links.new(p1.outputs[0],pa.inputs[2]); pr_=pn.nodes.new("ShaderNodeValToRGB"); pr_.color_ramp.elements[0].position=.45; pr_.color_ramp.elements[0].color=(.17,.11,.07,1); pr_.color_ramp.elements[1].position=.85; pr_.color_ramp.elements[1].color=(.52,.39,.27,1); pn.links.new(pa.outputs[0],pr_.inputs[0]); pn.links.new(pr_.outputs[0],pb_.inputs["Base Color"]); pbm=pn.nodes.new("ShaderNodeBump"); pbm.inputs["Strength"].default_value=.4; pbm.inputs["Distance"].default_value=.002; pn.links.new(p2.outputs[0],pbm.inputs["Height"]); pn.links.new(pbm.outputs[0],pb_.inputs["Normal"]); me.materials.append(pm)
bm.to_mesh(me); bm.free(); [setattr(p,"material_index",0) for p in me.polygons]; pe=D.objects.new("PEBBLES",me); col("01_Terrain").objects.link(pe); print("pebble faces",len(me.polygons))
# ---------- bullet: secant ogive, boat tail, aluminium tip, 8 right-hand rifling grooves
for m in ("M_Copper2","M_Tip","M_Lead"):
    if m in D.materials: D.materials.remove(D.materials[m])
SEG=160; R=.00648; pr=[(-.0335,0),(-.0335,.0047),(-.0331,.0052),(-.0322,.0054),(-.0235,.00640)]+[(x,R) for x in np.linspace(-.0230,-.0025,44)]
xt=.0262; og=lambda x:R*(1-((x+.0025)/.0385)**1.95)**.98
pr+=[(x,og(x)) for x in np.linspace(-.0015,xt,40)]; rt=og(xt); pr+=[(xt+.00005,rt*.93),(xt+.0004,rt*.93),(xt+.0005,rt*.985)]+[(x,og(x)*.99) for x in np.linspace(xt+.0012,.0346,16)]+[(.0351,.00030),(.0353,0)]
bm=bmesh.new(); rings=[]; tw=2*math.pi/.381*1.6
for x,r in pr:
    if r<1e-7: rings.append([bm.verts.new((x,0,0))]); continue
    e=min(1,max(0,(x+.0226)/.0012))*min(1,max(0,(-.0030-x)/.0025)); ring=[]
    for i in range(SEG):
        a0=2*math.pi*i/SEG; a=a0+x*tw; p=(a0*8/(2*math.pi))%1; d=min(1,max(0,(.22-abs(p-.5))/.055)); rr=r-.00042*e*d; ring.append(bm.verts.new((x,rr*math.cos(a),rr*math.sin(a))))
    rings.append(ring)
tipx=xt+.0003
for (xa,_),(xb,_),A,B in zip(pr,pr[1:],rings,rings[1:]):
    for i in range(SEG):
        j=(i+1)%SEG; f=bm.faces.new((A[0],B[j],B[i]) if len(A)==1 else (A[i],A[j],B[0]) if len(B)==1 else (A[i],A[j],B[j],B[i])); f.smooth=True; f.material_index=1 if xb>tipx else (2 if xb<-.0334 else 0)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
for e in bm.edges:
    if len(e.link_faces)==2 and e.calc_face_angle(0)>math.radians(38): e.smooth=False
me=D.meshes.new("BULLET"); bm.to_mesh(me); bm.free(); bu=D.objects.new("BULLET",me); col("05_FX").objects.link(bu); bu.rotation_mode="QUATERNION"
def metal(name,c0,c1,r0,r1,soot):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Metallic"].default_value=1
    tc=N("ShaderNodeTexCoord")
    def ns(s3,sc_,det,lo,hi):
        mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=s3; n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=sc_; n.inputs["Detail"].default_value=det; L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],n.inputs["Vector"]); r=N("ShaderNodeMapRange"); r.inputs[1].default_value=lo; r.inputs[2].default_value=hi; L(n.outputs[0],r.inputs[0]); return r.outputs[0]
    big=ns((1,1,1),160,4,.35,.68); fine=ns((90,2600,2600),1,3,.42,.62); spots=ns((1,1,1),900,3,.60,.70)
    def mx(a,bb,f,bl="MIX"):
        m_=N("ShaderNodeMix"); m_.data_type="RGBA"; m_.blend_type=bl; cs=[s for s in m_.inputs if s.type=="RGBA"]
        for s_,v in ((cs[0],a),(cs[1],bb),(m_.inputs[0],f)):
            if hasattr(v,"links"): L(v,s_)
            else: s_.default_value=v
        return next(o for o in m_.outputs if o.type=="RGBA")
    c=mx((*c0,1),(*c1,1),big); sp=N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); sr=N("ShaderNodeMapRange"); sr.inputs[1].default_value=-.008; sr.inputs[2].default_value=-.034; sr.inputs[4].default_value=soot; L(sp.outputs[0],sr.inputs[0])
    sm=N("ShaderNodeMath"); sm.operation="MULTIPLY"; L(sr.outputs[0],sm.inputs[0]); L(big,sm.inputs[1]); c=mx(c,(.07,.05,.04,1),sm.outputs[0]); s2=N("ShaderNodeMath"); s2.operation="MULTIPLY"; s2.inputs[1].default_value=.45; L(spots,s2.inputs[0]); c=mx(c,(.16,.08,.05,1),s2.outputs[0])
    ao=N("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value=.004; L(c,ao.inputs["Color"]); c=mx(c,ao.outputs["Color"],.6); L(c,b.inputs["Base Color"])
    rr=N("ShaderNodeMapRange"); rr.inputs[3].default_value=r0; rr.inputs[4].default_value=r1; L(fine,rr.inputs[0]); ad=N("ShaderNodeMath"); ad.operation="ADD"; L(rr.outputs[0],ad.inputs[0]); s3=N("ShaderNodeMath"); s3.operation="MULTIPLY"; s3.inputs[1].default_value=.18; L(big,s3.inputs[0]); L(s3.outputs[0],ad.inputs[1]); L(ad.outputs[0],b.inputs["Roughness"])
    bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.22; bp.inputs["Distance"].default_value=.0002; L(fine,bp.inputs["Height"]); L(bp.outputs[0],b.inputs["Normal"]); return m
me.materials.append(metal("M_Copper2",(.62,.27,.13),(.86,.45,.25),.16,.34,.85)); me.materials.append(metal("M_Tip",(.50,.49,.47),(.72,.71,.69),.14,.30,0)); me.materials.append(metal("M_Lead",(.10,.095,.09),(.22,.21,.20),.45,.62,.5))
# ---------- soldier cloth: fold relief from the painted texture + weave, smoother silhouette
for o in D.objects:
    if o.type=="MESH" and o.name.startswith(("YOU_","SNIPER_")) and o.name!="SNIPER_ghillie":
        if not any(m.type=="SUBSURF" for m in o.modifiers): s=o.modifiers.new("ss","SUBSURF"); s.levels=1; s.render_levels=1
for m in D.materials:
    if m.name.startswith("mat0") and m.name not in("mat0.001","mat0.005"):
        nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); im=next(n for n in nt.nodes if n.type=="TEX_IMAGE")
        for l in list(b.inputs["Normal"].links): nt.links.remove(l)
        bw=N("ShaderNodeRGBToBW"); L(im.outputs[0],bw.inputs[0]); b1=N("ShaderNodeBump"); b1.inputs["Strength"].default_value=.35; b1.inputs["Distance"].default_value=.01; L(bw.outputs[0],b1.inputs["Height"])
        uv=N("ShaderNodeTexCoord"); n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=420; n.inputs["Detail"].default_value=2; L(uv.outputs["UV"],n.inputs["Vector"]); b2=N("ShaderNodeBump"); b2.inputs["Strength"].default_value=.18; b2.inputs["Distance"].default_value=.002; L(n.outputs[0],b2.inputs["Height"]); L(b1.outputs[0],b2.inputs["Normal"]); L(b2.outputs[0],b.inputs["Normal"])
        b.inputs["Roughness"].default_value=.86
        try: b.inputs["Sheen Weight"].default_value=.25; b.inputs["Sheen Roughness"].default_value=.5
        except Exception: pass
        for n in nt.nodes:
            if n.type=="HUE_SAT": n.inputs["Value"].default_value=1.65; n.inputs["Saturation"].default_value=.8
# ---------- compositor: bloom, tiny dispersion, vignette, warm mids / cool shadows
ng=D.node_groups.get("CMP_V2") or D.node_groups.new("CMP_V2","CompositorNodeTree"); ng.nodes.clear()
if not any(i.in_out=="OUTPUT" for i in ng.interface.items_tree): ng.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor")
N,L=ng.nodes.new,ng.links.new
def menu(s,op):
    for o in op:
        try: s.default_value=o; return
        except Exception: pass
rl=N("CompositorNodeRLayers"); gl=N("CompositorNodeGlare"); menu(gl.inputs["Type"],["Fog Glow","Bloom"]); menu(gl.inputs["Quality"],["High","Medium"]); gl.inputs["Threshold"].default_value=1.5; gl.inputs["Strength"].default_value=.28; gl.inputs["Size"].default_value=.6
ld=N("CompositorNodeLensdist"); ld.inputs["Dispersion"].default_value=.004; el_=N("CompositorNodeEllipseMask"); el_.inputs["Value"].default_value=1; el_.inputs["Size"].default_value=(.98,.98); bl=N("CompositorNodeBlur"); bl.inputs["Size"].default_value=(320,320)
vg=N("ShaderNodeMix"); vg.data_type="RGBA"; vg.blend_type="MULTIPLY"; vg.inputs[0].default_value=.15; cb=N("CompositorNodeColorBalance")
for s in cb.inputs:
    if s.type=="RGBA" and s.name=="Lift": s.default_value=(.975,.995,1.035,1)
    if s.type=="RGBA" and s.name=="Gamma": s.default_value=(1.03,1,.97,1)
go=N("NodeGroupOutput"); L(rl.outputs["Image"],gl.inputs["Image"]); L(gl.outputs["Image"],ld.inputs["Image"]); L(ld.outputs["Image"],vg.inputs[6]); L(el_.outputs["Mask"],bl.inputs["Image"]); L(bl.outputs["Image"],vg.inputs[7]); L(vg.outputs[2],cb.inputs["Image"]); L(cb.outputs["Image"],go.inputs[0])
sc.compositing_node_group=ng; sc.render.use_compositing=True
# ---------- render settings
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=1080,1920,100; e=sc.eevee; e.taa_render_samples=48; e.use_raytracing=True; e.light_threshold=.02
for a,v in (("ray_tracing_options.resolution_scale","2"),):
    try: e.ray_tracing_options.resolution_scale="2"
    except Exception as x: print(x)
sc.view_settings.exposure=0; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position="CENTER"
exec(compile(open(r"D:\3d shorts\sniper\scripts\v2_cast.py",encoding="utf8").read(),"cast","exec"),globals())
bpy.ops.wm.save_as_mainfile(filepath=r"D:\3d shorts\sniper\sniper_v2_base.blend",compress=True); print("BASE SAVED")
