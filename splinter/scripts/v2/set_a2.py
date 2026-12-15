# SET A v2: finger, plank, splinter. 1 unit = 1 cm. The finger points down to -Y, its pad faces +Y and the lens; it drags towards +Y onto a splinter that points -Y and up.
with D.libraries.load(ROOT+"assets/human_base_meshes/hand_rig.blend") as (a,b): b.objects=["HAND","HAND_RIG"]
HAND,HRIG=[o for o in b.objects if o.type=="MESH"][0],[o for o in b.objects if o.type=="ARMATURE"][0]
link(HAND,"01_Hand_Wood"); link(HRIG,"01_Hand_Wood"); HRIG.hide_render=True; HRIG.rotation_mode="QUATERNION"
from mathutils.bvhtree import BVHTree
CURL={"index1":6,"index2":2,"index3":-6,"middle1":-30,"middle2":-82,"middle3":-45,"ring1":-40,"ring2":-84,"ring3":-45,"little1":-42,"little2":-78,"little3":-42}
def hpose(**k):
    for pb in HRIG.pose.bones: pb.rotation_mode="XYZ"; pb.rotation_euler=(R(CURL.get(pb.name,0)+k.get(pb.name,0)),0,0)
hme=HAND.data; B00=HRIG.data.bones["index3"].matrix_local.copy(); BL=HRIG.data.bones["index3"].length*100
def getco(me): a=np.empty(len(me.vertices)*3); me.vertices.foreach_get("co",a); return a.reshape(-1,3)
def local(Bm,c): BI=np.array(Bm.inverted()); return (c@BI[:3,:3].T+BI[:3,3])*100
hc=getco(hme); h0=local(B00,hc); sec=h0[(abs(h0[:,1]-BL*.45)<.06)&(np.hypot(h0[:,0],h0[:,2])<1.4)]; cen=.5*(sec.max(0)+sec.min(0)); best=None
for th in range(-45,46):
    c_,s_=cos(R(th)),sin(R(th)); w_=np.ptp((sec[:,0]-cen[0])*c_+(sec[:,2]-cen[2])*s_); h_=np.ptp(-(sec[:,0]-cen[0])*s_+(sec[:,2]-cen[2])*c_)
    if best is None or w_-h_>best[0]: best=(w_-h_,th)
ROLL=M.Rotation(R(-best[1]),4,"Y"); B3=B00@ROLL; hl=local(B3,hc); sec=hl[(abs(hl[:,1]-BL*.45)<.06)&(np.hypot(hl[:,0],hl[:,2])<1.4)]; XC=.5*(sec[:,0].max()+sec[:,0].min()); ZC=.5*(sec[:,2].max()+sec[:,2].min())
def bvh(me,c): me.calc_loop_triangles(); t=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get("vertices",t); return BVHTree.FromPolygons([tuple(x) for x in c],[tuple(x) for x in t.reshape(-1,3)])
bv=bvh(hme,hl); hit=bv.ray_cast(V((XC,BL*.52,-5)),V((0,0,1))); PAD=hit[0]
# finer mesh around the pad, so the skin can really dent
bm=bmesh.new(); bm.from_mesh(hme); P0_=np.array(PAD); BI_=np.array(B3.inverted())
def pd_(v): return np.linalg.norm((BI_[:3,:3]@np.array(v.co)+BI_[:3,3])*100-P0_)
for rad,lim in((1.5,.09),(.85,.045),(.5,.026),(.28,.014)):
    for _ in range(2):
        cl_={v:pd_(v)<rad for v in bm.verts}; es=[e for e in bm.edges if cl_[e.verts[0]] and cl_[e.verts[1]] and e.calc_length()*100>lim]
        if es: bmesh.ops.subdivide_edges(bm,edges=es,cuts=1,use_grid_fill=True,smooth=0)
bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(hme); bm.free(); hme.polygons.foreach_set("use_smooth",[True]*len(hme.polygons)); hc=getco(hme); hl=local(B3,hc); HP=hl-np.array(PAD); print("hand verts",len(hc),"pad normal",hit[1])
# relax the subdivided patch so it is round, not faceted
ed=np.empty(len(hme.edges)*2,int); hme.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2); deg=np.maximum(1,np.bincount(ed.ravel(),minlength=len(hc)))[:,None]; wr=sstep(np.linalg.norm(HP,axis=1),1.7,1.2)[:,None]
for it in range(12):
    for lam in(.5,-.52): s_=np.zeros_like(HP); np.add.at(s_,ed[:,0],HP[ed[:,1]]); np.add.at(s_,ed[:,1],HP[ed[:,0]]); HP=HP+lam*wr*(s_/deg-HP)
