exec(open(r"D:\3d shorts\freefall\scripts\f_lib.py").read())
def vis(names,on):
    for o in D.objects:
        if o.name.startswith(names): o.hide_render=not on; o.hide_viewport=not on
P_SPREAD={'Spine':[('X',7)],'Spine1':[('X',8)],'Spine2':[('X',6)],'Neck':[('X',-18)],'Head':[('X',-22)],'Arm.L':[('Y',-42),('X',18)],'ForeArm.L':[('Y',-52),('X',6)],'Arm.R':[('Y',42),('X',18)],'ForeArm.R':[('Y',52),('X',6)],'Hand.L':[('X',12)],'Hand.R':[('X',12)],'UpLeg.L':[('Y',-24),('X',10)],'Leg.L':[('X',42)],'UpLeg.R':[('Y',24),('X',10)],'Leg.R':[('X',36)],'Foot.L':[('X',22)],'Foot.R':[('X',22)]}
P_HOOK={'UpLeg.L':[('Y',-10),('X',-46)],'Leg.L':[('X',6)],'Foot.L':[('X',28)],'UpLeg.R':[('Y',14),('X',-30)],'Leg.R':[('X',20)],'Foot.R':[('X',30)],'Spine':[('X',-4)]}
P_LIMP={'Spine':[('X',8)],'Spine1':[('X',8),('Z',10)],'Neck':[('X',12)],'Head':[('X',10),('Y',16)],'Arm.L':[('X',35),('Y',-70)],'ForeArm.L':[('X',-25),('Z',20)],'Arm.R':[('X',45),('Y',38)],'ForeArm.R':[('X',-45)],'UpLeg.L':[('X',6),('Y',-16)],'Leg.L':[('X',58)],'UpLeg.R':[('X',-16),('Y',14)],'Leg.R':[('X',34)],'Foot.L':[('X',30)],'Foot.R':[('X',30)]}
SKY=sc.world.node_tree.nodes['SKY_BG'].inputs[1]; R=math.radians
def hero(f):
    sc.frame_set(f); vis(('HELMET','NECK','AIRMAN'),True); vis(('ST_',),f>=894); vis(('AIR_',),479<=f<=583); vis(('B17',),False); vis(('W_Glint',),f<894); sc['glint']=1.0 if f<240 else 0.0; D.objects['L_StFill'].hide_render=f<894; cam.data.dof.use_dof=False
    if f<102:
        vis(('HELMET','NECK'),False); SKY.default_value=1.0; pose(P_HOOK); root.rotation_euler=(0,0,R(180)); root.location=(0,0,0); reach('Arm.L','ForeArm.L',(-.33,.60,.20),(-1,-.2,.2)); reach('Arm.R','ForeArm.R',(.40,.52,.02),(1,-.3,0)); qset('Hand.L',[('X',-35)]); qset('Hand.R',[('X',30)])
        W.location=(-600,900,-6700); W.rotation_euler=(0,0,R(35)); aim((.03,.30,.98),(.03,.80,-.2),-3,20)
    elif f<600:
        SKY.default_value=1.35; pose(P_SPREAD); root.rotation_mode='XYZ'; root.rotation_euler=(R(84),0,R(18)); root.location=(0,0,0); W.location=(-6200,12600,-4380); W.rotation_euler=(0,0,R(35)); aim((.95,-2.30,-1.02),(.02,-.02,-.10),6,24); ar=D.objects['AIR_ROOT']; ar.location=(0,0,0)
    else:
        SKY.default_value=2.6; ix,iy,iz=sc['imp']; W.location=(0,0,0); W.rotation_euler=(0,0,0); pose(P_LIMP); root.rotation_euler=(R(66),R(-12),R(158)); root.location=(ix-.1,iy,iz-3.1); aim((ix-.75,iy-1.75,iz-5.9),(ix-.05,iy+.12,iz-2.9),-9,24)
    bpy.context.view_layer.update()

if 'L_SkyFill' not in D.objects:
    l=D.lights.new('L_SkyFill','AREA'); l.shape='DISK'; l.size=4; l.energy=170; l.color=(.78,.89,1); l.use_shadow=False; o=D.objects.new('L_SkyFill',l); D.collections['07_Lights_Cam'].objects.link(o); o.parent=rig; o.location=(-.8,-1.2,.3)
