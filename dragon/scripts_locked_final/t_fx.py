src=open("D:/3d shorts/dragon/scripts/t_inner.py").read(); exec(src[:src.index('K_=FLAP')]); exec(open(H+"m_fx.py").read())
for k,v in dict(lvl_w=.85,lvl_c=.85,fill_tube=1.,fill_seat=.8,grow=1.,heat=.45).items(): sc[k]=v
K_=FLAP.data.shape_keys.key_blocks; K_["shut"].value=1
e=sc.eevee; e.volumetric_tile_size="2"; e.volumetric_samples=96; e.volumetric_start=3; e.volumetric_end=14; e.use_volumetric_shadows=False
print([p for p in dir(e) if "volum" in p])
mt=volmat("VF",ek=14.,dk=1.2); o=volob("VFIRE",FIRE_F%60,mt,par=IN); s=.030; o.scale=(s,)*3; o.location=(0,.55,2.5); LFIRE.data.energy=160
bpy.context.view_layer.update(); print("bb",[tuple(round(q,1) for q in b) for b in(o.bound_box[0],o.bound_box[6])])
sh("f1",(0,-9,2.6),(0,.6,2.3),40); o.rotation_euler=(R(90),0,0); sh("f2",(0,-9,2.6),(0,.6,2.3),40); mt2=D.materials["VF"]; o.data.filepath=FIRE_F%95; o.rotation_euler=(R(-90),0,0); sh("f3",(0,-9,2.6),(0,.6,2.3),40)
c=volob("CL",CLOUD%3,volmat("VC",None,dens="density",smoke=(.8,.8,.82),dk=.0)if 0 else NT("VC").m,par=IN)
n=NT("VC2"); v=n.n("ShaderNodeVolumePrincipled"); v.inputs["Color"].default_value=(.75,.77,.8,1); v.inputs["Density"].default_value=6.; v.inputs["Density Attribute"].default_value="density"; c.data.materials.clear(); c.data.materials.append(n.fin(vol=v.outputs[0])); c.scale=(.012,)*3; c.location=(0,-1,2.5); o.hide_render=True; sh("f4",(0,-9,2.6),(0,.6,2.3),40)