attrf(hme,"pad",HP,"FLOAT_VECTOR"); attrf(hme,"press",np.zeros(len(HP))); BM_=np.array(B3)
def set_hand(hp): setv(HAND,((hp+np.array(PAD))/100)@BM_[:3,:3].T+BM_[:3,3])
set_hand(HP)
def hand_to(p,fdir,nail):
    """pad origin at p, finger end along fdir, nail side along nail"""
    bpy.context.view_layer.update(); y=V(fdir).normalized(); z=V(nail); z=(z-y*z.dot(y)).normalized(); x=y.cross(z); T=M(((x.x,y.x,z.x,p[0]),(x.y,y.y,z.y,p[1]),(x.z,y.z,z.z,p[2]),(0,0,0,1))); HRIG.matrix_world=T@M.Translation(-PAD)@M.Diagonal((100,100,100,1))@(HRIG.pose.bones["index3"].matrix@ROLL).inverted(); bpy.context.view_layer.update(); return T
def dent(depth,d,hole=0.,pinch=0.,a=.085):
    """skin pushed in along d (pad coordinates) by a point at the pad origin. hole: radius of the opening"""
    d=np.array(d)/np.linalg.norm(d); ax=HP@d; rv=HP-ax[:,None]*d; r_=np.linalg.norm(rv,axis=1); near_=sstep(np.abs(HP[:,2]),1.0,.45); pr=a/np.sqrt(r_**2+a*a); cut_=sstep(r_,1.0,.12); g=depth*pr*cut_*near_; bulge=.10*depth*np.exp(-((r_-.42)/.20)**2)*near_; rim=pinch*np.exp(-((r_-hole-.018)/.020)**2)*near_; out=HP+(g-bulge)[:,None]*d-rim[:,None]*d
    if hole>0: k=np.sqrt(r_**2+hole**2); out=out+(rv/(r_[:,None]+1e-6))*((k-r_)*sstep(r_,.22,.0)*near_)[:,None]+d*(.30*np.exp(-(r_/(hole*.9))**2)*near_)[:,None]
    attrf(hme,"press",np.clip(pr*cut_*near_,0,1)); set_hand(out); return out
