# the punchline: beetle on the claw, boiling jet from its rear into the dragon's eye
CP,dT,uT,sT=[V(K[k]) for k in("CLAW_P","CLAW_D","CLAW_U","CLAW_S")]; BE=O["BEETLE"]; BS=K["BS"]; BZ=K["BZ"]
XC=(dT-uT*dT.dot(uT)).normalized(); UP=uT.normalized(); LD=UP.cross(XC)      # frame axes: right, up, away from camera
def P(x,u,d): return CP+XC*x+UP*u+LD*d
for o in O:
    if o.name.startswith("TALON_"): o.hide_render=o.name!="TALON_Finger_2_L"
TA=O["TALON_Finger_2_L"]; KT=2.3; TA.matrix_world=M.Translation(CP)@M.Scale(KT,4)@M.Translation(-CP)
BE.rotation_mode="QUATERNION"; BE.scale=(BS,)*3
def place(yaw,pitch,x=0.,u=0.,d=0.):
    f=(-XC*cos(R(yaw))-LD*sin(R(yaw))); rt=f.cross(UP).normalized(); q=M((rt,f,UP)).transposed().to_quaternion()@Q((1,0,0),R(-pitch)); BE.rotation_quaternion=q; BE.location=P(x,u,d)+UP*(-BZ*BS); bpy.context.view_layer.update(); return f
bv=[o for o in O if o.type=="MESH" and o.name.startswith("Object_") and o.users_collection[0].name=="04_Beetle"]
def info():
    for o in bv:
        k=np.array([o.matrix_local@v.co for v in o.data.vertices]); print(o.name,o.parent.name,o.data.materials[0].name,k.min(0).round(2),k.max(0).round(2))
exec(open(ROOT+"dragon/scripts/m_macro.py").read().split("n=NT(\"Talon\")")[0])
for c_ in("05_Punch",):
    if c_ not in D.collections: sc.collection.children.link(D.collections.new(c_))
    for o in list(D.collections[c_].objects): D.objects.remove(o)
# ---- claw: dark layered horn, a gentle arch right under the beetle
top=lambda x:-.42*x*x-16.*max(0,x-.030)**2; rad_=lambda x:.0012+.034*max(0,1-ss(x,-.10,.092))**.60*(1+1.6*ss(-x,.03,.62))
XT=.092; XS=[-.62+(.62+XT)*k/220 for k in range(221)]; claw=tube("P_Claw",[P(x,top(x)-rad_(x),.02) for x in XS],lambda t:rad_(-.62+(.62+XT)*t),None,"05_Punch",96,lambda t:(1.,1.))
n=NT("P_Horn"); g=n.vf("SUBTRACT",n.n("ShaderNodeNewGeometry").outputs["Position"],tuple(CP)); cx=n.vf("DOT_PRODUCT",g,tuple(XC)); cu=n.vf("DOT_PRODUCT",g,tuple(UP)); cdp=n.vf("DOT_PRODUCT",g,tuple(LD)); loc=n.comb(cx,cdp,cu); ring=n.noise(n.comb(n.f("ADD",cx,n.f("MULTIPLY",n.noise(loc,5,2),.02)),0.,0.),34,3,.5); big=n.noise(loc,11,5,.6); med=n.noise(loc,60,5,.65); sp_=n.noise(loc,420,3); pit=n.vor(loc,210,"F1"); scr=n.mr(n.f("ABSOLUTE",n.f("SUBTRACT",n.noise(n.vf("MULTIPLY",loc,(10.,130.,130.)),1.,2),.5)),.012,.0,smooth=True); scr=n.f("MULTIPLY",scr,n.mr(big,.5,.62))
c=n.ramp(n.f("ADD",n.f("MULTIPLY",big,.55),n.f("ADD",n.f("MULTIPLY",med,.30),n.f("MULTIPLY",ring,.15))),[(.32,(.013,.012,.013)),(.50,(.034,.030,.030)),(.66,(.075,.065,.060)),(.82,(.17,.145,.125))]); c=n.mix(n.f("MULTIPLY",scr,.5),c,(.22,.19,.16)); c=n.mix(n.mr(pit,.16,.05,0,.35),c,(.008,.007,.007)); h=n.f("ADD",n.f("MULTIPLY",ring,1.3),n.f("ADD",n.f("MULTIPLY",med,.55),n.f("ADD",n.f("MULTIPLY",sp_,.07),n.f("MULTIPLY",n.mr(pit,.0,.22),.05)))); HM=n.fin(n.bsdf(col=c,rough=n.mr(n.f("ADD",n.f("MULTIPLY",med,.6),n.f("MULTIPLY",sp_,.4)),.35,.65,.34,.62),nrm=n.bump(h,.75,.0042),coat=.10,coatr=.3)); claw.data.materials.clear(); claw.data.materials.append(HM)
# ---- beetle materials
def bmat2(name,base,dark,rough,metal,ridge=False,coat=1.):
    n=NT(name); oc=n.tc("Object"); x,y,z=n.sep(oc)[0:3]; mic=n.noise(oc,34,3,.5); big=n.noise(oc,5,3); lw=n.n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.35; c=n.mix(n.mr(big,.35,.7),dark,base); h=n.f("MULTIPLY",mic,.16)
    if ridge:
        rg=n.f("ABSOLUTE",n.f("SINE",n.f("MULTIPLY",x,62.))); h=n.f("ADD",n.f("MULTIPLY",n.f("POWER",rg,.6),1.),h); c=n.mix(n.mr(rg,.0,.35),tuple(v*.25 for v in dark),c); c=n.mix(n.f("MULTIPLY",lw.outputs["Facing"],.7),c,(.02,.20,.24))
        c=n.mix(n.mr(n.f("ABSOLUTE",x),.008,.0),c,(.003,.005,.006))
    sh=(n.bsdf(col=c,rough=n.mr(mic,.3,.7,rough*1.35,rough*1.0),metal=metal,coat=coat*.6,coatr=.16,nrm=n.bump(h,.40,.010 if ridge else .004))); xr=n.prop("beetle_xray"); a_=n.f("ADD",n.f("SUBTRACT",1.,xr),n.f("MULTIPLY",xr,n.f("ADD",.10,n.f("MULTIPLY",n.f("POWER",lw.outputs["Facing"],1.5),.6)))); m=n.fin(n.mixs(a_,n.transp(),sh)); m.surface_render_method="DITHERED"; return m
