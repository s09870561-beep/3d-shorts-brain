"""Jagged glass left in the frame around the hole, plus snapped, bent glazing bars."""
src=open(r"D:\3d shorts\freefall\scripts\f14_fix.py").read(); exec(src[:src.index("me=D.meshes.new('ST_Intact')")].replace("kill('ST_Intact')","kill('ST_Teeth')")); random.seed(31)
m,nt,N,L=newmat('M_Teeth'); lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; b=N('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(.32,.42,.42,1); b.inputs['Roughness'].default_value=.12; t=N('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.80,.88,.87,1); mx=N('ShaderNodeMixShader'); mx.inputs[0].default_value=.42; L(t.outputs[0],mx.inputs[1]); L(b.outputs[0],mx.inputs[2]); o=N('ShaderNodeOutputMaterial'); L(mx.outputs[0],o.inputs[0])
u0,u1=(ri-1)*rh,(ri+2)*rh; y0,y1=-HL+(ci-2)*cw,-HL+(ci+3)*cw; bm=bmesh.new()
def run(fix,a,b,ax,inn):
    p=a
    while p<b-.04:
        w=min(b-p,random.uniform(.10,.46)); h=random.choice((random.uniform(.05,.22),random.uniform(.2,.75))); k=random.uniform(.15,.85); tip=p+w*k; j=random.uniform(.2,.6); pts=[(p,0),(p+w,0),(p+w*(k+(1-k)*j),h*(1-j)*random.uniform(.7,1.2)),(tip,h)]
        P=[slope(1,(fix+inn*d) if ax=='y' else s,s if ax=='y' else fix+inn*d,.02) for s,d in pts]; n=(P[1]-P[0]).cross(P[3]-P[0]).normalized()*.004; A=[bm.verts.new(q+n) for q in P]; B=[bm.verts.new(q-n) for q in P]; bm.faces.new(A); bm.faces.new(B[::-1]); [bm.faces.new((A[i],B[i],B[(i+1)%4],A[(i+1)%4])) for i in range(4)]; p+=w+random.choice((0,0,random.uniform(0,.25)))
run(u0+.01,y0,y1,'y',1); run(u1-.01,y0,y1,'y',-1); run(y0+.016,u0,u1,'u',1); run(y1-.016,u0,u1,'u',-1)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=D.meshes.new('ST_Teeth'); bm.to_mesh(me); bm.free(); me.materials.append(m); o=D.objects.new('ST_Teeth',me); D.collections['05_Station'].objects.link(o); o.parent=W; o.visible_shadow=False
bm=bmesh.new()
def stub(a,d0,bend,l):
    p=Vector(a); d=Vector(d0); prev=None; n=7
    for i in range(n+1):
        x=Vector((0,1,0))*.016; z=d.cross(Vector((0,1,0))).normalized()*.0275; ring=[bm.verts.new(p+x*s+z*t) for s,t in((-1,-1),(1,-1),(1,1),(-1,1))]
        if prev: [bm.faces.new((prev[j],prev[(j+1)%4],ring[(j+1)%4],ring[j])) for j in range(4)]
        prev=ring; p=p+d*l/n; d=(d+Vector((bend[0],bend[1],bend[2]))/n).normalized()
    bm.faces.new(prev)
dn=(slope(1,1,0)-slope(1,0,0)).normalized()
for c in range(ci-1,ci+3):
    y=-HL+c*cw; stub(slope(1,u0,y),dn,(random.uniform(-.2,.2),random.uniform(-.5,.5),-random.uniform(.5,1.8)),random.uniform(.35,1.0)); stub(slope(1,u1,y),-dn,(random.uniform(-.2,.2),random.uniform(-.5,.5),-random.uniform(.3,1.2)),random.uniform(.3,.9))
me=D.meshes.new('ST_TeethBars'); bm.to_mesh(me); bm.free(); me.materials.append(D.materials['green_metal_rust']); o=D.objects.new('ST_TeethBars',me); D.collections['05_Station'].objects.link(o); o.parent=W; print('teeth ok')