def skin2(nm,unit=1.,fpb=1.):
    """finger skin with light going through it. 'pad' attribute in cm (x across, y to the tip, z to the nail). unit = object units per cm"""
    q=NT(nm); p=q.attr("pad","Vector"); s=q.sep(p); x,y,z=s[0],s[1],s[2]; n1=q.noise(p,1.3,3); n2=q.noise(p,7.,3); n3=q.noise(p,38.,2)
    R0=.80; th=q.f("ARCTAN2",x,q.f("SUBTRACT",R0,z)); uu=q.f("DIVIDE",q.f("ADD",q.f("MULTIPLY",th,R0),1.3),2.6); vv=q.f("DIVIDE",q.f("ADD",y,2.2),3.6); fp=q.img(FPR,q.comb(uu,vv,0.),nc=True); rid=q.rgb(fp)[0]; inm=q.f("MULTIPLY",q.mr(q.f("ABSOLUTE",q.f("SUBTRACT",uu,.5)),.49,.40,smooth=True),q.f("MULTIPLY",q.mr(vv,.02,.12,smooth=True),q.mr(vv,.99,.90,smooth=True))); onpad=q.f("MULTIPLY",inm,q.mr(z,.95,.55,smooth=True))
    crease=q.f("ADD",q.mr(q.f("ABSOLUTE",q.f("ADD",y,q.f("ADD",1.30,q.f("MULTIPLY",q.f("SUBTRACT",n1,.5),.12)))),.0,.07,1.,0.,smooth=True),q.mr(q.f("ABSOLUTE",q.f("ADD",y,3.5)),.0,.12,1.,0.,smooth=True)); crease=q.f("MULTIPLY",crease,q.f("MULTIPLY",q.mr(q.f("ABSOLUTE",x),1.0,.7),q.mr(z,1.0,.5)))
    lines=q.vor(q.vf("ADD",q.mp(p,sc=(1.,1.5,1.)),q.vf("SCALE",q.noise(p,9.,1,out=1),sc=.05)),24.,"DISTANCE_TO_EDGE"); lines=q.f("MULTIPLY",q.mr(lines,.0,.09),q.f("SUBTRACT",1.,onpad))
    c=q.mix(q.mr(n1,.32,.70),(.74,.285,.165),(.82,.39,.245)); tipr=q.mr(q.vf("LENGTH",q.mp(p,loc=(0,-.1,-.35),sc=(1,.8,1))),1.5,.35,smooth=True); c=q.mix(q.f("MULTIPLY",tipr,.65),c,(.74,.215,.145)); c=q.mix(q.f("MULTIPLY",q.mr(n2,.50,.72),.30),c,(.62,.22,.17)); c=q.mix(q.f("MULTIPLY",q.mr(q.noise(p,15.,2),.60,.74),.22),c,(.80,.55,.43)); c=q.mix(q.f("MULTIPLY",q.f("MULTIPLY",onpad,q.mr(rid,.62,.15)),.32),c,(.56,.17,.12)); c=q.mix(q.f("MULTIPLY",crease,.45),c,(.50,.13,.09))
    nail=q.f("MULTIPLY",q.f("MULTIPLY",q.mr(z,.86,.98,smooth=True),q.mr(q.f("ABSOLUTE",x),.56,.48,smooth=True)),q.f("MULTIPLY",q.mr(y,-.38,-.28,smooth=True),q.mr(y,1.3,1.2))); c=q.mix(q.f("MULTIPLY",nail,.5),c,(.78,.47,.38))
    pr=q.attr("press"); wn=q.prop("wound"); blan=q.prop("blanch"); d=q.f("ADD",q.vf("LENGTH",p),q.f("MULTIPLY",q.f("SUBTRACT",n2,.5),.16)); halo=q.f("MULTIPLY",q.mr(d,.75,.16,smooth=True),q.mr(d,.10,.24,smooth=True)); c=q.mix(q.f("MULTIPLY",halo,q.f("MULTIPLY",blan,.62)),c,(.70,.095,.07)); c=q.mix(q.f("MULTIPLY",q.mr(d,.20,.05,smooth=True),q.f("MULTIPLY",blan,.60)),c,(.84,.62,.50)); c=q.mix(q.f("MULTIPLY",q.mr(d,.085,.03,smooth=True),wn),c,(.40,.02,.018))
    un=q.prop("under"); d2=q.vf("LENGTH",q.vf("MULTIPLY",p,(1.,.42,.4))); tb=q.f("ADD",.45,q.f("MULTIPLY",q.prop("throb"),.45)); c=q.mix(q.f("MULTIPLY",q.mr(q.f("ADD",d2,q.f("MULTIPLY",q.f("SUBTRACT",n2,.5),.10)),.50,.06,smooth=True),q.f("MULTIPLY",un,tb)),c,(.72,.030,.020)); c=q.mix(q.f("MULTIPLY",q.mr(q.vf("LENGTH",q.vf("MULTIPLY",p,(1.,.28,.3))),.055,.018,smooth=True),q.f("MULTIPLY",un,.80)),c,(.10,.022,.016))
    h=q.f("ADD",q.f("MULTIPLY",q.f("MULTIPLY",rid,onpad),.80*fpb),q.f("ADD",q.f("MULTIPLY",lines,.065),q.f("ADD",q.f("MULTIPLY",n3,.10),q.f("MULTIPLY",n2,.35)))); h=q.f("SUBTRACT",h,q.f("MULTIPLY",crease,1.4)); nb=q.bump(h,.50,.012*unit)
    rg=q.f("ADD",q.mr(rid,.2,.8,.50,.36),q.f("MULTIPLY",q.f("SUBTRACT",n2,.5),.25)); rg=q.mix(nail,q.comb(rg,rg,rg),(.22,)*3); q.p,q.x,q.y,q.z,q.c,q.nb,q.rg,q.n2=p,x,y,z,c,nb,rg,n2
    b=q.n("ShaderNodeBsdfPrincipled"); b.subsurface_method="BURLEY" if "BURLEY" in [i.identifier for i in b.bl_rna.properties["subsurface_method"].enum_items] else b.subsurface_method
    for k,v in (("Base Color",c),("Roughness",rg),("Normal",nb),("Specular IOR Level",.42),("Subsurface Weight",1.),("Subsurface Radius",(1.,.30,.16)),("Subsurface Scale",.20*unit),("Coat Weight",.10),("Coat Roughness",.25)): q.put(b.inputs[k],v)
    q.b=b; q.fin(b.outputs[0]); return q
