exec(open("D:/3d shorts/dragon/scripts/rlib.py").read()); sc.frame_set(1); r=sc.render
for o in("FX_BLAST","FX_PUFF","FX_STEAM","HORN","FX_INNERFIRE","FX_FLARE"): O[o].hide_render=True
for k in("W","C"): O["CLIMB_"+k].hide_render=True
def sh(n): t0=time.time(); sc.update_tag(); r.filepath=ROOT+"_temp/dragon/"+n; bpy.ops.render.render(write_still=True); print("T",n,round(time.time()-t0,1),flush=True)
S=sc
useset("EYE"); S["sky"]=.25; S["pupil"]=.35; S["eye_glow"]=0.; O["HLID_UP"].rotation_euler=(R(-34),0,0); O["HLID_LO"].rotation_euler=(R(26),0,0); cam((.3,-9,.2),(0,0,0),60,8.2,2.8,0,EX); sh("e1")
O["HLID_UP"].rotation_euler=(0,0,0); O["HLID_LO"].rotation_euler=(0,0,0); S["eye_glow"]=0.; sh("e2")
useset("EXT"); S["sky"]=.75; O["EMBER"].location=CP+V((.02,-.16,.02)); S["ember"]=1.; O["EMBER_light"].data.energy=.06; p,q=beetle(0,0); BE.location=p; BE.rotation_quaternion=q
c=CP+V((.50,-.10,.10)); cam(c,CP+V((0,-.01,.012)),100,(c-CP).length,11); LID(40,45); HT.location=(-.9,-2.2,1.35); HT.rotation_euler=(R(15),0,R(70)); sh("e3")
S["beetle_xray"]=1.; sh("e4")
S["beetle_xray"]=0.; HT.location=(0,-2.3,5.6); HT.rotation_euler=(R(-78),0,0); JAW.rotation_euler=(R(-25),0,0); useset("EXT",True); O["EMBER"].hide_render=True
F=O["FX_FLAME"]; m0=V((0,-2.5,6.9)); F.location=m0; S["fl_on"]=1.; S["fl_len"]=60.; S["fl_t"]=1.3; S["hole"]=13.; S["hole_glow"]=1.; S["shaft"]=1.; S["sunrise"]=.6
cp=V((3.2,-19,.9)); F.rotation_quaternion=Q((0,0,1),math.atan2(cp.x-m0.x,-(cp.y-m0.y))); O["FX_SHAFT"].location=(0,6,0); O["FX_SHAFT"].scale=(1,1,K["CZ"])
for k in range(4): l=O[f"FLAME_light{k}"]; l.location=m0+V((0,-.6,1.2+k*7)); l.data.energy=(2500,5000,7000,9000)[k]
O["CLOUDS"].location=(0,0,K["CZ"]); cam(cp,(0,-2,13.5),24); sh("e5")
useset("IN"); S["sky"]=.04; 
for k,v in dict(lvl_w=.85,lvl_c=.85,fill_tube=1.,fill_seat=.95,grow=1.,heat=.25,fi_on=1.,fi_lo=.75,fi_hi=9.,fi_t=2.,fi_fill=.1,fi_gain=5.).items(): S[k]=v
O["FX_INNERFIRE"].hide_render=False; O["IN_fire"].data.energy=220; O["IN_key"].data.energy=600; vol(2,16); FK["half"].value=1; cam((1.2,-6.2,1.6),(0,.3,1.6),35,0,4,0,IX); sh("e6")
