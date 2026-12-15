# runs inside b3_anim's namespace
vis(D.objects["EARTH_ROOT"],[(635,745)])
# ============ muzzle flash
fl_m=fade("FX_Flash",(1,.42,.10),5,1.0,1.0,0.0,.8)
def star(bm):
    r=random.Random(3)
    def spike(L_,R_,M):
        b0=bmesh.new(); lathe([(0,.015),(L_*.22,R_),(L_*.6,R_*.62),(L_,0)],18)(b0); b0.transform(M); m_=D.meshes.new("t"); b0.to_mesh(m_); b0.free(); bm.from_mesh(m_); D.meshes.remove(m_)
    spike(.95,.10,Matrix()); spike(.60,.17,Matrix()); spike(.34,.22,Matrix())
    for k in range(7):
        a=k*2*math.pi/7+.3; d=V((r.uniform(.3,1),math.cos(a),math.sin(a))); spike(r.uniform(.22,.42),.035,d.to_track_quat('X','Z').to_matrix().to_4x4())
for i,f0 in enumerate((189,1157)):
    fl=mesh(f"FX_flash{i}",star,mat=fl_m); fl.location=(SX+.74,0,H+.24); fl.visible_shadow=False; vis(fl,[(f0,f0+3)]); key(fl,"scale",[f0,f0+1,f0+3],[(1.0,)*3,(1.7,1.4,1.4),(1.2,.7,.7)])
    li=D.lights.new(f"FX_flashlight{i}","POINT"); li.color=(1,.62,.3); li.shadow_soft_size=.15; lo=D.objects.new(li.name,li); col("05_FX").objects.link(lo); lo.location=(SX+1.2,-.2,H+.5); key(li,"energy",[f0-1,f0,f0+2,f0+5],[0,110,50,0])
