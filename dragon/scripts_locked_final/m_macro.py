# hero talons + the beetle on the claw
def tube(name,pts,rad,mat,c,seg=24,flat=None):
    """lofted tube along pts; rad(t)->radius; flat(t)->(sx,sz)"""
    vs=[];fs=[];K=len(pts)-1; up=V((0,0,1))
    for k,p in enumerate(pts):
        a=V(pts[max(0,k-1)]); b=V(pts[min(K,k+1)]); t=(b-a).normalized(); s=t.cross(up).normalized(); u=s.cross(t); r=rad(k/K); fx,fz=flat(k/K) if flat else(1,1)
        for i in range(seg): q=2*pi*i/seg; vs.append(V(p)+s*(r*fx*cos(q))+u*(r*fz*sin(q)))
    for k in range(K):
        for i in range(seg): a=k*seg+i; b=k*seg+(i+1)%seg; fs.append((a,b,b+seg,a+seg))
    fs.append(tuple(range(seg))[::-1]); fs.append(tuple(range(K*seg,K*seg+seg))); o=mesh(name,vs,fs,mat,c); [setattr(o.data.polygons[-j],'use_smooth',False) for j in(1,2)]; return o
n=NT("Talon"); u_=n.attr("tal","Vector"); tx,ty,tz=n.sep(u_)[0:3]; oc=n.tc("Object"); gr_=n.noise(n.comb(n.f("MULTIPLY",tx,2.2),n.f("MULTIPLY",ty,1.3),0.),9,5); ring=n.noise(n.comb(n.f("MULTIPLY",tx,1.),0.,n.f("MULTIPLY",ty,.06)),34,4,.6); sp_=n.noise(oc,90,4)
c=n.ramp(n.f("ADD",n.f("MULTIPLY",tx,.75),n.f("MULTIPLY",n.f("SUBTRACT",gr_,.5),.5)),[(0,(.30,.22,.13)),(.35,(.22,.145,.08)),(.75,(.075,.045,.028)),(1,(.028,.018,.014))]); c=n.mix(n.mr(sp_,.56,.70),c,(.05,.036,.024)); c=n.mix(n.f("MULTIPLY",n.mr(tx,.02,.16),1.),(.06,.04,.028),c)
h=n.f("ADD",n.f("MULTIPLY",ring,.7),n.f("ADD",n.f("MULTIPLY",gr_,.5),n.f("MULTIPLY",sp_,.25))); talM=n.fin(n.bsdf(col=c,rough=n.mr(sp_,.3,.7,.26,.55),nrm=n.bump(h,.8,.006),sss=.08,sssr=.02,coat=.25,coatr=.3))
TAL={}; sc.frame_set(1); bpy.context.view_layer.update()
for f in("Finger_1","Finger_2","Finger_3"):
    for s in "LR":
        b_=pb(f"DEF-{f}.002.{s}"); a=A.matrix_world@b_.head; e=A.matrix_world@b_.tail; d=e-a; d.z=0; d.normalize(); b0=a-d*.05+V((0,0,.03)); g0=gz(*(b0+d*.46).xy); pts=[b0+d*(.50*t)+V((0,0,.11*sin(pi*min(1,t*1.15))*(1-t*.5)+(g0+.012-b0.z)*t**1.7)) for t in[k/40 for k in range(41)]]
        o=tube(f"TALON_{f}_{s}",pts,lambda t:.098*(1-t**1.9)**.75+.0025,talM,"03_Dragon",28,lambda t:(.80,1.08)); at=o.data.attributes.new("tal","FLOAT_VECTOR","POINT"); at.data.foreach_set("vector",np.array([(k/40,i/28*6.28,0) for k in range(41) for i in range(28)],np.float32).ravel())
        bpy.context.view_layer.update(); mw=o.matrix_world.copy(); o.parent=A; o.parent_type="BONE"; o.parent_bone=b_.name; bpy.context.view_layer.update(); o.matrix_world=mw; TAL[f+s]=(o,pts)
