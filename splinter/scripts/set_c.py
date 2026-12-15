# SET C: cell scale. 1 unit = one white blood cell (13 microns). The splinter is a tower at the origin; the cells come from a vessel on the -X side.
for n,v in(("fr",.62),("fg",.13),("fb",.10),("fd",85.),("f0",12.)): P(n,v)
def fog(q,sh,k=1.):
    d=q.n("ShaderNodeCameraData").outputs["View Distance"]; t=q.f("SUBTRACT",1.,q.f("EXPONENT",q.f("MULTIPLY",q.f("MAXIMUM",q.f("SUBTRACT",d,q.prop("f0")),0.),q.f("DIVIDE",-k,q.prop("fd"))))); return q.mixs(t,sh,q.emis(q.comb(q.prop("fr"),q.prop("fg"),q.prop("fb")),1.))
# ---- tower
TL,TW=420.,38.
def tower_r(A,Z):
    a=A; r_=1+.13*np.cos(2*a+.6)+.07*np.cos(3*a+2.)+.035*np.cos(7*a+1.+.004*Z)+.022*np.cos(13*a+.5+.006*Z)+.016*np.cos(23*a+2.2+.01*Z)+.011*np.cos(41*a+.02*Z)+.007*np.cos(67*a+1.7+.03*Z)
    st=.018*np.tanh(6*np.sin(.11*Z+3*a+1.))+.012*np.tanh(7*np.sin(.23*Z-5*a))+.008*np.tanh(6*np.sin(.5*Z+9*a+2)); return TW/2*(r_+st)
def tower_p(A,Z): r_=tower_r(A,Z); return np.stack([r_*np.cos(A)+.00006*Z*Z,r_*np.sin(A)*.8,Z],-1)
na,nz=420,520; az_=np.linspace(0,2*pi,na,endpoint=False); zz_=-6+(TL+6)*np.linspace(0,1,nz)**2.0; At,Zt=np.meshgrid(az_,zz_); tv=tower_p(At,Zt); fs=[(j*na+i,j*na+(i+1)%na,(j+1)*na+(i+1)%na,(j+1)*na+i) for j in range(nz-1) for i in range(na)]
q=NT("Wood_Tower"); uv=q.attr("UVMap","Vector"); c1=q.img(TEX+"diff_2k.jpg",q.mp(uv,sc=(.016,.013,1))); c2=q.img(TEX+"diff_2k.jpg",q.mp(uv,loc=(.3,.1,0),sc=(.075,.055,1))); g2=q.rgb(c2)[1]; cw=q.mix(1.,q.mix(.55,c1,c2),(.80,.56,.40),"MULTIPLY"); cw=q.mix(q.mr(g2,.14,.05),cw,(.035,.016,.010)); n1=q.nmap(q.img(TEX+"nor_gl_2k.jpg",q.mp(uv,loc=(.3,.1,0),sc=(.075,.055,1)),nc=True),1.6)
wet=q.prop("wet"); q.fin(fog(q,q.bsdf(col=cw,rough=q.mix(wet,(.72,)*3,(.22,)*3),nrm=n1,spec=.4,ec=(.62,1.,.55),es=q.f("MULTIPLY",wet,.06)))); P("wet",0); TOW=mesh("TOWER",tv.reshape(-1,3),fs,q.m,"03_Cells"); ua=np.abs(At-pi)/pi*60+0; setuv(TOW.data,np.stack([ua,Zt],-1).reshape(-1,2))
# ---- tissue floor
def floor_z(x,y):
    p=np.stack([x,y,x*0],-1).reshape(-1,3); z=1.5*ns(p,.055).reshape(x.shape)+.55*ns(p,.17,2.).reshape(x.shape)+.2*ns(p,.5,4.).reshape(x.shape); d=np.hypot(x,y/.8); return z+3.2*np.exp(-((d-21.)/5.)**2)-1.2
nf=420; s_=np.linspace(-1,1,nf); s_=np.sign(s_)*(.35*abs(s_)+.65*abs(s_)**2.4); Fx,Fy=np.meshgrid(-25+190*s_,170*s_); Fz=floor_z(Fx,Fy)
def tissue(nm,melt=False):
    q=NT(nm); p=q.tc("Object"); n1=q.noise(p,.09,3); st=q.noise(q.mp(p,sc=(1.,.22,1)),.8,4,dist=.6); v=q.vor(q.mp(p,sc=(1,.55,1)),.22,"DISTANCE_TO_EDGE"); c=q.mix(q.mr(n1,.35,.65),(.50,.045,.04),(.62,.12,.10)); c=q.mix(q.f("MULTIPLY",q.mr(st,.48,.66),.7),c,(.76,.30,.25)); c=q.mix(q.mr(v,.10,.0),c,(.30,.012,.015)); rg=q.mr(st,.3,.7,.42,.6); es=.07; ec=c
    if melt: m=q.attr("melt"); c=q.mix(m,c,q.mix(st,(.50,.035,.02),(.66,.20,.07))); rg=q.f("SUBTRACT",rg,q.f("MULTIPLY",m,.18))
    q.fin(fog(q,q.bsdf(col=c,rough=rg,spec=.25,nrm=q.bump(q.f("ADD",st,q.f("MULTIPLY",q.mr(v,.0,.2),.5)),.6,.4),ec=c,es=es))); return q.m
