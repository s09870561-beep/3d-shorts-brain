# Veins reel: shared helpers, exec'd into one namespace by every build script.
# Units: 1 Blender unit = 1 mm. Vein runs along +X (toward the heart). Cutaway plane is y = 0, camera looks along +Y.
exec(open("D:/3d shorts/dragon/scripts/lib.py").read())          # coll, link, mesh, empty, NT, append, ss, aim
ROOT="D:/3d shorts/"; VD=ROOT+"veins/"; TMP=ROOT+"_temp/veins/"; os.makedirs(TMP,exist_ok=True)
sc=bpy.context.scene; r=sc.render
COLLS=("01_Tissue","02_Vein","03_Blood","04_Needle","05_Arm","06_FX","07_Camera_Light","08_Asset_Anchors")
def setup_scene():
    try: r.engine="BLENDER_EEVEE_NEXT"
    except TypeError: r.engine="BLENDER_EEVEE"
    r.resolution_x=1080; r.resolution_y=1920; r.fps=30; sc.frame_start=1; sc.frame_end=1076; r.use_persistent_data=True
    vs_=sc.view_settings; sc.display_settings.display_device="sRGB"; vs_.view_transform="AgX"
    for l in("AgX - Medium High Contrast","Medium High Contrast"):
        try: vs_.look=l; break
        except TypeError: pass
    im=r.image_settings
    try: im.media_type="IMAGE"
    except Exception: pass
    im.file_format="PNG"; im.color_mode="RGB"; im.color_management="FOLLOW_SCENE"; im.compression=15
    e_=sc.eevee
    for k,v in dict(use_raytracing=True,ray_tracing_method="SCREEN",use_fast_gi=True,fast_gi_method="AMBIENT_OCCLUSION_ONLY",fast_gi_distance=.8,
                    use_shadows=True,shadow_ray_count=2,shadow_step_count=6,shadow_resolution_scale=1.,light_threshold=.03,taa_render_samples=24,use_volumetric_shadows=False).items():
        try: setattr(e_,k,v)
        except Exception as x: print("eevee",k,x)
    rt=e_.ray_tracing_options
    for k,v in dict(resolution_scale="2",screen_trace_quality=.5,screen_trace_thickness=.3,trace_max_roughness=.5,use_denoise=True).items():
        try: setattr(rt,k,v)
        except Exception as x: print("rt",k,x)
    for c in COLLS: coll(c)
def wipe(*colls):
    """remove every object in these collections (and orphan meshes/materials)"""
    for c in colls:
        for o in list(coll(c).objects): D.objects.remove(o,do_unlink=True)
    for blk in (D.meshes,D.materials,D.node_groups,D.curves,D.lights):
        for x in list(blk):
            if x.users==0: blk.remove(x)
def rig():
    RIG=D.objects.get("CAM_RIG_MASTER") or empty("CAM_RIG_MASTER","07_Camera_Light"); RIG.rotation_mode="QUATERNION"
    CAM=D.objects.get("Camera")
    if CAM is None or CAM.type!="CAMERA":
        cd=D.cameras.new("Camera"); CAM=D.objects.new("Camera",cd); link(CAM,"07_Camera_Light")
    for c in list(CAM.users_collection):
        if c.name!="07_Camera_Light": c.objects.unlink(CAM)
    if "07_Camera_Light" not in [c.name for c in CAM.users_collection]: link(CAM,"07_Camera_Light")
    CAM.parent=RIG; CAM.location=(0,0,0); CAM.rotation_euler=(0,0,0); sc.camera=CAM; cd=CAM.data
    cd.sensor_fit="VERTICAL"; cd.sensor_height=36; cd.sensor_width=20.25; cd.clip_start=.05; cd.clip_end=5000
    return RIG,CAM,cd
def cam(p,t,lens,foc=0.,fst=2.8,roll=0.):
    RIG,CAM,cd=rig(); RIG.location=V(p); RIG.rotation_quaternion=aim(p,t,roll); cd.lens=lens
    cd.dof.use_dof=foc>0; cd.dof.focus_distance=foc or 10; cd.dof.aperture_fstop=fst
