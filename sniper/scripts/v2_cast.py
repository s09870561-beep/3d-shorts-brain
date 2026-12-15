# runs at the end of v2_base.py: boots, cuffs, flag, fine ground
import re,sys; sys.path.insert(0,r"D:\3d shorts\sniper\scripts"); import v2_ground as VG
sst=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
# ---------- flag and rank colours -> camouflage from the same texture
im=D.images["mat0.003_baseColor.png"]; w_,h_=im.size; a=np.empty(w_*h_*4,np.float32); im.pixels.foreach_get(a); a=a.reshape(h_,w_,4)[::-1].copy()
a[350:680,1895:2048,:3]=a[1240:1570,300:453,:3]; im.pixels.foreach_set(a[::-1].ravel()); im.update(); im.pack(); print("flag covered")
# ---------- real boots
you=D.objects["YOU_rig"]; yr=D.objects["YOU_ROOT"]; yr.location=(0,0,0); yr.rotation_euler=(0,0,0); you.data.pose_position="REST"; bpy.context.view_layer.update()
sh=lambda n:re.sub(r"_\d+$","",n).replace("mixamorig:",""); BN={sh(b.name):b.name for b in you.data.bones}; lim=D.objects["YOU_limbs"]
with D.libraries.load(r"D:\3d shorts\assets\sketchfab\sniper_boots.blend") as (s,d): d.objects=[n for n in s.objects]
src=[o for o in d.objects if o]; [sc.collection.objects.link(o) for o in src]; bpy.context.view_layer.update()
M=lim.matrix_world.copy(); Mi=M.inverted(); P=[M@v.co for v in lim.data.vertices]; zf=min(p.z for p in P); sc["floor"]=zf
# pull trouser cuffs down over the collar, remove the old foot
for v,p in zip(lim.data.vertices,P):
    z=p.z-zf; 
    if z>.265 and z<.62: v.co=Mi@V((p.x,p.y,p.z-.045*(1-float(sst(.30,.60,z)))))
bm=bmesh.new(); bm.from_mesh(lim.data); bm.verts.ensure_lookup_table(); kill=[bm.verts[i] for i,p in enumerate(P) if p.z-zf<.215]; bmesh.ops.delete(bm,geom=kill,context="VERTS"); bm.to_mesh(lim.data); bm.free()
for side,tag,sg in (("Right","001",-1),("Left","002",1)):
    parts=[o for o in src if o.type=="MESH" and o.name.startswith("laces_mesh."+tag)]; pts=np.array([(o.matrix_world@v.co)[:] for o in parts if "sole" in o.name for v in o.data.vertices]); c=pts[:,:2].mean(0); u,s_,vt=np.linalg.svd(pts[:,:2]-c,full_matrices=False); ax=vt[0]; ax=ax if ax[1]<0 else -ax     # toes point to -Y in the asset
    q=pts[:,:2]-c; t=q@ax; lat=q@np.array([-ax[1],ax[0]]); k=.312/(t.max()-t.min()); z0=pts[:,2].min(); bm=bmesh.new(); mats=[]; uvs=None
    for o in parts:
        me=o.data.copy(); Mo=o.matrix_world
        for v in me.vertices:
            p=Mo@v.co; d2=np.array([p.x,p.y])-c; z=(p.z-z0)*k; z=z if z<.10 else .10+(z-.10)*1.32; v.co=((d2@ax-t.min())*k-.112, (d2@np.array([-ax[1],ax[0]])-(lat.max()+lat.min())/2)*k+sg*.120, zf+z)
        for p_ in me.polygons: p_.material_index=len(mats)
        mats.append(o.data.materials[0]); bm.from_mesh(me); D.meshes.remove(me)
    me=D.meshes.new("YOU_boot"+side); [me.materials.append(m) for m in mats]; bm.to_mesh(me); bm.free(); [setattr(p_,"use_smooth",True) for p_ in me.polygons]
    if "custom_normal" in me.attributes: me.attributes.remove(me.attributes["custom_normal"])
    b=D.objects.new("YOU_boot"+side,me); col("03_Characters").objects.link(b); b.parent=you; b.matrix_parent_inverse=you.matrix_world.inverted()
    gs={n:b.vertex_groups.new(name=BN[side+n]) for n in ("Leg","Foot","ToeBase")}
    for v in me.vertices:
        z=v.co.z-zf; wl=float(sst(.15,.25,z)); wt=float(sst(.085,.150,v.co.x))*(1-float(sst(.10,.14,z))); 
        for n,x in (("Leg",wl),("ToeBase",(1-wl)*wt),("Foot",(1-wl)*(1-wt))):
            if x>0: gs[n].add([v.index],x,"REPLACE")
    md=b.modifiers.new("arm","ARMATURE"); md.object=you
    print("boot",side,"faces",len(me.polygons),"flip check",[round(x,3) for x in (min(v.co.x for v in me.vertices),max(v.co.x for v in me.vertices),max(v.co.z for v in me.vertices)-zf)])
