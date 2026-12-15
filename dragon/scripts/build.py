# builds everything (no animation) -> dragon_base.blend
import sys,json; H="D:/3d shorts/dragon/scripts/"
import bpy; bpy.ops.wm.read_homefile(use_empty=False,use_factory_startup=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
import time; T00=time.time()
for f in("lib","m_dragon","m_world","m_macro","m_inner","m_fx","m_eye"): exec(compile(open(H+f"{f}.py").read(),f+".py","exec")); print("==",f,round(time.time()-T00),flush=True)
r=sc.render; r.engine="BLENDER_EEVEE"; r.resolution_x=1080; r.resolution_y=1920; r.resolution_percentage=50; r.fps=30; r.use_persistent_data=True; r.image_settings.file_format="PNG"; r.image_settings.color_management="FOLLOW_SCENE"; sc.frame_start=1; sc.frame_end=1191
sc.view_settings.view_transform="AgX"; sc.view_settings.look="AgX - Medium High Contrast"; e=sc.eevee; e.taa_render_samples=24; e.use_raytracing=True; e.volumetric_tile_size="2"; e.volumetric_samples=96; e.use_volumetric_shadows=False; e.use_volume_custom_range=True; e.light_threshold=.02
try: e.ray_tracing_options.resolution_scale="2"
except Exception as x: print(x)
r.use_motion_blur=True; r.motion_blur_shutter=.5; r.motion_blur_position="START"
RIG=empty("CAM_RIG_MASTER","07_Camera_Light",s=.5); cd=D.cameras.new("Camera"); ca=link(D.objects.new("Camera",cd),"07_Camera_Light"); ca.parent=RIG; RIG.rotation_mode="QUATERNION"; sc.camera=ca; cd.clip_start=.01; cd.clip_end=900; cd.sensor_width=36
NT("keepx")
C_=dict(tp=[list(p) for p in tp],CLAW_P=list(CLAW_P),CLAW_D=list(CLAW_D),CLAW_U=list(CLAW_U),CLAW_S=list(CLAW_S),BZ=float(BZ),BS=BS,IX=IX,EX=EX,CZ=CZ,SACZ=SACZ,SACX=SACX,GAS=GAS,FT={k:[list(p) for p in v] for k,v in FT.items()},feet=[[float(q) for q in f] for f in feet],sk=SK.name,jaw=JAW.name)
sc.frame_set(1); bpy.context.view_layer.update(); C_["chest"]=[round(x,3) for x in (A.matrix_world@pb("DEF-Spine.005").head)]; C_["chest2"]=[round(x,3) for x in (A.matrix_world@pb("DEF-Spine.003").head)]; print("chest",C_["chest"],C_["chest2"])
dg=bpy.context.evaluated_depsgraph_get(); BV=wverts(body); m_=(abs(BV[:,0])<.25)&(BV[:,2]>2.2)&(BV[:,2]<3.6)&(BV[:,1]<0); C_["chestfront"]=[[float(z),float(BV[m_&(abs(BV[:,2]-z)<.12)][:,1].min())] for z in(2.3,2.6,2.9,3.2,3.5)]; print("front of chest (z,y)",C_["chestfront"])
json.dump(C_,open(ROOT+"dragon/scripts/consts.json","w")); 
try: bpy.ops.file.pack_all()
except Exception as x: print("pack",x)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+"dragon/dragon_base.blend",compress=False); print("SAVED",round(time.time()-T00))