def P(n,v): sc[n]=float(v)
def light(nm,kind,loc,e,col_,rad=.2,aim_at=None,shadow=True,spot=None):
    o=D.objects.get(nm)
    if not o: l=D.lights.new(nm,kind); o=D.objects.new(nm,l); link(o,"07_Camera_Light")
    o.location=loc; o.data.energy=e; o.data.color=col_; o.data.use_shadow=shadow
    if kind in("POINT","SPOT"): o.data.shadow_soft_size=rad
    if kind=="AREA": o.data.size=rad
    if kind=="SUN": o.data.angle=R(rad)
    if spot and kind=="SPOT": o.data.spot_size=R(spot); o.data.spot_blend=1.
    if aim_at is not None: o.rotation_mode="QUATERNION"; o.rotation_quaternion=aim(loc,aim_at)
    o.hide_render=e<=0; return o
def kelvin(k):
    """approximate blackbody colour, kept below 1.0"""
    t=k/100.
    r_=1. if t<=66 else min(1,1.293*((t-60)**-.1332))
    g_=min(1,.39*math.log(t)-.6318) if t<=66 else min(1,1.1299*((t-60)**-.0755))
    b_=1. if t>=66 else (0. if t<=19 else min(1,.5432*math.log(t-10)-1.1962))
    m=max(r_,g_,b_); return (r_/m*.95,g_/m*.95,b_/m*.95)
def setv(ob,co):
    me=ob.data; me.vertices.foreach_set("co",np.asarray(co,dtype=np.float32).ravel()); me.update()
def attrf(me,name,arr,typ="FLOAT",dom="POINT"):
    a=me.attributes.get(name) or me.attributes.new(name,typ,dom); a.data.foreach_set("value" if typ in("FLOAT","INT") else "vector",np.asarray(arr,dtype=np.float32 if typ!="INT" else np.int32).ravel()); return a
def lerp(a,b,t): return a+(b-a)*t
def key(f,*k):
    """piecewise smoothstep keys: (frame,value)..."""
    if f<=k[0][0]: return V(k[0][1]) if isinstance(k[0][1],(tuple,list)) else k[0][1]
    for (a,x),(b,y) in zip(k,k[1:]):
        if f<=b:
            t=ss(f,a,b); return V(x).lerp(V(y),t) if isinstance(x,(tuple,list)) else lerp(x,y,t)
    return V(k[-1][1]) if isinstance(k[-1][1],(tuple,list)) else k[-1][1]
def sn(x): return np.sin(x)
def ns(p,s=1.,seed=0.):
    """cheap smooth numpy noise (sum of sines), p (n,3) -> about -1..1"""
    q=p*s+seed; x,y,z=q[:,0],q[:,1],q[:,2]; return (sn(1.7*x+1.3*sn(1.1*y+.3)+.5)+sn(1.9*y+1.2*sn(1.3*z+1.7)+2.1)+sn(1.6*z+1.1*sn(1.2*x+.9)+4.2))/3
def evaluated_copy(o,name=None):
    """apply all modifiers without bpy.ops: returns a new plain mesh object, removes the original"""
    dg=bpy.context.evaluated_depsgraph_get(); oe=o.evaluated_get(dg); m=D.meshes.new_from_object(oe,preserve_all_data_layers=True,depsgraph=dg)
    nm=name or o.name; cs=list(o.users_collection); mw=o.matrix_world.copy(); D.objects.remove(o,do_unlink=True)
    n=D.objects.new(nm,m); n.matrix_world=mw
    for c in cs: c.objects.link(n)
    return n
def box(nm,lo,hi,mats,c,div=(1,1,1)):
    """axis box from lo to hi, faces get material index by direction: 0 = cut face (-Y), 1 = everything else"""
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.)
    for v in bm.verts: v.co=V([lo[i]+(hi[i]-lo[i])*(v.co[i]+.5) for i in range(3)])
    for f in bm.faces: f.material_index=0 if f.normal.y<-.9 else 1
    m=D.meshes.new(nm); bm.to_mesh(m); bm.free()
    for x in mats: m.materials.append(x)
    o=D.objects.new(nm,m); link(o,c); return o
