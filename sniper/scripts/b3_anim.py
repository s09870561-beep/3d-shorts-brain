import bpy,math,random,bmesh,pickle,re,numpy as np
from mathutils import Vector,Matrix,Quaternion,Euler
D=bpy.data; sc=bpy.context.scene; SX=-1400.0; H=34.0; N=1185
col=lambda n:D.collections[n]
V=Vector
for o in list(col("05_FX").objects)+list(col("06_Graphics").objects): D.objects.remove(o)
ca=D.objects["Camera"]; ca.parent=None
if "CAM_RIG_MASTER" in D.objects: D.objects.remove(D.objects["CAM_RIG_MASTER"])
for a in list(D.actions): D.actions.remove(a)
# ============ look fixes (each applied once)
for m in D.materials:
    if m.name.startswith("mat0") and "fix" not in m:
        nt=m.node_tree; b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); lk=b.inputs["Base Color"].links
        if lk:
            s=lk[0].from_socket; hs=nt.nodes.new("ShaderNodeHueSaturation"); face=m.name=="mat0.001"
            hs.inputs["Saturation"].default_value=.9 if face else .7; hs.inputs["Value"].default_value=1.25 if face else 2.1
            nt.links.new(s,hs.inputs["Color"]); last=hs.outputs[0]
            if not face:
                mx=nt.nodes.new("ShaderNodeMix"); mx.data_type="RGBA"; mx.inputs[0].default_value=.28
                cs=[i for i in mx.inputs if i.type=="RGBA"]; cs[1].default_value=(.50,.38,.23,1); nt.links.new(last,cs[0]); last=next(o for o in mx.outputs if o.type=="RGBA")
            nt.links.new(last,b.inputs["Base Color"]); m["fix"]=1
g=D.materials["M_Ghillie"]
if "fix" not in g:
    nt=g.node_tree; b=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); s=b.inputs["Base Color"].links[0].from_socket
    hs=nt.nodes.new("ShaderNodeHueSaturation"); hs.inputs["Value"].default_value=1.7; nt.links.new(s,hs.inputs["Color"]); nt.links.new(hs.outputs[0],b.inputs["Base Color"]); g["fix"]=1
for n in sc.world.node_tree.nodes:
    if n.type=="HUE_SAT": n.inputs["Saturation"].default_value=1.55
    if n.type=="BACKGROUND" and n.inputs[0].links: n.inputs[1].default_value=.85
for o in D.objects:
    if o.type=="MESH" and o.name.startswith(("YOU_","SNIPER_")) and o.name!="SNIPER_ghillie" and "nrm" not in o:
        if "custom_normal" in o.data.attributes: o.data.attributes.remove(o.data.attributes["custom_normal"])
        bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o["nrm"]=1
        for p_ in o.data.polygons: p_.use_smooth=True
for o in [o for o in D.objects if o.name.startswith("scat_") and SX+3<o.location.x<SX+60 and abs(o.location.y)<4.5]: D.objects.remove(o)
for n in D.materials["M_Sand"].node_tree.nodes:
    if n.type=="BUMP" and n.inputs["Distance"].default_value>.2: n.inputs["Strength"].default_value=.14
    if n.type=="HUE_SAT": n.inputs["Saturation"].default_value=.85; n.inputs["Value"].default_value=2.3
    if n.type=="VALTORGB": n.color_ramp.elements[0].color=(.46,.27,.12,1); n.color_ramp.elements[1].color=(.74,.53,.30,1)
# ============ helpers
def mesh(name,fn,c="05_FX",mat=None,smooth=True):
    bm=bmesh.new(); fn(bm); m=D.meshes.new(name); bm.to_mesh(m); bm.free(); o=D.objects.new(name,m); col(c).objects.link(o)
    if mat: m.materials.append(mat)
    if smooth:
        for p in m.polygons: p.use_smooth=True
    return o
def newmat(name):
    m=D.materials.get(name) or D.materials.new(name); m.use_nodes=True; m.node_tree.nodes.clear(); return m,m.node_tree.nodes.new,m.node_tree.links.new
