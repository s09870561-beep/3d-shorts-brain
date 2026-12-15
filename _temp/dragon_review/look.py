import bpy, math
from mathutils import Vector
sc=bpy.context.scene
for o in list(sc.objects): sc.collection.objects.unlink(o) if o.name in sc.collection.objects else None
for o in bpy.data.objects:
    if o.name not in sc.collection.objects and not o.name.startswith('Icosphere') and o.type!='CAMERA' and o.type!='LIGHT': sc.collection.objects.link(o)
A=bpy.data.objects['Object_6']
A.animation_data_create(); act=bpy.data.actions['Idle Stand']; A.animation_data.action=act
try:
    A.animation_data.action_slot=act.slots[0]
except Exception as e: print('slot',e)
sc.frame_set(int(act.frame_range[0])+5); bpy.context.view_layer.update()
for o in bpy.data.objects: print(o.type,o.name,len(o.data.vertices) if o.type=='MESH' else '',o.hide_render, [round(v,2) for v in o.dimensions])
print('ACTIONS',[a.name for a in bpy.data.actions])
for m in bpy.data.images: print('IMG',m.name,m.size[:])
for o in list(bpy.data.objects):
    if o.type in('LIGHT','CAMERA'): bpy.data.objects.remove(o)
if not any(o.type=='MESH' for o in sc.objects): print('NO MESH IN SCENE')
dg=bpy.context.evaluated_depsgraph_get()
P=[]
for o in sc.objects:
    if o.type=='MESH' and not o.hide_render:
        e=o.evaluated_get(dg); me=e.to_mesh()
        P+=[e.matrix_world@v.co for v in me.vertices][::7]; e.to_mesh_clear()
lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)])
c=(lo+hi)/2; s=max(hi-lo); print('BB',lo,hi)
w=bpy.data.worlds.new('W'); sc.world=w; w.use_nodes=True
bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.5,.6,.75,1); bg.inputs[1].default_value=.6
l=bpy.data.lights.new('S','SUN'); l.energy=4; l.angle=.03; lo_=bpy.data.objects.new('S',l); sc.collection.objects.link(lo_); lo_.rotation_euler=(math.radians(50),0,math.radians(35))
cd=bpy.data.cameras.new('C'); co=bpy.data.objects.new('C',cd); sc.collection.objects.link(co); sc.camera=co
cd.clip_start=s/1000; cd.clip_end=s*50
sc.render.resolution_x=960; sc.render.resolution_y=720; sc.render.resolution_percentage=100
try: sc.render.image_settings.media_type='IMAGE'
except Exception: pass
sc.render.image_settings.file_format='PNG'
arm=next((o for o in sc.objects if o.type=='ARMATURE'),None)
def shot(n,tgt,d,dist,lens=50):
    d=Vector(d).normalized(); co.location=tgt+d*dist; co.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); cd.lens=lens
    sc.render.filepath=f'D:/3d shorts/_temp/dragon_review/{n}.png'; bpy.ops.render.render(write_still=True)
shot('a_34',c,(1,-1,.35),s*1.7); shot('b_34b',c,(-1,-1,.35),s*1.7); shot('c_side',c,(1,0,.05),s*1.7)
if arm:
    b=arm.pose.bones.get('DEF-Bone_014') or next((b for b in arm.pose.bones if '014' in b.name),None)
    print('JAW',b)
    if b:
        j=arm.matrix_world@b.head
        for n,d in (('d_h1',(1,-1,.1)),('e_h2',(-1,-1,.1)),('f_h3',(1,0,0))): shot(n,j,d,s*.32)
