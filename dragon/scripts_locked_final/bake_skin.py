# one-time: bake the procedural skin to 4K maps (cycles, emit)
import sys; H="D:/3d shorts/dragon/scripts/"
import bpy; bpy.ops.wm.read_homefile(use_empty=False,use_factory_startup=True)
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
exec(open(H+"lib.py").read()); src=open(H+"m_dragon.py").read(); exec(src[:src.index("# ---- skin")])
IM={i.name:i for i in D.images}; n=NT("BAKE"); uv=n.tc("UV"); gen=n.tc("Generated"); dim=[max(co[:,i])-min(co[:,i]) for i in range(3)]; P0=n.mp(gen,sc=tuple(dim))
wob=n.n("ShaderNodeTexNoise"); n.put(wob.inputs["Vector"],P0); wob.inputs["Scale"].default_value=5; P3=n.vf("ADD",P0,n.vf("SCALE",n.vf("SUBTRACT",wob.outputs["Color"],(.5,.5,.5)),sc=.09))
base=n.img(IM["Low_Poly_Bake_baseColor.png"],uv); r,g,b=n.rgb(base)[0:3]
lum=n.f("ADD",n.f("MULTIPLY",r,.45),n.f("MULTIPLY",g,.55)); lum=n.f("POWER",n.f("MULTIPLY",lum,5.5,clamp=True),.70)
hd=n.f("MINIMUM",1.,n.attr("w_head")); horn=n.f("MULTIPLY",hd,n.mr(g,.062,.115,smooth=True)); claw=n.f("MULTIPLY",n.attr("w_toe"),n.mr(g,.09,.16,smooth=True)); tip=n.f("MULTIPLY",n.mr(n.f("SUBTRACT",b,r),.012,.05,smooth=True),n.f("SUBTRACT",1.,n.attr("w_wing"))); bone=n.f("MAXIMUM",claw,n.f("MAXIMUM",horn,tip))
big=n.noise(P3,.9,3); fine=n.noise(P3,14,4); w_=n.attr("w_wing")
t=n.f("ADD",n.f("MULTIPLY",lum,.62),n.f("MULTIPLY",n.f("SUBTRACT",big,.36),.75))
skin=n.ramp(t,[(0,(.055,.036,.026)),(.30,(.17,.105,.066)),(.62,(.34,.215,.125)),(1,(.56,.41,.25))])
wingc=n.ramp(n.f("ADD",n.f("MULTIPLY",lum,.55),n.f("MULTIPLY",n.f("SUBTRACT",big,.36),.6)),[(0,(.07,.030,.022)),(.4,(.22,.085,.050)),(1,(.46,.25,.14))]); skin=n.mix(w_,skin,wingc)
e1=n.vor(P3,13,"DISTANCE_TO_EDGE",.95); e2=n.vor(P3,34,"DISTANCE_TO_EDGE",1.); cell=n.rgb(n.vor(P3,13,"F1",.95,"Color"))[0]
gap=n.f("SUBTRACT",1.,n.mr(e1,0,.085,smooth=True)); body_=n.f("MULTIPLY",n.f("SUBTRACT",1.,n.f("MULTIPLY",w_,.75)),n.f("SUBTRACT",1.,bone))
skin=n.mix(n.f("MULTIPLY",gap,n.f("MULTIPLY",body_,.75)),skin,(.030,.018,.013)); skin=n.mix(1.,skin,n.ramp(cell,[(0,(.72,.72,.72)),(1,(1.22,1.17,1.1))]),"MULTIPLY")
bc=n.ramp(n.f("ADD",n.f("MULTIPLY",lum,.35),n.f("MULTIPLY",n.noise(n.mp(P0,sc=(1,1,1)),22,4),.5)),[(0,(.16,.12,.075)),(.45,(.46,.37,.245)),(1,(.70,.62,.47))])
colr=n.mix(bone,skin,bc)
hgt=n.f("ADD",n.f("MULTIPLY",n.mr(e1,0,.22,smooth=True),n.mr(cell,0,1,.7,1.15)),n.f("ADD",n.f("MULTIPLY",n.mr(e2,0,.2,smooth=True),.22),n.f("MULTIPLY",fine,.45))); hgt=n.f("ADD",n.f("MULTIPLY",hgt,body_),n.f("MULTIPLY",n.f("SUBTRACT",1.,body_),n.f("MULTIPLY",fine,.30)))
nrm=n.bump(hgt,.9,.030,n.nmap(n.img(IM["Low_Poly_Bake_normal.png"],uv,True),1.))
masks=n.comb(n.f("MULTIPLY",n.f("SUBTRACT",1.,n.mr(e1,0,.075,smooth=True)),body_),bone,n.f("MULTIPLY",n.f("ADD",n.f("MULTIPLY",fine,.6),n.f("MULTIPLY",big,.4)),1.))
body.data.materials.clear(); body.data.materials.append(n.m); sc=bpy.context.scene; sc.render.engine="CYCLES"; sc.cycles.samples=4; sc.cycles.use_denoising=False; sc.render.bake.margin=12
for o in coll("03_Dragon").objects: o.hide_render=False
A.data.pose_position="REST"; bpy.context.view_layer.objects.active=body; [o.select_set(False) for o in D.objects]; body.select_set(True); tx=n.n("ShaderNodeTexImage"); n.t.nodes.active=tx; em=n.n("ShaderNodeEmission"); bs=n.n("ShaderNodeBsdfPrincipled")
for nm,srcs,nc in(("col",colr,False),("mask",masks,True),("nrm",None,True)):
    im=D.images.new("dr_"+nm,4096,4096,alpha=False); 
    if nc: im.colorspace_settings.name="Non-Color"
    tx.image=im
    if srcs is not None: n.put(em.inputs[0],srcs); n.t.links.new(em.outputs[0],n.out.inputs[0]); bpy.ops.object.bake(type="EMIT")
    else: n.put(bs.inputs["Normal"],nrm); n.t.links.new(bs.outputs[0],n.out.inputs[0]); bpy.ops.object.bake(type="NORMAL")
    im.filepath_raw=AST+"tex/dr_"+nm+".png"; im.file_format="PNG"; im.save(); print("BAKED",nm,flush=True)