def emis(name,c,s=1.0,alpha=1.0,objalpha=False):
    m,n,L=newmat(name); o=n("ShaderNodeOutputMaterial"); e=n("ShaderNodeEmission"); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s
    if alpha<1 or objalpha:
        t=n("ShaderNodeBsdfTransparent"); x=n("ShaderNodeMixShader"); x.inputs[0].default_value=alpha; L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); m.surface_render_method="BLENDED"
        if objalpha:
            oi=n("ShaderNodeObjectInfo"); q=n("ShaderNodeMath"); q.operation="MULTIPLY"; q.inputs[1].default_value=alpha; L(oi.outputs["Alpha"],q.inputs[0]); L(q.outputs[0],x.inputs[0])
    else: L(e.outputs[0],o.inputs[0])
    return m
YEL=emis("G_Yellow",(1,.62,.03),1.5); WHT=emis("G_White",(1,1,1),1.3); COR=emis("G_Coral",(1,.12,.10),1.15)
BLU=emis("G_Blue",(.55,.82,1),1.4,.8,True); BLK=emis("G_Black",(0,0,0),0); GRN=emis("G_Green",(.12,1,.35),1.6,.95,True)
def key(id_,path,frames,vals,interp="LINEAR",const=()):
    """fast keyframes; vals = n scalars or n tuples"""
    frames=list(frames); vals=np.asarray(vals,float); vals=vals.reshape(len(frames),-1)
    id_.animation_data_create(); ad=id_.animation_data
    if not ad.action: ad.action=D.actions.new(id_.name+"_act")
    it={"CONSTANT":0,"LINEAR":1,"BEZIER":2}[interp]; arr=np.full(len(frames),it,np.int32); cs=set(const)
    for j,f in enumerate(frames):
        if f in cs: arr[j]=0
    prop=id_.path_resolve(path); single=not hasattr(prop,"__len__")
    for i in range(vals.shape[1]):
        fc=ad.action.fcurve_ensure_for_datablock(id_,path) if single else ad.action.fcurve_ensure_for_datablock(id_,path,index=i)
        fc.keyframe_points.clear(); fc.keyframe_points.add(len(frames))
        fc.keyframe_points.foreach_set("co",np.stack([np.asarray(frames,float),vals[:,i]],-1).ravel()); fc.keyframe_points.foreach_set("interpolation",arr); fc.update()
def vis(o,ranges):
    d={0:1}
    for a,b in ranges: d[a]=0; d.setdefault(b+1,1)
    fr=sorted(d)
    for o_ in [o]+list(o.children_recursive):
        key(o_,"hide_render",fr,[d[f] for f in fr],"CONSTANT"); key(o_,"hide_viewport",fr,[d[f] for f in fr],"CONSTANT")
