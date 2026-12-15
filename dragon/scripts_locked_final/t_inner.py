import sys; H="D:/3d shorts/dragon/scripts/"
import bpy; bpy.ops.wm.read_homefile(use_empty=False,use_factory_startup=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
exec(open(H+"lib.py").read()); sc=bpy.context.scene; from mathutils import noise as NZ
mc=open(H+"m_macro.py").read(); exec(mc[mc.index("def tube("):mc.index('n=NT("Talon")')]); exec(open(H+"m_inner.py").read())
w=NT("W","W"); e=w.n("ShaderNodeBackground"); w.put(e.inputs[0],(.05,.03,.03)); w.put(e.inputs[1],.5); w.t.links.new(e.outputs[0],w.out.inputs[0]); sc.world=w.m
sc.render.engine="BLENDER_EEVEE"; cd=D.cameras.new("C"); ca=link(D.objects.new("C",cd),"07"); sc.camera=ca; r=sc.render; r.resolution_x=540; r.resolution_y=960; r.use_persistent_data=True; r.image_settings.file_format="PNG"; sc.eevee.taa_render_samples=24; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.eevee.use_raytracing=True; cd.clip_start=.01; cd.clip_end=800; ca.rotation_mode="QUATERNION"
def sh(n,p,t,lens=50):
    t0=time.time(); p=V(p)+V((IX,0,0)); t=V(t)+V((IX,0,0)); ca.location=p; ca.rotation_quaternion=aim(p,t); cd.lens=lens; r.filepath=ROOT+"_temp/dragon/"+n; bpy.ops.render.render(write_still=True); print("T",n,round(time.time()-t0,1),flush=True)
K_=FLAP.data.shape_keys.key_blocks
for k,v in dict(lvl_w=.85,lvl_c=.85,fill_tube=1.,fill_seat=.8,grow=1.).items(): sc[k]=v
sh("i1",(0,-20,-.5),(0,0,-.5),50); K_["shut"].value=1; sh("i2",(1.2,-3.6,1.2),(0,.2,.6),50)
sc["grow"]=.55; K_["shut"].value=0; sh("i3",(2,-10,3.5),(0,.6,2.2),50)
sc["grow"]=1.; sc["heat"]=.8; sc["heat_wall"]=.35; sc["bone_crack"]=1.; LFIRE.data.energy=250; sh("i4",(0,-9,2.6),(0,.6,2.3),40)
