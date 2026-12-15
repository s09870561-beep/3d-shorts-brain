# usage: blender -b sniper_v2_base.blend --python v2_hero.py -- <frames csv> <pct> <spp> <tag>
import bpy,math,random,re,sys,bmesh,time,numpy as np
from mathutils import Vector as V,Matrix,Quaternion
A=sys.argv[sys.argv.index("--")+1:]; FR=[int(x) for x in A[0].split(",")]; PCT,SPP,TAG=int(A[1]),int(A[2]),A[3]
D=bpy.data; sc=bpy.context.scene; SX=-1400.0; H=34.0; col=lambda n:D.collections[n]; SD=V(sc["sundir"])
ca=D.objects["Camera"]; rig=D.objects["CAM_RIG_MASTER"]; bu=D.objects["BULLET"]; you=D.objects["YOU_rig"]; yr=D.objects["YOU_ROOT"]
ca.parent=rig; ca.matrix_parent_inverse=Matrix(); ca.location=(0,0,0); ca.rotation_mode="XYZ"; ca.rotation_euler=(0,0,0); rig.rotation_mode="QUATERNION"; cd=ca.data
# ================= posing (angles in the soldier's own space: +X forward, +Y left)
Rx=lambda a:Matrix.Rotation(math.radians(a),3,'X'); Ry=lambda a:Matrix.Rotation(math.radians(a),3,'Y'); Rz=lambda a:Matrix.Rotation(math.radians(a),3,'Z')
short=lambda n:re.sub(r"_\d+$","",n).replace("mixamorig:","")
Wr=Matrix([you["Wr"][0:3],you["Wr"][3:6],you["Wr"][6:9]])
def pose(d):
    Aw={}; Wi=Wr.inverted(); st=[b for b in you.data.bones if not b.parent]
    while st:
        b=st.pop(0); st+=list(b.children); rest=b.matrix_local.to_3x3().normalized()
        base=(Aw[b.parent.name]@b.parent.matrix_local.to_3x3().normalized().inverted()@rest) if b.parent else rest
        a=(Wi@d[short(b.name)]@Wr@rest) if short(b.name) in d else base; Aw[b.name]=a
        pb=you.pose.bones[b.name]; pb.rotation_mode="QUATERNION"; pb.rotation_quaternion=(base.inverted()@a).to_quaternion()
def arms(d,l,r):
    """l/r = (abduct, upper swing fwd, elbow bend, inward)"""
    for S,sg,(ab,up,eb,inw) in (("Left",1,l),("Right",-1,r)):
        dn=Rx(-sg*(90-ab)); d[S+"Arm"]=Ry(-up)@dn; C1=Rz(sg*40); C2=Rz(sg*66); d[S+"ForeArm"]=Rz(-sg*inw)@Ry(-up-eb)@Rx(-sg*(90-ab*.4))@C1; h=Rz(-sg*inw)@Ry(-up-eb-4)@Rx(-sg*(92-ab*.4)); d[S+"Hand"]=h@C2   # rest pose has bent elbows/wrists
        d[S+"HandThumb1"]=h@Rx(-sg*8)@Rz(sg*20)@C2
        for k,fn in enumerate(("Index","Middle","Ring","Pinky")):
            for i in (1,2,3): d[f"{S}Hand{fn}{i}"]=h@Rx(-sg*(19+5*k)*i)@C2
STAND={"Hips":Rz(4)@Rx(2),"Spine":Rz(2)@Ry(2),"Spine1":Ry(3),"Spine2":Rz(-3)@Ry(4),"Neck":Ry(7),"Head":Rz(-10)@Ry(3),
 "LeftUpLeg":Rx(5)@Ry(-3)@Rz(8),"LeftLeg":Rx(3)@Ry(6)@Rz(8),"LeftFoot":Rz(14),"RightUpLeg":Rx(-6)@Ry(-9)@Rz(-10),"RightLeg":Rx(-4)@Ry(11)@Rz(-10),"RightFoot":Rz(-18)}
arms(STAND,(13,-2,16,6),(15,3,20,8))
STEP={"Hips":Rz(-6)@Ry(3),"Spine":Rz(-2)@Ry(5),"Spine1":Rz(2)@Ry(7),"Spine2":Rz(6)@Ry(8),"Neck":Rz(3)@Ry(9),"Head":Ry(4),
 "LeftUpLeg":Rx(2)@Ry(-24),"LeftLeg":Rx(1)@Ry(-6),"LeftFoot":Rz(6)@Ry(-1),"RightUpLeg":Rx(-3)@Ry(13),"RightLeg":Rx(-2)@Ry(40),"RightFoot":Rz(-8)@Ry(38),"RightToeBase":Rz(-8)@Ry(4)}
