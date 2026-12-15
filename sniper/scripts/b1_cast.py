import bpy,re,math,random,pickle
from mathutils import Vector,Matrix,Quaternion
D=bpy.data; sc=bpy.context.scene
SX=-1400.0; H=34.0
def col(n):
    c=D.collections.get(n)
    if not c: c=D.collections.new(n); sc.collection.children.link(c)
    return c
def mv(o,cn):
    for c in list(o.users_collection): c.objects.unlink(o)
    col(cn).objects.link(o)
for n in ("01_Terrain","02_Cutters","03_Characters","04_Props","05_FX","06_Graphics","07_Camera_Light","08_Asset_Anchors"): col(n)
def short(n): return re.sub(r"_\d+$","",n).replace("mixamorig:","")
def Rx(a): return Matrix.Rotation(math.radians(a),3,'X')
def Ry(a): return Matrix.Rotation(math.radians(a),3,'Y')
def Rz(a): return Matrix.Rotation(math.radians(a),3,'Z')
# ---- sample walk
w=D.objects["SRC_walk"]; W=w.matrix_world.to_3x3().normalized()
cyc=[]
Q=Rz(90)
for f in range(1,33):
    sc.frame_set(f); d={}
    for pb in w.pose.bones:
        P=(W@pb.matrix.to_3x3()).normalized(); R=(W@pb.bone.matrix_local.to_3x3()).normalized()
        d[short(pb.name)]=(Q@(P@R.inverted())@Q.inverted())
    cyc.append(d)
for o in list(w.children_recursive)+[w]: D.objects.remove(o)
# ---- clean YOU
def detach(o):
    m=o.matrix_world.copy(); o.parent=None; o.matrix_world=m
you=D.objects["YOU_rig"]
you.animation_data_clear()
detach(you)
for pb in you.pose.bones:
    pb.rotation_mode='QUATERNION'; pb.location=(0,0,0); pb.scale=(1,1,1); pb.rotation_quaternion=(1,0,0,0)
NM={"Object_7":"helmet","Object_9":"head","Object_11":"pack","Object_13":"torso","Object_15":"limbs","Object_17":"finger"}
meshes={k:D.objects[n] for n,k in NM.items()}
for k,o in meshes.items(): o.name="YOU_"+k
for o in list(D.objects):
    if o.type=="EMPTY" and o.name.split(".")[0] in ("Sketchfab_model","Object_2","RootNode","Object_6","Object_8","Object_10","Object_12","Object_14","Object_16","Helmet","Head","Backpack","Torso","Limbs","Finger","4f0d712c42c547d9bc7fa1985841edff") and o.name not in("Sketchfab_model.001","Sketchfab_model.002","RootNode.001","Object_16.001"):
        D.objects.remove(o)
def order(rig):
    out=[]
    def r(b): out.append(b); [r(c) for c in b.children]
    for b in rig.data.bones:
        if not b.parent: r(b)
    return out
def apply_deltas(rig,deltas,Wr):
    """deltas: world-space rotation from the T-pose (rig rest faces +X, left=+Y)"""
    A={}; L={}
    Wi=Wr.inverted()
    for b in order(rig):
        rest=b.matrix_local.to_3x3().normalized()
        base=(A[b.parent.name]@b.parent.matrix_local.to_3x3().normalized().inverted()@rest) if b.parent else rest
        s=short(b.name)
        a=(Wi@deltas[s]@Wr@rest) if s in deltas else base
        A[b.name]=a; L[b.name]=(base.inverted()@a).to_quaternion()
    return L
Wr=you.matrix_world.to_3x3().normalized()
you["Wr"]=[v for r in Wr for v in r]
def setpose(rig,L):
    for n,q in L.items(): rig.pose.bones[n].rotation_quaternion=q
KEEP=[b.name for b in you.data.bones if not re.search("Thumb|Index|Middle|Ring|Pinky|_End|root",b.name)]
table=[]
def jw(rig,s):
    for pb in rig.pose.bones:
        if short(pb.name)==s: return rig.matrix_world@pb.head
