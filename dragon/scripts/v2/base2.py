# helpers for dragon_v2_lean.blend (new dragon, beetle, claw, hero eye)
import bpy,json,math,sys,time,os,random,bmesh
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q,noise as NZ
from math import radians as R,sin,cos,pi,exp
D=bpy.data; sc=bpy.context.scene; S=sc; O=D.objects; ROOT="D:/3d shorts/"; K=json.load(open(ROOT+"dragon/scripts/consts.json")); r=sc.render; OUT=ROOT+"_temp/dragon/st/"
exec(open(ROOT+"dragon/scripts/lib.py").read().split("def append(")[0]); S=sc=bpy.context.scene
def ss(x,a=0.,b=1.):
    if a==b: return float(x>=a)
    t=min(1,max(0,(x-a)/(b-a))); return t*t*(3-2*t)
def aim(p,t,roll=0): return (V(t)-V(p)).to_track_quat('-Z','Y')@Q((0,0,1),R(roll))
RIG=O["CAM_RIG_MASTER"]; cd=O["Camera"].data
def cam(p,t,lens,foc=0,fst=4.,roll=0): RIG.location=V(p); RIG.rotation_quaternion=aim(p,t,roll); cd.lens=lens; cd.dof.use_dof=foc>0; cd.dof.focus_distance=foc or 5; cd.dof.aperture_fstop=fst
def vol(a,b,n=96): e=sc.eevee; e.volumetric_start=a; e.volumetric_end=b; e.volumetric_samples=n
def shot(n,pct=50,spp=16):
    r.resolution_percentage=pct; sc.eevee.taa_render_samples=spp; r.use_motion_blur=False; sc.update_tag(); r.filepath=(OUT if ":" not in n else "")+n; t=time.time(); bpy.ops.render.render(write_still=True); print(n,round(time.time()-t,1))
def show(*names):
    for c in D.collections: c.hide_render=c.name not in names+("07_Camera_Light",)
def area(nm,loc,tgt,e,col_,size):
    o=O.get(nm)
    if not o: l=D.lights.new(nm,"AREA"); o=D.objects.new(nm,l); D.collections["07_Camera_Light"].objects.link(o)
    o.data.shape="DISK"; o.data.size=size; o.data.energy=e; o.data.color=col_; o.location=loc; o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler(); o.hide_render=e<=0; return o
def sun(az,el,e,col_): d=V((cos(R(az))*cos(R(el)),sin(R(az))*cos(R(el)),sin(R(el)))); s=O["SUN"]; s.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); s.data.energy=e; s.data.color=col_
wc=D.collections["03_Wyvern"]; WY=list(wc.objects); W_={o.name.split(".")[0]:o for o in WY if o.name.split(".")[0] in("WY_Wings","WY_Membres","WY_head","WY_Eyes","WY_Body")}; SU=.609375
# sky: sunset clouds + a painted sunrise glow
w=NT("Sky2","W"); ENV=w.n("ShaderNodeTexEnvironment",image=D.images.load(ROOT+"assets/dragon/hdri/belfast_sunset_puresky_4k.hdr",check_existing=True)); w.put(ENV.inputs[0],w.mp(w.tc("Generated"),rot=(0,0,0))); MAPN=ENV.inputs[0].links[0].from_node; G_=w.vf("NORMALIZE",w.tc("Generated")); SDN=w.n("ShaderNodeCombineXYZ"); dt=w.f("MAXIMUM",w.vf("DOT_PRODUCT",G_,SDN.outputs[0]),0.); lump=w.mr(w.rgb(ENV.outputs[0])[0],.15,.75,.55,1.25)
gl=w.vf("ADD",w.vf("SCALE",w.comb(1.,.36,.09),sc=w.f("MULTIPLY",w.f("POWER",dt,9.),w.f("MULTIPLY",lump,w.prop("dawn_wide")))),w.vf("SCALE",w.comb(1.,.70,.34),sc=w.f("MULTIPLY",w.f("POWER",dt,90.),w.prop("dawn_core")))); camr=w.n("ShaderNodeLightPath").outputs[0]; bg=w.n("ShaderNodeBackground"); w.put(bg.inputs[0],w.vf("ADD",w.mix(1.,ENV.outputs[0],(.50,.62,.95),"MULTIPLY"),gl)); w.put(bg.inputs[1],w.f("ADD",w.prop("sky"),w.f("MULTIPLY",camr,w.prop("sky_cam")))); w.t.links.new(bg.outputs[0],w.out.inputs[0]); sc.world=w.m; sc.world.sun_threshold=1e6
def sun_to(deg,up=0.): ph=(SU-.5)*2*pi; th=math.degrees(math.atan2(sin(ph),-cos(ph))); MAPN.inputs[2].default_value=(R(-up),0,R(th-deg))
def dawn(az,el,wide,core): SDN.inputs[0].default_value=cos(R(az))*cos(R(el)); SDN.inputs[1].default_value=sin(R(az))*cos(R(el)); SDN.inputs[2].default_value=sin(R(el)); S["dawn_wide"]=wide; S["dawn_core"]=core
def embers(nm,c,ext,N,size,seed,strength=9.,vel=V((.2,0,1)),cn="03_Wyvern"):
    if nm in O: D.objects.remove(O[nm])
    r_=random.Random(seed); vs=[];fs=[]
    for i in range(N):
        p=V([c[k]+r_.uniform(-1,1)*ext[k] for k in range(3)]); s=size*.42*r_.uniform(.35,1.)**2; d=(vel.normalized()+V([r_.uniform(-.6,.6) for _ in range(3)])).normalized(); L=s*r_.uniform(3.,10.); a=d.orthogonal().normalized()*s; b=d.cross(a); k=len(vs); rings=(-.92,-.6,0.,.6,.92); vs+=[p+d*L*h+(a*cos(q)+b*sin(q))*math.sqrt(1-h*h) for h in rings for q in(0,1.0472,2.0944,3.1416,4.1888,5.2360)]; fs+=[(k+i*6+j,k+i*6+(j+1)%6,k+i*6+6+(j+1)%6,k+i*6+6+j) for i in range(4) for j in range(6)]+[tuple(k+j for j in range(6)),tuple(k+24+j for j in range(6))]
    if "V2_Ember" not in D.materials: q=NT("V2_Ember"); rn=q.n("ShaderNodeNewGeometry").outputs["Random Per Island"]; q.fin(q.emis(q.ramp(rn,[(0,(1,.13,.01)),(1,(1,.40,.07))]),q.mr(rn,0,1,1.5,strength)))
    m=D.meshes.new(nm); m.from_pydata(vs,[],fs); m.materials.append(D.materials["V2_Ember"]); o=D.objects.new(nm,m); D.collections[cn].objects.link(o); o.visible_shadow=False; return o
for o in O:
    if o.animation_data: o.animation_data_clear()
r.engine="BLENDER_EEVEE"; r.use_persistent_data=True; sc.view_settings.exposure=0.; sc.eevee.volumetric_tile_size="2"; print("BASE2 ok",list(W_))
