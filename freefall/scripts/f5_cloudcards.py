# blender -b --factory-startup -P f5_cloudcards.py : render real cloud VDBs from above (sun as in the film) to RGBA cards
import bpy, math, glob, os, time
from mathutils import Vector
OUT=r"D:\3d shorts\freefall\assets\clouds"+"\\"; os.makedirs(OUT,exist_ok=True)
D=bpy.data
for o in list(D.objects): D.objects.remove(o)
sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=48; c.use_denoising=True; c.volume_bounces=6; c.max_bounces=8
try: c.volume_step_rate=2.0
except Exception: pass
sc.render.resolution_x=sc.render.resolution_y=1024; sc.render.film_transparent=True; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_mode='RGBA'; sc.render.image_settings.color_depth='16'; sc.view_settings.view_transform='Standard'; sc.view_settings.exposure=-1.15
w=D.worlds.new('w'); sc.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.36,.56,.95,1); bg.inputs[1].default_value=.9
s=D.lights.new('s','SUN'); s.energy=9; s.color=(1,.955,.88); s.angle=.01; so=D.objects.new('s',s); sc.collection.objects.link(so); so.rotation_euler=(math.radians(48),0,math.radians(-130))
cam=D.cameras.new('c'); cam.type='ORTHO'; co=D.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
m=D.materials.new('v'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); pv=nt.nodes.new('ShaderNodeVolumePrincipled'); out=nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(pv.outputs[0],out.inputs['Volume']); pv.inputs['Color'].default_value=(.98,.985,1,1); pv.inputs['Anisotropy'].default_value=.35
for k,f in enumerate(sorted(glob.glob(r"D:\3d shorts\assets\dragon\vdb\cloud\CloudPack\CloudPackVDB\*.vdb"))[:8]):
    t=time.time(); v=D.volumes.new('v'); v.filepath=f; o=D.objects.new('v',v); sc.collection.objects.link(o); v.grids.load(); bpy.context.view_layer.update()
    bb=[Vector(b) for b in o.bound_box]; lo=Vector(min(b[i] for b in bb) for i in range(3)); hi=Vector(max(b[i] for b in bb) for i in range(3)); d=hi-lo
    ax=max(d.x,d.y); sca=10/ax; o.scale=(sca,)*3; mid=(lo+hi)/2*sca; pv.inputs['Density'].default_value=9/1.0; v.materials.append(m)
    try: pv.inputs['Density Attribute'].default_value=v.grids[0].name
    except Exception as e: print(e)
    co.location=(mid.x,mid.y,mid.z+20); cam.ortho_scale=10.6; sc.render.filepath=OUT+f"cloud{k}.png"; bpy.ops.render.render(write_still=True); print('CARD',k,[g.name for g in v.grids],[round(x,1) for x in d],round(time.time()-t),'s',flush=True); D.objects.remove(o)