for d in cyc:
    L=apply_deltas(you,d,Wr); setpose(you,L); bpy.context.view_layer.update()
    low=min(jw(you,s).z for s in ("LeftToeBase","RightToeBase","LeftFoot","RightFoot","LeftToe_End","RightToe_End"))
    table.append(({n:tuple(L[n]) for n in KEEP},low-you.matrix_world.translation.z,tuple(jw(you,"LeftFoot")),tuple(jw(you,"RightFoot"))))
pickle.dump(table,open(r"D:\3d shorts\sniper\scripts\walk_table.pkl","wb"))
print("stride L foot x range",min(t[2][0] for t in table),max(t[2][0] for t in table),"low",min(t[1] for t in table),max(t[1] for t in table))
# ---- SNIPER: copy, no pack
srig=you.copy(); srig.data=you.data.copy(); srig.name="SNIPER_rig"; col("03_Characters").objects.link(srig)
sm=[]
for k,o in meshes.items():
    if k=="pack": continue
    c=o.copy(); c.data=o.data.copy(); c.name="SNIPER_"+k; c.parent=srig; c.matrix_parent_inverse=o.matrix_parent_inverse.copy()
    col("03_Characters").objects.link(c); sm.append(c)
    for m in c.modifiers:
        if m.type=="ARMATURE": m.object=srig
mv(you,"03_Characters")
for o in meshes.values(): mv(o,"03_Characters")
root=D.objects.new("SNIPER_ROOT",None); col("03_Characters").objects.link(root)
d={"Hips":Ry(90),"Spine":Ry(84),"Spine1":Ry(74),"Spine2":Ry(64),"Neck":Rz(-10)@Ry(38),"Head":Rx(8)@Ry(6),
 "LeftUpLeg":Rz(-13)@Ry(91),"LeftLeg":Rz(-11)@Ry(90),"RightUpLeg":Rz(13)@Ry(91),"RightLeg":Rz(15)@Ry(90),
 "LeftFoot":Rx(72)@Ry(95),"RightFoot":Rx(-72)@Ry(95)}
setpose(srig,apply_deltas(srig,d,Wr)); bpy.context.view_layer.update()
# place: right shoulder just behind butt stock (-0.71,0), hips low
rs=jw(srig,"RightArm"); hp=jw(srig,"Hips")
srig.location+=Vector((-0.70-rs.x,-0.05-rs.y,0.13-hp.z)); bpy.context.view_layer.update()
def ik(sh,t,l1,l2,pole):
    v=t-sh; dd=min(v.length,(l1+l2)*0.995); u=v.normalized(); a=(l1*l1-l2*l2+dd*dd)/(2*dd); h=math.sqrt(max(0,l1*l1-a*a))
    p=(pole-u*pole.dot(u)).normalized(); e=sh+u*a+p*h; return (e-sh).normalized(),(sh+u*dd-e).normalized()
for S,t,pole,sg in (("Right",Vector((-0.30,-0.03,0.10)),Vector((0,-0.8,-0.8)),-1),("Left",Vector((-0.52,0.10,0.11)),Vector((0.2,0.9,-0.7)),1)):
    a,b,c=jw(srig,S+"Arm"),jw(srig,S+"ForeArm"),jw(srig,S+"Hand")
    u,v=ik(a,t,(b-a).length,(c-b).length,pole)
    y=Vector((0,sg,0))
    d[S+"Arm"]=y.rotation_difference(u).to_matrix(); d[S+"ForeArm"]=y.rotation_difference(v).to_matrix(); d[S+"Hand"]=y.rotation_difference(Vector((0.9,-sg*0.35,0.05)).normalized()).to_matrix()
    for fn in ("Index","Middle","Ring","Pinky"):
        for i in (1,2,3): d[f"{S}Hand{fn}{i}"]=y.rotation_difference(Vector((0.6-0.5*i,-sg*0.8,-0.2*i)).normalized()).to_matrix()
setpose(srig,apply_deltas(srig,d,Wr)); bpy.context.view_layer.update()
print("sniper head",jw(srig,"Head"),"hand",jw(srig,"RightHand"),"hips",jw(srig,"Hips"))
# ---- rifle: muzzle to +X, bipod feet on ground
top=D.objects["Sketchfab_model.001"]
for o in list(D.objects):
    if o.name.startswith(".50 BMG"): D.objects.remove(o)
