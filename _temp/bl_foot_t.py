import bpy,math,numpy as np
from mathutils import Vector,Matrix
R=r"D:\3d shorts";D=bpy.data;SC=bpy.context.scene
for o in list(D.objects): D.objects.remove(o,do_unlink=True)
F=R+r"\assets\human_base_meshes\human-base-meshes-bundle-v1.4.1\human_base_meshes_bundle.blend"
with D.libraries.load(F) as (a,b): b.objects=[n for n in a.objects if n in("Foot - Realistic","GEO-body_male_realistic") or "skeletion" in n]
S=[]
for o in b.objects: SC.collection.objects.link(o)
bpy.context.view_layer.update()
def wb(o): P=np.array([(o.matrix_world@v.co)[:] for v in o.data.vertices]);return P.min(0),P.max(0)
for n in("GEO-skeletion.leg_femur.L","GEO-skeletion.leg_femur.R","GEO-skeletion.skull","GEO-skeletion.hip"): print("W",n,*[np.round(v,3) for v in wb(D.objects[n])])
bd=D.objects["GEO-body_male_realistic"];print("W body loc",bd.location[:],bd.matrix_world.to_scale())
for m in (D.objects["Foot - Realistic"],bd):
    x=m.modifiers[0];x.levels=x.render_levels=x.total_levels
    if m.animation_data: print("anim")
mt=D.materials.new("s");mt.use_nodes=True;p=next(n for n in mt.node_tree.nodes if n.type=="BSDF_PRINCIPLED");p.inputs["Base Color"].default_value=(.62,.33,.22,1);p.inputs["Roughness"].default_value=.45
ft=D.objects["Foot - Realistic"]
for o in(ft,bd): o.data.materials.clear();o.data.materials.append(mt)
for o in SC.objects:
    if "skeletion" in o.name: o.hide_render=True
w=D.worlds.new("w");SC.world=w;w.use_nodes=True;w.node_tree.nodes["Background"].inputs[0].default_value=(.45,.7,1,1)
l=D.lights.new("k","SUN");l.energy=3;lo=D.objects.new("k",l);lo.rotation_euler=(math.radians(55),0,math.radians(140));SC.collection.objects.link(lo)
c=D.cameras.new("c");co=D.objects.new("c",c);SC.collection.objects.link(co);SC.camera=co;c.lens=50;c.clip_start=.01
r=SC.render;r.resolution_x,r.resolution_y=540,960;r.engine="BLENDER_EEVEE";SC.eevee.taa_render_samples=8
def shot(aim,az,el,d,n):
    a,e=math.radians(az),math.radians(el);v=Vector((math.sin(a)*math.cos(e),-math.cos(a)*math.cos(e),math.sin(e)));co.location=Vector(aim)+v*d;co.rotation_euler=(-v).to_track_quat("-Z","Y").to_euler();r.filepath=R+rf"\blister\stills\t_{n}.png";bpy.ops.render.render(write_still=True)
mn,mxx=wb(ft);print("FOOT",mn,mxx)
ha=(float((mn[0]+mxx[0])/2),float(mxx[1])-.03,float(mn[2])+.07);shot(ha,140,12,.42,"footA1");shot(ha,95,8,.6,"footA2")
BX=-2.2645;hb=(BX+.10,.07,.07);hb=(-2.165,.05,.07)
shot(hb,140,12,.42,"footB1");shot(hb,95,8,.6,"footB2")