TIS=tissue("Tissue_C"); FLO=mesh("FLOOR",np.stack([Fx,Fy,Fz],-1).reshape(-1,3),[(j*nf+i,j*nf+i+1,(j+1)*nf+i+1,(j+1)*nf+i) for j in range(nf-1) for i in range(nf-1)],TIS,"03_Cells")
def ctube(nm,P_,rad,mat,n=12):
    P_=np.array(P_,float); d=np.gradient(P_,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; u=np.cross(d,[.13,.31,.94]); u/=np.linalg.norm(u,axis=1)[:,None]; w_=np.cross(d,u); a=np.linspace(0,2*pi,n,endpoint=False); rad=np.broadcast_to(rad,(len(P_),)); vs=(P_[:,None]+rad[:,None,None]*(np.cos(a)[None,:,None]*u[:,None]+np.sin(a)[None,:,None]*w_[:,None])).reshape(-1,3); m=len(P_); return mesh(nm,vs,[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(m-1) for k in range(n)],mat,"03_Cells")
q=NT("Fibre"); st=q.noise(q.mp(q.tc("Object"),sc=(.3,1,1)),1.2,3); q.fin(fog(q,q.bsdf(col=q.mix(st,(.70,.24,.20),(.80,.44,.36)),rough=.38,spec=.4,nrm=q.bump(st,.5,.3),ec=(.7,.2,.15),es=.05))); FIB=q.m; gf=np.random.default_rng(5)
for i in range(46):                         # collagen ropes crossing the space, kept off the cells' road and the camera
    y0=gf.uniform(-110,110); x0=gf.uniform(-75,90); h=gf.uniform(1,42); a=gf.uniform(0,pi); L_=gf.uniform(60,150)
    if abs(y0)<46 and x0<30: x0=gf.uniform(45,110)
    t=np.linspace(-.5,.5,40); X_=x0+cos(a)*L_*t; Y_=y0+sin(a)*L_*t
    if np.any((np.hypot(X_,Y_)<32)|((X_<20)&(abs(Y_)<40))|((Y_<-25)&(X_<70))): continue
    ctube(f"rope{i}",np.stack([X_,Y_,h+26*(2*t)**2*gf.uniform(-.3,.8)+2*np.sin(t*9+i)],-1),gf.uniform(.5,1.7),FIB)
# ---- vessel
VX,VZ,VR=-64.,9.,13.; nth,nyv=160,260; Th,Yv=np.meshgrid(np.linspace(pi,3*pi,nth,endpoint=False),np.linspace(-95,95,nyv)); RVS=(Th,Yv)
q=NT("Vessel_C"); p=q.attr("vuv","Vector"); pd=q.vf("ADD",q.mp(p,sc=(1,.42,1)),q.vf("SCALE",q.noise(p,.45,2,out=1),sc=1.6)); v=q.vor(pd,.42,"DISTANCE_TO_EDGE"); n1=q.noise(p,.25,3); st=q.noise(q.mp(p,sc=(1,.2,1)),1.6,2); c=q.mix(q.mr(n1,.35,.65),(.50,.010,.010),(.64,.035,.028)); c=q.mix(q.mr(v,.035,.0),c,(.28,.003,.006)); c=q.mix(q.f("MULTIPLY",q.mr(st,.5,.7),.2),c,(.70,.12,.09)); q.fin(fog(q,q.bsdf(col=c,rough=.36,spec=.35,nrm=q.bump(q.f("ADD",q.mr(v,.0,.07),q.f("MULTIPLY",st,.3)),.5,.3),ec=(.9,.05,.03),es=.10))); VES=mesh("VESSEL",np.zeros((nth*nyv,3)),[(j*nth+i,j*nth+(i+1)%nth,(j+1)*nth+(i+1)%nth,(j+1)*nth+i) for j in range(nyv-1) for i in range(nth)],q.m,"03_Cells"); attrf(VES.data,"vuv",np.stack([Th*VR,Yv,Yv*0],-1).reshape(-1,3),"FLOAT_VECTOR")
# ---- white cells: 6 wobbling shapes, instanced on points by geometry nodes; per-cell colour state through instance attributes
def ico(n):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=n,radius=.5); v=np.array([x.co[:] for x in bm.verts]); f=[tuple(x.index for x in y.verts) for y in bm.faces]; bm.free(); return v,f
q=NT("White_Cell"); oc=q.tc("Object"); g_=q.n("ShaderNodeNewGeometry"); tr=q.n("ShaderNodeVectorTransform",vector_type="VECTOR",convert_from="WORLD",convert_to="OBJECT"); q.put(tr.inputs[0],g_.outputs["Incoming"]); vd=q.vf("NORMALIZE",tr.outputs[0])
ia=lambda n:q.n("ShaderNodeAttribute",attribute_type="INSTANCER",attribute_name=n).outputs["Fac"]; glow,dead=q.prop("hero_glow"),q.prop("hero_dead"); seed=.3
def cellmat(nm,inst=True):
    q=NT(nm); oc=q.attr("rp","Vector"); g_=q.n("ShaderNodeNewGeometry"); tr=q.n("ShaderNodeVectorTransform",vector_type="VECTOR",convert_from="WORLD",convert_to="OBJECT"); q.put(tr.inputs[0],g_.outputs["Incoming"]); vd=q.vf("NORMALIZE",tr.outputs[0])
    ia=lambda n:q.n("ShaderNodeAttribute",attribute_type="INSTANCER",attribute_name=n).outputs["Fac"]
    glow,dead=(ia("glow"),ia("dead")) if inst else (q.prop("hero_glow"),q.prop("hero_dead"))
    ds=None                                  # lobed nucleus seen through the cell: distance from the view ray to three beads
    for c_,r_ in(((-.15,.06,.06),.15),((.04,-.11,-.03),.16),((.17,.09,.02),.14)):
        d=q.f("DIVIDE",q.vf("LENGTH",q.vf("CROSS_PRODUCT",q.vf("SUBTRACT",c_,oc),vd)),r_); ds=d if ds is None else q.f("SMOOTH_MIN",ds,d,.5)
    nuc=q.mr(ds,1.10,.55,smooth=True); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.45; rim=lw.outputs[1]; gr=q.mr(q.vor(oc,17.),.28,.08)
    c=q.mix(q.f("MULTIPLY",nuc,.62),(.58,.47,.55),(.17,.045,.34)); c=q.mix(q.f("MULTIPLY",gr,.30),c,(.42,.24,.44)); c=q.mix(q.f("MULTIPLY",q.f("POWER",rim,1.5),.75),c,(.70,.66,.72)); cd_=q.mix(q.f("MULTIPLY",nuc,.5),(.235,.215,.20),(.12,.10,.11)); c=q.mix(dead,c,cd_); cg=q.mix(gr,(.16,.80,.10),(.50,1.,.28)); c=q.mix(q.f("MINIMUM",q.f("MULTIPLY",glow,.8),.85),c,(.20,.52,.14))
    li=q.f("MULTIPLY",q.f("SUBTRACT",1.,dead),q.f("ADD",.03,q.f("MULTIPLY",rim,.12))); es=q.f("ADD",li,q.f("MULTIPLY",glow,q.f("ADD",.30,q.f("MULTIPLY",gr,.55)))); ec=q.mix(q.f("MINIMUM",q.f("MULTIPLY",glow,1.6),1.),(1.,.82,.84),cg); h=q.f("ADD",q.noise(oc,7.,3),q.f("MULTIPLY",gr,.3))
    q.fin(fog(q,q.bsdf(col=c,rough=q.mix(dead,(.33,)*3,(.7,)*3),spec=.45,nrm=q.bump(h,.55,.05),ec=ec,es=es))); return q.m
