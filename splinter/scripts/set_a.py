# SET A: hand, plank and sliver. 1 unit = 1 cm. Plank grain along Y, camera on the -Y side, finger points at the camera.
with D.libraries.load(ROOT+"assets/human_base_meshes/hand_rig.blend") as (a,b): b.objects=["HAND","HAND_RIG"]
HAND,HRIG=[o for o in b.objects if o.type=="MESH"][0],[o for o in b.objects if o.type=="ARMATURE"][0]
link(HAND,"01_Hand_Wood"); link(HRIG,"01_Hand_Wood"); HRIG.hide_render=True; HRIG.rotation_mode="QUATERNION"
CURL={"index1":6,"index2":2,"index3":-6,"middle1":-30,"middle2":-82,"middle3":-45,"ring1":-40,"ring2":-84,"ring3":-45,"little1":-42,"little2":-78,"little3":-42}
def hpose(**k):
    for pb in HRIG.pose.bones: pb.rotation_mode="XYZ"; pb.rotation_euler=(R(CURL.get(pb.name,0)+k.get(pb.name,0)),0,0)
# pad frame in the index end bone: X across, Y towards the fingertip, Z towards the nail; origin on the skin
hme=HAND.data; hc=np.empty(len(hme.vertices)*3); hme.vertices.foreach_get("co",hc); hc=hc.reshape(-1,3); B00=HRIG.data.bones["index3"].matrix_local.copy(); BL=HRIG.data.bones["index3"].length*100
from mathutils.bvhtree import BVHTree
def local(Bm): BI=np.array(Bm.inverted()); return (hc@BI[:3,:3].T+BI[:3,3])*100
h0=local(B00); sec=h0[(abs(h0[:,1]-BL*.45)<.06)&(np.hypot(h0[:,0],h0[:,2])<1.4)]; cen=.5*(sec.max(0)+sec.min(0)); best=None
for th in range(-45,46,1):                                     # widest direction across the finger = X
    c_,s_=cos(R(th)),sin(R(th)); w_=np.ptp((sec[:,0]-cen[0])*c_+(sec[:,2]-cen[2])*s_); h_=np.ptp(-(sec[:,0]-cen[0])*s_+(sec[:,2]-cen[2])*c_)
    if best is None or w_-h_>best[0]: best=(w_-h_,th,w_,h_)
print("section roll",best,"centre",cen,len(sec)); ROLL=M.Rotation(R(-best[1]),4,"Y"); B3=B00@ROLL; hl=local(B3); sec=hl[(abs(hl[:,1]-BL*.45)<.06)&(np.hypot(hl[:,0],hl[:,2])<1.4)]; XC=.5*(sec[:,0].max()+sec[:,0].min())
hme.calc_loop_triangles(); tr=np.empty(len(hme.loop_triangles)*3,int); hme.loop_triangles.foreach_get("vertices",tr); bv=BVHTree.FromPolygons([tuple(x) for x in hl],[tuple(x) for x in tr.reshape(-1,3)])
hit=bv.ray_cast(V((XC,BL*.52,-5)),V((0,0,1))); PAD=hit[0]; top_=bv.ray_cast(V((XC,BL*.52,5)),V((0,0,-1)))[0]; print("pad",PAD,"normal",hit[1],"thick",round(top_.z-PAD.z,2))
attrf(hme,"pad",hl-np.array(PAD),"FLOAT_VECTOR")
def hand_to(p,fdir,nail):
    """puts the pad point at p with the finger end pointing along fdir and the nail facing 'nail'"""
    bpy.context.view_layer.update(); y=V(fdir).normalized(); z=V(nail); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); T=M(((x.x,y.x,z.x,p[0]),(x.y,y.y,z.y,p[1]),(x.z,y.z,z.z,p[2]),(0,0,0,1)))
    S=M.Diagonal((100,100,100,1)); pb=HRIG.pose.bones["index3"].matrix@ROLL; HRIG.matrix_world=T@M.Translation(-PAD)@S@pb.inverted(); bpy.context.view_layer.update()
