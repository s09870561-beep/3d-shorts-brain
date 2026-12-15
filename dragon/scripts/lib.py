# shared helpers (exec'd by build.py)
import bpy,math,random,bmesh,sys,os,time
import numpy as np
from mathutils import Vector as V,Matrix as M,Quaternion as Q,Euler
from math import radians as R,sin,cos,pi,exp
D=bpy.data; ROOT="D:/3d shorts/"; AST=ROOT+"assets/dragon/"
def coll(n):
    c=D.collections.get(n)
    if not c: c=D.collections.new(n); bpy.context.scene.collection.children.link(c)
    return c
def link(o,c): coll(c).objects.link(o); return o
def mesh(name,verts,faces,mats,c,smooth=True,idx=None):
    m=D.meshes.new(name); m.from_pydata([tuple(v) for v in verts],[],faces); m.update()
    for x in (mats if isinstance(mats,(list,tuple)) else [mats]): m.materials.append(x)
    if idx is not None: m.polygons.foreach_set("material_index",idx)
    m.polygons.foreach_set("use_smooth",[smooth]*len(m.polygons)); return link(D.objects.new(name,m),c)
def empty(name,c,loc=(0,0,0),s=.3):
    o=D.objects.new(name,None); o.empty_display_size=s; o.location=loc; return link(o,c)
