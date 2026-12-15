# dawn ridge: sky, terrain, scanned rocks, plants, layered fog
sc=bpy.context.scene; rnd=random.Random(7); FOG=(.36,.43,.51)
w=NT("Sky","W"); t=w.n("ShaderNodeTexEnvironment",image=D.images.load(AST+"hdri/kloppenheim_01_puresky_4k.hdr")); w.put(t.inputs[0],w.mp(w.tc("Generated"),rot=(0,0,R(0)))); w.sky_rot=t.inputs[0].links[0].from_node
cam_=w.n("ShaderNodeLightPath").outputs[0]; bg=w.n("ShaderNodeBackground"); w.put(bg.inputs[0],t.outputs[0]); w.put(bg.inputs[1],w.f("ADD",w.prop("sky"),w.f("MULTIPLY",cam_,w.prop("sky_cam")))); w.t.links.new(bg.outputs[0],w.out.inputs[0]); sc.world=w.m; sc["sky"]=.75; sc["sky_cam"]=.0
def fogify(m,k=1.):
    """aerial perspective inside the material: far and low = fog colour"""
    if m.get("fog") or not m.node_tree: return
    n=NT.__new__(NT); n.m=m; n.t=m.node_tree; o=next((x for x in n.t.nodes if x.type=="OUTPUT_MATERIAL" and x.is_active_output),None)
    if not o or not o.inputs[0].links: return
    s=o.inputs[0].links[0].from_socket; d=n.n("ShaderNodeCameraData").outputs["View Distance"]; z=n.sep(n.n("ShaderNodeNewGeometry").outputs["Position"])[2]
    f=n.f("SUBTRACT",1.,n.f("EXPONENT",n.f("MULTIPLY",n.f("MULTIPLY",n.f("MAXIMUM",n.f("SUBTRACT",d,10.),0.),-.011*k),n.mr(z,-12,70,1.5,.30))))
    lp=n.n("ShaderNodeLightPath").outputs[0]; f=n.f("MULTIPLY",n.f("MULTIPLY",n.f("MULTIPLY",f,.80),lp),n.f("SUBTRACT",1.,n.f("MULTIPLY",n.prop("fog_off"),1.)))
    e=n.emis(n.mix(n.prop("sunrise"),FOG,(.95,.62,.42)),n.f("ADD",.52,n.f("MULTIPLY",n.prop("sunrise"),.30))); n.t.links.new(n.mixs(f,s,e),o.inputs[0]); m["fog"]=1
from mathutils import noise as NZ
# feet heights
dg=bpy.context.evaluated_depsgraph_get(); sc.frame_set(1); BV=wverts(body); feet=[]
at=body.data.attributes.new("chestd","FLOAT","POINT"); at.data.foreach_set("value",np.linalg.norm(BV-np.array([0,-2.55,2.95]),axis=1).astype(np.float32))
for nm in("palm.L_","palm.R_","toe.L_","toe.R_"):
    b_=next(b for b in P if ("DEF-"+nm) in b.name); c=A.matrix_world@b_.head; s_=BV[(np.hypot(BV[:,0]-c.x,BV[:,1]-c.y)<.75)&(BV[:,2]<c.z+.2)]; zz=np.percentile(s_[:,2],4); feet.append((c.x,c.y,zz)); print("foot",nm,[round(v,2) for v in(c.x,c.y,zz)])
def gz(x,y):
    r=math.hypot(x,y); z=-.10; W_=1e-3; a=0
    for fx,fy,fz in feet: k=exp(-((x-fx)**2+(y-fy)**2)/.9); a+=k*fz; W_+=k
    near=a/W_ if W_>.02 else -.1; z=near*min(1,W_*1.5)+(-.10)*(1-min(1,W_*1.5))
    rough=ss(r,2.5,12); z+=rough*(NZ.fractal(V((x*.13,y*.13,3)),1.,2.,5)*1.5)+.05*NZ.fractal(V((x*1.1,y*1.1,9)),1.,2.,4)*ss(r,1,5)
    z-=ss(r,16,60)*26+ss(-y,9,30)*3*0; return z