def skin(nm,unit=1.,rough=.56):
    """finger skin. 'pad' attribute in cm (x across, y to tip, z to nail). unit: object units per cm"""
    q=NT(nm); p=q.attr("pad","Vector"); s=q.sep(p); x,y,z=s[0],s[1],s[2]
    n1=q.noise(p,1.1,2); n2=q.noise(p,6.,3); wob=q.f("MULTIPLY",q.f("SUBTRACT",q.noise(p,2.2,1),.5),.55)
    # fingerprint: an oval whorl on the pad, turning into long loops further down
    rr=q.f("SQRT",q.f("ADD",q.f("POWER",q.f("ABSOLUTE",q.f("ADD",x,q.f("MULTIPLY",wob,.35))),2.),q.f("ADD",q.f("MULTIPLY",q.f("POWER",q.f("ABSOLUTE",q.f("SUBTRACT",y,.12)),2.),.42),.0004)))
    ph=q.f("MULTIPLY",q.f("ADD",rr,q.f("MULTIPLY",wob,.22)),2*pi/.052); rid=q.f("SINE",ph); onpad=q.f("MULTIPLY",q.mr(z,.95,.35,smooth=True),q.mr(y,-2.6,-1.2,smooth=True))
    crease=q.f("ADD",q.mr(q.f("ABSOLUTE",q.f("ADD",y,1.28)),.0,.10,1.,0.,smooth=True),q.mr(q.f("ABSOLUTE",q.f("ADD",y,3.5)),.0,.12,1.,0.,smooth=True))
    crease=q.f("MULTIPLY",crease,q.f("MULTIPLY",q.mr(q.f("ABSOLUTE",x),1.1,.8),q.mr(z,1.0,.5)))
    c=q.mix(q.mr(n1,.35,.7),(.60,.175,.095),(.68,.235,.135)); c=q.mix(q.f("MULTIPLY",q.mr(q.vf("LENGTH",p),2.0,.3,smooth=True),.55),c,(.66,.125,.075)); c=q.mix(q.f("MULTIPLY",q.mr(n2,.45,.75),.25),c,(.52,.12,.075)); c=q.mix(q.f("MULTIPLY",q.f("MULTIPLY",onpad,q.mr(rid,.1,-1.)),.42),c,(.40,.065,.04)); c=q.mix(q.f("MULTIPLY",crease,.35),c,(.42,.07,.045))
    # nail of the index finger
    nail=q.f("MULTIPLY",q.f("MULTIPLY",q.mr(z,.86,.98,smooth=True),q.mr(q.f("ABSOLUTE",x),.56,.48,smooth=True)),q.f("MULTIPLY",q.mr(y,-.38,-.28,smooth=True),q.mr(y,1.3,1.2))); c=q.mix(q.f("MULTIPLY",nail,.45),c,(.72,.30,.22))
    # wound: small red ring with a dark centre
    d=q.vf("LENGTH",p); wn=q.prop("wound"); c=q.mix(q.f("MULTIPLY",q.mr(q.f("ADD",d,q.f("MULTIPLY",q.f("SUBTRACT",n2,.5),.12)),.42,.05,smooth=True),q.f("MULTIPLY",wn,.75)),c,(.62,.03,.02)); c=q.mix(q.f("MULTIPLY",q.mr(d,.055,.035,smooth=True),wn),c,(.03,.012,.01))
    h=q.f("ADD",q.f("MULTIPLY",q.f("MULTIPLY",rid,onpad),q.f("SUBTRACT",1.,nail)),q.f("MULTIPLY",n2,.8)); h=q.f("SUBTRACT",h,q.f("MULTIPLY",crease,1.6)); nb=q.bump(h,.55,.010*unit)
    fr=q.n("ShaderNodeLayerWeight"); fr.inputs[0].default_value=.35; rim=q.f("MULTIPLY",q.f("POWER",fr.outputs[1],2.),.16)      # light leaking through the edges of the finger
    q.c=c; q.fin(q.bsdf(col=c,rough=q.mix(nail,(rough,)*3,(.22,)*3),nrm=nb,spec=.35,ec=(1.,.20,.10),es=q.f("ADD",rim,.02),sheen=.0)); return q.m