D.materials.remove(q.m); CELL=cellmat("White_Cell"); CELLH=cellmat("White_Cell_hero",False); P("hero_glow",0); P("hero_dead",0)
iv,ifc=ico(5); VARC=D.collections.new("cell_shapes"); VARC.use_fake_user=True; SHP=[]
for k in range(6):
    m=D.meshes.new(f"cellshape{k}"); m.from_pydata(iv.tolist(),[],ifc); m.materials.append(CELL); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); attrf(m,"rp",iv,"FLOAT_VECTOR"); o=D.objects.new(f"cellshape{k}",m); VARC.objects.link(o); SHP.append(o)
def wobble(t):
    for k,o in enumerate(SHP):
        n_=iv*2; s=k*7.3; d=.10*ns(n_,1.5,s+t*.045)+.065*ns(n_,3.6,s*2-t*.06)+.035*np.abs(ns(n_,8.5,s+t*.05)); setv(o,iv*(1+d*1.25)[:,None])
def instancer(nm,N,coll_,mats=None):
    m=D.meshes.new(nm); m.from_pydata([(0,0,0)]*N,[],[]); o=D.objects.new(nm,m); link(o,"03_Cells")
    for a,t in(("rot","FLOAT_VECTOR"),("scl","FLOAT_VECTOR"),("glow","FLOAT"),("dead","FLOAT"),("vid","INT")): m.attributes.new(a,t,"POINT")
    m.attributes["vid"].data.foreach_set("value",np.arange(N,dtype=np.int32)%max(1,len(coll_.objects)))
    t=D.node_groups.new(nm,"GeometryNodeTree"); t.interface.new_socket("Geometry",in_out="INPUT",socket_type="NodeSocketGeometry"); t.interface.new_socket("Geometry",in_out="OUTPUT",socket_type="NodeSocketGeometry"); N_=t.nodes.new; gi,go=N_("NodeGroupInput"),N_("NodeGroupOutput"); ip=N_("GeometryNodeInstanceOnPoints"); ci=N_("GeometryNodeCollectionInfo"); ci.inputs["Collection"].default_value=coll_; ci.inputs["Separate Children"].default_value=True; ci.inputs["Reset Children"].default_value=True
    def na_(n,ty): x=N_("GeometryNodeInputNamedAttribute"); x.data_type=ty; x.inputs["Name"].default_value=n; return x.outputs[0]
    L=t.links.new; mp=N_("GeometryNodeMeshToPoints"); mp.inputs["Radius"].default_value=.01; L(gi.outputs[0],mp.inputs[0]); L(mp.outputs[0],ip.inputs["Points"]); L(ci.outputs[0],ip.inputs["Instance"]); ip.inputs["Pick Instance"].default_value=True; L(na_("vid","INT"),ip.inputs["Instance Index"]); er=N_("FunctionNodeEulerToRotation"); L(na_("rot","FLOAT_VECTOR"),er.inputs[0]); L(er.outputs[0],ip.inputs["Rotation"]); L(na_("scl","FLOAT_VECTOR"),ip.inputs["Scale"]); L(ip.outputs[0],go.inputs[0]); md=o.modifiers.new("inst","NODES"); md.node_group=t; return o