# ---- beetle: recoloured as a bombardier
bo=append(AST+"beetle_violet_ground_sirnoahmiller_CCBY.blend","ALL"); bpy.context.view_layer.update(); BE=empty("BEETLE","04_Beetle",s=.05); parts={}
for o in bo: link(o,"04_Beetle")
bpy.context.view_layer.update()
def bmat(name,cols,rough,metal=0.,xray=False,coat=.6,sc_=14):
    n=NT(name); oc=n.tc("Object"); t=n.noise(oc,sc_,4); s=n.noise(oc,sc_*9,2); c=n.ramp(t,[(.3,cols[0]),(.7,cols[1])]); kw={}
    sh=n.bsdf(col=c,rough=n.mr(s,.3,.7,rough*.75,rough*1.3),metal=metal,coat=coat,coatr=.12,nrm=n.bump(n.f("ADD",s,n.f("MULTIPLY",t,.5)),.35,.01),ec=(1,.25,.03),es=n.f("MULTIPLY",n.prop("beetle_glow"),.6 if xray else 0.))
    if not xray: return n.fin(sh)
    lw=n.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.35; edge=n.f("ADD",.07,n.f("MULTIPLY",n.f("POWER",lw.outputs["Facing"],1.5),.55)); a=n.f("ADD",n.f("SUBTRACT",1.,n.prop("beetle_xray")),n.f("MULTIPLY",n.prop("beetle_xray"),edge)); m=n.fin(n.mixs(a,n.transp(),sh)); m.surface_render_method="DITHERED"; m.use_transparent_shadow=True; return m
shell=bmat("Beetle_Elytra",((.010,.028,.040),(.018,.070,.085)),.30,.55,True); orange=bmat("Beetle_Orange",((.36,.095,.012),(.62,.22,.035)),.34); belly=bmat("Beetle_Belly",((.035,.018,.010),(.12,.05,.022)),.4,0,True); blk=bmat("Beetle_Eye",((.006,.006,.007),(.012,.012,.014)),.12)
mm={"legs":orange,"Antena":orange,"garra":orange,"casco.001":orange,"casco.002":orange,"casco.004":orange,"casco.003":shell,"Abdom1":belly,"details":belly,"Eyes":blk}; root=next(o for o in bo if o.parent is None)
LEG={1:[],2:[],3:[]}
for o in list(bo):
    if o.type!="MESH": continue
    base=o.data.materials[0].name.rsplit(".",1)[0] if o.data.materials[0].name.count(".")>1 else o.data.materials[0].name; mt=mm.get(o.data.materials[0].name) or mm.get(base) or belly; mw=o.matrix_world.copy(); o.parent=None; o.data=o.data.copy(); o.data.transform(mw); o.matrix_world=M.Identity(4); o.parent=BE; o.data.materials.clear(); o.data.materials.append(mt); [setattr(p,"use_smooth",True) for p in o.data.polygons]; k=np.array([v.co for v in o.data.vertices]); parts[o.name]=(k.min(0),k.max(0)); 
    if mt is orange and np.ptp(k[:,0])>.55 and o.name not in("Object_64",): yc=k[:,1].mean(); LEG[1 if yc>.2 else(2 if yc>-.42 else 3)].append((o,yc))
for o in bo:
    if o.type!="MESH": D.objects.remove(o)
allb=np.array([p for v in parts.values() for p in v]); print("beetle bb",allb.min(0),allb.max(0),{k:[o.name for o,_ in v] for k,v in LEG.items()})
BZ=allb[:,2].min()
for k,v in LEG.items():
    h=empty(f"BLEG{k}","04_Beetle",(0,float(np.mean([y for _,y in v])) if v else 0,0),.1); h.parent=BE
    for o,_ in v: o.parent=h; o.location=-h.location
BS=.034; BE.scale=(BS,)*3
to,tp=TAL["Finger_2L"]; bpy.context.view_layer.update(); i=15; pT=V(tp[i]); dT=(V(tp[i+4])-V(tp[i-4])).normalized(); sT=dT.cross(V((0,0,1))).normalized(); uT=sT.cross(dT); top=pT+uT*(.098*(1-(i/40)**1.9)**.75*1.08)
CLAW_P,CLAW_D,CLAW_U,CLAW_S=top,dT,uT,sT; print("claw top",top[:],"dir",dT[:],"up",uT[:])
def beetle(along,ang,lift=0.,side=0.):
    """place beetle: metres along the claw from the perch, yaw in degrees (0 = facing the tip)"""
    i_=15+along/(.50/40); i0=int(max(0,min(39,i_))); q=V(tp[i0]).lerp(V(tp[i0+1]),i_-i0); t=min(.98,i_/40); up=(uT); p=q+up*(.098*(1-t**1.9)**.75*1.08-BZ*BS*.82+lift)+sT*side; f=(Q(up,R(ang))@dT); r_=f.cross(up).normalized(); m=M((r_,f,up)).transposed(); return p,m.to_quaternion()
BE.rotation_mode="QUATERNION"; BE.location,BE.rotation_quaternion=beetle(0,0)