arms(STEP,(13,-20,10,4),(14,17,22,10))
def foot(y,faceY=0.0,gz=.02):
    yr.rotation_euler=(0,0,math.pi/2+math.radians(faceY)); yr.location=(0,y,0); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); o=D.objects["YOU_limbs"].evaluated_get(dg); m=o.to_mesh(); z=min((o.matrix_world@v.co).z for v in m.vertices); o.to_mesh_clear()
    yr.location.z=gz-z; bpy.context.view_layer.update()
# ================= materials for air and ghost
def newmat(n):
    m=D.materials.get(n)
    if m: D.materials.remove(m)
    m=D.materials.new(n); m.use_nodes=True; m.node_tree.nodes.clear(); return m,m.node_tree.nodes.new,m.node_tree.links.new
def math_(N,L,op,a,b=None):
    m=N("ShaderNodeMath"); m.operation=op; m.use_clamp=op!="EXPONENT"
    for i,v in enumerate((a,b)):
        if v is None: continue
        if hasattr(v,"links"): L(v,m.inputs[i])
        else: m.inputs[i].default_value=v
    return m.outputs[0]
def air(name,ior,x0,x1,edge,gain,turb=0):
    """thin refracting shell: bends the background, faint bright edge like a schlieren photo; fades x0->x1 (object X)"""
    m,N,L=newmat(name); o=N("ShaderNodeOutputMaterial"); rf=N("ShaderNodeBsdfRefraction"); rf.inputs["IOR"].default_value=ior; rf.inputs["Roughness"].default_value=0; tr=N("ShaderNodeBsdfTransparent"); em=N("ShaderNodeEmission"); em.inputs[0].default_value=(1,.93,.82,1); em.inputs[1].default_value=edge
    tc=N("ShaderNodeTexCoord"); sp=N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); mr=N("ShaderNodeMapRange"); mr.inputs[1].default_value=x0; mr.inputs[2].default_value=x1; mr.interpolation_type="SMOOTHSTEP"; L(sp.outputs[0],mr.inputs[0])
    lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5; fc=math_(N,L,"POWER",lw.outputs["Facing"],14.0 if not turb else 4.0); al=math_(N,L,"MULTIPLY",fc,mr.outputs[0]); al=math_(N,L,"MULTIPLY",al,gain)
    if turb:
        n=N("ShaderNodeTexNoise"); n.inputs["Scale"].default_value=turb; n.inputs["Detail"].default_value=3; mp=N("ShaderNodeMapping"); mp.inputs["Scale"].default_value=(.35,1,1); L(tc.outputs["Object"],mp.inputs[0]); L(mp.outputs[0],n.inputs["Vector"]); bp=N("ShaderNodeBump"); bp.inputs["Strength"].default_value=.5; bp.inputs["Distance"].default_value=.004; L(n.outputs[0],bp.inputs["Height"]); L(bp.outputs[0],rf.inputs["Normal"])
        r2=N("ShaderNodeMapRange"); r2.inputs[1].default_value=.45; r2.inputs[2].default_value=.62; L(n.outputs[0],r2.inputs[0]); al=math_(N,L,"MULTIPLY",al,r2.outputs[0])
    m1=N("ShaderNodeMixShader"); L(al,m1.inputs[0]); L(tr.outputs[0],m1.inputs[1]); L(em.outputs[0],m1.inputs[2]); L(m1.outputs[0],o.inputs[0]); m.surface_render_method="BLENDED"; return m
def lathe(name,prof,seg,mat,parent=None,wob=0):
    bm=bmesh.new(); rs=[]; rn=random.Random(3)
    for x,r in prof: rs.append([bm.verts.new((x,(r*(1+wob*math.sin(x*90+3*2*math.pi*i/seg)*.5+wob*rn.uniform(-.2,.2)))*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg))) for i in range(seg)])
    for a,b in zip(rs,rs[1:]):
        for i in range(seg): bm.faces.new((a[i],a[(i+1)%seg],b[(i+1)%seg],b[i])).smooth=True
    m=D.meshes.new(name); bm.to_mesh(m); bm.free(); o=D.objects.new(name,m); col("05_FX").objects.link(o); m.materials.append(mat); o.visible_shadow=False
    if parent: o.parent=parent
    return o
# Mach ~1.2-2.5 waves: nose cone, shoulder cone, tail cone, then a turbulent wake
shock=[]
for nm,x0,r0,ang,Ln,g_ in (("nose",.0360,.0004,27,.06,.10),):
    t=math.tan(math.radians(ang)); shock.append(lathe("FX_shock_"+nm,[(x0-Ln*k/24,r0+Ln*k/24*t*(1-.16*k/24)) for k in range(25)],72,air("FX_Shock_"+nm,1.02,x0-Ln,x0,1.5,g_),bu))
