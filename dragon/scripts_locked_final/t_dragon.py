import sys; H="D:/3d shorts/dragon/scripts/"
import bpy; bpy.ops.wm.read_homefile(use_empty=False,use_factory_startup=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
exec(open(H+"lib.py").read()); exec(open(H+"m_dragon.py").read())
sc=bpy.context.scene; sc.render.engine="BLENDER_EEVEE"
w=NT("W","W"); e=w.n("ShaderNodeBackground"); w.put(e.inputs[0],w.n("ShaderNodeTexEnvironment",image=D.images.load(AST+"hdri/kloppenheim_01_puresky_4k.hdr")).outputs[0]); w.put(e.inputs[1],1.); w.t.links.new(e.outputs[0],w.out.inputs[0]); sc.world=w.m
l=D.lights.new("S","SUN"); l.energy=3; l.color=(1,.85,.7); lo_=link(D.objects.new("S",l),"07"); lo_.rotation_euler=(R(55),0,R(-40))
cd=D.cameras.new("C"); ca=link(D.objects.new("C",cd),"07"); sc.camera=ca; r=sc.render; r.resolution_x=720; r.resolution_y=720; r.image_settings.file_format="PNG"; sc.eevee.taa_render_samples=24; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"
sc.frame_set(1)
def sh(n,p,t,lens=50): ca.location=p; ca.rotation_mode="QUATERNION"; ca.rotation_quaternion=aim(p,t); cd.lens=lens; r.filepath=ROOT+"_temp/dragon/"+n; bpy.ops.render.render(write_still=True)
JAW.rotation_mode="XYZ"
# rest of idle: where does the skull sit?
for c_ in(N3.constraints[0],SK.constraints[0]): c_.mute=True
bpy.context.view_layer.update(); print("idle skull",(A.matrix_world@SK.head)[:]);
for c_ in(N3.constraints[0],SK.constraints[0]): c_.mute=False
r.use_persistent_data=True; KB=body.data.shape_keys.key_blocks
sc["pupil"]=.5
def T(n,*a):
    t0=time.time(); sh(n,*a); print("T",n,round(time.time()-t0,1),flush=True)
LID=lambda up,lo:[setattr(D.objects[f"LID_{p}_{s}"],"rotation_euler",(R(-(up if p=="UP" else lo)),0,0)) for p in("UP","LO") for s in "LR"]
JAW.rotation_euler=(R(12),0,0); LID(45,40); T("t0",(2.9,-7.8,3.9),(0,-4.5,4.2),70)
JAW.rotation_euler=(R(-25),0,0); LID(70,60); T("t1",(2.2,-7.8,3.9),(0,-4.5,4.0),70); 
LID(15,30); JAW.rotation_euler=(R(12),0,0); T("t3",(2.4,-6.2,4.6),(0.2,-4.4,4.3),90)
LID(45,45); HT.rotation_euler=(R(12),0,R(0)); T("t4",(1.6,-9,3.4),(0.,-4.4,4.0),60)