def seti(o,pos,rot,scl,glow=0.,dead=0.):
    m=o.data; N=len(m.vertices); setv(o,pos); A_=m.attributes; A_["rot"].data.foreach_set("vector",np.asarray(rot,np.float32).ravel()); A_["scl"].data.foreach_set("vector",np.asarray(scl,np.float32).ravel()); A_["glow"].data.foreach_set("value",np.broadcast_to(np.asarray(glow,np.float32),(N,)).copy()); A_["dead"].data.foreach_set("value",np.broadcast_to(np.asarray(dead,np.float32),(N,)).copy()); m.update(); o.update_tag()
NR,NC=520,2300; N=NR+NC; CEL=instancer("CELLS",N,VARC)
# droplets of bleach
dv,df=ico(2); DC=D.collections.new("drop_shape"); DC.use_fake_user=True; q=NT("Bleach"); lw=q.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.4; q.fin(fog(q,q.bsdf(col=(.26,.62,.16),rough=.10,spec=.6,ec=(.28,1.,.16),es=q.mr(lw.outputs[1],0,1,.18,.75)))); m=D.meshes.new("drop"); m.from_pydata(dv.tolist(),[],df); m.materials.append(q.m); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); DC.objects.link(D.objects.new("drop",m)); ND_=2600; DRP=instancer("BLEACH",ND_,DC)
# ---- crowd: NR road cells (run, climb, attack, fall) and NC rain cells (only for the dying)
gc=np.random.default_rng(21); W_FACE=pi                       # the wood side that faces the vessel is at angle pi
ang=pi+gc.normal(0,.62,NR); climb=np.zeros(NR,bool); climb[:230]=True; hgt_=np.where(gc.random(NR)<.6,gc.exponential(11.,NR),gc.uniform(4,95,NR))+.8; t0=np.sort(gc.uniform(207,256,NR)); gc.shuffle(t0); dur=gc.uniform(26,40,NR); size=gc.uniform(.85,1.25,NR); ph=gc.uniform(0,6.3,NR); sy=gc.uniform(-26,26,NR); sy[300:390]=gc.uniform(6,50,90); sx=np.full(NR,VX+VR*.7); ring=20.5+np.abs(gc.normal(0,1,NR))*5.5+1.2; lane=gc.uniform(-.8,.8,NR); t0[:8]=np.array([207,209,212,211,214,215,216,217]); sy[:8]=np.array([.2,-2.6,2.9,-5.2,5.6,-8.3,8.4,-11.]); zv8=VZ-1.3+np.array([0,.9,-.5,-.6,.7,.3,-.4,.2]); ang[:8]=pi+np.array([.05,-.18,.14,-.33,.3,-.08,.42,-.45]); dur[:8]=34
gw=np.random.default_rng(77); t0[9:210]=gw.uniform(200,217,201); t0[300:390]=gw.uniform(197,211,90); dur[9:210]=gw.uniform(30,42,201); dur[300:390]=gw.uniform(32,44,90)      # the wave on 'rush'
tw_a=np.where(climb,ang,ang); die=552+gc.random(NR)**.8*46; die[8]=552
PX,PY,PR=-44.,-4.,23.                                         # the pile
def pile_h(x,y): d=np.hypot(x-PX,(y-PY)); return 9.5*np.exp(-(d/13.5)**2)+1.6*np.exp(-(d/24.)**2)
rp=np.abs(gc.normal(0,1,N))*10.5; ra=gc.uniform(0,2*pi,N); ex,ey=PX+rp*np.cos(ra),PY+rp*np.sin(ra); ez=floor_z(ex,ey)+pile_h(ex,ey)+gc.uniform(-.1,.45,N); rt=np.concatenate([die,556+gc.random(NC)**.75*56]); rz=np.concatenate([np.zeros(NR),gc.uniform(40,75,NC)]); rsz=np.concatenate([size,gc.uniform(.85,1.2,NC)]); rr0=gc.uniform(0,6.3,(N,3)); rv_=gc.normal(0,.09,(N,3)); GRV=.055
def crowd(f):
    t=np.clip((f-t0)/dur,0,1); e=t*t*(3-2*t); pr=tower_p(ang,np.full(NR,1.)); rx=np.cos(ang); ry=np.sin(ang)*.8; fx_=rx*ring*1.06; fy_=ry*ring*1.06; tx=np.where(climb,pr[:,0]-.0+rx*.35,fx_); ty=np.where(climb,pr[:,1]+ry*.35,fy_)
    x=sx+(tx-sx)*e; y=sy+(ty-sy)*e+3.*lane*np.sin(pi*e); hop=.55*np.abs(np.sin(e*9+ph))*(1-np.abs(2*e-1)); z=floor_z(x,y)+.42*size+hop; out=sstep(t,0,.16); z=np.where(t<.16,lerp(VZ-3.+3*np.sin(ph),z,out),z)
    cl=np.clip((f-(t0+dur))/70.,0,1)**.8; hz=1.+hgt_*cl+.15*np.sin(f*.12+ph); pw=tower_p(ang+.10*np.sin(ph+f*.013)*cl,hz); on=climb&(t>=1); P_=np.stack([x,y,z],-1); P_[on]=(pw+np.stack([rx,ry,rx*0],-1)*.34)[on]
    hi=(gc_hi<.5)&climb; 
    k8=np.clip((f-(t0[:8]-12))/12.,0,1); pre=(t[:8]<=0); P_[:8]=np.where(pre[:,None],np.stack([VX+VR-.9+2.6*k8**1.3,sy[:8],zv8],-1),P_[:8]+np.stack([0*k8,0*k8,np.maximum(0,1-t[:8]/.16)*(zv8-P_[:8,2])],-1)); sq=np.sin(f*.28+ph)*.10; S3=np.stack([size*(1+.28*(t>0)*(t<1)+sq),size*(1-.08-sq*.5),size*(1-.10-sq*.5)],-1); S3[on]=np.stack([size*.62,size*(1.18+sq),size*(1.2-sq)],-1)[on]; roll=np.stack([0*ph,e*9+ph*.2,np.where(on,ang,np.arctan2(ty-sy,tx-sx))],-1); roll[on,1]=0; roll[on,0]=(ph+.2*np.sin(f*.05+ph))[on]; S3[:8]=np.where(pre[:,None],size[:8,None]*np.stack([1.25-.1*k8,.55+.45*k8**2,.55+.45*k8**2],-1),S3[:8]); w8=sstep(f-t0,-2,4); w8[:8]=(k8>0); S3*=w8[:,None]; return P_,roll,S3,on