# no wake mesh: it read as glass
def ghostmat():
    m,N,L=newmat("FX_Ghost"); o=N("ShaderNodeOutputMaterial"); e=N("ShaderNodeEmission"); e.inputs[0].default_value=(.80,.92,1,1); e.inputs[1].default_value=2.0; t=N("ShaderNodeBsdfTransparent"); lw=N("ShaderNodeLayerWeight"); lw.inputs[0].default_value=.5
    a=math_(N,L,"POWER",lw.outputs["Facing"],4.5); a=math_(N,L,"MULTIPLY",a,.92); a=math_(N,L,"ADD",a,.008); oi=N("ShaderNodeObjectInfo"); a=math_(N,L,"MULTIPLY",a,oi.outputs["Alpha"])
    x=N("ShaderNodeMixShader"); L(a,x.inputs[0]); L(t.outputs[0],x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],o.inputs[0]); m.surface_render_method="BLENDED"; m.use_transparency_overlap=False; m.use_backface_culling=True; return m
def ghost():
    """merged shell of the standing pose"""
    dg=bpy.context.evaluated_depsgraph_get(); bm=bmesh.new(); gm=ghostmat()
    for o in D.objects:
        if o.name.startswith("YOU_") and o.type=="MESH":
            e=o.evaluated_get(dg); m=D.meshes.new_from_object(e); m.transform(e.matrix_world); bm.from_mesh(m); D.meshes.remove(m)
    bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); m=D.meshes.new("GHOST"); bm.to_mesh(m); bm.free(); m.materials.clear(); m.materials.append(gm)
    for p in m.polygons: p.use_smooth=True; p.material_index=0
    g=D.objects.new("GHOST",m); col("05_FX").objects.link(g); g.visible_shadow=False; return g
