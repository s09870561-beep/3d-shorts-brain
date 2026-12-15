# AIRMAN rig: own skeleton (head faces -Y in rest), bone-heat weights, helmet+mask+goggles rigid on the head, leather gloves.
import bpy, bmesh, math, numpy as np
from mathutils import Vector, Matrix, Quaternion
D=bpy.data; sc=bpy.context.scene; CH=D.collections['03_Characters']
for n in ('AIRMAN_rig',):
    if n in D.objects: raise SystemExit('rig exists: start from a clean import')
a=D.objects['AIRMAN']; hl=D.objects['HELMET']
for o in (a,hl): o.hide_viewport=False; o.hide_render=False; o.hide_set(False)
# head off (the helmet model is a full head), neck stays
bm=bmesh.new(); bm.from_mesh(a.data); names=[m.name for m in a.data.materials]
kill=[f for f in bm.faces if (names[f.material_index] in ('Material.006','Material.004')) or (names[f.material_index]=='Material.001' and f.calc_center_median().z>1.60) or (f.calc_center_median().z>1.545 and abs(f.calc_center_median().x)<.16 and names[f.material_index] in('Material.007','Material.002'))]
bmesh.ops.delete(bm,geom=kill,context='FACES'); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0004); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(a.data); bm.free()
for p in a.data.polygons: p.use_smooth=True
s=.84; hl.data.transform(Matrix.Translation((0.003,.020,1.652))@Matrix.Scale(s,4)); hl.location=(0,0,0)
for p in hl.data.polygons: p.use_smooth=True
J=dict(Hips=((0,.06,.94),(0,.065,1.06)),Spine=((0,.065,1.06),(0,.07,1.20)),Spine1=((0,.07,1.20),(0,.08,1.34)),Spine2=((0,.08,1.34),(0,.08,1.49)),Neck=((0,.07,1.49),(0,.045,1.58)),Head=((0,.045,1.58),(0,.03,1.80)))
par=dict(Spine='Hips',Spine1='Spine',Spine2='Spine1',Neck='Spine2',Head='Neck')
for sd,x in (('L',1),('R',-1)):
    J.update({f'Shoulder.{sd}':((.03*x,.08,1.45),(.17*x,.09,1.435)),f'Arm.{sd}':((.17*x,.09,1.435),(.375*x,.122,1.245)),f'ForeArm.{sd}':((.375*x,.122,1.245),(.575*x,.118,1.045)),f'Hand.{sd}':((.575*x,.118,1.045),(.70*x,.105,.925)),
      f'UpLeg.{sd}':((.105*x,.06,.92),(.160*x,.052,.50)),f'Leg.{sd}':((.160*x,.052,.50),(.205*x,.098,.10)),f'Foot.{sd}':((.205*x,.098,.10),(.245*x,-.03,.035)),f'Toe.{sd}':((.245*x,-.03,.035),(.265*x,-.10,.03))})
    par.update({f'Shoulder.{sd}':'Spine2',f'Arm.{sd}':f'Shoulder.{sd}',f'ForeArm.{sd}':f'Arm.{sd}',f'Hand.{sd}':f'ForeArm.{sd}',f'UpLeg.{sd}':'Hips',f'Leg.{sd}':f'UpLeg.{sd}',f'Foot.{sd}':f'Leg.{sd}',f'Toe.{sd}':f'Foot.{sd}'})
ad=D.armatures.new('AIRMAN_rig'); r=D.objects.new('AIRMAN_rig',ad); CH.objects.link(r); r.show_in_front=True; ad.display_type='STICK'
vl=bpy.context.view_layer
for o in vl.objects.selected: o.select_set(False)
vl.objects.active=r; r.select_set(True); win=bpy.context.window_manager.windows[0]; area=next(x for x in win.screen.areas if x.type=='VIEW_3D'); reg=next(x for x in area.regions if x.type=='WINDOW')
ov=dict(window=win,area=area,region=reg)
with bpy.context.temp_override(**ov,active_object=r,object=r,selected_objects=[r]):
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(h,t) in J.items(): b=ad.edit_bones.new(n); b.head=h; b.tail=t
    for n,p in par.items(): ad.edit_bones[n].parent=ad.edit_bones[p]
    for b in ad.edit_bones: b.align_roll(Vector((0,-1,0)) if not b.name.startswith(('Foot','Toe')) else Vector((0,0,1)))
    bpy.ops.object.mode_set(mode='OBJECT')