cl=lambda x,a=0,b=1:max(a,min(b,x))
def sm(a,b,f): t=cl((f-a)/(b-a)); return t*t*(3-2*t)
def eo(a,b,f,k=7): t=cl((f-a)/(b-a)); return (1-2**(-k*t))/(1-2**-k)
def eio(a,b,f,p=4): t=cl((f-a)/(b-a)); return t**p/(t**p+(1-t)**p)
def lp(a,b,t): return a+(b-a)*t
SHOTS=[(1,129),(130,186),(187,265),(266,423),(424,525),(526,634),(635,745),(746,867),(868,986),(987,1023),(1024,1056),(1057,1088),(1089,1122),(1123,1185)]
CUT=set(b for a,b in SHOTS); F=list(range(1,N+1))
# ============ bullet mesh
cop,n,L=newmat("M_Copper"); o=n("ShaderNodeOutputMaterial"); b=n("ShaderNodeBsdfPrincipled"); b.inputs["Metallic"].default_value=1
tc=n("ShaderNodeTexCoord"); mp=n("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(60,400,400); ns=n("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value=1.2; ns.inputs["Detail"].default_value=4
L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],ns.inputs["Vector"]); rr=n("ShaderNodeMapRange"); rr.inputs[3].default_value=.2; rr.inputs[4].default_value=.48; L(ns.outputs[0],rr.inputs[0]); L(rr.outputs[0],b.inputs["Roughness"])
cr=n("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color=(.42,.17,.07,1); cr.color_ramp.elements[1].color=(.80,.40,.20,1); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.65; L(ns.outputs[0],cr.inputs[0]); L(cr.outputs[0],b.inputs["Base Color"]); L(b.outputs[0],o.inputs[0])
def lathe(prof,seg=40):
    def f(bm):
        rings=[[bm.verts.new((x,r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg))) for i in range(seg)] if r>1e-6 else [bm.verts.new((x,0,0))] for x,r in prof]
        for A,B in zip(rings,rings[1:]):
            for i in range(seg):
                j=(i+1)%seg
                if len(A)==1: bm.faces.new((A[0],B[j],B[i]))
                elif len(B)==1: bm.faces.new((A[i],A[j],B[0]))
                else: bm.faces.new((A[i],A[j],B[j],B[i]))
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    return f
R=.0065; prof=[(-.030,0),(-.030,.0050),(-.0295,.0054),(-.021,R),(-.0065,R),(-.0063,.0060),(-.0048,.0060),(-.0046,R),(-.002,R)]
prof+=[(-.002+.032*t,R*math.sqrt(max(0,1-t**2))**1.15) for t in np.linspace(.08,.985,16)]+[(.0302,0)]
BUL=mesh("BULLET",lathe(prof),mat=cop)
def fade(name,c,s,k,x0,x1,power=1.6):
    m,n,L=newmat(name); o=n("ShaderNodeOutputMaterial"); e=n("ShaderNodeEmission"); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; t=n("ShaderNodeBsdfTransparent"); x=n("ShaderNodeMixShader")
    tc=n("ShaderNodeTexCoord"); sp=n("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); mr=n("ShaderNodeMapRange"); mr.inputs[1].default_value=x0; mr.inputs[2].default_value=x1; L(sp.outputs[0],mr.inputs[0])
    pw=n("ShaderNodeMath"); pw.operation="POWER"; pw.inputs[1].default_value=power; L(mr.outputs[0],pw.inputs[0]); lw=n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.35
    f=n("ShaderNodeMath"); f.operation="MULTIPLY"; f.inputs[1].default_value=k; L(pw.outputs[0],f.inputs[0]); q=n("ShaderNodeMath"); q.operation="MULTIPLY"; L(f.outputs[0],q.inputs[0])
    if name=="FX_Cone": L(lw.outputs["Facing"],q.inputs[1])
    else:
        iv=n("ShaderNodeMath"); iv.operation="SUBTRACT"; iv.inputs[0].default_value=1; L(lw.outputs["Facing"],iv.inputs[1]); L(iv.outputs[0],q.inputs[1])
    L(q.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); m.surface_render_method="BLENDED"; return m
TRL=mesh("BULLET_trail",lathe([(-.95,.0010),(-.6,.0035),(-.2,.0050),(-.031,.0046)],20),mat=fade("FX_Trail",(.9,.95,1),1.0,.17,-.95,-.03,2.2))
CON=mesh("BULLET_cone",lathe([(.034,.0005),(-.05,.047),(-.14,.10)],48),mat=fade("FX_Cone",(.85,.94,1),1.2,.75,-.14,.034,1.3))
for c in (TRL,CON): c.parent=BUL; c.visible_shadow=False
# ============ bullet path per frame: pos, dir, scale (0 = sized by camera distance)
def arc04(u): return V((lp(-805,-600,u),0,12+190*u-190*u*u))
def line04(u): return V((lp(-805,-600,u),0,12+190*u))
def path05(u): return V((lp(-92,0,u),10.0*u**2.2,1.5))
S01A=-34.0
def b08(f): return -62+.36*(f-868)
def bullet(f):
    X=V((1,0,0))
    if f<=129: return V((S01A+14*(f-1)/128,0,1.6)),X,3
    if 190<=f<=265: return V((SX+.74+.85*(f-190),0,H+.24+.004*(f-190))),V((1,0,.02)),3
    if 424<=f<=525:
        u=lp(.36,.995,sm(424,512,f)*.35+.65*cl((f-424)/84)); return arc04(u),(arc04(u+.005)-arc04(u)).normalized(),0
    if 526<=f<=634:
        u=max(.02,sm(556,616,f)); return path05(u)+V((0,0,.6)),(path05(u+.01)-path05(u)).normalized(),34
    if 868<=f<=986: return V((b08(f),0,1.6)),X,3
    if 1057<=f<=1088: return V(((f-1068)*.21,-.03,1.40)),X,7.5
    if f>=1158:
        t=eo(1158,1185,f,6.5); return V((lp(SX+.74,S01A,t),0,lp(H+.24,1.6,sm(.80,.996,t)))),X,3
    return V((0,0,-500)),X,3
# ============ YOU: walk phase and position
STR=1.62
def phase(f):
    if f<=130: return .10+.55*(f-1)/129
    if f<=430: return .1+.75*(f-266)/157
    if f<=1023: return .02+.02*(f-987)/36
    return .04+.5*sm(1026,1046,f)+.015*cl((f-1046)/60)
def YY(f):
    if f<=130: return STR*(phase(f)-phase(1))-.35
    if f<=430: return STR*(phase(f)-phase(266))-.5
    return STR*(phase(max(f,987))-phase(987))
# ============ camera per frame -> pos, look, lens, roll, focus dist (0=deep), fstop
def cam(f):
    P,d,s=bullet(f); nz=lambda a,sd:a*(math.sin(f*.071+sd)+.6*math.sin(f*.163+sd*2.1)+.3*math.sin(f*.31+sd*3.7))
    if f<=129:
        t=sm(1,118,f); az=math.radians(lp(173,164,t)); r=lp(.46,.66,t); p=P+V((r*math.cos(az),-r*math.sin(az),lp(.10,.135,t))); Y_=V((0,YY(f),1.1))
        ld=(P-p).normalized().lerp((Y_-p).normalized(),lp(.45,.49,t)); return p,p+ld*5,lp(40,50,t),0,0,0
    if f<=186:
        q=eio(130,174,f,3.2); a,al,l0,_,_,_=cam(129); z=V((SX-1.80,.44,H+.82))
        p=V((lp(a.x,z.x,q),lp(a.y,z.y,q),lp(a.z,z.z,sm(.12,.9,q))+13*max(0,math.sin(math.pi*cl(q)))**.75)); tl=z+V((40,-4.2,-4.2))
        ld=(al-a).normalized().lerp((tl-z).normalized(),sm(.2,.98,q)); return p+V((0,nz(.004,1),nz(.004,2))),p+ld*10,lp(l0,30,sm(.1,.9,q)),0,0,0
    if f<=265:
        tr=sm(189.5,196,f); u=sm(195,262,f); rel=V((lp(-.15,-.45,u),lp(-1.15,-.85,u),lp(.12,.2,u)))
        p=V((SX+.45,-2.7,H+.50)).lerp(P+rel,tr); t=V((SX+.12,0,H+.30)).lerp(P+V((-.06,0,-.02)),tr); sh=max(0,1-(f-189)/14) if f>=189 else 0; rn=random.Random(f)
        if f<190: p=V((SX+.45,-2.7,H+.50)); t=V((SX+.12,0,H+.30))
        return p+V((0,rn.uniform(-1,1)*.02*sh,rn.uniform(-1,1)*.03*sh)),t,lp(30,34,tr),0,0,0
    if f<=423:
        p=V((-160,0,6)); el0=math.atan2(1.0-6,160); el1=math.radians(10.6); q=sm(326,368,f); over=.012*math.sin(cl((f-368)/16)*math.pi)
        am=lp(.0011,.0035,q); yaw=nz(am*.6,1.3)+(1-q)*math.atan2(YY(f),160); el=lp(el0,el1,q)+over+nz(am*.6,4)
        return p,p+V((math.cos(el)*math.cos(yaw),math.cos(el)*math.sin(yaw),math.sin(el)))*100,math.exp(lp(math.log(330),math.log(42),sm(322,366,f))),0,0,0
    if f<=525:
        q=sm(452,492,f); dist=math.exp(lp(math.log(2.3),math.log(440),q)); c=P.lerp(V((-701,0,88)),sm(.45,1,q)); p=c+V((-dist*.10*(1-q),-dist,dist*.05)); return p,c,lp(50,36,q),0,0,0
    if f<=634:
        t=(f-526)/108; return V((lp(-84,-66,sm(526,634,f)),lp(-9,8,sm(526,634,f)),lp(33,25,t))),V((lp(-30,-14,t),lp(1,4.6,t),0)),34,0,0,0
    if f<=745:
        q=eo(635,668,f,6); dist=lp(13.2,47,q)-2.5*sm(690,745,f); az,el=math.radians(-44),math.radians(20); C=V((0,0,3000))
        return C+V((math.cos(az)*math.cos(el),math.sin(az)*math.cos(el),math.sin(el)))*dist,C+V((0,0,-1.2*q)),40,0,0,0
    if f<=867:
        c=V((SX-.25,0,H+.28)); q=sm(752,842,f); az=math.radians(lp(-30,-195,q)); r=lp(2.5,1.65,q)+.9*math.sin(math.pi*q); k=sm(806,846,f)
        p=c+V((r*math.cos(az),r*math.sin(az),lp(.14,.56,sm(780,842,f))+.35*math.sin(math.pi*q))); far=p+V((40,-4.2,-3.6)); ld=(c-p).normalized().lerp((far-p).normalized(),k); return p,p+ld*5,32,0,0,0
    if f<=986:
        k=sm(958,984,f); p=P+V((lp(-.95,-.46,k),lp(-.25,-.13,k),lp(.25,.11,k))); return p,P+V((lp(.75,.40,k),0,lp(0,.02,k))),lp(33,42,k),0,0,0
    if f<=1023:
        t=(f-987)/36; return V((1.35+nz(.004,1)-.10*t,2.55+nz(.004,2)-.18*t,1.62+nz(.003,3))),V((.03,YY(f)+.06,1.52)),62,0,2.75,2.8
    if f<=1056:
        j=.02*math.exp(-(f-1043)/3)*math.sin((f-1043)*2) if f>=1043 else 0; return V((1.55,1.55,.22+j)),V((0,lp(.15,.60,sm(1024,1056,f)),.34)),30,0,0,0
    if f<=1088:
        w=sm(1066,1079,f); return V((3.05-.12*w,.13,1.52)),V((0,lp(.42,.46,w),1.34)),38,math.radians(2.5)*w,0,0
    if f<=1122: return V((-2.0,lp(2.5,2.3,(f-1089)/33),1.58)),V((0,.84,1.45)),46,0,0,0
    z,tl,l0,_,_,_=cam(186); a,al,l1,_,dd,fs=cam(1)
    if f==1185: return a,al,l1,0,dd,fs
    kick=.03*math.exp(-(f-1158)/3)*math.cos((f-1158)*2.2) if f>=1158 else 0
    if f<1158: return z+V((.45*sm(1123,1157,f),0,-.05*sm(1123,1157,f))),z+(tl-z).normalized()*10,l0,0,0,0
    t=eo(1158,1185,f,6.5); P0=bullet(1158)[0]; P1=bullet(1185)[0]; k=sm(0,.8,(f-1158)/27); z1=z+V((.45,0,-.05))
    p=P+(z1-P0).lerp(a-P1,k)+V((0,0,kick)); ld=(tl-z).normalized().lerp((al-a).normalized(),k); return p,p+ld*10,lp(l0,l1,k),0,0,0
# ============ bake YOU
tab=pickle.load(open(r"D:\3d shorts\sniper\scripts\walk_table.pkl","rb")); nT=31
you=D.objects["YOU_rig"]; yr=D.objects["YOU_ROOT"]; names=list(tab[0][0])
fr=[f for f in F if f<=130 or 264<=f<=430 or 985<=f<=1124]; Qs={n:[] for n in names}; loc=[]
short=lambda n:re.sub(r"_\d+$","",n).replace("mixamorig:","")
Wr=Matrix([you["Wr"][0:3],you["Wr"][3:6],you["Wr"][6:9]]); restR={b.name:b.matrix_local.to_3x3().normalized() for b in you.data.bones}
TURN={"Head":(38,10),"Neck":(22,12),"Spine2":(14,10),"Spine1":(8,8)}   # startled turn toward the shot (left), small duck as the round passes
for f in fr:
    ph=(phase(f)%1)*nT; i=int(ph); u=ph-i; A=tab[i]; B=tab[(i+1)%nT]
    for n in names:
        q=Quaternion(A[0][n]).slerp(Quaternion(B[0][n]),u)
        if short(n) in TURN and f>=1066:
            dg_,dk_=TURN[short(n)]; a=sm(1097,1107,f)*dg_; dk=dk_*sm(1067,1072,f)*(1-sm(1078,1092,f)); R_=restR[n]
            dW=Matrix.Rotation(math.radians(a),3,'Z')@Matrix.Rotation(math.radians(dk),3,'Y'); q=(R_.inverted()@(Wr.inverted()@dW@Wr)@R_).to_quaternion()@q
        if Qs[n] and Quaternion(Qs[n][-1]).dot(q)<0: q=-q
        Qs[n].append(tuple(q))
    loc.append((0,YY(f),-lp(A[1],B[1],u)-.015))
for n in names: key(you,f'pose.bones["{n}"].rotation_quaternion',fr,Qs[n])
key(yr,"location",fr,loc)
# ============ bake camera + bullet
rig=D.objects.new("CAM_RIG_MASTER",None); col("07_Camera_Light").objects.link(rig); ca.parent=rig; ca.matrix_parent_inverse=Matrix(); ca.location=(0,0,0); ca.rotation_euler=(0,0,0); cd=ca.data
for c in list(ca.users_collection): c.objects.unlink(ca)
col("07_Camera_Light").objects.link(ca); rig.rotation_mode=BUL.rotation_mode="QUATERNION"
PL,QL,LL,DL,FS,BP,BQ,BS=[],[],[],[],[],[],[],[]; pq=bq=None
for f in F:
    p,t,l,ro,dd,fs=cam(f); q=(t-p).to_track_quat('-Z','Y')@Quaternion((0,0,1),ro)
    if pq and pq.dot(q)<0: q=-q
    pq=q; PL.append(p[:]); QL.append(q[:]); LL.append(l); DL.append(dd or 1e3); FS.append(fs or 64)
    P,d,s=bullet(f)
    if s==0: s=8*((p-P).length/2.3)**.64
    q=d.to_track_quat('X','Z')@Quaternion((1,0,0),f*.55)
    if bq and bq.dot(q)<0: q=-q
    bq=q; BP.append(P[:]); BQ.append(q[:]); BS.append((s,)*3)
key(rig,"location",F,PL,const=CUT); key(rig,"rotation_quaternion",F,QL,const=CUT); key(cd,"lens",F,LL,const=CUT); cd.sensor_width=36
cd.dof.use_dof=True; key(cd,"dof.use_dof",F,[1 if d<900 else 0 for d in DL],"CONSTANT"); key(cd,"dof.focus_distance",F,DL,"CONSTANT"); key(cd,"dof.aperture_fstop",F,FS,"CONSTANT")
cd.clip_start=.02; key(cd,"clip_end",[1,635,746],[9000,220,9000],"CONSTANT")
key(BUL,"location",F,BP,const=CUT); key(BUL,"rotation_quaternion",F,BQ,const=CUT); key(BUL,"scale",F,BS,const=CUT)
vis(BUL,[(1,129),(190,265),(424,525),(526,634),(868,986),(1058,1088),(1158,1185)]); vis(CON,[(190,265),(424,474)]); vis(TRL,[(1,129),(190,265),(424,474),(868,986),(1058,1088),(1158,1185)])
key(CON,"scale",[1,868,986],[(1,1,1),(1,1,1),(.6,.8,.8)])
key(sc.world.node_tree,'nodes["SPACE"].inputs[0].default_value',[1,635,746],[0,1,0],"CONSTANT")
sun=D.objects["SUN"]; sun.rotation_mode="QUATERNION"
SD={1:(.55,-.45,-.6),187:(-.35,.75,-.6),266:(.6,-.5,-.62),424:(-.3,.7,-.6),526:(.35,.6,-.6),635:(-.75,.35,-.35),746:(.1,.75,-.6),868:(.35,.7,-.6),987:(-.75,-.35,-.6),1057:(-.6,-.6,-.6),1089:(.6,-.6,-.6),1123:(.55,-.45,-.6)}
key(sun,"rotation_quaternion",list(SD),[V(v).to_track_quat('-Z','Y')[:] for v in SD.values()],"CONSTANT")
root=D.objects["SNIPER_ROOT"]; rf=list(range(186,215))+list(range(1154,1184)); rx=[]
for f in rf:
    g=f-(189 if f<400 else 1157); k=0 if g<0 else (.065*(g if g<1 else math.exp(-(g-1)/4.5))); rx.append((SX-k,0,H+k*.12))
key(root,"location",[1]+rf,[(SX,0,H)]+rx)
exec(compile(open(r"D:\3d shorts\sniper\scripts\b4_gfx.py",encoding="utf8").read(),"b4","exec"),globals())
print("loop err",(V(PL[0])-V(PL[-1])).length,abs(LL[0]-LL[-1]),Quaternion(QL[0]).rotation_difference(Quaternion(QL[-1])).angle)