def dustvol(name,c,size,dens,nscale,seed,col_=(.86,.70,.52)):
    """bounded, sun-lit dust cloud (noise-eroded ellipsoid)"""
    m,N,L=newmat("V_"+name); o=N("ShaderNodeOutputMaterial"); v=N("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value=(*col_,1); v.inputs["Anisotropy"].default_value=.45; tc=N("ShaderNodeTexCoord")
    ln=N("ShaderNodeVectorMath"); ln.operation="LENGTH"; L(tc.outputs["Object"],ln.inputs[0]); n=N("ShaderNodeTexNoise"); n.noise_dimensions="4D"; n.inputs["W"].default_value=seed; n.inputs["Scale"].default_value=nscale; n.inputs["Detail"].default_value=5; n.inputs["Roughness"].default_value=.58; L(tc.outputs["Object"],n.inputs["Vector"])
    a=N("ShaderNodeMath"); a.operation="MULTIPLY_ADD"; a.inputs[1].default_value=-1.0; a.inputs[2].default_value=.72; L(ln.outputs["Value"],a.inputs[0]); b=N("ShaderNodeMath"); b.operation="MULTIPLY_ADD"; b.inputs[1].default_value=1.9; b.inputs[2].default_value=-.95; L(n.outputs[0],b.inputs[0]); s=N("ShaderNodeMath"); s.operation="ADD"; L(a.outputs[0],s.inputs[0]); L(b.outputs[0],s.inputs[1]); mr=N("ShaderNodeMapRange"); mr.name="DEN"; n.name="NZ"; mr.inputs[2].default_value=.45; mr.inputs[4].default_value=dens; L(s.outputs[0],mr.inputs[0]); L(mr.outputs[0],v.inputs["Density"]); L(v.outputs[0],o.inputs["Volume"])
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); me=D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); ob=D.objects.new(name,me); col("05_FX").objects.link(ob); ob.location=c; ob.scale=size; return ob
def motes(name,c,ext,n,s0,s1,seed):
    """airborne sand grains"""
    r=random.Random(seed); bm=bmesh.new()
    for _ in range(n):
        p=V(c)+V([r.uniform(-1,1)*e for e in ext]); s=s0*(s1/s0)**(r.random()**2); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=s,matrix=Matrix.Translation(p)@Matrix.Diagonal((1,r.uniform(.5,1),r.uniform(.5,1),1)))
    m=D.materials.get("M_Grain") or D.materials.new("M_Grain"); m.use_nodes=True; b=next(x for x in m.node_tree.nodes if x.type=="BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value=(.78,.60,.40,1); b.inputs["Roughness"].default_value=.6; b.inputs["Emission Color"].default_value=(1,.80,.55,1); b.inputs["Emission Strength"].default_value=.55
    me=D.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o=D.objects.new(name,me); col("05_FX").objects.link(o); o.visible_shadow=False; return o
# ================= camera / motion helpers
def keys(o,path,f,vals):
    for k,v in zip((f-1,f,f+1),vals): setattr(o,path,v); o.keyframe_insert(path,frame=k)
    from bpy_extras import anim_utils
    act=o.animation_data.action; cb=anim_utils.action_get_channelbag_for_slot(act,o.animation_data.action_slot)
    for fc in cb.fcurves:
        for kp in fc.keyframe_points: kp.interpolation="LINEAR"
def aim(p,t,roll=0): return (V(t)-V(p)).to_track_quat('-Z','Y')@Quaternion((0,0,1),math.radians(roll))
def shot(f,bp,bd,bs,bv,cp,ct,lens,foc,fst,cv=(0,0,0),roll=0,spin=0):
    bu.scale=(bs,)*3; q=V(bd).to_track_quat('X','Z'); keys(bu,"location",f,[V(bp)+V(bv)*k for k in(-1,0,1)]); bu.rotation_quaternion=q@Quaternion((1,0,0),spin)
    keys(rig,"location",f,[V(cp)+V(cv)*k for k in(-1,0,1)]); rig.rotation_quaternion=aim(cp,ct,roll); cd.lens=lens; cd.dof.use_dof=foc>0; cd.dof.focus_distance=foc or 10; cd.dof.aperture_fstop=fst; cd.clip_start=.02; cd.clip_end=9000
def place(c,t,lens,sx,sy,dist,toward,ang,roll=0):
    """bullet centre at screen (sx,sy from top-left, 0..1), its nose pointing on screen toward `toward`, turned `ang` deg from the view axis (+ = flying away, - = flying at the lens)"""
    q=aim(c,t,roll); k=18/lens; X=lambda x,y,z:V((x-.5)*2*k*z*9/16*V((1,0,0))+(.5-y)*2*k*z*V((0,1,0))+V((0,0,-z))); p=V(c)+q@X(sx,sy,dist)
    u=V(((toward[0]-sx)*9/16,-(toward[1]-sy),0)).normalized(); a=math.radians(abs(ang)); d=u*math.sin(a)+V((0,0,-math.cos(a) if ang>0 else math.cos(a))); ray=X(sx,sy,dist).normalized(); d=V((0,0,-1)).rotation_difference(ray)@d; return p,(q@d).normalized()
def lookat_screen(c,P,lens,sx,sy):
    """aim point so world point P lands at screen (sx,sy)"""
    c,P=V(c),V(P); t=P.copy()
    for _ in range(12):
        q=aim(c,t); l=q.inverted()@(P-c); k=18/lens; x=.5+l.x/-l.z/(2*k)*16/9; y=.5-l.y/-l.z/(2*k); z=-l.z; t=t+q@V(((x-sx)*2*k*z*9/16,(sy-y)*2*k*z,0))
    return t
def card(name,loc,target,size,e,color,objs):
    """small soft light that only touches the given objects"""
    l=D.lights.new(name,"AREA"); l.shape="DISK"; l.size=size; l.energy=e; l.color=color; l.use_shadow=False; o=D.objects.new(name,l); col("07_Camera_Light").objects.link(o); o.location=loc; o.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    c=D.collections.new("LL_"+name); [c.objects.link(x) for x in objs]; o.light_linking.receiver_collection=c; return o
def only(names):
    for o in list(col("05_FX").objects):
        if o is bu or o in shock: continue
        o.hide_render=o.name not in names
exec(compile(open(r"D:\3d shorts\sniper\scripts\v2_shots.py",encoding="utf8").read(),"shots","exec"),globals())
for a_,v_ in (("volumetric_tile_size","4"),("volumetric_samples",96),("use_volumetric_shadows",True)):
    try: setattr(sc.eevee,a_,v_)
    except Exception as x_: print("vol",x_)
r=sc.render; r.resolution_percentage=PCT; sc.eevee.taa_render_samples=SPP; r.image_settings.media_type="IMAGE"; r.image_settings.file_format="PNG"; r.image_settings.color_management="FOLLOW_SCENE"; r.use_sequencer=False
import os
for f in FR:
    setup[f]()
    for k_ in os.environ.get("T","").split(";"):
        if k_: exec(k_)
    sc.frame_set(f); r.filepath=rf"D:\3d shorts\_temp\sniper_v2\{TAG}_{f:04d}.png"; t0=time.time(); bpy.ops.render.render(write_still=True); print("RENDERED",f,round(time.time()-t0,1),"s",flush=True)