SKIN=skin("Skin_A"); hme.materials.clear(); hme.materials.append(SKIN); P("wound",0)
# plank
PW,PL=17.,64.; nx,ny=300,900; X,Y=np.meshgrid(np.linspace(-.5,.5,nx),np.linspace(0,1,ny)); ui=.28+X*.5; vi=.05+Y*2.1
di=D.images.load(TEX+"disp_2k.jpg"); di.colorspace_settings.name="Non-Color"; W_,H_=di.size; px=np.empty(W_*H_*4,np.float32); di.pixels.foreach_get(px); px=px.reshape(H_,W_,4)[...,0]; DISP=px
def dsamp(u,v): return px[(v%1*(H_-1)).astype(int),(u%1*(W_-1)).astype(int)]
hgt=sum(dsamp(ui+i*.0008,vi+j*.0008) for i in(-1,0,1) for j in(-1,0,1))/9; hgt=(hgt-np.median(hgt))*1.5; ed=np.clip((.5-abs(X))/.02,0,1); Zp=hgt-.35*(1-ed)**2
vs=np.stack([X*PW,Y*PL-16,Zp],-1).reshape(-1,3); fs=[(j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i) for j in range(ny-1) for i in range(nx-1)]
q=wood("Wood_Plank",1,1,1.0,(1.15,1.08,1.0),1.45); q.fin(q.bsdf(col=q.col,rough=q.rg,nrm=q.nn,spec=.3)); WOODA=q.m
PLANK=mesh("PLANK",vs,fs,WOODA,"01_Hand_Wood"); setuv(PLANK.data,np.stack([ui,vi],-1).reshape(-1,2))
sv=[];sf=[];su=[]
for x0 in(-PW/2,PW/2):
    e=vs.reshape(ny,nx,3)[:,0 if x0<0 else -1]; k=len(sv); sv+=[tuple(p) for p in e]+[(x0*1.0,p[1],-3.2) for p in e]; su+=[(0.1,v) for v in vi[:,0]]+[(0.3,v) for v in vi[:,0]]; sf+=[(k+i,k+i+1,k+ny+i+1,k+ny+i) for i in range(ny-1)]
