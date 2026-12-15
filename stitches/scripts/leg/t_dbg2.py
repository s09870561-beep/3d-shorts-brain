exec(open("D:/3d shorts/stitches/scripts/leg/a_ext.py").read()); exec(open(WS + "leg/a_sec2.py").read())
_ws=wound_set
def wound_set(w,st,*a): print("   WS",{k:(round(v,5) if isinstance(v,float) else v) for k,v in st.items()},a); return _ws(w,st,*a)
for f in (240,):
    print("F",f); apply(f); print("  ",{k:round(float(sc[k]),4) for k in sc.keys() if k.startswith(("w_","s_","age"))}, D.objects["LEG"].data.materials[0].name, [ (l.name,round(l.data.energy,2),[round(x,2) for x in l.matrix_world.to_quaternion()],round(l.data.angle,3) if l.data.type=="SUN" else round(l.data.shadow_soft_size if hasattr(l.data,"shadow_soft_size") else 0,3), l.hide_render) for l in D.objects if l.type=="LIGHT"])