gc_hi=gc.random(NR)
def cells(f):
    """positions, states of every cell at frame f"""
    P0,R0,S0,on=crowd(min(f,551)); pos=np.zeros((N,3)); pos[:NR]=P0; rot=rr0.copy(); rot[:NR]=R0; scl=np.ones((N,3))*rsz[:,None]; scl[:NR]=S0; glow=np.zeros(N); dead=np.zeros(N)
    sw=sstep(f,372+0*ph,391)*(f<411)+(1-sstep(f,411.,425.))*(f>=411); wave=.5+.5*np.sin(f*.5+ph); g=sw*np.where(f>=411,1.25,(.55+.45*wave*sstep(np.array([f]),388,396)[0])); glow[:NR]=g; puff=1+.30*sstep(np.array([f]),372,408)[0]*(f<411)+(-.12*(f>=411)*(1-ss(f,430,470))); lun=ss(f,405,411)*(1-ss(f,413,424)) if f>=405 else 0.; scl[:NR]*=puff
    fl=~on; dr=-pos[:NR]*np.array([1,1.4,0]); dr/=np.linalg.norm(dr,axis=1)[:,None]+1e-6; back=ss(f,396,405)*(1-ss(f,405,410)); pos[:NR]+=dr*((1.5*lun-.7*back)*fl)[:,None]
    if f>=552 or f>=540:
        tt=np.maximum(f-rt,0.); dead=sstep(f-rt,-6,10); st=np.zeros((N,3)); st[:NR]=pos[:NR]; st[NR:,0]=ex[NR:]+4; st[NR:,1]=ey[NR:]; st[NR:,2]=rz[NR:]; fall=np.sqrt(2*np.maximum(st[:,2]+1.-ez,1.)/GRV); fall=np.maximum(fall,9.); u=np.clip(tt/fall,0,1); hop=np.where(st[:,2]<ez+2.5,3.*np.sin(pi*u),0); p=st+(np.stack([ex,ey,ez],-1)-st)*np.stack([u,u,u*u],-1); p[:,2]+=hop; bn=np.clip((tt-fall)/8.,0,1); p[:,2]+=.35*np.sin(pi*bn)*(tt>fall)*(1-bn); pos=np.where((tt>0)[:,None],p,st); rot=rot+rv_*np.minimum(tt,fall+4)[:,None]; sh=1-.14*dead; scl=scl*sh[:,None]; hit_=np.exp(-((tt-fall-1.5)/2.)**2)*(tt>0); scl[:,2]*=1-.35*hit_; scl[NR:]*=(f>=rt[NR:]-1)[:,None]
    if f>=672: m=sstep(np.array([f]),677.,688.)[0]; scl=scl*(1-.8*m); pos[:,2]-=2.6*m; dead=dead
    return pos,rot,scl,glow,dead
# bleach drops: leave the cells at 411, hit the wood, run down
di_=gc.integers(0,NR,ND_); dspd=gc.uniform(7,15,ND_); doff=gc.normal(0,1,(ND_,3)); dsz_=.04+.18*gc.random(ND_)**2.6; dth=gc.normal(0,.16,ND_); dh=np.abs(gc.normal(0,1,ND_))*6+.8
def bleach(f):
    if not 409<=f<=475: DRP.hide_render=True; return
    DRP.hide_render=False; P0,_,_,on=crowd(411); s=P0[di_]+doff*.4; aa=ang[di_]+dth; tg=tower_p(aa,dh+np.maximum(P0[di_,2]-1,0)*on[di_]); u=np.clip((f-411)/dspd,0,1); p=s+(tg-s)*u[:,None]; p[:,2]+=np.sin(pi*u)*(2.2+doff[:,2]); done=u>=1; run=np.maximum(f-411-dspd,0)*(.05+.10*dsz_); z=np.maximum(dh+np.maximum(P0[di_,2]-1,0)*on[di_]-run,.1); w_=tower_p(aa,z); p=np.where(done[:,None],w_,p); sz=dsz_*2.2*(f>=411)*(1-sstep(np.array([f]),440.,472.)[0]); S3=np.stack([sz,sz,sz],-1); S3[done]*=np.array([.45,1.1,1.9]); rt_=np.stack([aa*0,aa*0,aa],-1); seti(DRP,p,rt_,S3)