# own weights: distance to bone capsules, then Laplacian smoothing over welded surface + harness follows nearest body point
V=np.array([v.co[:] for v in a.data.vertices]); B=[n for n in J if n not in('Head',)]
H=np.array([J[n][0] for n in B]); Tn=np.array([J[n][1] for n in B]); dd=Tn-H; t=np.clip(((V[:,None]-H)*dd).sum(-1)/(dd*dd).sum(-1),0,1); dist=np.linalg.norm(V[:,None]-(H+t[...,None]*dd),axis=-1)
rad=np.array([.17 if n in('Hips','Spine','Spine1','Spine2') else .07 if n.startswith(('Arm','ForeArm','Hand')) else .10 if n.startswith(('UpLeg','Leg')) else .08 for n in B]); dn=dist/rad
for k,n in enumerate(B):                      # no cross-body leakage
    if n.endswith('.L'): dn[V[:,0]<(-.0 if 'Leg' in n or 'Foot' in n else .02),k]=99
    if n.endswith('.R'): dn[V[:,0]>(.0 if 'Leg' in n or 'Foot' in n else -.02),k]=99
    if n.startswith('Arm'): dn[(abs(V[:,0])<.185)&(V[:,2]<1.36),k]=99
    if n.startswith('UpLeg'): dn[V[:,2]>1.0,k]=99
    if n.startswith(('ForeArm','Hand')): dn[abs(V[:,0])<.28,k]=99
W=1/(dn**2+.02)**2.2; W/=W.sum(1,keepdims=True)
E=np.array([e.vertices[:] for e in a.data.edges]); deg=np.bincount(E.ravel(),minlength=len(V))[:,None]+1
for _ in range(7):
    S=W.copy(); np.add.at(S,E[:,0],W[E[:,1]]); np.add.at(S,E[:,1],W[E[:,0]]); W=S/deg
W[W<.02]=0; W/=W.sum(1,keepdims=True)
a.vertex_groups.clear()
for k,n in enumerate(B):
    g=a.vertex_groups.new(name=n)
    for i in np.nonzero(W[:,k])[0]: g.add([int(i)],float(W[i,k]),'REPLACE')
g=hl.vertex_groups.new(name='Head'); g.add(range(len(hl.data.vertices)),1,'REPLACE')
for o in (a,hl):
    o.parent=r; md=o.modifiers.new('arm','ARMATURE'); md.object=r; md.use_deform_preserve_volume=True
# ---- materials: matte cloth/leather, no emission; gloves on the hands
for o in (a,hl):
    for m in o.data.materials:
        nt=m.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Emission Strength'].default_value=0; b.inputs['Metallic'].default_value=0
        for l in list(b.inputs['Metallic'].links): nt.links.remove(l)
        for l in list(b.inputs['Roughness'].links):
            mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=.55; mr.inputs[4].default_value=.92; nt.links.new(l.from_socket,mr.inputs[0]); nt.links.new(mr.outputs[0],b.inputs['Roughness'])
        if not b.inputs['Roughness'].links: b.inputs['Roughness'].default_value=.78
        if 'Coat Weight' in b.inputs:
            for l in list(b.inputs['Coat Weight'].links): nt.links.remove(l)
            b.inputs['Coat Weight'].default_value=0
print([ (m.name, m.users) for m in a.data.materials], len(a.data.polygons)); bpy.ops.wm.save_mainfile()