N=220; ext=95
g=lambda i:(lambda u:(abs(u)**2.2)*(1 if u>0 else -1)*ext)(2*i/N-1)
vs=[(g(i),g(j),gz(g(i),g(j))) for i in range(N+1) for j in range(N+1)]; fs=[(a,a+1,a+N+2,a+N+1)[::-1] for i in range(N) for j in range(N) for a in(i*(N+1)+j,)]
n=NT("Ground"); P_=n.tc("Object"); m1=n.mp(P_,sc=(.28,.28,.28)); m2=n.mp(P_,rot=(0,0,1.1),sc=(1.3,1.3,1.3)); T_=lambda nm,v,nc=False: n.img(AST+"tex/"+nm,v,nc,True); mk=n.noise(P_,.55,4)
c=n.mix(n.mr(mk,.42,.58,smooth=True),T_("aerial_rocks_02_diff.jpg",m1),T_("rock_face_03_diff.jpg",m2)); c=n.mix(1.,c,n.ramp(n.noise(P_,.23,3),[(.3,(.55,.54,.50)),(.7,(.98,.92,.84))]),"MULTIPLY"); up=n.sep(n.n("ShaderNodeNewGeometry").outputs["Normal"])[2]; mo=n.f("MULTIPLY",n.mr(n.noise(P_,1.7,5),.50,.62,smooth=True),n.mr(up,.7,.95)); c=n.mix(n.f("MULTIPLY",mo,.8),c,n.ramp(n.noise(P_,30,3),[(.3,(.025,.034,.012)),(.7,(.10,.12,.035))]))
ro=n.mix(.5,T_("aerial_rocks_02_rough.jpg",m1,True),T_("rock_face_03_rough.jpg",m2,True)); ground=mesh("Ground",vs,fs,n.fin(n.bsdf(col=c,rough=n.mr(n.rgb(ro)[0],.2,.9,.55,.92),nrm=n.bump(n.f("ADD",n.f("MULTIPLY",mo,.6),n.noise(P_,9,5)),.6,.05,n.nmap(T_("aerial_rocks_02_nor_gl.jpg",m1,True),1.)))),"01_Terrain"); fogify(ground.data.materials[0])
DA=ROOT+"assets/polyhaven/dam/dam_assets.blend"; want=["AST_mountainside__main","AST_namaqualand_boulder_05__main","AST_namaqualand_boulder_06__main","AST_boulder_01__main","AST_rock_face_01__main","AST_rock_moss_set_01__rock02","AST_rock_moss_set_01__rock04","AST_rock_moss_set_02__rock08","AST_rock_moss_set_02__rock10","AST_grass_medium_02__a","AST_grass_medium_02__b","AST_grass_medium_02__c","AST_namaqualand_stones_01__a","AST_namaqualand_stones_01__b","AST_namaqualand_stones_01__c","AST_fir_sapling_medium__a_LOD0","AST_fir_sapling_medium__b_LOD0"]
ast={}
for c in append(DA,cols=want):
    c.use_fake_user=True; ms=[o for o in c.all_objects if o.type=="MESH"]; nm=c.name[4:].split("__")[0]+"|"+c.name.split("__")[1]; o=ms[0]; print("AST",nm,len(ms),sum(len(x.data.vertices) for x in ms),[round(v,2) for v in o.dimensions]); ast[c.name]=o
    for x in ms:
        for s in x.material_slots:
            if s.material: fogify(s.material)
def put(k,x,y,s,rz=None,dz=0,tilt=0,c="01_Terrain",z=None):
    o=ast[k]; q=D.objects.new(k[4:14],o.data); L=link(q,c); bb=np.array([v[:] for v in o.bound_box]); cx=(bb.min(0)+bb.max(0))/2; rz=rnd.uniform(0,6.28) if rz is None else rz; q.rotation_euler=(R(tilt)*rnd.uniform(-1,1),R(tilt)*rnd.uniform(-1,1),rz); q.scale=(s,)*3; zz=gz(x,y) if z is None else z; off=q.rotation_euler.to_matrix()@V((cx[0]*s,cx[1]*s,bb[:,2].min()*s)); q.location=V((x,y,zz+dz))-off; return q
# boulders and cliffs framing the dragon
for k,x,y,s,rz,dz in(("AST_namaqualand_boulder_05__main",-5.2,1.5,1.6,.4,-.3),("AST_namaqualand_boulder_06__main",5.6,2.8,1.8,2.1,-.3),("AST_boulder_01__main",-3.4,-2.8,.8,.9,-.15),("AST_boulder_01__main",3.6,-1.2,1.0,3.9,-.2),("AST_namaqualand_boulder_06__main",-13,10,7.,.3,-1.2),("AST_namaqualand_boulder_05__main",13,13,6.5,2.4,-1.),("AST_boulder_01__main",-19,20,6.,1.4,-2),("AST_mountainside__main",-30,52,3.4,.2,-14),("AST_mountainside__main",26,70,4.6,.5,-18),("AST_mountainside__main",-2,120,7.5,-.3,-30),("AST_mountainside__main",-75,120,8.5,.8,-34),("AST_mountainside__main",80,140,9.,-.5,-34)):
    if k in ast: put(k,x,y,s,rz,dz)
stones=[k for k in ast if "stones" in k or "moss_set" in k]; 
for i in range(110):
    r=1.2+11*rnd.random()**1.3; a=rnd.uniform(0,6.28); x,y=r*cos(a),r*sin(a)-1.5
    if min(math.hypot(x-f[0],y-f[1]) for f in feet)<.55: continue
    k=rnd.choice(stones); d=max(ast[k].dimensions); s=rnd.uniform(.08,.38)*(1+.9*(rnd.random()<.12))/d; put(k,x,y,s,None,-.15*s*d,18)
gr=[k for k in ast if "grass" in k]; ms_=0
for i in range(420):
    r=1.0+10*rnd.random()**.9; a=rnd.uniform(0,6.28); x,y=r*cos(a),r*sin(a)-2
    if NZ.noise(V((x*.6,y*.6,1)))<-.10 or min(math.hypot(x-f[0],y-f[1]) for f in feet)<.35: continue
    k=rnd.choice(gr); q=put(k,x,y,rnd.uniform(.8,1.7),None,-.01,8,"01_Grass"); q.visible_shadow=False
for i in range(26):
    a=rnd.uniform(.2,2.95); r=rnd.uniform(20,55); x,y=r*cos(a),r*sin(a); k=rnd.choice([k for k in ast if "fir" in k]); q=put(k,x,y,rnd.uniform(4.2,8)/max(ast[k].dimensions),None,-.2,4); q.visible_shadow=False
# key light: the warm break in the cloud sits behind-left; soft cool fill comes from the sky
sun=D.lights.new("SUN","SUN"); SUN=link(D.objects.new("SUN",sun),"07_Camera_Light"); sun.energy=2.6; sun.color=(1,.80,.60); sun.angle=R(1.5); SUN.rotation_euler=(R(62),0,R(128))
