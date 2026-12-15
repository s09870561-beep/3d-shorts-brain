import sys; H="D:/3d shorts/dragon/scripts/"
import bpy; bpy.ops.wm.read_homefile(use_empty=False,use_factory_startup=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for f in("lib.py","m_dragon.py","m_world.py","m_macro.py"): exec(open(H+f).read())
sc.render.engine="BLENDER_EEVEE"; cd=D.cameras.new("C"); ca=link(D.objects.new("C",cd),"07"); sc.camera=ca; r=sc.render; r.resolution_x=540; r.resolution_y=960; r.use_persistent_data=True; r.image_settings.file_format="PNG"; sc.eevee.taa_render_samples=24; sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; sc.eevee.use_raytracing=True; cd.clip_start=.01; cd.clip_end=800; ca.rotation_mode="QUATERNION"
def sh(n,p,t,lens=50,foc=0,fst=2.8):
    t0=time.time(); ca.location=p; ca.rotation_quaternion=aim(p,t); cd.lens=lens; cd.dof.use_dof=foc>0; cd.dof.focus_distance=foc or 5; cd.dof.aperture_fstop=fst; r.filepath=ROOT+"_temp/dragon/"+n; bpy.ops.render.render(write_still=True); print("T",n,round(time.time()-t0,1),flush=True)
JAW.rotation_mode="XYZ"; JAW.rotation_euler=(R(6),0,0); sc["pupil"]=.35
LID=lambda up,lo:[setattr(D.objects[f"LID_{p}_{s}"],"rotation_euler",(R(-(up if p=="UP" else lo)),0,0)) for p in("UP","LO") for s in "LR"]; LID(40,45)
HT.location=(.25,-2.9,2.7); HT.rotation_euler=(R(-8),0,R(14)); sc.frame_set(1)
sh("w1",(1.75,-6.3,.35),(.45,-3.2,1.75),35,4.2,2.); sh("w2",(3,-19,2.2),(0,0,4.2),28)
p=V(CLAW_P)+V((.30,-.42,.16)); sh("w3",p,V(CLAW_P)+V((0,0,.02)),85,(p-V(CLAW_P)).length,5.6)
p=V(CLAW_P)+V((.42,-.30,.10)); sh("w4",p,V(CLAW_P)+V((0,0,.05)),100,(p-V(CLAW_P)).length,8)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+"_temp/dragon/world_test.blend",compress=False)