def cyl(nm,p0,p1,rad,c,seg=48,mats=()):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=rad,radius2=rad,depth=1.)
    m=D.meshes.new(nm); bm.to_mesh(m); bm.free()
    for x in mats: m.materials.append(x)
    o=D.objects.new(nm,m); link(o,c); p0,p1=V(p0),V(p1); o.location=(p0+p1)/2; o.rotation_mode="QUATERNION"; o.rotation_quaternion=(p1-p0).to_track_quat('Z','Y'); o.scale=(1,1,(p1-p0).length); return o
def boolean(o,cutter,op="DIFFERENCE",solver="MANIFOLD"):
    md=o.modifiers.new("b_"+cutter.name,"BOOLEAN"); md.operation=op; md.object=cutter
    try: md.solver=solver
    except TypeError: md.solver="EXACT"
    return md
def nmesh(nm,vs,fs,mats,c,smooth=True): return mesh(nm,vs,fs,mats,c,smooth)
exec(open(VD+"scripts/sdf.py").read())
def compositor(vig=.14,glow=.16,thr=1.6,disp=.004):
    """fog glow, micro dispersion, soft vignette, warm mids / cool shadows (5.x group-based compositor)"""
    ng=D.node_groups.get("CMP_Veins") or D.node_groups.new("CMP_Veins","CompositorNodeTree"); ng.nodes.clear()
    if not any(i.in_out=="OUTPUT" for i in ng.interface.items_tree): ng.interface.new_socket("Image",in_out="OUTPUT",socket_type="NodeSocketColor")
    N,Lk=ng.nodes,ng.links.new
    def menu(sock,opts):
        for o in opts:
            try: sock.default_value=o; return o
            except Exception: pass
    rl=N.new("CompositorNodeRLayers"); gl=N.new("CompositorNodeGlare"); menu(gl.inputs["Type"],["Fog Glow","FOG_GLOW","Bloom"]); menu(gl.inputs["Quality"],["High","HIGH","Medium"])
    gl.inputs["Threshold"].default_value=thr; gl.inputs["Strength"].default_value=glow
    try: gl.inputs["Size"].default_value=.55
    except Exception: pass
    ld=N.new("CompositorNodeLensdist"); ld.inputs["Distortion"].default_value=0.; ld.inputs["Dispersion"].default_value=disp
    el=N.new("CompositorNodeEllipseMask"); el.inputs["Value"].default_value=1.
    try: el.inputs["Size"].default_value=(.92,.95)
    except Exception: pass
    bl=N.new("CompositorNodeBlur")
    try: bl.inputs["Size"].default_value=(300,300)
    except Exception: pass
    vg=N.new("ShaderNodeMix"); vg.data_type="RGBA"; vg.blend_type="MULTIPLY"; vg.inputs[0].default_value=vig
    cb=N.new("CompositorNodeColorBalance"); menu(cb.inputs["Type"],["Lift/Gamma/Gain","LIFT_GAMMA_GAIN"])
    for s_ in cb.inputs:
        if s_.type=="RGBA" and s_.name=="Lift": s_.default_value=(.985,.995,1.03,1)
        if s_.type=="RGBA" and s_.name=="Gamma": s_.default_value=(1.03,1.,.97,1)
    go=N.new("NodeGroupOutput")
    Lk(rl.outputs["Image"],gl.inputs["Image"]); Lk(gl.outputs["Image"],ld.inputs["Image"]); Lk(ld.outputs["Image"],vg.inputs[6]); Lk(el.outputs["Mask"],bl.inputs["Image"]); Lk(bl.outputs["Image"],vg.inputs[7])
    Lk(vg.outputs[2],cb.inputs["Image"]); Lk(cb.outputs["Image"],go.inputs[0]); sc.compositing_node_group=ng
    try: r.use_compositing=True
    except Exception: pass
    return ng
def still(path,pct=100,spp=48,mb=False):
    r.resolution_percentage=pct; sc.eevee.taa_render_samples=spp; r.use_motion_blur=mb; r.motion_blur_shutter=.5; r.filepath=path; t=time.time(); bpy.ops.render.render(write_still=True); return time.time()-t