m=top.matrix_world.copy(); top.parent=root; top.matrix_parent_inverse=Matrix(); top.matrix_world=Matrix.Translation((0,0,0.185))@Matrix.Rotation(-math.pi/2,4,'Z')@m
for o in [top]+list(top.children_recursive): mv(o,"04_Props")
# ---- ghillie strips from posed mesh
import bmesh
dg=bpy.context.evaluated_depsgraph_get(); random.seed(4)
pts=[]
for o in sm:
    if o.name.endswith(("finger","head")): continue
    e=o.evaluated_get(dg); me=e.to_mesh(); M=e.matrix_world; N=M.to_3x3()
    for p in me.polygons:
        n=(N@p.normal).normalized(); c=M@p.center
        ar=p.area*(M.median_scale**2)
        if n.z<-0.15 or (c.x>-0.62 and not o.name.endswith("helmet")): continue
        k=ar*5200; k=int(k)+(random.random()<k%1)
        vs=[M@me.vertices[i].co for i in p.vertices]
        for _ in range(k):
            r=[random.random() for _ in vs]; s=sum(r); pts.append((sum((v*(q/s) for v,q in zip(vs,r)),Vector()),n))
    e.to_mesh_clear()
bm=bmesh.new(); cl=bm.loops.layers.color.new("Col")
cols=[(.46,.36,.20),(.36,.30,.15),(.24,.23,.11),(.55,.45,.28),(.30,.22,.12)]
for p,n in pts:
    L=random.uniform(.06,.15); wd=random.uniform(.003,.008)
    t=Vector((random.uniform(-1,.5),random.uniform(-.8,.8),random.uniform(-.5,.35))); t=(t-n*t.dot(n)*.8+n*.35).normalized()
    s=t.cross(n).normalized()*wd; q=p+t*L*.55+n*.012; e=p+t*L+Vector((0,0,-L*.35))
    e.z=max(e.z,.01); c=random.choice(cols); g=random.uniform(.7,1.25)
    v=[bm.verts.new(x) for x in (p-s,p+s,q+s,q-s,e)]
    for fc in (bm.faces.new((v[0],v[1],v[2],v[3])),bm.faces.new((v[3],v[2],v[4]))):
        for l in fc.loops: l[cl]=(c[0]*g,c[1]*g,c[2]*g,1)
me=D.meshes.new("Ghillie"); bm.to_mesh(me); gh=D.objects.new("SNIPER_ghillie",me); col("03_Characters").objects.link(gh)
mt=D.materials.new("M_Ghillie"); mt.use_nodes=True; b=next(n for n in mt.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value=.9
at=mt.node_tree.nodes.new("ShaderNodeVertexColor"); at.layer_name="Col"; mt.node_tree.links.new(at.outputs[0],b.inputs["Base Color"]); me.materials.append(mt)
for o in (srig,gh):
    m=o.matrix_world.copy(); o.parent=root; o.matrix_parent_inverse=Matrix(); o.matrix_world=m
root.location=(SX,0,H)
# ---- character material cleanup: roughness up, no emission
for o in list(meshes.values())+sm:
    for m in o.data.materials:
        for n in m.node_tree.nodes:
            if n.type=="BSDF_PRINCIPLED":
                for l in list(n.inputs["Roughness"].links)+list(n.inputs["Metallic"].links): m.node_tree.links.remove(l)
                n.inputs["Roughness"].default_value=.82; n.inputs["Metallic"].default_value=0; n.inputs["Emission Strength"].default_value=0
    for p in o.data.polygons: p.use_smooth=True
yr=D.objects.new("YOU_ROOT",None); col("03_Characters").objects.link(yr)
m=you.matrix_world.copy(); m.translation=(0,0,0); you.parent=yr; you.matrix_parent_inverse=Matrix(); you.matrix_world=m
yr.rotation_euler=(0,0,math.pi/2)   # faces +Y
print("ghillie strips",len(pts),"objects",len(D.objects))
bpy.ops.wm.save_mainfile()