SKQ=skin2("Skin_A2"); hme.materials.clear(); hme.materials.append(SKQ.m); P("wound",0); P("blanch",0); P("under",0); P("throb",0)
# ---- plank: 4k wood, 9 cm per repeat, real relief, finest near the splinter
di=D.images.load(TEX4+"disp_4k.jpg"); W_,H_=di.size; px=np.empty(W_*H_*4,np.float32); di.pixels.foreach_get(px); DISP=px.reshape(H_,W_,4)[...,0].copy(); D.images.remove(di)
def dsamp(u,v):
    u=(u%1)*(W_-1); v=(v%1)*(H_-1); i,j=u.astype(int),v.astype(int); i1,j1=np.minimum(i+1,W_-1),np.minimum(j+1,H_-1); a,b_=u-i,v-j; return DISP[j,i]*(1-a)*(1-b_)+DISP[j,i1]*a*(1-b_)+DISP[j1,i]*(1-a)*b_+DISP[j1,i1]*a*b_
TIL=9.; PU,PV=.36,.22; DMED=float(np.median(DISP[::16,::16]))
def plank_z(x,y): return (dsamp(PU+x/TIL,PV+y/TIL)-DMED)*.62+.05*np.sin(x*.5+1)*np.sin(y*.21)
ROOTY=1.15; 
def tear(x,y):
    """groove left by the splinter (y>0: towards its root) and the raised wedge it still hangs on"""
    g=np.exp(-((x-.02*np.sin(y*3))/.085)**2)*sstep(y,-1.6,-.6)*sstep(y,ROOTY+.25,ROOTY-.05); w=np.exp(-((x-.05)/.12)**2)*sstep(y,ROOTY-.12,ROOTY+.10)*sstep(y,ROOTY+1.5,ROOTY+.1); lip=np.exp(-((np.abs(x)-.14)/.035)**2)*sstep(y,-1.3,-.4)*sstep(y,ROOTY+.3,ROOTY); return -.085*g+.16*w+.03*lip