# ============ soft dust puffs
pm,n,L=newmat("FX_Dust"); o=n("ShaderNodeOutputMaterial"); df=n("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value=(.74,.56,.36,1); em=n("ShaderNodeEmission"); em.inputs[0].default_value=(.74,.56,.38,1); em.inputs[1].default_value=.35
ad=n("ShaderNodeAddShader"); t=n("ShaderNodeBsdfTransparent"); x=n("ShaderNodeMixShader"); lw=n("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5
iv=n("ShaderNodeMath"); iv.operation="SUBTRACT"; iv.inputs[0].default_value=1; L(lw.outputs["Facing"],iv.inputs[1]); pw=n("ShaderNodeMath"); pw.operation="POWER"; pw.inputs[1].default_value=2.4; L(iv.outputs[0],pw.inputs[0])
tc=n("ShaderNodeTexCoord"); ns=n("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value=1.6; ns.inputs["Detail"].default_value=4; L(tc.outputs["Object"],ns.inputs["Vector"]); mr=n("ShaderNodeMapRange"); mr.inputs[1].default_value=.35; mr.inputs[2].default_value=.7; L(ns.outputs[0],mr.inputs[0])
q=n("ShaderNodeMath"); q.operation="MULTIPLY"; L(pw.outputs[0],q.inputs[0]); L(mr.outputs[0],q.inputs[1]); oi=n("ShaderNodeObjectInfo"); q2=n("ShaderNodeMath"); q2.operation="MULTIPLY"; L(q.outputs[0],q2.inputs[0]); L(oi.outputs["Alpha"],q2.inputs[1])
L(df.outputs[0],ad.inputs[0]); L(em.outputs[0],ad.inputs[1]); L(q2.outputs[0],x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(ad.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); pm.surface_render_method="BLENDED"
sph=mesh("FX_puffsrc",lambda bm:bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1),mat=pm); pmesh=sph.data; D.objects.remove(sph)
def puffs(tag,c,d,f0,cnt,size,dur,spread,al=.8,seed=1,end=9999):
    r=random.Random(seed)
    for k in range(cnt):
        o=D.objects.new(f"FX_{tag}_{k:02d}",pmesh); col("05_FX").objects.link(o); o.visible_shadow=False
        v=V(d)*r.uniform(.3,1)+V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(-.1,.8)))*spread; s=size*r.uniform(.5,1.2); fs=[f0+dur*i/6 for i in range(7)]
        key(o,"location",fs,[tuple(V(c)+v*eo(0,1,i/6,4)) for i in range(7)]); key(o,"scale",fs,[(s*lp(.2,1,eo(0,1,i/6,4)),)*3 for i in range(7)])
        key(o,"color",fs,[(1,1,1,al*(1-i/6)**1.3*min(1,i*2+.5)) for i in range(7)]); o.rotation_euler=(r.random()*6,r.random()*6,r.random()*6); vis(o,[(f0,min(end,int(f0+dur)))])
puffs("muzA",(SX+.8,0,H+.08),(1.3,0,.1),189,14,.42,46,.55,.75,1,265); puffs("muzB",(SX+.8,0,H+.08),(1.3,0,.1),1157,12,.42,28,.55,.75,2)
puffs("boot",(0.08,.86,.03),(0,.15,.06),1041,9,.17,15,.2,.55,3,1056)
puffs("pyr",(760,0,4),(0,0,10),378,16,62,44,70,.8,4,423)
0 and puffs("miss",(5.2,-1.5,.1),(.6,0,1.2),1077,14,.6,12,.8,.95,5,1088)
# ============ pyramid rise
py=D.objects["PYRAMID"]; fs=list(range(374,412)); key(py,"location",[1]+fs,[(900,0,-150)]+[(900,0,lp(-150,-6,eo(377,402,f,6))+2.5*math.sin(cl((f-396)/12)*math.pi)) for f in fs]); vis(py,[(374,423)])
# ============ scope overlay (camera space, unit = half frame height)
def scope(bm):
    r0=.5625*.93; seg=96
    for i in range(seg):
        a,b_=2*math.pi*i/seg,2*math.pi*(i+1)/seg; bm.faces.new([bm.verts.new((r*math.cos(t),r*math.sin(t),0)) for r,t in ((r0,a),(r0,b_),(4,b_),(4,a))])
    def box(x0,x1,y0,y1): bm.faces.new([bm.verts.new((x,y,0)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
    th=.0016; box(-r0,r0,-th,th); box(-th,th,-r0,r0)
    for s in (1,-1): box(*sorted((s*.30,s*r0)),-.007,.007)
    box(-.007,.007,-r0,-.30); box(-.007,.007,.30,r0)
    for k in range(1,9):
        w=.012 if k%2 else .022; box(-w,w,-k*.033-.0012,-k*.033+.0012)
        for s in (1,-1): box(s*k*.033-.0012,s*k*.033+.0012,-w*.6,w*.6)
S=mesh("SCOPE",scope,"06_Graphics",BLK,False); S.parent=ca; S.visible_shadow=False; S.location=(0,0,-.2); ff=list(range(266,424)); key(S,"scale",ff,[(.2*18/LL[f-1],.2*18/LL[f-1],1) for f in ff])
def rim(bm):
    r0=.5625*.93
    for i in range(96):
        a,b_=2*math.pi*i/96,2*math.pi*(i+1)/96; bm.faces.new([bm.verts.new((r*math.cos(t),r*math.sin(t),0)) for r,t in ((r0,a),(r0,b_),(r0+.007,b_),(r0+.007,a))])
RM=mesh("SCOPE_rim",rim,"06_Graphics",emis("G_Rim",(.25,.5,.75),.6),False); RM.parent=S; RM.location=(0,0,.0005); vis(S,[(266,423)])
# ============ paths / dashes / arrows
def curve(name,pts,r,mat,f0,f1,ranges,ease=None):
    c=D.curves.new(name,"CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new("POLY"); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(*q,1)
    c.materials.append(mat); o=D.objects.new(name,c); col("06_Graphics").objects.link(o); o.visible_shadow=False; c.bevel_factor_mapping_end="RESOLUTION"
    fs=list(range(f0,f1+1)); key(c,"bevel_factor_end",fs,[cl(ease(f)) if ease else eo(f0,f1,f,4) for f in fs]); vis(o,ranges); return o
def dashes(name,a,b,r,nn,mat,ranges):
    a,b=V(a),V(b); q=(b-a).to_track_quat('Z','Y').to_matrix().to_4x4(); Ld=(b-a).length/nn
    def f(bm):
        for k in range(nn): bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=r,radius2=r,depth=Ld*.58,matrix=Matrix.Translation(a.lerp(b,(k+.5)/nn))@q)
    o=mesh(name,f,"06_Graphics",mat); o.visible_shadow=False; vis(o,ranges); return o
def arrow(name,L_,r,mat): # along +X from origin
    def f(bm):
        M=Matrix.Rotation(math.pi/2,4,'Y'); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r,radius2=r,depth=L_*.68,matrix=Matrix.Translation((L_*.34,0,0))@M); bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=r*2.3,radius2=0,depth=L_*.34,matrix=Matrix.Translation((L_*.83,0,0))@M)
    o=mesh(name,f,"06_Graphics",mat,False); o.visible_shadow=False; return o
def ring(name,c,R_,r,mat,nrm=(0,0,1)):
    def f(bm):
        A,B=64,10
        v=[[bm.verts.new(((R_+r*math.cos(2*math.pi*j/B))*math.cos(2*math.pi*i/A),(R_+r*math.cos(2*math.pi*j/B))*math.sin(2*math.pi*i/A),r*math.sin(2*math.pi*j/B))) for j in range(B)] for i in range(A)]
        for i in range(A):
            for j in range(B): bm.faces.new((v[i][j],v[(i+1)%A][j],v[(i+1)%A][(j+1)%B],v[i][(j+1)%B]))
    o=mesh(name,f,"06_Graphics",mat); o.location=c; o.rotation_euler=V(nrm).to_track_quat('Z','Y').to_euler(); o.visible_shadow=False; return o
# S04 gravity
dashes("G04_aimline",line04(0),line04(1),1.0,26,WHT,[(483,525)])
curve("G04_arc",[arc04(i/80) for i in range(81)],1.5,YEL,424,525,[(462,525)],lambda f:(BP[f-1][0]+805)/205)
cu=D.objects["G04_arc"].data; fs=list(range(462,526)); key(cu,"bevel_depth",fs,[.0034*(V(PL[f-1])-V(BP[f-1])).length for f in fs]); vis(D.objects["G04_arc"],[(466,525)])
ga=arrow("G04_gravity",1,.085,COR); fs=list(range(432,480)); sz=lambda f:BS[f-1][0]*.058*max(.01,eo(432,440,f))
key(ga,"location",fs,[tuple(V(BP[f-1])+V((0,0,BS[f-1][0]*(.017+.004*math.sin(f*.35))+sz(f)))) for f in fs]); ga.rotation_euler=(0,math.pi/2,0); key(ga,"scale",fs,[(sz(f),)*3 for f in fs]); vis(ga,[(432,479)])
gb=arrow("G04_drop",1,.030,COR); gb.location=tuple(line04(1)+V((4,0,-2))); gb.rotation_euler=(0,math.pi/2,0); fs=list(range(480,526)); key(gb,"scale",fs,[(186*max(.01,eo(480,497,f,5)),186*max(.01,eo(480,486,f)),186*max(.01,eo(480,486,f))) for f in fs]); vis(gb,[(480,525)])
rg=ring("G04_target",arc04(1),5,.9,YEL,(0,1,0)); vis(rg,[(490,525)])
# S05 wind
dashes("G05_straight",(-92,0,1.5),(0,0,1.5),.13,24,WHT,[(526,634)]); curve("G05_bend",[path05(i/60) for i in range(61)],.24,YEL,526,634,[(526,634)],lambda f:(BP[f-1][0]+92)/92)
r1=ring("G05_you",(0,0,.6),1.5,.16,WHT); vis(r1,[(526,634)]); r2=ring("G05_miss",(0,10,.6),1.5,.2,YEL); vis(r2,[(612,634)])
g5=arrow("G05_ten",10,.22,COR); g5.location=(0,0,2.6); fs=list(range(592,635)); key(g5,"scale",fs,[(max(.01,eo(592,612,f)),1,1) for f in fs]); g5.rotation_euler=(0,0,math.pi/2); vis(g5,[(592,634)])
rnd=random.Random(5)
for k in range(16):
    a=arrow(f"G05_wind{k:02d}",6,.16,BLU); x0=rnd.uniform(-88,6); z0=rnd.uniform(2,9); ph=rnd.uniform(0,40); a.rotation_euler=(0,0,math.pi/2); fs=list(range(552,635,2)); tt=[((f*1.15+ph*1.1)%46) for f in fs]
    key(a,"location",fs,[(x0,-24+t_,z0) for t_ in tt],const=[f for f,t_,u_ in zip(fs,tt,tt[1:]+[0]) if u_<t_]); key(a,"color",fs,[(1,1,1,math.sin(math.pi*t_/46)**.7*sm(552,564,f)) for f,t_ in zip(fs,tt)]); vis(a,[(552,634)])
# S06 Earth
E=D.objects["EARTH_ROOT"]; E.rotation_mode="XYZ"; fs=list(range(635,746))
if "e0" not in E: E["e0"]=list(E.rotation_euler)
e0=E["e0"]; key(E,"rotation_euler",fs,[(e0[0],e0[1],e0[2]+math.radians(lp(-14,12,sm(655,735,f)))) for f in fs])
def sphp(az,el,r): az,el=math.radians(az),math.radians(el); return V((r*math.cos(az)*math.cos(el),r*math.sin(az)*math.cos(el),3000+r*math.sin(el)))
curve("G06_turn",[sphp(-78+i,2,10.7) for i in range(58)],.20,COR,676,706,[(676,745)])
hd=mesh("G06_head",lambda bm:bmesh.ops.create_cone(bm,cap_ends=True,segments=24,radius1=.62,radius2=0,depth=1.3),"06_Graphics",COR,False); hd.visible_shadow=False; hd.rotation_mode="QUATERNION"; fs=list(range(676,746)); az=lambda f:-78+57*eo(676,706,f,4)
key(hd,"location",fs,[sphp(az(f)+2.5,2,10.7)[:] for f in fs]); key(hd,"rotation_quaternion",fs,[(sphp(az(f)+3,2,10.7)-sphp(az(f)+2,2,10.7)).to_track_quat('Z','Y')[:] for f in fs]); vis(hd,[(676,745)])
# S07 range line
dashes("G07_line",(SX+9,0,H+.1),(0,0,2.5),.045,330,YEL,[(826,867)]); r7=ring("G07_you",(0,0,3),11,1.3,YEL,(1,0,0)); vis(r7,[(838,867)])
# sound rings: slower than the bullet (S02), then sweeping past YOU (S11)
for k in range(5):
    r_=ring(f"FX_sound{k}",(0,0,0),1,.012,BLU,(1,0,0)); f0=194+k*9; fs=list(range(f0,266)); key(r_,"location",fs,[(SX+.8+.36*(f-f0),0,H+.25) for f in fs]); key(r_,"scale",fs,[(.12+.045*(f-f0),)*3 for f in fs]); key(r_,"color",fs,[(1,1,1,.7*(1-(f-f0)/80)) for f in fs]); vis(r_,[(f0,265)])
for k in range(4):
    r_=ring(f"FX_sweep{k}",(0,0,0),1,.012,BLU,(1,0,0)); f0=1093+k*5; fs=list(range(f0,1123)); key(r_,"location",fs,[(-9+.9*(f-f0),.8,1.3) for f in fs]); key(r_,"scale",fs,[(1.7+.02*(f-f0),)*3 for f in fs]); key(r_,"color",fs,[(1,1,1,.75) for f in fs]); vis(r_,[(f0,1122)])
# S08 force gates
for nm,fc in (("gravity",895),("wind",913),("planet",940)):
    x=b08(fc+3); a=ring(f"G08_{nm}",(x,0,1.6),.36,.014,BLU,(1,0,0)); key(a,"color",[868],[(1,1,1,.8)]); vis(a,[(868,fc+2)]); b_=ring(f"G08_{nm}_ok",(x,0,1.6),.36,.02,GRN,(1,0,0)); fs=list(range(fc+3,fc+24)); key(b_,"scale",fs,[(1+.5*eo(fc+3,fc+20,f),)*3 for f in fs]); key(b_,"color",fs,[(1,1,1,1-(f-fc-3)/21) for f in fs]); vis(b_,[(fc+3,fc+23)])
dashes("G08_path",(-62,0,1.6),(0,0,1.45),.006,150,WHT,[(868,986)])
# ============ scatter: visible only where seen, shadows only near the hero spots
def near(o,x,rad): return math.hypot(o.location.x-x,o.location.y)<rad
for o in D.objects:
    if not o.name.startswith("scat_"): continue
    x=o.location.x; o.visible_shadow=(near(o,0,13) or near(o,SX,11)) ; 
    if x<SX+25: vis(o,[(150,265),(746,867),(1123,1172)])
    elif x<-95: vis(o,[(130,265),(424,525),(746,867),(1123,1185)])
    else: vis(o,[(1,160),(266,360),(526,634),(868,1122),(1172,1185)])
vis(D.objects["YOU_ROOT"],[(1,160),(266,423),(526,634),(868,1122),(1172,1185)]); vis(root,[(150,265),(746,867),(1123,1170)])
# ============ audio + markers + render
try:
    se=sc.sequence_editor_create(); st=se.strips
    for s in list(st): st.remove(s)
    st.new_sound("AUDIO_SYNC",r"D:\3d shorts\sniper\sniper_vo_v3_LOCKED.wav",1,1)
except Exception as e_: print("audio",e_)
sc.render.use_sequencer=False; sc.timeline_markers.clear()
for i,(a,b_) in enumerate(SHOTS): sc.timeline_markers.new(f"S{i+1:02d}",frame=a)
r=sc.render; r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position="START"; sc.eevee.taa_render_samples=16
sc.frame_set(1); bpy.ops.wm.save_mainfile(); print("OK objects",len(D.objects))