e=vs.reshape(ny,nx,3)[0]; k=len(sv); sv+=[tuple(p) for p in e]+[(p[0],p[1],-3.2) for p in e]; su+=[(u,.1) for u in ui[0]]+[(u,.2) for u in ui[0]]; sf+=[(k+i,k+i+1,k+nx+i+1,k+nx+i) for i in range(nx-1)]
PSIDE=mesh("PLANK_side",sv,sf,WOODA,"01_Hand_Wood"); setuv(PSIDE.data,su)
# sliver standing up from the plank, sharp end towards the finger (+Y); SL_TIP breaks off with the finger
q=wood("Wood_Sliver",.16,.10,1.1,(1.05,.85,.66),.62); q.fin(q.bsdf(col=q.col,rough=q.rg,nrm=q.nn,spec=.3)); WOODS=q.m
SLIV=shard("SLIVER",'01_Hand_Wood',WOODS,L=2.9,W=.34,seed=4,tip=.8,jag=.02,uvs=1.); STUB=shard("SLIVER_stub",'01_Hand_Wood',WOODS,L=1.25,W=.32,seed=4,tip=.05,jag=.16,top=.5); PIECE=shard("SLIVER_piece",'01_Hand_Wood',WOODS,L=.62,W=.12,seed=9,tip=.6,jag=.1)
extra=[shard(f"fibre{i}",'01_Hand_Wood',WOODS,L=random.Random(i).uniform(.5,1.6),W=.05+.05*random.Random(i+5).random(),seed=20+i,tip=.8,n=12,m=24) for i in range(26)]
for i,o in enumerate(extra):
    g=random.Random(100+i); y=g.uniform(-13,22); x=g.uniform(-5.5,5.5)
    if abs(x)<1.3 and -3<y<9: x+=2.6*(1 if x>0 else -1)
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=V((g.uniform(-.25,.25),1,g.uniform(.08,.35))).to_track_quat("Z","X"); o.location=(x,y,float(np.interp(0,[0],[0]))+.02)
for o in(SLIV,STUB,PIECE): o.rotation_mode="QUATERNION"
# wood dust
dq=NT("Wood_Dust"); dq.fin(dq.bsdf(col=(.45,.30,.19),rough=.9)); dust=mesh("DUST",[(0,0,0)],[],dq.m,"01_Hand_Wood"); rgd=np.random.default_rng(3); ND=90; dp0=rgd.normal(0,1,(ND,3)); dsz=rgd.uniform(.012,.05,ND); drt=rgd.normal(0,1,(ND,3,3))*.6+np.eye(3)*[[1.9],[.5],[.4]]
CUBE=np.array([(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)],float); CF=[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
dust.data.clear_geometry(); dust.data.from_pydata([(0,0,0)]*(ND*8),[],[tuple(i*8+k for k in f) for i in range(ND) for f in CF]); dust.data.materials.append(dq.m) if not dust.data.materials else None
# timeline of the hand -------------------------------------------------------------
EA=V((0,-3.,42.)); F0,N0=V((0,-.80,-.60)),V((0,-.6,.80)); F1,N1=V((0,-1,.03)),V((0,0,-1)); ROOT_S=V((-.22,-2.75,-.06)); DIR_S=V((0,.88,.48)).normalized(); HITP=ROOT_S+DIR_S*2.05      # where the pad meets the sliver
def frame_a(f):
    """hand, sliver, dust for frame f (1..96 and, for the loop, 1062..1079 -> f-1078)"""
    P("wound",ss(f,36,44)); snap=f>=41
    y=HITP.y+.95*0+lerp(4.4,0.,min(1,max(0,(f+8)/42.))) if f<34 else HITP.y-.75*ss(f,34,39)     # slides at an even speed, then the sliver goes in
    zc=.02+.17*ss(f,30,36); p=V((.34*(1-ss(f,41,52)),y,zc+.10*sin(f*.7)*.15)); fd,nl=F0,N0
    if f>=39:
        t=ss(f,41,66); rec=ss(f,41,44)*(1-ss(f,44,52)); p=p.lerp(EA,t)+V((.5*sin(pi*t),.9*sin(pi*t),.4*sin(pi*t))); a=t*pi; fd=F0.lerp(F1,t).normalized(); nl=V((sin(a)*.95,-.35*(1-t),cos(a))); p+=V((0,.35,.25))*rec
    hpose(index1=-6*ss(f,39,44)*(1-ss(f,52,66)),index2=-14*ss(f,40,45)*(1-ss(f,50,64)),index3=-10*ss(f,40,45)*(1-ss(f,50,62))+7*ss(f,28,36)*(1-ss(f,39,44)))
    hand_to(p,fd,nl); rot=DIR_S.to_track_quat("Z","X"); bend=ss(f,34,40)
    d2=V((.10*bend,.88,.48+.16*bend)).normalized(); base=ROOT_S
    # shard() has its sharp tip at z=0: flip it so the tip is the free end
    SLIV.rotation_quaternion=(-d2).to_track_quat("Z","X"); SLIV.location=base+d2*2.55; SLIV.hide_render=snap; STUB.rotation_quaternion=V((.04,.88,.40)).normalized().to_track_quat("Z","X"); STUB.location=base; STUB.hide_render=not snap; PIECE.hide_render=True
    t=max(0,f-41)/30.; c=HITP+V((0,-.5,.1)); vel=dp0*np.array([4.5,4.,3.2])+np.array([0,-3.,6.]); pos=np.array(c)+vel*t*.55+np.array([0,0,-.5*60])*t*t*.5; pos[:,2]=np.maximum(pos[:,2],.05); s=dsz*(f>=41)
    setv(dust,(pos[:,None]+np.einsum("ij,njk->nik",CUBE,drt)*s[:,None,None]).reshape(-1,3)); dust.hide_render=not(41<=f<80)
print("SET A ok")
