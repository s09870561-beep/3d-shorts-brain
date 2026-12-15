# fire breath: a travelling, widening flame volume fixed to the dragon's throat.
# scene props: b_t seconds, b_front / b_tail metres of flame travelled from the mouth, b_gain brightness
for k,v in dict(b_t=0.,b_front=9.,b_tail=-1.,b_gain=26.).items(): S[k]=S.get(k,v)
def breath(L=6.,w0=.065,w1=.125,speed=9.,name="BREATH",calm=False):
    if name in O: D.objects.remove(O[name])
    B=(w0+w1*L**1.12)*1.5
    n=NT("V3_Breath"); T=n.tc("Object"); x,y,z=n.sep(T)[0:3]; zp=n.f("MAXIMUM",z,0.); w=n.f("ADD",w0,n.f("MULTIPLY",n.f("POWER",zp,1.12),w1)); X=n.f("DIVIDE",x,w); Y=n.f("DIVIDE",y,w)
    # travel coordinate grows like a log, so eddies get bigger as the flame widens; everything rides it outward
    k0=w1/w0; h=n.f("SUBTRACT",n.f("MULTIPLY",n.f("LOGARITHM",n.f("ADD",1.,n.f("MULTIPLY",zp,k0)),math.e),1./w1*.42),n.f("MULTIPLY",n.prop("b_t"),speed)); C=n.comb(X,Y,h)
    w1_=n.vf("SCALE",n.vf("SUBTRACT",n.noise(n.vf("SCALE",C,sc=.75),1.,2,out="Color"),(.5,.5,.5)),sc=n.mr(zp,0.,1.2,.5,2.1)); C2=n.vf("ADD",C,w1_); big=n.noise(n.vf("MULTIPLY",C2,(.8,.8,.62)),1.,2,.5); det=n.noise(n.vf("MULTIPLY",C2,(1.9,1.9,1.25)),1.,6,.62)
    x2,y2,_=n.sep(C2)[0:3]; rr=n.f("SQRT",n.f("ADD",n.f("MULTIPLY",n.f("ADD",X,n.f("MULTIPLY",n.f("SUBTRACT",x2,X),.42)),n.f("ADD",X,n.f("MULTIPLY",n.f("SUBTRACT",x2,X),.42))),n.f("MULTIPLY",n.f("ADD",Y,n.f("MULTIPLY",n.f("SUBTRACT",y2,Y),.42)),n.f("ADD",Y,n.f("MULTIPLY",n.f("SUBTRACT",y2,Y),.42)))))
    ragged=n.mr(zp,0.,L*.6,.10,.74) if calm else n.mr(zp,0.,1.6,.25,1.5); fr=n.mr(n.f("SUBTRACT",n.f("ADD",n.prop("b_front"),n.f("MULTIPLY",n.f("SUBTRACT",big,.5),1.2)),z),0.,.9); tl=n.mr(n.f("SUBTRACT",n.f("ADD",z,n.f("MULTIPLY",n.f("SUBTRACT",big,.5),.8)),n.prop("b_tail")),0.,.7); life=n.mr(zp,L*1.0,L*(.62 if calm else .35),0.,1.)
    tm=n.f("ADD",n.f("SUBTRACT",1.12,rr),n.f("MULTIPLY",n.f("ADD",n.f("SUBTRACT",det,.52),n.f("MULTIPLY",n.f("SUBTRACT",big,.5),.9)),n.f("MULTIPLY",ragged,1.9)))
    tm=n.f("SUBTRACT",tm,n.f("MULTIPLY",n.f("SUBTRACT",1.,life),1.1)); tm=n.f("MULTIPLY",n.f("MULTIPLY",tm,fr),tl); msk=n.mr(tm,.06,.30,smooth=True); msk=n.f("MULTIPLY",msk,n.mr(z,-.02,.03))
    hot=n.f("MINIMUM",n.f("MULTIPLY",tm,n.mr(zp,0.,L,1.0,1.12 if calm else .66)),1.05)
    if calm: dia=n.f("MULTIPLY",n.f("POWER",n.f("ABSOLUTE",n.f("SINE",n.f("MULTIPLY",n.f("POWER",zp,.8),2.6))),6.),n.f("MULTIPLY",n.mr(rr,.75,.0,smooth=True),n.mr(zp,L*.9,.5))); hot=n.f("ADD",n.f("MULTIPLY",hot,.86),n.f("MULTIPLY",dia,.42))   # shock diamonds: a steady supersonic flame
    em=n.ramp(hot,[(.05,(1,.015,.0)),(.25,(1,.045,.0)),(.48,(1,.14,.002)),(.70,(1,.30,.015)),(.88,(1,.50,.07)),(1.,(1,.70,.24))])
    dn=n.f("MULTIPLY",msk,n.f("DIVIDE",2.3,w) if calm else n.mr(zp,0.,2.5,34.,8.)); rad=n.f("MULTIPLY",n.f("ADD",.012,n.f("POWER",n.f("MAXIMUM",hot,0.),3.0)),n.prop("b_gain"))   # rad = brightness of a thick flame at this heat
    v=n.n("ShaderNodeVolumePrincipled"); n.put(v.inputs["Color"],(.012,.008,.007)); n.put(v.inputs["Density"],dn); n.put(v.inputs["Emission Color"],em); n.put(v.inputs["Emission Strength"],n.f("MULTIPLY",dn,rad)); m=n.fin(vol=v.outputs[0])
    vs=[]; NS,NR=12,7   # a fitted cone, not a box: fewer empty steps
    for i in range(NR+1):
        z_=-.03+(L*1.02+.03)*i/NR; R_=(w0+w1*max(z_,0)**1.12)*1.75+.02
        for j in range(NS): q=2*pi*j/NS; vs.append((R_*cos(q),R_*sin(q),z_))
    fs=[(i*NS+j,i*NS+(j+1)%NS,(i+1)*NS+(j+1)%NS,(i+1)*NS+j) for i in range(NR) for j in range(NS)]+[tuple(range(NS))[::-1],tuple(NR*NS+j for j in range(NS))]
    return mesh(name,vs,fs,m,"03_Wyvern",False)