EL2=bmat2("P_Elytra",(.012,.085,.115),(.006,.030,.050),.26,.60,True); OR2=bmat2("P_Orange",(.55,.15,.018),(.30,.060,.010),.30,0.); BL2=bmat2("P_Belly",(.16,.055,.018),(.05,.020,.010),.30,0.); EY2=bmat2("P_Eye",(.010,.010,.012),(.004,.004,.005),.08,0.)
for o in bv:
    k=o.data.materials[0].name; o.data.materials[0]=EL2 if "Elytra" in k else OR2 if "Orange" in k else EY2 if "Eye" in k else BL2
for i in(1,2,3): O[f"BLEG{i}"].rotation_euler=(0,0,0)
def pose(yaw,pitch,x=0.,u=0.,d=0.):
    f=place(yaw,pitch,x,u+top(x),d)
    for i in(1,2,3):
        b=O[f"BLEG{i}"]; y0=b.get("y0"); 
        if y0 is None: y0=b["y0"]=b.location.y
        b.rotation_euler=(R(pitch),0,0); b.location.y=y0*cos(R(pitch)); b.location.z=y0*sin(R(pitch))
    bpy.context.view_layer.update(); return BE.matrix_world@V((0,-1.02,.34)),-(BE.matrix_world.to_3x3()@V((0,1,0))).normalized()
# ---- eye of the dragon behind, shocked
ER=O["EYE_ROOT"]; ER.rotation_mode="QUATERNION"
def eye(x,u,d,s,look,roll=0.):
    f=(look-P(x,u,d)).normalized(); z=(UP-f*UP.dot(f)).normalized(); xx=(-f).cross(z).normalized(); ER.matrix_world=M.Translation(P(x,u,d))@M((xx,-f,z)).transposed().to_4x4()@M.Rotation(R(roll),4,'Y')@M.Scale(s,4); bpy.context.view_layer.update()
hs=D.materials["HERO_Scale"]
for nn in hs.node_tree.nodes:
    if nn.type=="VALTORGB" and not hs.get("v2"):
        for e,cc in zip(nn.color_ramp.elements,((.014,.011,.010),(.050,.040,.035),(.15,.12,.10))): e.color=(*cc,1)
hs["v2"]=1
for nn in D.materials["HERO_Eye"].node_tree.nodes:
    if nn.type=="MATH" and nn.operation=="ADD" and abs(nn.inputs[0].default_value-.34)<1e-3: nn.inputs[0].default_value=.16
def camu(p,t,lens,foc,fst):
    cam(p,t,lens,foc,fst); z=(p-t).normalized(); x=UP.cross(z).normalized(); RIG.rotation_quaternion=M((x,z.cross(x),z)).transposed().to_quaternion()
