"""Hair pass: the shell tapers into the scalp at the hairline, a wispy alpha edge, fine strands. hair_fix(); hair_mats(). Safe to rerun (taper is applied once)."""
import bpy,numpy as np
D=bpy.data
def _dist(nv,E,L,src,it=200):
    d=np.full(nv,9.);d[src]=0.
    for _ in range(it):
        a=np.minimum(d[E[:,0]]+L,9.);b=np.minimum(d[E[:,1]]+L,9.);nd=d.copy();np.minimum.at(nd,E[:,1],a);np.minimum.at(nd,E[:,0],b)
        if np.allclose(nd,d):break
        d=nd
    return d
def hair_fix(names=("YOU","G1","G2","G3","F1","F2","F3"),taper=.028):
    out=[]
    for n in names:
        o=D.objects[n];me=o.data;hi=next(i for i,m in enumerate(me.materials) if m.name.startswith("M_Hair"));nv=len(me.vertices)
        v=np.zeros(nv*3);me.vertices.foreach_get("co",v);v=v.reshape(-1,3)
        mi=np.zeros(len(me.polygons),int);me.polygons.foreach_get("material_index",mi)
        hf=np.nonzero(mi==hi)[0];hv=np.zeros(nv,bool);ek={}
        for i in hf:
            p=me.polygons[i];vs=list(p.vertices);hv[vs]=True
            for a,b in zip(vs,vs[1:]+vs[:1]):k=(min(a,b),max(a,b));ek[k]=ek.get(k,0)+1
        E=np.array(list(ek.keys()));cnt=np.array(list(ek.values()));L=np.linalg.norm(v[E[:,0]]-v[E[:,1]],axis=1)
        src=np.unique(E[cnt==1].ravel())
        d=_dist(nv,E,L,src) if len(src) else np.full(nv,9.);d[~hv]=9.
        if len(src) and not me.get("hair_taper"):
            nr=np.zeros(nv*3);me.vertices.foreach_get("normal",nr);nr=nr.reshape(-1,3)
            k=0. if n.startswith("G") or n=="YOU" else 1.684-1.640
            off=.006+.018*np.clip((v[:,2]+k-.02-1.56)/.09,0,1);u=np.clip(d/taper,0,1);w=1-u*u*(3-2*u)
            dv=-(nr*(off*w*.85)[:,None])*hv[:,None]
            if me.shape_keys:
                for kb in me.shape_keys.key_blocks:
                    c=np.zeros(nv*3);kb.data.foreach_get("co",c);kb.data.foreach_set("co",(c.reshape(-1,3)+dv).astype(np.float32).ravel())
            me.vertices.foreach_set("co",(v+dv).astype(np.float32).ravel());me["hair_taper"]=1
        for nm,val in(("hedge",d),("hhas",np.ones(nv))):
            a=me.attributes.get(nm) or me.attributes.new(nm,"FLOAT","POINT");a.data.foreach_set("value",val.astype(np.float32))
        me.update();out.append((n,int(hv.sum()),len(src)))
    return out
def hair_mats():
    NT=bpy.app.driver_namespace["rc"]["NT"]
    for a,c in(("dark",(.030,.020,.014)),("brown",(.095,.050,.026)),("blond",(.34,.21,.10)),("black",(.013,.012,.012))):
        m=D.materials["M_Hair_"+a];n=NT(m.node_tree);P=n.n("ShaderNodeAttribute",attribute_name="rest").outputs["Vector"];sp=n.n("ShaderNodeSeparateXYZ",(P,))
        ang=n.m("ARCTAN2",sp.outputs[0],n.m("ADD",sp.outputs[1],.03))
        # strands run front-to-back over the crown: fine across (angle), long along (y,z)
        st=n.n("ShaderNodeTexNoise",{"Vector":n.xyz(n.m("MULTIPLY",ang,260.),n.m("MULTIPLY",sp.outputs[1],7.),n.m("MULTIPLY",sp.outputs[2],7.)),"Scale":1.,"Detail":3.,"Roughness":.6}).outputs[0]
        cl=n.n("ShaderNodeTexNoise",{"Vector":n.xyz(n.m("MULTIPLY",ang,26.),n.m("MULTIPLY",sp.outputs[1],22.),n.m("MULTIPLY",sp.outputs[2],22.)),"Scale":1.,"Detail":4.,"Roughness":.7}).outputs[0]
        h=n.m("ADD",n.m("MULTIPLY",st,.65),n.m("MULTIPLY",cl,.35))
        e=n.n("ShaderNodeAttribute",attribute_name="hedge").outputs["Fac"];has=n.n("ShaderNodeAttribute",attribute_name="hhas").outputs["Fac"]
        col=n.mix(n.mr(h,.30,.72),(*[v*.35 for v in c],1),(*[min(v*2.1,.8) for v in c],1))
        # thin edge: skin shows through, lighter tips
        col=n.mix(n.m("MULTIPLY",n.mr(e,.0,.014,1.,0.),has),col,(*[min(v*1.6,.8) for v in c],1))
        al=n.mr(n.m("ADD",e,n.m("MULTIPLY",n.m("SUBTRACT",st,.5),.020)),.0,.010,0.,1.,True)
        al=n.m("SUBTRACT",1.,n.m("MULTIPLY",has,n.m("SUBTRACT",1.,al)))
        bm=n.n("ShaderNodeBump",{"Strength":.8,"Distance":.006,"Height":h}).outputs[0]
        p=n.n("ShaderNodeBsdfPrincipled",{"Base Color":col,"Roughness":n.mr(cl,.3,.7,.42,.62),"Normal":bm,"Alpha":al,"Sheen Weight":.35,"Sheen Roughness":.45,"Sheen Tint":(*[min(v*3.,.8) for v in c],1),"Specular IOR Level":.4})
        n.n("ShaderNodeOutputMaterial",(p.outputs[0],))