# ---- hero cell that tries to swallow the wood
hv,hf=ico(6); HERO=mesh("HERO_CELL",hv,hf,CELLH,"03_Cells"); attrf(HERO.data,"rp",hv,"FLOAT_VECTOR"); HA=pi+.02
def hero(f):
    HERO.hide_render=not(214<=f<=366)
    if HERO.hide_render: return
    n_=hv*2; t=ss(f,216,249); w0=tower_p(np.array([HA]),np.array([3.6]))[0]; s0=np.array([VX+VR+2.,-1.2,3.2]); p=s0+(np.array([w0[0]-.8,w0[1],3.4])-s0)*t; p[2]+=1.2*abs(sin(t*8))*(1-t); spread=ss(f,247,262); strain=.5+.5*sin(f*.55); d=.13*ns(n_,1.5,f*.05)+.07*ns(n_,3.8,-f*.06)+.03*np.abs(ns(n_,9.,f*.04))
    b=n_*(1+d)[:,None]*1.35; th=np.arctan2(n_[:,2],n_[:,1]); flat=1-np.abs(n_[:,0])**1.5; arms=np.maximum(0,np.cos(th*5+.6))**2.5*(1.+.45*np.sin(th*2+1)); ext=spread*(.35+1.15*arms*(.82+.18*strain))*flat; b[:,1]*=1+ext; b[:,2]*=1+ext*.95; b[:,0]=b[:,0]*(1-.50*spread)+spread*.42*(b[:,1]**2)/(3.4)*.55; slip=ss(f,262,276); stretch=1+.22*(1-t)*sin(pi*t); b[:,0]*=stretch; b*=1-.97*ss(f,346,366); setv(HERO,b+p+np.array([.35*spread,0,-.8*slip*spread])); P("hero_glow",0)
# ---- flesh that melts: a thick curtain behind and beside the wood
nu_,nv_=360,220; Mu,Mv=np.meshgrid(np.linspace(-1,1,nu_),np.linspace(0,1,nv_)); MC=np.array([-6.,-72.,0.]); MDIR=np.array([cos(-.15),sin(-.15),0.]); MN=np.array([-sin(-.15),cos(-.15),0.])
col_a=np.zeros(nu_); gm=np.random.default_rng(8); cen=np.sort(gm.uniform(-1,1,26)); amp=gm.uniform(.35,1.,26); wid=gm.uniform(.010,.026,26); dly=gm.uniform(0,16,26)
MELT=mesh("MELTING_FLESH",np.zeros((nu_*nv_,3)),[(j*nu_+i,j*nu_+i+1,(j+1)*nu_+i+1,(j+1)*nu_+i) for j in range(nv_-1) for i in range(nu_-1)],tissue("Tissue_Melt",True),"03_Cells")
for o in(MELT,): attrf(o.data,"melt",np.zeros(nu_*nv_))
def melt(f):
    MELT.hide_render=not 425<=f<=640
    if MELT.hide_render: DRIP.hide_render=True; return
    m=ss(f,500,600); U=Mu*46; z=34*(1-Mv)-1; p3=np.stack([U,z,z*0],-1).reshape(-1,3); rel=(2.2*ns(p3,.12)+1.1*ns(p3,.33,3.)+.45*ns(p3,.9,5.)).reshape(U.shape); ledge=9*np.exp(-((Mv-.12)/.16)**2)+5*np.exp(-((Mv-.52)/.12)**2)*(1+.5*np.sin(Mu*5)); d=rel+ledge; dz_=np.zeros_like(U); fat=np.zeros_like(U)
    for c_,a_,w_,dl in zip(cen,amp,wid,dly):
        g=np.exp(-((Mu-c_)/w_)**2); k=max(0.,(f-506-dl)/80.); k=k**1.15*a_; L_=26*k; s=np.clip((Mv-.06)/.5,0,1); dz_+=g*L_*s**.6*(1-.3*s); fat+=g*min(1,k*2.5)*(1.1+1.6*np.exp(-((Mv-.30)/.10)**2))
    sag=4.5*m*np.sin(pi*np.clip(Mv*1.2,0,1))*(1+.5*np.sin(Mu*7)); zn=np.maximum(z-dz_-sag,-1.5+.4*np.sin(U*.7)); W3=MC+U[...,None]*MDIR+((d+fat*1.5))[...,None]*MN; W3[...,2]=zn; setv(MELT,W3.reshape(-1,3)); drips(f,W3); attrf(MELT.data,"melt",np.clip(.75*m+.35*fat*m,0,1).ravel())