for m in {m for o in D.objects if o.name.startswith("YOU_boot") for m in o.data.materials}:
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; pb=next(n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"); pb.inputs["Emission Strength"].default_value=0
    for nm,lo,hi in (("Roughness",.60,.92),):
        lk=pb.inputs[nm].links
        if lk: r_=N("ShaderNodeMapRange"); r_.inputs[3].default_value=lo; r_.inputs[4].default_value=hi; L(lk[0].from_socket,r_.inputs[0]); L(r_.outputs[0],pb.inputs[nm])
    lk=pb.inputs["Base Color"].links
    if lk: # dust settles low and in the creases; slightly darker leather above
        s0=lk[0].from_socket; hv=N("ShaderNodeHueSaturation"); hv.inputs["Value"].default_value=.80; hv.inputs["Saturation"].default_value=1.15; L(s0,hv.inputs["Color"]); tc=N("ShaderNodeTexCoord"); sp=N("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"],sp.inputs[0]); ns=N("ShaderNodeTexNoise"); ns.inputs["Scale"].default_value=38; ns.inputs["Detail"].default_value=5; L(tc.outputs["Object"],ns.inputs["Vector"])
        zz=N("ShaderNodeMapRange"); zz.inputs[1].default_value=zf+.11; zz.inputs[2].default_value=zf; L(sp.outputs[2],zz.inputs[0]); mu=N("ShaderNodeMath"); mu.operation="MULTIPLY"; L(zz.outputs[0],mu.inputs[0]); L(ns.outputs[0],mu.inputs[1]); mm=N("ShaderNodeMath"); mm.operation="MULTIPLY"; mm.inputs[1].default_value=1.25; mm.use_clamp=True; L(mu.outputs[0],mm.inputs[0])
        mx_=N("ShaderNodeMix"); mx_.data_type="RGBA"; c_=[i for i in mx_.inputs if i.type=="RGBA"]; c_[1].default_value=(.46,.32,.20,1); L(hv.outputs[0],c_[0]); L(mm.outputs[0],mx_.inputs[0]); L(next(o for o in mx_.outputs if o.type=="RGBA"),pb.inputs["Base Color"])
for o in src: D.objects.remove(o)
you.data.pose_position="POSE"
# ---------- ground: macro patch from the shared function, fine patch under the feet
for n in ("PATCH",): D.objects.remove(D.objects[n])
xs=np.arange(-21,13,.05); ys=np.arange(-9,11,.05); X,Y=np.meshgrid(xs,ys,indexing="ij"); hole=np.clip(np.minimum.reduce([X+1.9,2.6-X,Y+1.9,2.9-Y])/.25,0,1); Z=VG.G(X,Y)-.035*hole; grid("PATCH",X,Y,Z,mt)
st=.011; xs=np.arange(-2.0,2.7,st); ys=np.arange(-2.0,3.0,st); X,Y=np.meshgrid(xs,ys,indexing="ij")
di=D.images.load(TX+"gravelly_sand_disp_2k.jpg",check_existing=True); iw,ih=di.size; dp=np.empty(iw*ih*4,np.float32); di.pixels.foreach_get(dp); dp=dp.reshape(ih,iw,4)[:,:,0]
def samp(x,y,s): 
    u=(x/s%1)*iw; v=(y/s%1)*ih; i=u.astype(int)%iw; j=v.astype(int)%ih; fu,fv=u%1,v%1; return (dp[j,i]*(1-fu)+dp[j,(i+1)%iw]*fu)*(1-fv)+(dp[(j+1)%ih,i]*(1-fu)+dp[(j+1)%ih,(i+1)%iw]*fu)*fv
