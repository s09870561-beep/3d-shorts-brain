# US flight gear: move the UVs of the Soviet shoulder boards (and any red/teal trim) onto plain cloth. Glass: no total internal reflection on back faces.
import bpy, numpy as np
from collections import defaultdict
D=bpy.data; a=D.objects['AIRMAN']; me=a.data; uv=me.uv_layers.active.data; px={}
def tex(m):
    if m.name not in px:
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); l=b.inputs['Base Color'].links
        if not l or l[0].from_node.type!='TEX_IMAGE': px[m.name]=None; return None
        i=l[0].from_node.image; w,h=i.size; p=np.empty(w*h*4,np.float32); i.pixels.foreach_get(p); px[m.name]=p.reshape(h,w,4)
    return px[m.name]
def samp(T,u,v): h,w=T.shape[:2]; return T[np.clip((np.asarray(v)%1*h).astype(int),0,h-1),np.clip((np.asarray(u)%1*w).astype(int),0,w-1),:3]
bad=[]; cloth=defaultdict(list)
W=np.array([(i,j,1-i-j) for i in (.1,.33,.6,.8) for j in (.1,.33,.6,.8) if i+j<1])
for p in me.polygons:
    m=me.materials[p.material_index]; T=tex(m)
    if T is None or m.name=='M_Glove': continue
    U=np.array([uv[l].uv[:] for l in p.loop_indices]); c=p.center; S=samp(T,W@U[:3,0],W@U[:3,1]); mx,mn=S.max(1),S.min(1); sat=(mx-mn)/(mx+1e-4); red=((S[:,0]>.30)&(S[:,1]<S[:,0]*.55)).mean(); teal=((S[:,2]>S[:,0]*1.15)&(sat>.25)).mean()
    sh=c.z>1.33 and .07<abs(c.x)<.26
    if sh and (red>.06 or teal>.06): bad.append(p.index)
    if .05<abs(c.x)<.22 and 1.0<c.z<1.4 and c.y>0 and sat.mean()<.6 and red==0 and teal==0: cloth[p.material_index].append((p.area,tuple(U.mean(0))))
# grow to whole boards: neighbours sharing the same UV island patch near the shoulder
vs={v for i in bad for v in me.polygons[i].vertices}
grow=[p.index for p in me.polygons if p.index not in bad and all(v in vs for v in p.vertices)]; bad+=grow
for i in bad:
    p=me.polygons[i]; cl=cloth.get(p.material_index) or [(0,(.5,.5))]; u0=max(cl)[1]; U=np.array([uv[l].uv[:] for l in p.loop_indices]); d=U-U.mean(0); k=min(1,.012/(abs(d).max()+1e-6))
    for l,q in zip(p.loop_indices,d*k+np.array(u0)): uv[l].uv=q
print('re-clothed faces',len(bad),{me.materials[me.polygons[i].material_index].name for i in bad})
for n in('M_ShardGlass','M_RoofGlass'):
    nt=D.materials[n].node_tree; f=next(x for x in nt.nodes if x.type=='FRESNEL')
    if not f.inputs[0].links:
        g=nt.nodes.new('ShaderNodeNewGeometry'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[3].default_value=1.5; mr.inputs[4].default_value=1/1.5; nt.links.new(g.outputs['Backfacing'],mr.inputs[0]); nt.links.new(mr.outputs[0],f.inputs[0])
for x in D.materials['M_ShardGlass'].node_tree.nodes:
    if x.type=='MATH': x.inputs[1].default_value=1.5
    if x.type=='BSDF_GLOSSY': x.inputs[0].default_value=(.8,.84,.85,1)
D.materials['M_AirFlow'].node_tree.nodes['STRENGTH'].inputs[1].default_value=.50
nt=D.materials['M_ShardGlass'].node_tree; lw=next(x for x in nt.nodes if x.type=='LAYER_WEIGHT'); mu=next(x for x in nt.nodes if x.type=='MATH' and x.operation=='MULTIPLY')
if not any(x.type=='MATH' and x.operation=='POWER' for x in nt.nodes):
    lw.inputs[0].default_value=.5; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=5; nt.links.new(lw.outputs['Facing'],pw.inputs[0]); nt.links.new(pw.outputs[0],mu.inputs[0])