# ---- the jet: pulsed boiling spray, narrow at the nozzle, billowing where it hits
def jet(a,b,w0=.0022,w1=.030,dens=900.):
    L=(b-a).length; q=(b-a).to_track_quat('Z','Y'); n=NT("P_Jet"); T0_=n.tc("Object"); T=n.vf("SUBTRACT",T0_,n.comb(0.,0.,0.)); TS=n.vf("SUBTRACT",T0_,n.comb(0.,0.,n.f("MULTIPLY",n.prop("jet_t"),.9))); x,y,z=n.sep(T)[0:3]; zz=n.f("DIVIDE",z,L); rr=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",x,x),n.f("MULTIPLY",y,y)))
    wv=n.vf("ADD",T,n.vf("SCALE",n.vf("SUBTRACT",n.noise(TS,38,3,out="Color"),(.5,.5,.5)),sc=n.mr(zz,0.,1.,.0012,.045))); wx,wy,wz=n.sep(wv)[0:3]; rw=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",wx,wx),n.f("MULTIPLY",wy,wy))); w=n.f("ADD",w0,n.f("MULTIPLY",n.f("POWER",n.f("MAXIMUM",zz,0.),1.25),w1)); core=n.mr(n.f("DIVIDE",rw,w),1.,.15,smooth=True); pul=n.f("ADD",.62,n.f("MULTIPLY",n.f("SINE",n.f("MULTIPLY",z,360.)),n.mr(zz,.0,.8,.60,.1))); str_=n.mr(n.noise(n.vf("MULTIPLY",n.vf("SUBTRACT",wv,n.comb(0.,0.,n.f("MULTIPLY",n.prop("jet_t"),1.4))),(230.,230.,26.)),1.,6,.68),.44,.64,.0,1.7)
    puff=n.f("MULTIPLY",n.mr(n.f("DIVIDE",n.vf("LENGTH",n.vf("MULTIPLY",n.vf("SUBTRACT",wv,(0.,0.,L*.97)),(1.,1.,1.7))),.085),1.,.2,smooth=True),n.mr(n.noise(wv,30,5,.65),.46,.66)); fade=n.f("DIVIDE",n.f("MULTIPLY",core,n.f("MULTIPLY",pul,str_)),n.f("ADD",1.,n.f("MULTIPLY",zz,5.))); dn=n.f("ADD",n.f("MULTIPLY",fade,dens),n.f("MULTIPLY",puff,n.prop("puff"))); dn=n.f("MULTIPLY",dn,n.f("MULTIPLY",n.mr(z,-.0005,.001),n.f("MULTIPLY",n.mr(zz,1.12,1.0),n.mr(n.f("SUBTRACT",n.prop("jet_f"),zz),0.,.12))))
    v=n.n("ShaderNodeVolumePrincipled"); n.put(v.inputs["Color"],(.80,.79,.77)); n.put(v.inputs["Density"],dn); v.inputs["Anisotropy"].default_value=.35; n.put(v.inputs["Emission Color"],(1.,.93,.82)); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",dn,n.prop("jet_em"))); m=n.fin(vol=v.outputs[0]); B=.115
    o=mesh("P_JetBox",[(i,j,k) for i in(-B,B) for j in(-B,B) for k in(-.002,L*1.12)],[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],m,"05_Punch",False); o.matrix_world=M.Translation(a)@q.to_matrix().to_4x4()
    # droplets
    r_=random.Random(8); bm=bmesh.new(); ax=q@V((0,0,1))
    for i in range(420):
        t=r_.random()**1.3*1.0; w=(w0+w1*t**1.25)*1.15; an=r_.uniform(0,6.283); rr_=w*r_.random()**.6; p=a+q@V((rr_*cos(an),rr_*sin(an),t*L)); s=r_.uniform(.00015,.0007)*(.5+.8*t); d=(p-(a-ax*.02)).normalized(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=s,matrix=M.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4()@M.Diagonal((1,1,r_.uniform(1.2,4.5),1)))
    for i in range(150): d=V((r_.gauss(0,1),r_.gauss(0,1),-abs(r_.gauss(0,.7)))).normalized(); p=b+q@(d*r_.uniform(.02,.11)); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r_.uniform(.0004,.0013),matrix=M.Translation(p))
    m=D.meshes.new("P_Drops"); bm.to_mesh(m); bm.free(); n=NT("P_Drop"); m.materials.append(n.fin(n.bsdf(col=(.78,.74,.64),rough=.05,coat=1.,ec=(1,.86,.62),es=.12))); m.polygons.foreach_set("use_smooth",[True]*len(m.polygons)); link(D.objects.new("P_Drops",m),"05_Punch"); return o
