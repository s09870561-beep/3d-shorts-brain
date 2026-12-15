# rigs hand_raw.blend: root + 3 bones on index, middle, ring, little; saves assets/human_base_meshes/hand_rig.blend
import bpy,json,numpy as np,math
from mathutils import Vector as V,Matrix as M
F=json.load(open("D:/3d shorts/_temp/splinter/fingers.json")); names={0:"middle",1:"ring",2:"index",4:"little"}; J={"middle":(.030,.056,.100),"ring":(.029,.054,.096),"index":(.027,.050,.092),"little":(.025,.044,.078)}
H=bpy.data.objects["HAND"]; sc=bpy.context.scene
ar=bpy.data.armatures.new("HAND_RIG"); A=bpy.data.objects.new("HAND_RIG",ar); sc.collection.objects.link(A); bpy.context.view_layer.objects.active=A; bpy.ops.object.mode_set(mode="EDIT")
co=np.empty(len(H.data.vertices)*3); H.data.vertices.foreach_get("co",co); co=co.reshape(-1,3); up=co[co[:,2]>co[:,2].max()-.02].mean(0)
r=ar.edit_bones.new("root"); r.head=V(up); r.tail=V((.405,-.115,.84)); kn={}
for i,nm in names.items():
    ln=F[i]["line"]; s=[q[0] for q in ln]; c=np.array([q[1] for q in ln]); at=lambda x:V([np.interp(x,s,c[:,k]) for k in range(3)])
    d,pp,mc=J[nm]; tp=V(F[i]["tip"]); ok=[k for k in range(len(s)) if np.isfinite(c[k]).all() and s[k]<pp+.018]; dirp=(at(pp+.016)-at(pp)).normalized(); mcp=at(pp)+dirp*(mc-pp); mcp.x=min(mcp.x,.418)
    pts=[mcp,at(pp),at(d),tp]; par=r
    for k,x in enumerate(("1","2","3")):
        e=ar.edit_bones.new(nm+x); e.head=pts[k]; e.tail=pts[k+1]; e.parent=par; par=e
        yv=(e.tail-e.head).normalized(); e.align_roll(V((1,0,0)))     # local +Z = back of the hand
    kn[nm]=[list(q) for q in pts]
bpy.ops.object.mode_set(mode="OBJECT"); bpy.ops.object.select_all(action="DESELECT"); pass
# own weights: position along each finger line, blended at the joints, then smoothed over the surface
fl={k:[np.array(x) for x in v] for k,v in kn.items()}; n=len(co); dist=[];us=[];nmz=list(fl)
for k in nmz:
    P=fl[k]; best=np.full(n,9.); u=np.zeros(n); acc=0.
    for i in range(3):
        a_,b_=P[i],P[i+1]; d_=b_-a_; l_=np.linalg.norm(d_); t=((co-a_)@d_)/l_**2; tc=np.clip(t,-.45 if i==0 else 0,1.5 if i==2 else 1); q=np.linalg.norm(co-a_-tc[:,None]*d_,axis=1); w=q<best; best[w]=q[w]; u[w]=acc+tc[w]*l_; acc+=l_
    dist.append(best); us.append(u)
dist=np.array(dist); near=dist.argmin(0); sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); W=np.zeros((n,13)); bn=["root"]+[k+x for k in nmz for x in "123"]
for j,k in enumerate(nmz):
    P=fl[k]; L1=np.linalg.norm(P[1]-P[0]); L2=L1+np.linalg.norm(P[2]-P[1]); u=us[j]; lim=1-sm(dist[j],.014,.022); me_=(near==j)*lim; w1=sm(u,-.004,.020)*me_; w2=sm(u,L1-.007,L1+.007)*me_; w3=sm(u,L2-.006,L2+.006)*me_; W[:,1+3*j]=w1-w2; W[:,2+3*j]=w2-w3; W[:,3+3*j]=w3
W=np.clip(W,0,1); ed=np.empty(len(H.data.edges)*2,int); H.data.edges.foreach_get("vertices",ed); ed=ed.reshape(-1,2); deg=np.bincount(ed.ravel(),minlength=n)[:,None]
for it in range(14):
    s_=np.zeros_like(W); np.add.at(s_,ed[:,0],W[ed[:,1]]); np.add.at(s_,ed[:,1],W[ed[:,0]]); W=.4*W+.6*s_/deg
W[:,0]=1-W[:,1:].sum(1)
for g,b_ in enumerate(bn):
    vg=H.vertex_groups.new(name=b_); w=W[:,g]
    for i in np.nonzero(w>.002)[0]: vg.add([int(i)],float(w[i]),"REPLACE")
H.parent=A; md=H.modifiers.new("rig","ARMATURE"); md.object=A
def pose(d):
    for b in A.pose.bones: b.rotation_mode="XYZ"; b.rotation_euler=(math.radians(d.get(b.name,0)),0,0)
bpy.ops.wm.save_as_mainfile(filepath="D:/3d shorts/assets/human_base_meshes/hand_rig.blend",compress=True)
pose({"index1":8,"index2":0,"index3":-8,"middle1":-50,"middle2":-65,"middle3":-40,"ring1":-58,"ring2":-65,"ring3":-40,"little1":-60,"little2":-62,"little3":-40})
sc.render.engine="BLENDER_WORKBENCH"; sc.render.resolution_x=600; sc.render.resolution_y=700; cd=bpy.data.cameras.new("c"); cam=bpy.data.objects.new("c",cd); sc.collection.objects.link(cam); sc.camera=cam; cd.type="ORTHO"; cd.ortho_scale=.22; cd.clip_start=.001; sc.display.shading.show_cavity=True
c=V((.42,-.12,.79))
for n,d in(("a",(-1,0,0)),("b",(0,-1,0)),("c",(1,0,0)),("d",(-.5,-.6,-.6))):
    d=V(d).normalized(); cam.location=c+d; cam.rotation_euler=(-d).to_track_quat("-Z","Y").to_euler(); sc.render.filepath=f"D:/3d shorts/_temp/splinter/i_{n}.png"; bpy.ops.render.render(write_still=True)
