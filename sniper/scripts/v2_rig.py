# leg-IK posing for the soldier: feet are planted exactly, no sliding (exec after v2_lib.py)
import sys; sys.path.insert(0,r"D:\3d shorts\sniper\scripts"); import v2_ground as VG
yr.location=(0,0,0); yr.rotation_euler=(0,0,0); you.data.pose_position="REST"; bpy.context.view_layer.update()
J={short(b.name):you.matrix_world@b.head_local for b in you.data.bones}; FL=sc["floor"]; you.data.pose_position="POSE"; yr.rotation_euler=(0,0,math.pi/2)
def kf(T,f):
    """monotone cubic through {frame: value or tuple}"""
    k=sorted(T); n=len(k)
    if f<=k[0]: return T[k[0]]
    if f>=k[-1]: return T[k[-1]]
    i=max(j for j in range(n-1) if k[j]<=f); tup=hasattr(T[k[0]],"__len__")
    def one(g):
        y=[g(T[q]) for q in k]; s=[(y[j+1]-y[j])/(k[j+1]-k[j]) for j in range(n-1)]
        def m(j):
            if j==0 or j==n-1: return 0.0 if j==0 else 0.0
            a,b=s[j-1],s[j]
            if a*b<=0: return 0.0
            h0,h1=k[j]-k[j-1],k[j+1]-k[j]; return 3*(h0+h1)/((2*h1+h0)/a+(h1+2*h0)/b)
        h=k[i+1]-k[i]; t=(f-k[i])/h; return (2*t**3-3*t*t+1)*y[i]+(t**3-2*t*t+t)*h*m(i)+(-2*t**3+3*t*t)*y[i+1]+(t**3-t*t)*h*m(i+1)
    return tuple(one(lambda v,c=c:v[c]) for c in range(len(T[k[0]]))) if tup else one(lambda v:v)
cl=lambda x,a=0.,b=1.:max(a,min(b,x))
def sm(a,b,f): t=cl((f-a)/(b-a)); return t*t*(3-2*t)
lp=lambda a,b,t:a+(b-a)*t
ANK=J["LeftFoot"].z-FL
def flat_ankle(x,y,yaw):
    a=math.radians(yaw); sx,sy=x+.062*math.cos(a),y+.062*math.sin(a); return V((x,y,float(VG.G(-sy,sx))+.003-.013+.001+ANK))
def ball(S): return J[S+"ToeBase"]-J[S+"Foot"]
HEEL=V((-.085,0,-ANK))
def planted(S,x,y,yaw,p):
    """ankle, foot delta, toe delta for a foot on the ground: p>0 heel up (pivot at the ball), p<0 toe up (pivot at the heel)"""
    A=flat_ankle(x,y,yaw); Z=Rz(yaw); R_=Z@Ry(p); pv=ball(S) if p>=0 else HEEL; return A+Z@pv-R_@pv,R_,(Z if p>=0 else R_)
MAXS=[0]
def solve(d,P,feet):
    """P = pelvis offset (x,y,z) in soldier space; feet={'Left':(ankle,Rfoot,Rtoe,yaw),..}; fills leg deltas, returns root world location"""
    h0=J["Hips"]; Rh=d.get("Hips",Matrix.Identity(3)); P=V(P); L1=(J["LeftLeg"]-J["LeftUpLeg"]).length; L2=(J["LeftFoot"]-J["LeftLeg"]).length; rest=J["LeftFoot"].z
    root=V((P.x,P.y,-FL+P.z)); off={S:h0+Rh@(J[S+"UpLeg"]-h0) for S in feet}
    for _ in range(4):
        for S,(A_,_r,_t,_y) in feet.items():
            h=root+off[S]; v=A_-h; mx=(L1+L2)*.9965; hor2=v.x**2+v.y**2
            if v.length>mx and hor2<mx*mx: root.z-=(-v.z)-math.sqrt(mx*mx-hor2)
    for S,(A_,Rf,Rt,yaw) in feet.items():
        h=root+off[S]; v=A_-h; D_=v.length; MAXS[0]=max(MAXS[0],D_/(L1+L2)); D_=min(D_,(L1+L2)*.9999); u=v.normalized(); a=(L1*L1-L2*L2+D_*D_)/(2*D_); hh=math.sqrt(max(0,L1*L1-a*a)); yy=math.radians(yaw*.8); pole=V((math.cos(yy),math.sin(yy),0)); pole=(pole-u*pole.dot(u)).normalized(); K=h+u*a+pole*hh; n=pole.cross(u).normalized()
        for nm,p0,p1,r0,r1 in ((S+"UpLeg",h,K,J[S+"UpLeg"],J[S+"Leg"]),(S+"Leg",K,h+u*D_,J[S+"Leg"],J[S+"Foot"])):
            q=(p1-p0).normalized(); x=n.cross(-q); M_=Matrix((x,n,-q)).transposed(); d[nm]=M_@((r1-r0).normalized().rotation_difference(V((0,0,-1))).to_matrix())
        d[S+"Foot"]=Rf; d[S+"ToeBase"]=Rt
    return V((-root.y,root.x,root.z))