def mouth_frame(deg):
    """throat point and breath direction in the world for the current pose"""
    bpy.context.view_layer.update(); b=PB["head"]; Mx=RG.matrix_world@b.matrix@b.bone.matrix_local.inverted(); a=R(deg*.46); d0=V((0,-.4,-.7)).normalized(); d=V((0,cos(a)*d0.y-sin(a)*d0.z,sin(a)*d0.y+cos(a)*d0.z)); return Mx@V((0,-1.16,5.36)),(Mx.to_3x3()@d).normalized(),Mx
def point(nm,loc,e,col_,rad):
    o=O.get(nm)
    if not o: l=D.lights.new(nm,"POINT"); o=D.objects.new(nm,l); D.collections["07_Camera_Light"].objects.link(o)
    o.location=loc; o.data.energy=e; o.data.color=col_; o.data.shadow_soft_size=rad; o.hide_render=e<=0; return o
def breath_set(deg,e=1.,reach=1.):
    p,d,Mx=mouth_frame(deg); o=O["BREATH"]; o.location=p; o.rotation_mode="QUATERNION"; o.rotation_quaternion=d.to_track_quat("Z","Y"); o.hide_render=e<=0
    for i,(z_,en,rd) in enumerate(((.30,9,.06),(1.1,110,.25),(2.6,360,.6),(4.4,480,.9))): point(f"B_L{i}",p+d*z_*reach,en*e,(1,.30,.055),rd).light_linking.receiver_collection=LN_
    return p,d
LN_=D.collections.get("LL_noeye") or D.collections.new("LL_noeye")   # flame light would wash the eyes pink
for o_ in list(W_.values())+[O["WY_TeethLo"],O["WY_TeethUp"]]:
    if o_.name.split(".")[0]!="WY_Eyes" and o_.name not in LN_.objects: LN_.objects.link(o_)
