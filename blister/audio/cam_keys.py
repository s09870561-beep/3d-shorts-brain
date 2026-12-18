# Camera speed per frame from the scene's own camera key tables (exact, no Blender needed).
# Proxy for how fast the picture moves: zoom rate (distance/lens, log), orbit rate (az/el), aim travel relative to distance.
import re, math, json, numpy as np, sys
sys.path.insert(0,'skintag/scripts'); import importlib.util
src=open('skintag/scripts/animlib.py').read().split('def ss(')[0].replace('import bpy,math,numpy as np','import math,numpy as np').replace('from mathutils import Vector,Matrix','')
ns={};exec(src,ns);curve=ns['curve']
fa=open('blister/scripts/bl_foot_anim.py',encoding='utf8').read();ma=open('blister/scripts/bl_macro_anim.py',encoding='utf8').read()
F1=eval(re.search(r'^F1=(\(.*?\))',fa,re.M).group(1))
tab=lambda s,n:eval(re.search(n+r'=curve\((\{.*?\})\)',s,re.S).group(1),{'F1':F1})
CA,CB,CM=curve(tab(fa,'CA')),curve(tab(fa,'CB')),curve(tab(ma,'CM'))
def foot(f):
    r,u,o,d,az,el,ln=[float(q) for q in (CA if f<600 else CB)(f)];return np.array([r,u+o,0.]),d,az,el,ln
def macro(f):
    x,z,d,az,el,ln=[float(v) for v in CM(f)];return np.array([x,z,0.]),d,az,el,ln
def speed(g,f):
    a0,d0,z0,e0,l0=g(f-.5);a1,d1,z1,e1,l1=g(f+.5);dm=(d0+d1)/2;lm=(l0+l1)/2
    zoom=abs(math.log((d1/l1)/(d0/l0)))
    orb=math.radians(math.hypot(z1-z0,e1-e0))*1.0
    aim=np.linalg.norm(a1-a0)/dm*lm/36
    return 100*(zoom*.5+orb+aim*.5)   # ~ % of frame per frame
def azrate(g,f): return g(f+.5)[2]-g(f-.5)[2]
def zoom(g,f): a=g(f-.5);b=g(f+.5);return math.log((b[1]/b[4])/(a[1]/a[4]))   # + = pulling out, - = pushing in
NF=1098;out=[];az=[];zm=[]
for f in range(1,NF+1):
    g=macro if 262<=f<=634 else foot
    out.append(speed(g,f));az.append(azrate(g,f));zm.append(zoom(g,f))
json.dump(out,open(sys.argv[1],'w'))
if len(sys.argv)>2: json.dump(dict(speed=out,az=az,zoom=zm),open(sys.argv[2],'w'))
print('ok')
