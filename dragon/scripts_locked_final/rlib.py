# load dragon_base/dragon + helpers shared by tests, animation and render
import bpy,json,math,sys,time,os,random
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q,noise as NZ
from math import radians as R,sin,cos,pi,exp
D=bpy.data; sc=bpy.context.scene; O=D.objects; ROOT="D:/3d shorts/"; K=json.load(open(ROOT+"dragon/scripts/consts.json")); IX,EX=K["IX"],K["EX"]
def ss(x,a=0.,b=1.):
    if a==b: return float(x>=a)
    t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def aim(p,t,roll=0): return (V(t)-V(p)).to_track_quat('-Z','Y')@Q((0,0,1),R(roll))
A=O["Object_6"]; body=O["Object_9"]; SK=A.pose.bones[K["sk"]]; JAW=A.pose.bones[K["jaw"]]; JAW.rotation_mode="XYZ"; HT=O["CTRL_HEAD"]; RIG=O["CAM_RIG_MASTER"]; CA=O["Camera"]; cd=CA.data; KB=body.data.shape_keys.key_blocks; FK=O["FLAP"].data.shape_keys.key_blocks; BE=O["BEETLE"]
SETS={"EXT":["01_Terrain","01_Grass","03_Dragon","04_Beetle","06_FX_Ext","06_FX_Wide"],"IN":["05_Inner","06_FX_In"],"EYE":["05_Eye"]}
INL=[o for o in O if o.type=="LIGHT" and o.name.startswith("IN_")]; EYL=[o for o in O if o.type=="LIGHT" and o.name.startswith("EYE_")]; EXL=[o for o in O if o.type=="LIGHT" and o not in INL and o not in EYL]
def useset(s,wide=False):
    for k,cs in SETS.items():
        for c in cs:
            if c in D.collections: D.collections[c].hide_render=(k!=s) or (c=="06_FX_Wide" and not wide)
    for L,k in((INL,"IN"),(EYL,"EYE"),(EXL,"EXT")):
        for l in L: l.hide_render=k!=s
tp=[V(p) for p in K["tp"]]; dT,uT,sT,CP=[V(K[k]) for k in("CLAW_D","CLAW_U","CLAW_S","CLAW_P")]
def beetle(along,ang,lift=0.,side=0.):
    i_=15+along/(.50/40); i0=int(max(0,min(39,i_))); q=tp[i0].lerp(tp[i0+1],max(0,min(1,i_-i0))); t=max(0,min(.98,i_/40)); dl=(tp[min(40,i0+3)]-tp[max(0,i0-3)]).normalized(); sd=dl.cross(V((0,0,1))).normalized(); up=sd.cross(dl); p=q+up*(.098*(1-t**1.9)**.75*1.08-K["BZ"]*K["BS"]+.0015+lift)+sd*side; f=Q(up,R(ang))@dl; r_=f.cross(up).normalized(); return p,M((r_,f,up)).transposed().to_quaternion()
def LID(up,lo):
    for s in "LR": O["LID_UP_"+s].rotation_euler=(R(-up),0,0); O["LID_LO_"+s].rotation_euler=(R(-lo),0,0)
def cam(p,t,lens,foc=0,fst=4.,roll=0,base=0.):
    off=V((base,0,0)); RIG.location=V(p)+off; RIG.rotation_quaternion=aim(p,t,roll); cd.lens=lens; cd.dof.use_dof=foc>0; cd.dof.focus_distance=foc or 5; cd.dof.aperture_fstop=fst
def vol(a,b): e=sc.eevee; e.volumetric_start=a; e.volumetric_end=b
