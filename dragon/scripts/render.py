# blender -b dragon.blend --python render.py -- <pct> <spp> <outdir> <frames 1-30,55,100-200:5>
exec(open("D:/3d shorts/dragon/scripts/rlib.py").read()); a=sys.argv[sys.argv.index("--")+1:]; pct,spp,out=int(a[0]),int(a[1]),a[2]; os.makedirs(out,exist_ok=True); F=[]; info=json.load(open(ROOT+"dragon/scripts/frames.json")); r=sc.render
for p in a[3].split(","): p,_,st=p.partition(":"); q=p.split("-"); F+=list(range(int(q[0]),int(q[-1])+1,int(st or 1)))
r.resolution_percentage=pct; sc.eevee.taa_render_samples=spp; r.use_persistent_data=True; r.use_motion_blur="--nomb" not in a; toggles=set(); [toggles.update(v["hide"]) for v in info.values()]; toggles-={"B_INNER*"}; BIN=[o for o in O if o.name.startswith("BI_")]; V_=O["FX_BLAST"].data; t00=time.time(); r.use_sequencer=False
for f in F:
    p=f"{out}/f_{f:04d}.png"
    if os.path.exists(p) and os.path.getsize(p)>5000: continue
    i=info[str(f)]; useset(i["set"],i["wide"]); hs=set(i["hide"]); [setattr(O[n],"hide_render",n in hs) for n in toggles if n in O]; [setattr(o,"hide_render","B_INNER*" in hs) for o in BIN]; vol(*i["vol"]); cd.dof.use_dof=i["foc"]
    if i["blast"] is not None: V_.filepath=K["GAS"][int(min(len(K["GAS"])-1,max(0,round(i["blast"]))))]
    sc.frame_set(f); r.filepath=p; t=time.time(); bpy.ops.render.render(write_still=True); print("FRAME",f,round(time.time()-t,1),flush=True)
print("DONE",len(F),round(time.time()-t00),"s",flush=True)
