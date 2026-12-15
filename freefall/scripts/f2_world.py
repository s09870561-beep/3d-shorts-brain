# World for the fall. Everything real-scale in metres; W_ROOT sits at z=-altitude so the faller and camera stay near the origin.
import bpy, math, random
D=bpy.data; sc=bpy.context.scene; MP=r"D:\3d shorts\freefall\assets\maps"+"\\"
T=D.collections['01_Terrain']; LC=D.collections['07_Lights_Cam']
for o in [o for o in D.objects if o.name.startswith(('W_','CLOUD_','L_Sun'))]: D.objects.remove(o)
for m in [m for m in D.materials if m.name.startswith(('M_W_','M_Cloud'))]: D.materials.remove(m)
root=D.objects.new('W_ROOT',None); T.objects.link(root); root.empty_display_size=50
def img(n,cs): i=D.images.load(MP+n,check_existing=True); i.reload(); i.colorspace_settings.name=cs; return i
def mathn(nt,op,a,b=None,c=None,cl=False):
    n=nt.nodes.new('ShaderNodeMath'); n.operation=op; n.use_clamp=cl
    for k,v in enumerate((a,b,c)):
        if v is None: continue
        if isinstance(v,(int,float)): n.inputs[k].default_value=v
        else: nt.links.new(v,n.inputs[k])
    return n.outputs[0]
def mix(nt,f,a,b,bt='MIX'):
    n=nt.nodes.new('ShaderNodeMix'); n.data_type='RGBA'; n.blend_type=bt; I=[i for i in n.inputs if i.type=='RGBA']
    if isinstance(f,(int,float)): n.inputs[0].default_value=f
    else: nt.links.new(f,n.inputs[0])
    for s,v in zip(I,(a,b)):
        if isinstance(v,tuple): s.default_value=v
        else: nt.links.new(v,s)
    return next(o for o in n.outputs if o.type=='RGBA')
# aerial haze: in-scatter by view distance, added as emission so it works at any sun angle and costs nothing
def haze(nt,surf,dens,col=(.36,.54,.80,1),mx=.93):
    L=nt.links.new; cd=nt.nodes.new('ShaderNodeCameraData'); geo=nt.nodes.new('ShaderNodeNewGeometry'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); L(geo.outputs['Incoming'],sp.inputs[0])
    up=mathn(nt,'MAXIMUM',mathn(nt,'ABSOLUTE',sp.outputs[2]),.035)      # column of haze: thinner when looking straight down
    f=mathn(nt,'SUBTRACT',1.0,mathn(nt,'EXPONENT',mathn(nt,'MULTIPLY',cd.outputs['View Distance'],-dens)))
    f=mathn(nt,'MULTIPLY',f,mx); e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=col; e.inputs[1].default_value=1.0
    m=nt.nodes.new('ShaderNodeMixShader'); L(f,m.inputs[0]); L(surf,m.inputs[1]); L(e.outputs[0],m.inputs[2]); return m.outputs[0]
def ground(name,ext,col,wat,z,fade=None):
    h=ext/2; me=D.meshes.new(name); n=24 if ext>50000 else 2
    vs=[(-h+ext*i/n,-h+ext*j/n,0) for j in range(n+1) for i in range(n+1)]; me.from_pydata(vs,[],[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)])
    uv=me.uv_layers.new(name='UV'); 
    for l in me.loops: v=me.vertices[l.vertex_index].co; uv.data[l.index].uv=((v.x+h)/ext,(v.y+h)/ext)
    o=D.objects.new(name,me); T.objects.link(o); o.parent=root; o.location.z=z
    m=D.materials.new('M_'+name); me.materials.append(m); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); L=nt.links.new; N=nt.nodes.new
    tc=N('ShaderNodeTexCoord'); a=N('ShaderNodeTexImage'); a.image=img(col,'sRGB'); w=N('ShaderNodeTexImage'); w.image=img(wat,'Non-Color'); L(tc.outputs['UV'],a.inputs[0]); L(tc.outputs['UV'],w.inputs[0])
    b=N('ShaderNodeBsdfPrincipled'); L(a.outputs[0],b.inputs['Base Color'])
    ro=N('ShaderNodeMapRange'); L(w.outputs[0],ro.inputs[0]); ro.inputs[3].default_value=.95; ro.inputs[4].default_value=.30; L(ro.outputs[0],b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.35
    # waves: two scales of noise on the water only
    ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.02; ns.inputs['Detail'].default_value=5; L(tc.outputs['Object'],ns.inputs['Vector']); bp=N('ShaderNodeBump'); bp.inputs['Distance'].default_value=6; L(ns.outputs[0],bp.inputs['Height']); L(mathn(nt,'MULTIPLY',w.outputs[0],.35),bp.inputs['Strength']); L(bp.outputs[0],b.inputs['Normal'])
    out=N('ShaderNodeOutputMaterial'); L(haze(nt,b.outputs[0],1/60000.),out.inputs[0]); o.visible_shadow=False; return o
ground('W_Far',90000,'g_far.jpg','g_far_w.png',-40); ground('W_Near',12000,'g_near.jpg','g_near_w.png',-4); ground('W_Town',2000,'g_town.jpg','g_town_w.png',0)
# ---- sky: Poly Haven HDRI above the horizon, flat haze below; sun peak clamped (the lamp is the key)
w=sc.world or D.worlds.new('World'); sc.world=w; nt=w.node_tree; L=nt.links.new; N=nt.nodes.new
env=next(n for n in nt.nodes if n.type=='TEX_ENVIRONMENT').image; env.packed_file or env.pack(); nt.nodes.clear()
tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.name='SKYROT'; L(tc.outputs['Generated'],mp.inputs[0]); e=N('ShaderNodeTexEnvironment'); e.image=env; L(mp.outputs[0],e.inputs[0])
cl=N('ShaderNodeVectorMath'); cl.operation='MINIMUM'; cl.inputs[1].default_value=(2.2,2.2,2.2); L(e.outputs[0],cl.inputs[0])
sp=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sp.inputs[0]); up=N('ShaderNodeMapRange'); up.interpolation_type='SMOOTHSTEP'; up.inputs[1].default_value=-.01; up.inputs[2].default_value=.24; L(sp.outputs[2],up.inputs[0])
bg=N('ShaderNodeBackground'); L(mix(nt,up.outputs[0],(.36,.54,.80,1),mix(nt,1.0,cl.outputs[0],(1.0,1.0,1.0,1),'MULTIPLY')),bg.inputs[0]); bg.inputs[1].default_value=1.0; bg.name='SKY_BG'
ow=N('ShaderNodeOutputWorld'); L(bg.outputs[0],ow.inputs[0]); 
try: w.sun_threshold=1e6
except Exception as ex: print(ex)
sl=D.lights.new('L_Sun','SUN'); sl.energy=4.2; sl.angle=math.radians(.6); sl.color=(1,.955,.88); so=D.objects.new('L_Sun',sl); LC.objects.link(so); so.rotation_euler=(math.radians(48),0,math.radians(-52))
D.images.load(MP+'clouds.png',check_existing=True)
sc['alt']=6700.0; root.location=(0,0,-6700)
sc.view_settings.exposure=0.0
print('world ok', env.name)