def warp_(n,lo,hi,c,k): t=np.linspace(-1,1,n); s=np.sinh(k*t)/np.sinh(k); return np.where(s<0,c+(c-lo)*s,c+(hi-c)*s)
gx,gy=warp_(760,-26,26,0,3.0),warp_(1100,-60,16,1.,3.4); X,Y=np.meshgrid(gx,gy); Z=plank_z(X,Y)+tear(X,Y)
q=NT("Plank2"); uv=q.attr("UVMap","Vector"); c=q.img(TEX4+"diff_4k.jpg",uv); ao=q.rgb(q.img(TEX4+"ao_4k.jpg",uv,nc=True))[0]; rr=q.rgb(q.img(TEX4+"rough_4k.jpg",uv,nc=True))[0]; nn=q.nmap(q.img(TEX4+"nor_gl_4k.jpg",uv,nc=True),1.1); ps=q.tc("Object"); fib=q.noise(q.mp(ps,sc=(95.,4.5,20.)),1.,3); big=q.noise(ps,.22,2)
cl_=q.rgb(c)[1]; c=q.mix(1.,c,q.ramp(cl_,[(.08,(.55,.40,.30)),(.28,(1.05,.80,.60)),(.50,(1.32,1.10,.90))]),"MULTIPLY"); c=q.mix(q.f("MULTIPLY",q.mr(fib,.62,.38),.50),c,(.10,.058,.034)); c=q.mix(q.f("MULTIPLY",q.mr(big,.35,.65),.35),c,(.22,.125,.065)); c=q.mix(q.mr(ao,.75,.25,0.,.8),c,(.03,.018,.012)); q.fin(q.bsdf(col=c,rough=q.mr(rr,.2,.9,.55,.92),spec=.3,nrm=q.bump(fib,.35,.006,nn)))
PLANK=nmesh("PLANK",np.stack([X,Y,Z],-1).reshape(-1,3),grid_faces(len(gy),len(gx)),q.m,"01_Hand_Wood"); setuv(PLANK.data,np.stack([PU+X/TIL,PV+Y/TIL],-1).reshape(-1,2))
# ---- the splinter on the plank (tip points to -Y and up). Breaks at SPL_L from the tip.
SW=spl_wood("Splinter_A"); SL_TOT=24.; DIR_S=V((.05,-.800,.60)).normalized(); TIP_S=V((0,0,.66))
SPT=spl_mesh("SPL_tip",'01_Hand_Wood',SW.m,0,SPL_L,.1); SPR=spl_mesh("SPL_root",'01_Hand_Wood',SW.m,SPL_L,SL_TOT,.1,jag0=True,jag1=False); SPW=spl_mesh("SPL_whole",'01_Hand_Wood',SW.m,0,SL_TOT,.1,jag1=False,m=420)
for o_2 in(SPW,SPR): o_2["rest"]=1
RSPL={o.name:getco(o.data) for o in(SPW,SPR)}
def bend_spl(o,tip,d,s0=.55,s1=1.35,flat=V((.03,-.995,.10)),flex=0.):
    """the splinter follows d near its tip and curves down into the grain of the plank at its root. flex: extra bend (degrees) from the push of the finger"""
    v=RSPL[o.name]; s=v[:,2]; S=np.linspace(0,SL_TOT*.1+.1,90); d=V(d).normalized(); f_=V(flat).normalized(); a0=d.angle(f_); ax=d.cross(f_).normalized(); pts=[np.array(tip,float)]; Rm=[]; b0=(-d).to_track_quat("Z","X")
    for i,x in enumerate(S):
        t=ss(x,s0,s1); rot=Q(ax,a0*t-R(flex)*sin(pi*min(1,x/s1))); dd=rot@d; Rm.append(np.array((rot@b0).to_matrix()))
        if i: pts.append(pts[-1]-np.array(dd)*(S[1]-S[0]))
    pts=np.array(pts); Rm=np.array(Rm); u=np.clip(s/(S[1]-S[0]),0,len(S)-1.001); i=u.astype(int); fr=(u-i)[:,None]; C=pts[i]*(1-fr)+pts[i+1]*fr; Rr=Rm[i]*(1-fr[...,None])+Rm[i+1]*fr[...,None]; xy=np.stack([v[:,0],v[:,1],0*s],-1); setv(o,C+np.einsum("nij,nj->ni",Rr,xy)); o.location=(0,0,0); o.rotation_mode="QUATERNION"; o.rotation_quaternion=(1,0,0,0)
def put_spl(o,tip,d): o.rotation_mode="QUATERNION"; o.rotation_quaternion=(-V(d)).to_track_quat("Z","X"); o.location=V(tip)
# torn fibres and dust on the plank
gr=np.random.default_rng(5); FB=[]
for i in range(90):
    L_=gr.uniform(.08,.75); rad=gr.uniform(.002,.010); near_=i<70; x0=gr.normal(0,1.1) if near_ else gr.uniform(-9,9); y0=gr.normal(1.2,2.2) if near_ else gr.uniform(-22,7)
    if abs(x0)<.35 and -1.2<y0<2.4: x0+=.6*np.sign(x0+.01)
    t=np.linspace(0,1,14); a_=gr.normal(0,.22); up=gr.uniform(.03,.45)*L_; px_=x0+np.sin(a_)*L_*t+.16*L_*np.sin(t*4+i)*t; py_=y0-np.cos(a_)*L_*t; pz_=plank_z(np.array([x0]),np.array([y0]))[0]+up*t**1.6-.01; rr_2=rad*(1-t)**.6+.0008; k=5; aa=2*pi*np.arange(k)/k; vv=(np.stack([px_,py_,pz_],-1)[:,None]+rr_2[:,None,None]*np.stack([np.cos(aa),0*aa,np.sin(aa)],-1)[None]).reshape(-1,3); FB.append((vv,grid_faces(14,k,True)))
o_=0; vs=[];fs=[]
for v,f in FB: vs.append(v); fs.append(f+o_); o_+=len(v)
q=NT("Fibres"); q.fin(q.bsdf(col=(.50,.37,.25),rough=.7,spec=.3)); FIBR=nmesh("FIBRES",np.vstack(vs),np.vstack(fs),q.m,"01_Hand_Wood")
print("SET A2 ok")