ed=np.clip(np.minimum.reduce([X+2.0,2.7-X,Y+2.0,3.0-Y])/.30,0,1); mic=(samp(X,Y,2.5)-dp.mean())*.022
def dent(Z,key,depth):
    d=VG.sole_mask(X,Y,key); inn=1-sst(-.012,.004,d); rim=np.exp(-((d-.016)/.011)**2); return Z-depth*inn+depth*.62*rim*(.7+.5*np.sin(X*61+1.7*np.sin(Y*47)))
base=VG.G(X,Y)+.003+mic*ed; smooth=VG.G(X,Y)+.003
def press(Z,keys):
    for k in keys: 
        ins=1-sst(-.02,.03,VG.sole_mask(X,Y,k)); Z=Z*(1-ins)+(smooth)*ins; Z=dent(Z,k,.013)
    return Z
Z0=press(base.copy(),("L0","R0")); Z1=press(Z0.copy(),("L1",)); Z0=Z0*ed+(VG.G(X,Y)-.004)*(1-ed); Z1=Z1*ed+(VG.G(X,Y)-.004)*(1-ed)
fo=grid("FINE",X,Y,Z0,mt); fo.shape_key_add(name="Basis"); k_=fo.shape_key_add(name="land"); co=np.stack([X,Y,Z1],-1).reshape(-1,3).astype(np.float32); k_.data.foreach_set("co",co.ravel()); k_.value=0; print("FINE",len(fo.data.polygons))

# ---------- bare trigger finger -> glove, blink shape key
gm=D.materials.new("M_GloveTip"); gm.use_nodes=True; g_=next(n for n in gm.node_tree.nodes if n.type=="BSDF_PRINCIPLED"); g_.inputs["Base Color"].default_value=(.155,.135,.095,1); g_.inputs["Roughness"].default_value=.85
for n in ("YOU_finger","SNIPER_finger"): D.objects[n].data.materials.clear(); D.objects[n].data.materials.append(gm)
hd_=D.objects["YOU_head"]; me=hd_.data; uvl=me.uv_layers.active.data; vuv={}
for l in me.loops: vuv.setdefault(l.vertex_index,[]).append(tuple(uvl[l.index].uv))
ec={}
for p_ in me.polygons:
    for e_ in p_.edge_keys: ec[e_]=ec.get(e_,0)+1
eyev={v for v,u_ in vuv.items() if any(q[0]<.315 and q[1]>.855 for q in u_)}; print("blink eye verts",len(eyev),[[(round(q[0]*1024),round((1-q[1])*1024)) for q in vuv[v]] for v in list(eyev)[:6]]); hd_.shape_key_add(name="Basis"); kb=hd_.shape_key_add(name="blink"); Mh=hd_.matrix_world; you.data.pose_position="REST"; bpy.context.view_layer.update(); Mh=hd_.matrix_world.copy(); Mhi=Mh.inverted(); nb=0
for x0,x1 in ((370,440),(585,655)):
    rv=[(v,next(u for u in vuv[v] if x0<u[0]*1024<x1 and 660<(1-u[1])*1024<705)) for v in eyev if any(x0<u[0]*1024<x1 and 660<(1-u[1])*1024<705 for u in vuv.get(v,[]))]
    if not rv: print("NO RIM"); continue
    W_={v:Mh@me.vertices[v].co for v,_ in rv}; ys=sorted(rv,key=lambda r:W_[r[0]].y); a_,b_=W_[ys[0][0]],W_[ys[-1][0]]
    line=lambda y:a_.z+(b_.z-a_.z)*(y-a_.y)/(b_.y-a_.y); up=[v for v,_ in rv if W_[v].z>line(W_[v].y)+1e-5]; lo=[v for v,_ in rv if W_[v].z<line(W_[v].y)-1e-5]; print("blink rim",len(rv),"up",len(up),"lo",len(lo),"width mm",round((b_-a_).length*1000,1),"open mm",round((max(W_[v].z for v in up)-min(W_[v].z for v in lo))*1000,1))
    lows=sorted([W_[v] for v in lo]+[a_,b_],key=lambda q:q.y); 
    def lowz(y):
        for p0,p1 in zip(lows,lows[1:]):
            if p0.y<=y<=p1.y: return p0.lerp(p1,(y-p0.y)/max(1e-9,p1.y-p0.y))
        return lows[0]
    for v in up:
        t_=lowz(W_[v].y); q=V((max(t_.x,W_[v].x)+.0012,W_[v].y,t_.z-.0004)); kb.data[v].co=Mhi@q; nb+=1
print("blink verts",nb); you.data.pose_position="POSE"
for o_ in (D.objects["YOU_rig"],): pass