class NT:
    """tiny node-graph builder: sockets or numbers everywhere"""
    def __init__(s,name,kind="MAT"):
        if kind=="MAT":
            s.m=D.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree
        else: s.m=D.worlds.new(name); s.m.use_nodes=True; s.t=s.m.node_tree
        s.t.nodes.clear(); s.out=s.n("ShaderNodeOutputMaterial" if kind=="MAT" else "ShaderNodeOutputWorld")
    def n(s,t,**kw):
        x=s.t.nodes.new(t)
        for k,v in kw.items(): setattr(x,k,v)
        return x
    def put(s,sock,v):
        if v is None: return
        if hasattr(v,"links"): s.t.links.new(v,sock)
        elif sock.type=="RGBA" and len(v)==3: sock.default_value=(*v,1)
        else: sock.default_value=v
    def f(s,op,a,b=None,c=None,clamp=False):
        x=s.n("ShaderNodeMath",operation=op,use_clamp=clamp)
        for i,v in enumerate((a,b,c)): s.put(x.inputs[i],v)
        return x.outputs[0]
    def vf(s,op,a,b=None,sc=None):
        x=s.n("ShaderNodeVectorMath",operation=op); s.put(x.inputs[0],a); s.put(x.inputs[1],b)
        if sc is not None: s.put(x.inputs["Scale"],sc)
        return x.outputs["Value"] if op in("LENGTH","DOT_PRODUCT","DISTANCE") else x.outputs[0]
    def mr(s,v,a,b,c=0.,d=1.,smooth=False):
        x=s.n("ShaderNodeMapRange",interpolation_type="SMOOTHSTEP" if smooth else "LINEAR")
        for i,q in enumerate((v,a,b,c,d)): s.put(x.inputs[i],q)
        return x.outputs[0]
    def mix(s,f,a,b,mode="MIX"):
        x=s.n("ShaderNodeMix",data_type="RGBA",blend_type=mode); s.put(x.inputs[0],f); s.put(x.inputs[6],a); s.put(x.inputs[7],b); return x.outputs[2]
    def ramp(s,v,stops):
        x=s.n("ShaderNodeValToRGB"); e=x.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1) if len(c)==3 else c
        s.put(x.inputs[0],v); return x.outputs[0]
    def noise(s,vec,scale,detail=3,rough=.55,w=None,out=0,dist=0):
        x=s.n("ShaderNodeTexNoise",noise_dimensions="4D" if w is not None else "3D"); s.put(x.inputs["Vector"],vec); s.put(x.inputs["Scale"],scale); s.put(x.inputs["Detail"],detail); s.put(x.inputs["Roughness"],rough); s.put(x.inputs["Distortion"],dist)
        if w is not None: s.put(x.inputs["W"],w)
        return x.outputs[out]
    def vor(s,vec,scale,feature="F1",rnd=1.,out="Distance"):
        x=s.n("ShaderNodeTexVoronoi",feature=feature); s.put(x.inputs["Vector"],vec); s.put(x.inputs["Scale"],scale); s.put(x.inputs["Randomness"],rnd); return x.outputs[out]
    def tc(s,o="Generated",ob=None):
        x=s.n("ShaderNodeTexCoord")
        if ob: x.object=ob
        return x.outputs[o]
    def mp(s,v,loc=None,rot=None,sc=None):
        x=s.n("ShaderNodeMapping"); s.put(x.inputs[0],v)
        for i,q in ((1,loc),(2,rot),(3,sc)): s.put(x.inputs[i],q)
        return x.outputs[0]
    def sep(s,v): x=s.n("ShaderNodeSeparateXYZ"); s.put(x.inputs[0],v); return x.outputs
    def rgb(s,v): x=s.n("ShaderNodeSeparateColor"); s.put(x.inputs[0],v); return x.outputs
    def comb(s,x_,y,z): x=s.n("ShaderNodeCombineXYZ"); [s.put(x.inputs[i],q) for i,q in enumerate((x_,y,z))]; return x.outputs[0]
    def img(s,path,vec=None,nc=False,box=False):
        i=path if isinstance(path,bpy.types.Image) else D.images.load(path,check_existing=True)
        if nc: i.colorspace_settings.name="Non-Color"
        x=s.n("ShaderNodeTexImage",image=i)
        if box: x.projection="BOX"; x.projection_blend=.25
        s.put(x.inputs[0],vec); return x.outputs[0]
    def prop(s,name):
        """scene property, keyframeable, shared by every material"""
        sc=bpy.context.scene
        if name not in sc: sc[name]=0.0
        x=s.n("ShaderNodeAttribute",attribute_type="VIEW_LAYER",attribute_name=name); return x.outputs["Fac"]
    def attr(s,name,o="Fac"): return s.n("ShaderNodeAttribute",attribute_name=name).outputs[o]
    def bump(s,h,st=.5,dist=.02,nrm=None):
        x=s.n("ShaderNodeBump"); s.put(x.inputs["Height"],h); s.put(x.inputs["Strength"],st); s.put(x.inputs["Distance"],dist); s.put(x.inputs["Normal"],nrm); return x.outputs[0]
    def nmap(s,col,st=1.): x=s.n("ShaderNodeNormalMap"); s.put(x.inputs["Color"],col); s.put(x.inputs["Strength"],st); return x.outputs[0]
    def bsdf(s,**kw):
        x=s.n("ShaderNodeBsdfPrincipled"); al=dict(col="Base Color",rough="Roughness",metal="Metallic",nrm="Normal",alpha="Alpha",sss="Subsurface Weight",sssr="Subsurface Scale",ec="Emission Color",es="Emission Strength",spec="Specular IOR Level",coat="Coat Weight",coatr="Coat Roughness",trans="Transmission Weight",ior="IOR",sheen="Sheen Weight")
        for k,v in kw.items(): s.put(x.inputs[al[k]],v)
        return x.outputs[0]
    def fin(s,sh=None,vol=None,blend=False):
        if sh is not None: s.t.links.new(sh,s.out.inputs[0])
        if vol is not None: s.t.links.new(vol,s.out.inputs["Volume"])
        if blend: s.m.surface_render_method="BLENDED"
        return s.m
    def emis(s,c,st): x=s.n("ShaderNodeEmission"); s.put(x.inputs[0],c); s.put(x.inputs[1],st); return x.outputs[0]
    def mixs(s,f,a,b): x=s.n("ShaderNodeMixShader"); s.put(x.inputs[0],f); s.t.links.new(a,x.inputs[1]); s.t.links.new(b,x.inputs[2]); return x.outputs[0]
    def adds(s,a,b): x=s.n("ShaderNodeAddShader"); s.t.links.new(a,x.inputs[0]); s.t.links.new(b,x.inputs[1]); return x.outputs[0]
    def transp(s): return s.n("ShaderNodeBsdfTransparent").outputs[0]
def append(path,names=None,cols=None):
    with D.libraries.load(path) as (a,b):
        if names: b.objects=[n for n in a.objects if n in names or names=="ALL"]
        if cols: b.collections=[n for n in a.collections if n in cols]
    return list(b.objects) if names else list(b.collections)
def ss(x,a=0.,b=1.):
    t=min(1,max(0,(x-a)/(b-a))) if b!=a else float(x>=a); return t*t*(3-2*t)
def aim(p,t,roll=0): return (V(t)-V(p)).to_track_quat('-Z','Y')@Q((0,0,1),R(roll))
