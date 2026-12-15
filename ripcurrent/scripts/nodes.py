"""tiny node helper: N(tree)('ShaderNodeMath', op='ADD')(a,b)"""
class NT:
    def __init__(s,t):s.t=t;t.nodes.clear();s.x=0
    def n(s,ty,inp=(),name=None,**kw):
        q=s.t.nodes.new(ty);s.x+=40;q.location=(s.x,-(s.x*7)%900)
        if name:q.name=q.label=name
        for k,v in kw.items():setattr(q,k,v)
        it=inp.items() if isinstance(inp,dict) else enumerate(inp)
        for k,v in it:
            if v is None:continue
            sk=q.inputs[k]
            if hasattr(v,"is_output") or hasattr(v,"links"):s.t.links.new(v,sk)
            else:sk.default_value=v
        return q
    def m(s,op,*a,clamp=False):return s.n("ShaderNodeMath",a,operation=op,use_clamp=clamp).outputs[0]
    def vm(s,op,*a):
        q=s.n("ShaderNodeVectorMath",a,operation=op);return q.outputs[1] if op in("LENGTH","DOT_PRODUCT","DISTANCE") else q.outputs[0]
    def mr(s,v,a,b,c=0.,d=1.,smooth=False):return s.n("ShaderNodeMapRange",{"Value":v,"From Min":a,"From Max":b,"To Min":c,"To Max":d},interpolation_type="SMOOTHSTEP" if smooth else "LINEAR",clamp=True).outputs[0]
    def mix(s,f,a,b,blend="MIX"):
        q=s.n("ShaderNodeMix",data_type="RGBA",blend_type=blend);q.clamp_factor=True
        I=[i for i in q.inputs if i.type=="RGBA"];F=q.inputs[0]
        for sk,v in((F,f),(I[0],a),(I[1],b)):
            if hasattr(v,"links"):s.t.links.new(v,sk)
            else:sk.default_value=v
        return [o for o in q.outputs if o.type=="RGBA"][0]
    def xyz(s,x=0.,y=0.,z=0.):return s.n("ShaderNodeCombineXYZ",(x,y,z)).outputs[0]
    def img(s,path,vec,raw=True,interp="Linear"):
        import bpy
        q=s.n("ShaderNodeTexImage",{"Vector":vec},interpolation=interp);q.image=bpy.data.images.load(path,check_existing=True)
        if raw:q.image.colorspace_settings.name="Non-Color"
        return q
    def ramp(s,f,stops):
        q=s.n("ShaderNodeValToRGB",{0:f});e=q.color_ramp.elements
        while len(e)>1:e.remove(e[-1])
        e[0].position,e[0].color=stops[0][0],(*stops[0][1],1)
        for p,c in stops[1:]:k=e.new(p);k.color=(*c,1)
        return q.outputs[0]