NK,nr_,ns2=30,120,22; gd_=np.random.default_rng(14); kx=np.sort(gd_.uniform(-27,15,NK)); ky=gd_.uniform(-58,-45,NK); kr=gd_.uniform(.65,1.75,NK); ksn=gd_.uniform(.30,.62,NK); kt0=492+gd_.random(NK)*22; kph=gd_.uniform(0,6.3,(NK,4)); klean=gd_.uniform(-5,5,NK); kt0[np.argmin(abs(kx+9))]=490; ktop=33.
q=NT("Flesh_Cord"); m=q.attr("melt"); uvw=q.attr("cuv","Vector"); st=q.noise(q.mp(uvw,sc=(3.2,.16,1)),1.6,4); n1=q.noise(uvw,.35,3); c=q.mix(q.mr(st,.38,.62),(.40,.018,.02),(.70,.15,.12)); c=q.mix(q.mr(n1,.5,.75),c,(.74,.30,.24)); cm=q.mix(q.mr(n1,.35,.65),(.40,.016,.014),(.60,.085,.040)); c=q.mix(m,c,cm); q.fin(fog(q,q.bsdf(col=c,rough=q.mr(m,0,1,.44,.20),spec=.42,nrm=q.bump(st,q.mr(m,0,1,.8,.12),.5),ec=c,es=.07,coat=q.f("MULTIPLY",m,.12),coatr=.12),.8))
DRIP=mesh("FLESH_CORDS",np.zeros((NK*nr_*ns2,3)),[(k*nr_*ns2+i*ns2+j,k*nr_*ns2+i*ns2+(j+1)%ns2,k*nr_*ns2+(i+1)*ns2+(j+1)%ns2,k*nr_*ns2+(i+1)*ns2+j) for k in range(NK) for i in range(nr_-1) for j in range(ns2)],q.m,"03_Cells"); _s=np.linspace(0,1,nr_); _b=2*pi*np.arange(ns2)/ns2; attrf(DRIP.data,"cuv",np.stack([np.broadcast_to(np.abs(_b-pi)[None,None,:],(NK,nr_,ns2))+np.arange(NK)[:,None,None]*9.,np.broadcast_to(_s[None,:,None]*34,(NK,nr_,ns2)),np.zeros((NK,nr_,ns2))],-1).reshape(-1,3),"FLOAT_VECTOR"); attrf(DRIP.data,"melt",np.zeros(NK*nr_*ns2))
def drips(f,W3):
    """each cord gets a thin waist, a blob runs down, the cord snaps into a hanging drip above and a slumped stump below"""
    DRIP.hide_render=bool(MELT.hide_render)
    if DRIP.hide_render: return
    s=_s[None,:]; g=np.clip((f-kt0)/34.,0,1.8)[:,None]; sn=ksn[:,None]; G_=lambda c,w:np.exp(-((s-c)/w)**2); lump=1+.16*np.sin(s*13+kph[:,:1])+.10*np.sin(s*29+kph[:,1:2]); waist=np.clip(g*1.12,0,1)**1.3; snap=np.clip((g-.95)/.35,0,1); cut=sn+.10*np.minimum(g,1); run=sn+.10+.34*g
    rad=lump*(1+1.1*np.exp(-s/.05)+.5*np.exp(-(1-s)/.05))-waist*lump*(.86*G_(sn,.17)); rad=rad+.42*np.clip(g*2,0,1)*G_(run,.030)*(run<1)+.34*np.clip(g*1.6,0,1)*G_(cut-.04,.028)*waist+.10*g*np.sin(s*47+kph[:,3:4]+f*.02)+1.3*np.clip(g-.2,0,1.2)*np.exp(-(1-s)/.07); gap=np.clip(np.abs(s-cut-.03*snap)-.0,0,1); rad=rad*np.where(snap>0,np.clip(gap/(.012+.10*snap),0,1)**.5,1); rad=np.maximum(rad,.015)*kr[:,None]
    z=ktop-s*(ktop+1.5); z=z-g*2.2*np.sin(pi*s)-np.where(s<cut,5.5*np.clip(g-.35,0,2)*np.clip(s/cut,0,1)**3,-0.)-np.where(s>=cut,10.*snap*(1-(s-cut)/(1-cut)),0); z=np.maximum(z,-1.5); cx_=kx[:,None]+klean[:,None]*(s-.5)+.8*np.sin(s*5+kph[:,2:3]); cy_=ky[:,None]+.8*np.sin(s*4+kph[:,3:4]); ob=1+.12*np.cos(2*_b[None,None,:]+kph[:,:1,None])+.07*np.cos(5*_b[None,None,:]+s[...,None]*4)
    p=np.stack([cx_[...,None]+rad[...,None]*ob*np.cos(_b),cy_[...,None]+rad[...,None]*ob*np.sin(_b),np.broadcast_to(z[...,None],(NK,nr_,ns2))],-1); setv(DRIP,p.reshape(-1,3)); attrf(DRIP.data,"melt",np.repeat(np.clip(g*(.35+1.1*G_(sn,.22)+.8*G_(run,.1)+.5*s),0,1),ns2,axis=1).ravel())
