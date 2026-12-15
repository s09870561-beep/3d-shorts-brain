"""Hook v2 extras: ST_Sheen (sky reflected on the glass roof seen from above) and ST_Spray (frozen glass splash round the boots). Run once after f16_teeth.py."""
import bpy, bmesh, math, random
from mathutils import Vector
D=bpy.data; random.seed(7); W=D.objects['W_ROOT']; IMP=Vector(bpy.context.scene['imp'])
for n in('ST_Sheen','ST_Spray'):
    if n in D.objects: o=D.objects[n]; me=o.data; D.objects.remove(o); D.meshes.remove(me)
HW,EZ,RZ,HL=11.,7.5,13.,30.; SL=math.hypot(HW,RZ-EZ); ca,sa=HW/SL,(RZ-EZ)/SL
def slope(s,u,y,off=0): return Vector((s*(HW-u*ca)+s*sa*off,y,EZ+u*sa+ca*off))
def add(n,bm,m,vs=False): me=D.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(m); o=D.objects.new(n,me); D.collections['05_Station'].objects.link(o); o.parent=W; o.visible_shadow=vs; return o
m=D.materials.get('M_Sheen') or D.materials.new('M_Sheen'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new; m.surface_render_method='BLENDED'; m.use_backface_culling=False
out=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); tr=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); tc=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=.16; ns.inputs['Detail'].default_value=5.; cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.42; cr.color_ramp.elements[0].color=(.10,.24,.42,1); cr.color_ramp.elements[1].position=.66; cr.color_ramp.elements[1].color=(.80,.90,1.,1)
wn=N('ShaderNodeTexWhiteNoise'); wn.noise_dimensions='3D'; sn=N('ShaderNodeVectorMath'); sn.operation='SNAP'; sn.inputs[1].default_value=(1.571,.75,9.); mr=N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=.30; mr.inputs['To Max'].default_value=.68
L(tc.outputs['Object'],ns.inputs['Vector']); L(ns.outputs[0],cr.inputs[0]); L(cr.outputs[0],em.inputs[0]); em.inputs[1].default_value=1.0; L(tc.outputs['Object'],sn.inputs[0]); L(sn.outputs[0],wn.inputs[0]); L(wn.outputs['Value'],mr.inputs['Value']); L(mr.outputs[0],mx.inputs[0]); L(tr.outputs[0],mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0])
bm=bmesh.new()
for s in(1,-1): bm.faces.new([bm.verts.new(p) for p in(slope(s,0,-HL,.012),slope(s,0,HL,.012),slope(s,SL,HL,.012),slope(s,SL,-HL,.012))])
add('ST_Sheen',bm,m)
# spray: object origin = impact point, so scaling it makes the splash open
bm=bmesh.new(); nrm=(slope(1,1,0,1)-slope(1,1,0,0)).normalized(); t1=Vector((0,1,0)); t2=nrm.cross(t1)
rnd=lambda:Vector([random.gauss(0,1) for _ in range(3)]).normalized()
for i in range(210):
    a=random.uniform(0,6.283); el=random.uniform(.10,1.15); r=.16+.62*random.random()**1.4; d=(t1*math.cos(a)+t2*math.sin(a))*math.cos(el)+nrm*math.sin(el)
    c=d*r+(t1*math.cos(a)+t2*math.sin(a))*.10; q=random.choice((.006,.009,.014,.022,.034))*random.uniform(.7,1.3)*(1.15-.6*r); e1=rnd(); e2=(rnd()-e1*rnd().dot(e1)).normalized(); n=e1.cross(e2).normalized()
    k=random.choice((3,4,4,5)); P=[c+(e1*math.cos(j*6.283/k+random.uniform(-.3,.3))+e2*math.sin(j*6.283/k))*q*random.uniform(.6,1.5) for j in range(k)]
    A=[bm.verts.new(p+n*.002) for p in P]; B=[bm.verts.new(p-n*.002) for p in P]; bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[j],B[j],B[(j+1)%k],A[(j+1)%k])) for j in range(k)]
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=add('ST_Spray',bm,D.objects['ST_Shards'].data.materials[0]); o.location=IMP; print('hook fx ok')
# ---- crack web: grows from under the boots by scaling about the impact point
if 'ST_Web' in D.objects: o=D.objects['ST_Web']; me=o.data; D.objects.remove(o); D.meshes.remove(me)
m=D.materials.get('M_Crack') or D.materials.new('M_Crack'); m.use_nodes=True; nt=m.node_tree; b=next(x for x in nt.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.62,.72,.74,1); b.inputs['Roughness'].default_value=.35; b.inputs['Emission Color'].default_value=(.75,.92,1,1); b.inputs['Emission Strength'].default_value=.10
random.seed(12); bm=bmesh.new(); up=nrm*.034; P2=lambda x,y:t1*x+t2*y+up
def line(p,q,w0,w1):
    d=(q-p); s=d.cross(nrm).normalized(); bm.faces.new([bm.verts.new(v) for v in(p+s*w0/2,p-s*w0/2,q-s*w1/2,q+s*w1/2)])
def web(cx,cy,n,R,rings,w):
    A=[6.283*i/n+random.uniform(-.13,.13) for i in range(n)]; rr=[R*(k/rings)**1.7 for k in range(1,rings+1)]; pts=[]
    for a in A:
        L_=R*random.uniform(.55,1.25); a0=a; p=Vector((cx,cy)); row=[]; r=0
        for k in range(rings+3):
            r1=rr[k] if k<rings else rr[-1]+(k-rings+1)*R*.16
            if r1>L_ and k>2: break
            a0+=random.uniform(-.05,.05); q=Vector((cx+math.cos(a0)*r1,cy+math.sin(a0)*r1)); line(P2(*p),P2(*q),w*max(.25,1-r/L_),w*max(.18,1-r1/L_)); row.append(q); p=q; r=r1
            if random.random()<.22 and k>1: e=q+Vector((math.cos(a0+random.choice((-.6,.6))),math.sin(a0+random.choice((-.6,.6)))))*R*.22; line(P2(*q),P2(*e),w*.45,w*.12)
        pts.append(row)
    for i in range(n):
        u,v=pts[i],pts[(i+1)%n]
        for k in range(min(len(u),len(v))):
            if random.random()<(.95 if k<4 else .5): line(P2(*u[k]),P2(*v[k]),w*.55*(1-.5*k/rings),w*.55*(1-.5*k/rings))
web(-.14,0,19,1.0,7,.0029); web(.15,.03,15,.75,6,.0027)
o=add('ST_Web',bm,m); o.location=IMP; print('web ok')