# ---- pile body and pus: one height field
npf=330; gx_=np.linspace(-1,1,npf); gx_=np.sign(gx_)*(.55*abs(gx_)+.45*abs(gx_)**2); Hx,Hy=np.meshgrid(PX+48*gx_,PY+48*gx_); Hf=floor_z(Hx,Hy); Hp=pile_h(Hx,Hy); l1,idl=lob(Hx,Hy,1.05,5.); dome=np.clip(l1,0,.85)**.5
q=NT("Pus_C"); m=q.prop("pusmix"); p=q.tc("Object"); n1=q.noise(p,.35,3); v=q.mr(q.vor(p,1.05,"SMOOTH_F1"),.2,.7); cg=q.mix(q.attr("seam"),(.10,.085,.08),(.23,.21,.195)); cy=q.mix(v,(.80,.59,.17),(.66,.40,.075)); cy=q.mix(q.mr(n1,.4,.7),cy,(.80,.64,.27)); c=q.mix(m,cg,cy); q.fin(fog(q,q.bsdf(col=c,rough=q.mix(m,(.65,)*3,(.16,)*3),spec=.5,nrm=q.bump(q.f("ADD",q.f("MULTIPLY",v,-.5),q.noise(p,1.2,2)),.35,.4),ec=q.mix(m,(.2,.2,.2),(.82,.58,.18)),es=q.mr(m,0,1,.02,.15),coat=q.f("MULTIPLY",m,.3),coatr=.06),.6)); P("pusmix",0)
PIL=mesh("PILE",np.zeros((npf*npf,3)),[(j*npf+i,j*npf+i+1,(j+1)*npf+i+1,(j+1)*npf+i) for j in range(npf-1) for i in range(npf-1)],q.m,"03_Cells"); attrf(PIL.data,"seam",dome.ravel())
def pile(f):
    PIL.hide_render=f<560
    if f<560: return
    d=np.hypot(Hx-PX,Hy-PY); g=sstep(f-1.15*d,582.,612.); m=float(np.interp(f,[676,684,700],[0,.8,1])); P("pusmix",m); u=max(0.,f-677); lum=(1-.70*(1-exp(-u/9.)))*dome*.42; ooze=1.5*(1-exp(-u/6.))*(u>0)+1.3*(u/28.)**1.6; wav=m*(.6*np.sin(Hx*.45-u*.16)*np.sin(Hy*.4+u*.13)+.9*exp(-u/10.)*np.sin(np.hypot(Hx-PX,Hy-PY)*.7-u*.75)); wav=wav+m*sum(b[3]*np.sqrt(np.clip(1-((Hx-PX-b[0])**2+(Hy-PY-b[1])**2)/(b[2]*min(1.,max(.05,(u-b[4])/9.)))**2,0,1))*min(1.,max(0.,(u-b[4])/9.)) for b in((-7,-5,2.0,1.5,3),(-10,1.5,1.2,.9,9),(-3,-8,1.4,1.1,7),(-13,-5,1.0,.8,5),(-5,3,1.7,1.2,12),(-9,-10,.9,.7,11))); sl=1-.42*(1-exp(-u/22.)); d=np.hypot(Hx-PX,Hy-PY); rimc=sstep(d,44,30); base=Hp*g*sl+(1-sl)*4.2*np.exp(-(d/30.)**4)
    setv(PIL,np.stack([Hx,Hy,Hf+base*1.-2.4+(1.9*g)*np.exp(-(d/21.)**4)+lum*g*np.exp(-(d/21.)**4)+ooze*rimc*np.exp(-(d/33.)**6)+wav*rimc],-1).reshape(-1,3))
def vessel_c(f):
    Th,Yv=RVS; pulse=.5*np.sin(f*.35-Yv*.12); rad=VR+pulse*.7+.35*ns(np.stack([Th*VR,Yv,Yv*0],-1).reshape(-1,3),.35).reshape(Th.shape); x=VX+rad*np.cos(Th); z=VZ+rad*np.sin(Th)
    for i in range(8):                       # first cells push through the wall
        k=sstep(np.array([f-t0[i]]),-16,0)[0]*(1-sstep(np.array([f-t0[i]]),5,16)[0]); d=np.hypot((Yv-sy[i]),(Th-2*pi+.10)*VR); x=x+.75*k*np.exp(-((d-.75)/.42)**2)+.35*k*np.exp(-(d/1.7)**2)
    setv(VES,np.stack([x,Yv,z],-1).reshape(-1,3)); VES.hide_render=f>345
def frame_c(f):
    wobble(f); CEL.hide_render=False; p,ro,s,g,d=cells(f); seti(CEL,p,ro,s,g,d); bleach(f); hero(f); melt(f); pile(f); vessel_c(f); P("wet",ss(f,414,420)*(1-ss(f,440,466)))
    k=ss(f,409,413)*(1-ss(f,424,462)); s1=ss(f,480,540); s2=ss(f,590,660); a=V((.62,.13,.10)).lerp(V((.50,.085,.05)),s1).lerp(V((.26,.05,.05)),s2); sky=ss(f,290,318)*(1-ss(f,352,372)); a=a.lerp(V((.86,.30,.22)),.75*sky); c=a.lerp(V((.20,.62,.16)),.62*k); P("fr",c[0]); P("fg",c[1]); P("fb",c[2]); P("fd",lerp(lerp(85,64,sky),30,k)); P("f0",lerp(12.,4.,k)); world(tuple(c),.34,(1.,.80,.76)); return c
print("SET C ok",N,"cells")
